from pathlib import Path
import argparse
import subprocess
import pandas as pd
import time

EXPORT_DIR = Path(r"C:\Users\Capstone\Desktop\MalwareAnalysis\Exports")
SCRIPTS_DIR = Path(r"C:\Users\Capstone\Desktop\MalwareAnalysis\Scripts")
PARSER_SCRIPT = SCRIPTS_DIR / "parse_sysmon_xml.py"
MASTER_DATASET = EXPORT_DIR / "master_dataset.csv"


def run_command(cmd: str):
    result = subprocess.run(cmd, shell=True)
    if result.returncode != 0:
        raise RuntimeError(f"Command failed: {cmd}")


def append_to_master(per_run_csv: Path, master_csv: Path):
    new_df = pd.read_csv(per_run_csv)

    if master_csv.exists():
        master_df = pd.read_csv(master_csv)

        if "sample_name" in master_df.columns and "sample_name" in new_df.columns:
            sample_name = new_df.loc[0, "sample_name"]
            master_df = master_df[master_df["sample_name"] != sample_name]

        combined_df = pd.concat([master_df, new_df], ignore_index=True)
    else:
        combined_df = new_df

    combined_df.to_csv(master_csv, index=False)
    print(f"\nUpdated master dataset: {master_csv}")


def countdown(seconds: int):
    print(f"\n[3] Observation window started: {seconds} seconds")
    for remaining in range(seconds, 0, -1):
        if remaining % 30 == 0 or remaining <= 10:
            print(f"  {remaining} seconds remaining...")
        time.sleep(1)
    print("Observation window complete.")


def launch_file(launcher_path: Path):
    ext = launcher_path.suffix.lower()

    if ext == ".bat":
        subprocess.Popen(
            ["cmd", "/c", str(launcher_path)],
            shell=False,
            creationflags=subprocess.CREATE_NEW_PROCESS_GROUP,
        )
    elif ext == ".ps1":
        subprocess.Popen(
            [
                "powershell",
                "-ExecutionPolicy",
                "Bypass",
                "-File",
                str(launcher_path),
            ],
            shell=False,
            creationflags=subprocess.CREATE_NEW_PROCESS_GROUP,
        )
    else:
        raise ValueError(f"Unsupported launcher type: {launcher_path}")


def infer_root_image(launcher_path: Path | None) -> str | None:
    if launcher_path is None:
        return None

    ext = launcher_path.suffix.lower()
    if ext == ".bat":
        return "cmd.exe"
    if ext == ".ps1":
        return "powershell.exe"
    return None


def resolve_launcher(sample_arg: str, launcher_arg: str | None) -> Path | None:
    if launcher_arg:
        launcher_path = Path(launcher_arg).expanduser()
        if not launcher_path.is_absolute():
            launcher_path = (SCRIPTS_DIR / launcher_path).resolve() if not launcher_path.exists() else launcher_path.resolve()
        return launcher_path

    sample_path = Path(sample_arg)
    if sample_path.suffix.lower() in {".bat", ".ps1"}:
        if not sample_path.is_absolute():
            candidate = (SCRIPTS_DIR / sample_path).resolve()
            if candidate.exists():
                return candidate
            candidate = sample_path.resolve()
            if candidate.exists():
                return candidate
        elif sample_path.exists():
            return sample_path

    return None


def sanitize_sample_name(sample_arg: str, launcher_path: Path | None) -> str:
    sample_path = Path(sample_arg)

    if sample_path.suffix.lower() in {".bat", ".ps1"}:
        return sample_path.name

    if launcher_path is not None:
        return launcher_path.name

    return sample_arg


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--sample", required=True, help="Sample name for dataset row, or launcher path")
    parser.add_argument("--label", required=True, choices=["benign", "malware"], help="Label")
    parser.add_argument("--duration", required=True, type=int, help="Observation window in seconds")
    parser.add_argument("--launcher", required=False, help="Path to .bat or .ps1 to auto-launch")
    parser.add_argument("--settle", type=int, default=5, help="Seconds to wait after clearing log before launch")
    parser.add_argument("--root-image", required=False, help="Preferred root image override")
    args = parser.parse_args()

    if args.duration <= 0:
        raise ValueError("--duration must be a positive integer")

    EXPORT_DIR.mkdir(parents=True, exist_ok=True)

    launcher_path = resolve_launcher(args.sample, args.launcher)
    sample_name = sanitize_sample_name(args.sample, launcher_path)

    xml_path = EXPORT_DIR / f"{sample_name}.xml"
    per_run_csv = EXPORT_DIR / f"{sample_name}_features.csv"

    print("\n[1] Clearing Sysmon log...")
    run_command(r'wevtutil cl Microsoft-Windows-Sysmon/Operational')

    if args.settle > 0:
        print(f"\n[2] Waiting {args.settle} seconds after log clear...")
        time.sleep(args.settle)

    preferred_root_image = args.root_image

    if launcher_path:
        if not launcher_path.exists():
            raise FileNotFoundError(f"Launcher not found: {launcher_path}")

        if not preferred_root_image:
            preferred_root_image = infer_root_image(launcher_path)

        print(f"\n[3] Launching automatically: {launcher_path.name}")
        if preferred_root_image:
            print(f"    Preferred root image: {preferred_root_image}")
        launch_file(launcher_path)
    else:
        print("\n[3] Launch the sample/app NOW inside the VM.")
        input("Press Enter immediately after launching it to start the timer...")

    countdown(args.duration)

    print("\n[4] Exporting Sysmon XML...")
    export_cmd = f'wevtutil qe Microsoft-Windows-Sysmon/Operational /f:xml > "{xml_path}"'
    run_command(export_cmd)

    print("\n[5] Parsing XML into per-run CSV...")
    parse_cmd = (
        f'py "{PARSER_SCRIPT}" '
        f'--xml "{xml_path}" '
        f'--out "{per_run_csv}" '
        f'--sample "{sample_name}" '
        f'--label "{args.label}" '
    )

    if preferred_root_image:
        parse_cmd += f'--root-image "{preferred_root_image}" '

    run_command(parse_cmd)

    print("\n[6] Appending row to master dataset...")
    append_to_master(per_run_csv, MASTER_DATASET)

    print("\nDone.")
    print(f"XML file: {xml_path}")
    print(f"Per-run CSV: {per_run_csv}")
    print(f"Master dataset: {MASTER_DATASET}")


if __name__ == "__main__":
    main()