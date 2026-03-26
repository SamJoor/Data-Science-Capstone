import xml.etree.ElementTree as ET
from pathlib import Path
import pandas as pd
import os
import argparse

PERSISTENCE_KEYWORDS = [
    r"\software\microsoft\windows\currentversion\run",
    r"\software\microsoft\windows\currentversion\runonce",
    r"\software\microsoft\windows\currentversion\policies\explorer\run",
    r"\software\microsoft\windows nt\currentversion\winlogon",
]

SYSTEM_DIR_PREFIXES = [
    r"c:\windows",
    r"c:\program files",
    r"c:\program files (x86)",
    r"c:\programdata",
]

# Still ignore background roots by default, but allow caller to override with --root-image
ROOT_IGNORE_IMAGES = {
    "conhost.exe",
    "python.exe",
    "py.exe",
    "explorer.exe",
}

def strip_ns(tag: str) -> str:
    return tag.split("}", 1)[-1] if "}" in tag else tag

def child_by_name(elem, name):
    for child in elem:
        if strip_ns(child.tag) == name:
            return child
    return None

def children_by_name(elem, name):
    return [child for child in elem if strip_ns(child.tag) == name]

def get_directory(path_str: str) -> str:
    try:
        return os.path.dirname(path_str.lower())
    except Exception:
        return ""

def is_system_directory(path_str: str) -> bool:
    p = path_str.lower()
    return any(p.startswith(prefix) for prefix in SYSTEM_DIR_PREFIXES)

def is_persistence_key(target_object: str) -> bool:
    t = target_object.lower()
    return any(keyword in t for keyword in PERSISTENCE_KEYWORDS)

def is_loopback_or_local(ip: str) -> bool:
    ip = (ip or "").strip().lower()
    return ip in {"127.0.0.1", "::1", "-", ""}

def parse_event_data(event):
    event_data = child_by_name(event, "EventData")
    data_map = {}
    if event_data is not None:
        for data in children_by_name(event_data, "Data"):
            name = data.attrib.get("Name", "")
            value = data.text.strip() if data.text else ""
            data_map[name] = value
    return data_map

def extract_events(root):
    events = []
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

def find_root_process_guid(events, preferred_root_image: str | None = None):
    preferred_root_image = (preferred_root_image or "").strip().lower()

    # First try exact preferred image if provided
    if preferred_root_image:
        for evt in events:
            if evt["event_id"] != "1":
                continue
            image = os.path.basename(evt["data"].get("Image", "").lower())
            process_guid = evt["data"].get("ProcessGuid", "")
            if process_guid and image == preferred_root_image:
                return process_guid, image, "preferred"

    # Fallback: first meaningful non-ignored ProcessCreate
    for evt in events:
        if evt["event_id"] != "1":
            continue

        image = os.path.basename(evt["data"].get("Image", "").lower())
        process_guid = evt["data"].get("ProcessGuid", "")

        if not process_guid:
            continue

        if image not in ROOT_IGNORE_IMAGES:
            return process_guid, image, "heuristic"

    return "", "", "none"

def build_process_tree(events, root_guid):
    parent_map = {}
    image_map = {}

    for evt in events:
        if evt["event_id"] != "1":
            continue

        d = evt["data"]
        process_guid = d.get("ProcessGuid", "")
        parent_guid = d.get("ParentProcessGuid", "")
        image = os.path.basename(d.get("Image", "").lower())

        if process_guid:
            parent_map[process_guid] = parent_guid
            image_map[process_guid] = image

    if not root_guid:
        return set(), parent_map, image_map

    descendants = {root_guid}
    changed = True

    while changed:
        changed = False
        for child_guid, parent_guid in parent_map.items():
            if parent_guid in descendants and child_guid not in descendants:
                descendants.add(child_guid)
                changed = True

    return descendants, parent_map, image_map

def compute_subtree_depth(proc_guid, parent_map, tracked_guids):
    depth = 1
    current = proc_guid
    visited = set()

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
    preferred_root_image: str | None = None
) -> pd.DataFrame:
    with open(xml_path, "r", encoding="utf-8", errors="ignore") as f:
        lines = [line.strip() for line in f if line.strip()]

    wrapped_xml = "<Events>\n" + "\n".join(lines) + "\n</Events>"
    root = ET.fromstring(wrapped_xml)

    events = extract_events(root)
    debug_total_events_seen = len(events)
    debug_event_ids = [evt["event_id"] for evt in events]

    root_guid, root_image, root_selection_method = find_root_process_guid(events, preferred_root_image)
    tracked_guids, parent_map, image_map = build_process_tree(events, root_guid)

    total_process_creation_events = 0
    unique_process_names = set()

    total_file_write_events = 0
    unique_directories_modified = set()
    system_directory_write_count = 0

    total_registry_modification_events = 0
    persistence_key_modifications = 0

    total_outbound_connections = 0
    unique_destination_ips = set()
    unique_ports_contacted = set()

    for evt in events:
        event_id = evt["event_id"]
        d = evt["data"]

        actor_guid = d.get("ProcessGuid", "")

        if actor_guid and actor_guid not in tracked_guids:
            continue

        if event_id == "1":
            process_guid = d.get("ProcessGuid", "")
            image = d.get("Image", "")
            if process_guid in tracked_guids:
                total_process_creation_events += 1
                if image:
                    unique_process_names.add(os.path.basename(image.lower()))

        elif event_id == "11":
            target_filename = d.get("TargetFilename", "")
            if target_filename:
                total_file_write_events += 1
                directory = get_directory(target_filename)
                if directory:
                    unique_directories_modified.add(directory)
                if is_system_directory(target_filename):
                    system_directory_write_count += 1

        elif event_id in {"12", "13", "14"}:
            target_object = d.get("TargetObject", "")
            if target_object:
                total_registry_modification_events += 1
                if is_persistence_key(target_object):
                    persistence_key_modifications += 1

        elif event_id == "3":
            destination_ip = d.get("DestinationIp", "")
            destination_port = d.get("DestinationPort", "")
            initiated = d.get("Initiated", "").lower()

            if initiated == "true" and not is_loopback_or_local(destination_ip):
                total_outbound_connections += 1
                unique_destination_ips.add(destination_ip)
                if destination_port:
                    unique_ports_contacted.add(destination_port)

    max_process_tree_depth = 0
    for proc_guid in tracked_guids:
        max_process_tree_depth = max(
            max_process_tree_depth,
            compute_subtree_depth(proc_guid, parent_map, tracked_guids)
        )

    ratio_system_directory_writes = (
        system_directory_write_count / total_file_write_events
        if total_file_write_events > 0 else 0.0
    )

    return pd.DataFrame([{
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
        "debug_total_events_seen": debug_total_events_seen,
        "debug_root_process_guid": root_guid,
        "debug_root_image": root_image,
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
        preferred_root_image=args.root_image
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