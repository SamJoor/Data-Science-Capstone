import argparse
import ipaddress
import os
from pathlib import Path
from typing import Dict, Iterable, List, Optional, Set, Tuple
import xml.etree.ElementTree as ET

import pandas as pd

PERSISTENCE_KEYWORDS = [
    r"\\software\\microsoft\\windows\\currentversion\\run",
    r"\\software\\microsoft\\windows\\currentversion\\runonce",
    r"\\software\\microsoft\\windows\\currentversion\\policies\\explorer\\run",
    r"\\software\\microsoft\\windows nt\\currentversion\\winlogon",
]

SYSTEM_DIR_PREFIXES = [
    r"c:\\windows",
    r"c:\\program files",
    r"c:\\program files (x86)",
    r"c:\\programdata",
]

ROOT_IGNORE_IMAGES = {
    "conhost.exe",
    "explorer.exe",
    "py.exe",
    "python.exe",
}

INTERPRETER_IMAGES = {
    "cmd.exe",
    "powershell.exe",
    "pwsh.exe",
    "wscript.exe",
    "cscript.exe",
    "python.exe",
    "py.exe",
}


def strip_ns(tag: str) -> str:
    return tag.split("}", 1)[-1] if "}" in tag else tag


def child_by_name(elem, name: str):
    for child in elem:
        if strip_ns(child.tag) == name:
            return child
    return None


def children_by_name(elem, name: str):
    return [child for child in elem if strip_ns(child.tag) == name]


def get_directory(path_str: str) -> str:
    try:
        return os.path.dirname((path_str or "").lower())
    except Exception:
        return ""


def is_system_directory(path_str: str) -> bool:
    p = (path_str or "").lower()
    return any(p.startswith(prefix) for prefix in SYSTEM_DIR_PREFIXES)


def is_persistence_key(target_object: str) -> bool:
    t = (target_object or "").lower()
    return any(keyword in t for keyword in PERSISTENCE_KEYWORDS)


def classify_ip(ip: str) -> str:
    ip = (ip or "").strip().lower()
    if ip in {"", "-"}:
        return "empty"
    if ip in {"localhost"}:
        return "loopback"

    try:
        obj = ipaddress.ip_address(ip)
    except ValueError:
        return "other"

    if obj.is_loopback:
        return "loopback"
    if obj.is_private or obj.is_link_local:
        return "private"
    if obj.is_multicast:
        return "multicast"
    return "public"


def parse_event_data(event) -> Dict[str, str]:
    event_data = child_by_name(event, "EventData")
    data_map: Dict[str, str] = {}
    if event_data is not None:
        for data in children_by_name(event_data, "Data"):
            name = data.attrib.get("Name", "")
            value = data.text.strip() if data.text else ""
            data_map[name] = value
    return data_map


def extract_events(root) -> List[Dict[str, object]]:
    events: List[Dict[str, object]] = []
    for event in root:
        if strip_ns(event.tag) != "Event":
            continue

        system = child_by_name(event, "System")
        if system is None:
            continue

        event_id_elem = child_by_name(system, "EventID")
        if event_id_elem is None or not event_id_elem.text:
            continue

        event_id = event_id_elem.text.strip()
        data_map = parse_event_data(event)

        events.append({
            "event_id": event_id,
            "data": data_map,
        })
    return events


def basename_lower(path_str: str) -> str:
    return os.path.basename((path_str or "").lower())


def find_root_process_guids(
    events: List[Dict[str, object]],
    preferred_root_image: Optional[str] = None,
) -> Tuple[List[str], List[str], str]:
    preferred_root_image = (preferred_root_image or "").strip().lower()

    process_creates = [evt for evt in events if evt["event_id"] == "1"]

    if preferred_root_image:
        matching_guids: List[str] = []
        matching_images: List[str] = []
        for evt in process_creates:
            data = evt["data"]
            image = basename_lower(data.get("Image", ""))
            guid = data.get("ProcessGuid", "")
            if guid and image == preferred_root_image:
                matching_guids.append(guid)
                matching_images.append(image)

        if matching_guids:
            return matching_guids, sorted(set(matching_images)), "preferred_all_matches"

    for evt in process_creates:
        data = evt["data"]
        image = basename_lower(data.get("Image", ""))
        guid = data.get("ProcessGuid", "")
        if guid and image not in ROOT_IGNORE_IMAGES:
            return [guid], [image], "heuristic_first_meaningful"

    return [], [], "none"


def build_process_tree(
    events: List[Dict[str, object]],
    root_guids: Iterable[str],
) -> Tuple[Set[str], Dict[str, str], Dict[str, str], Dict[str, str]]:
    parent_map: Dict[str, str] = {}
    image_map: Dict[str, str] = {}
    command_line_map: Dict[str, str] = {}

    for evt in events:
        if evt["event_id"] != "1":
            continue

        data = evt["data"]
        process_guid = data.get("ProcessGuid", "")
        parent_guid = data.get("ParentProcessGuid", "")
        image = basename_lower(data.get("Image", ""))
        command_line = data.get("CommandLine", "")

        if process_guid:
            parent_map[process_guid] = parent_guid
            image_map[process_guid] = image
            command_line_map[process_guid] = command_line

    roots = {guid for guid in root_guids if guid}
    if not roots:
        # Fallback when root selection fails: use every observed process as part of the run.
        return set(parent_map.keys()), parent_map, image_map, command_line_map

    descendants = set(roots)
    changed = True
    while changed:
        changed = False
        for child_guid, parent_guid in parent_map.items():
            if parent_guid in descendants and child_guid not in descendants:
                descendants.add(child_guid)
                changed = True

    return descendants, parent_map, image_map, command_line_map


def compute_subtree_depth(proc_guid: str, parent_map: Dict[str, str], tracked_guids: Set[str]) -> int:
    depth = 1
    current = proc_guid
    visited: Set[str] = set()

    while True:
        if current in visited:
            break
        visited.add(current)

        parent = parent_map.get(current, "")
        if not parent or parent not in tracked_guids:
            break

        depth += 1
        current = parent

    return depth


def parse_sysmon_xml(
    xml_path: Path,
    sample_name: str,
    label: str,
    preferred_root_image: Optional[str] = None,
) -> pd.DataFrame:
    with open(xml_path, "r", encoding="utf-8", errors="ignore") as f:
        raw = f.read()

    wrapped_xml = f"<Events>\n{raw}\n</Events>"
    root = ET.fromstring(wrapped_xml)

    events = extract_events(root)
    debug_total_events_seen = len(events)
    debug_event_ids = [evt["event_id"] for evt in events]

    root_guids, root_images, root_selection_method = find_root_process_guids(events, preferred_root_image)
    tracked_guids, parent_map, image_map, command_line_map = build_process_tree(events, root_guids)

    total_process_creation_events = 0
    unique_process_names: Set[str] = set()
    interpreter_process_events = 0
    total_command_line_length = 0
    max_command_line_length = 0

    total_file_write_events = 0
    unique_directories_modified: Set[str] = set()
    system_directory_write_count = 0

    total_registry_modification_events = 0
    persistence_key_modifications = 0

    total_outbound_connections = 0
    unique_destination_ips: Set[str] = set()
    unique_ports_contacted: Set[str] = set()
    loopback_connection_events = 0
    private_connection_events = 0
    public_connection_events = 0

    total_dns_queries = 0
    unique_domains_queried: Set[str] = set()

    # If tracking failed completely, do not drop actor events just because ProcessGuid is absent.
    filter_to_tracked = bool(tracked_guids)

    for evt in events:
        event_id = evt["event_id"]
        data = evt["data"]

        actor_guid = data.get("ProcessGuid", "")
        if filter_to_tracked and actor_guid and actor_guid not in tracked_guids:
            continue

        if event_id == "1":
            process_guid = data.get("ProcessGuid", "")
            image = data.get("Image", "")
            command_line = data.get("CommandLine", "")
            if not filter_to_tracked or process_guid in tracked_guids:
                total_process_creation_events += 1
                image_name = basename_lower(image)
                if image_name:
                    unique_process_names.add(image_name)
                    if image_name in INTERPRETER_IMAGES:
                        interpreter_process_events += 1
                cmd_len = len(command_line or "")
                total_command_line_length += cmd_len
                if cmd_len > max_command_line_length:
                    max_command_line_length = cmd_len

        elif event_id == "11":
            target_filename = data.get("TargetFilename", "")
            if target_filename:
                total_file_write_events += 1
                directory = get_directory(target_filename)
                if directory:
                    unique_directories_modified.add(directory)
                if is_system_directory(target_filename):
                    system_directory_write_count += 1

        elif event_id in {"12", "13", "14"}:
            target_object = data.get("TargetObject", "")
            if target_object:
                total_registry_modification_events += 1
                if is_persistence_key(target_object):
                    persistence_key_modifications += 1

        elif event_id == "3":
            destination_ip = data.get("DestinationIp", "")
            destination_port = data.get("DestinationPort", "")
            initiated = data.get("Initiated", "").lower()

            if initiated == "true":
                total_outbound_connections += 1
                if destination_ip and destination_ip != "-":
                    unique_destination_ips.add(destination_ip)
                    ip_class = classify_ip(destination_ip)
                    if ip_class == "loopback":
                        loopback_connection_events += 1
                    elif ip_class == "private":
                        private_connection_events += 1
                    elif ip_class == "public":
                        public_connection_events += 1
                if destination_port and destination_port != "-":
                    unique_ports_contacted.add(destination_port)

        elif event_id == "22":
            query_name = data.get("QueryName", "")
            if query_name:
                total_dns_queries += 1
                unique_domains_queried.add(query_name.lower())

    max_process_tree_depth = 0
    for proc_guid in tracked_guids:
        max_process_tree_depth = max(
            max_process_tree_depth,
            compute_subtree_depth(proc_guid, parent_map, tracked_guids),
        )

    ratio_system_directory_writes = (
        system_directory_write_count / total_file_write_events
        if total_file_write_events > 0 else 0.0
    )

    avg_command_line_length = (
        total_command_line_length / total_process_creation_events
        if total_process_creation_events > 0 else 0.0
    )

    return pd.DataFrame([{
        # Primary project columns
        "sample_name": sample_name,
        "label": label,
        "total_process_creation_events": total_process_creation_events,
        "unique_process_names": len(unique_process_names),
        "max_process_tree_depth": max_process_tree_depth,
        "total_file_write_events": total_file_write_events,
        "unique_directories_modified": len(unique_directories_modified),
        "ratio_system_directory_writes": ratio_system_directory_writes,
        "total_registry_modification_events": total_registry_modification_events,
        "persistence_key_modifications": persistence_key_modifications,
        "total_outbound_connections": total_outbound_connections,
        "unique_destination_ips": len(unique_destination_ips),
        "unique_ports_contacted": len(unique_ports_contacted),

        # Extra telemetry columns that help with safe/emulated samples
        "interpreter_process_events": interpreter_process_events,
        "avg_command_line_length": avg_command_line_length,
        "max_command_line_length": max_command_line_length,
        "total_dns_queries": total_dns_queries,
        "unique_domains_queried": len(unique_domains_queried),
        "loopback_connection_events": loopback_connection_events,
        "private_connection_events": private_connection_events,
        "public_connection_events": public_connection_events,

        # Debug columns
        "debug_total_events_seen": debug_total_events_seen,
        "debug_root_process_guids": ";".join(root_guids),
        "debug_root_images": ";".join(root_images),
        "debug_root_selection_method": root_selection_method,
        "debug_tracked_processes": len(tracked_guids),
        "debug_event_ids": ",".join(debug_event_ids),
    }])


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--xml", required=True, help="Path to input Sysmon XML file")
    parser.add_argument("--out", required=True, help="Path to output CSV file")
    parser.add_argument("--sample", required=True, help="Sample name")
    parser.add_argument("--label", required=True, choices=["benign", "malware"], help="Run label")
    parser.add_argument("--root-image", required=False, help="Preferred root image, e.g. cmd.exe or powershell.exe")
    args = parser.parse_args()

    xml_path = Path(args.xml)
    out_path = Path(args.out)

    if not xml_path.exists():
        raise FileNotFoundError(f"XML file not found: {xml_path}")

    df = parse_sysmon_xml(
        xml_path,
        args.sample,
        args.label,
        preferred_root_image=args.root_image,
    )

    pd.set_option("display.max_columns", None)
    pd.set_option("display.max_colwidth", None)

    print("\nFULL DATAFRAME:\n")
    print(df.to_string(index=False))

    out_path.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(out_path, index=False)
    print(f"\nSaved CSV to: {out_path}")


if __name__ == "__main__":
    main()
