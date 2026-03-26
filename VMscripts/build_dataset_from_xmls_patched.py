from pathlib import Path
import pandas as pd
from parse_sysmon_xml import parse_sysmon_xml

XML_FOLDER = Path(r"C:\Users\Capstone\Desktop\MalwareAnalysis\Exports")
OUTPUT_DATASET = XML_FOLDER / "master_dataset_rebuilt.csv"


def infer_label(filename: str) -> str:
    lower_name = filename.lower()
    if lower_name.startswith("benign"):
        return "benign"
    if lower_name.startswith("malware") or lower_name.startswith("suspicious"):
        return "malware"
    return "unknown"


def infer_root_image(sample_name: str, label: str):
    lower_name = sample_name.lower()

    if lower_name.startswith("benign"):
        return "cmd.exe"

    ps1_keywords = {
        "mass_file_creator",
        "rename_storm",
        "copy_fan_out",
        "extension_changer",
        "archive_churn",
        "base64_string_processor",
        "looping_powershell_utility",
        "localhost_connector",
        "test_web_requester",
        "dns_heavy_script",
        "upload_simulator",
        "beacon_style_timer",
    }

    if any(keyword in lower_name for keyword in ps1_keywords):
        return "powershell.exe"

    if label == "malware":
        return "cmd.exe"

    return None


def main():
    if not XML_FOLDER.exists():
        raise FileNotFoundError(f"XML folder not found: {XML_FOLDER}")

    xml_files = sorted(XML_FOLDER.glob("*.xml"))
    if not xml_files:
        raise FileNotFoundError(f"No XML files found in: {XML_FOLDER}")

    rows = []
    for xml_file in xml_files:
        try:
            sample_name = xml_file.stem
            label = infer_label(xml_file.name)
            root_image = infer_root_image(sample_name, label)

            df = parse_sysmon_xml(
                xml_file,
                sample_name,
                label,
                preferred_root_image=root_image
            )
            rows.append(df.iloc[0].to_dict())
            print(f"Parsed: {xml_file.name}")
        except Exception as e:
            print(f"Failed: {xml_file.name} -> {e}")

    if not rows:
        raise RuntimeError("No XML files were successfully parsed.")

    df = pd.DataFrame(rows)
    df = df.sort_values(["label", "sample_name"]).reset_index(drop=True)
    df.to_csv(OUTPUT_DATASET, index=False)

    print("\nSaved rebuilt dataset to:", OUTPUT_DATASET)
    print(df.head().to_string(index=False))


if __name__ == "__main__":
    main()
