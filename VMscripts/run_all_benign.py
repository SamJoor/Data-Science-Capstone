from pathlib import Path
import subprocess
import time

SCRIPTS_DIR = Path(r"C:\Users\Capstone\Desktop\MalwareAnalysis\Scripts")
BENIGN_DIR = Path(r"C:\Users\Capstone\Desktop\MalwareAnalysis\benign_launchers_autoclose")
RUN_CAPTURE = SCRIPTS_DIR / "run_capture.py"

DURATION = 120
PAUSE_BETWEEN_RUNS = 30

LAUNCHERS = [
    "benign_01_open_notepad.bat",
    "benign_02_open_calc.bat",
    "benign_03_open_paint.bat",
    "benign_04_open_cmd.bat",
    "benign_05_open_explorer.bat",
    "benign_06_open_taskmgr.bat",
    "benign_07_open_controlpanel.bat",
    "benign_08_open_settings.bat",
    "benign_09_notepad_create_file.bat",
    "benign_10_create_text_files.bat",
    "benign_11_create_and_rename.bat",
    "benign_12_create_folders.bat",
    "benign_13_copy_files.bat",
    "benign_14_move_file.bat",
    "benign_15_dir_listing.bat",
    "benign_16_netinfo.bat",
    "benign_17_ping_test.bat",
    "benign_18_open_example_site.bat",
    "benign_19_open_wikipedia.bat",
    "benign_20_download_example.bat",
    "benign_21_download_robots.bat",
    "benign_22_make_archive.bat",
    "benign_23_registry_test.bat",
    "benign_24_task_create_delete.bat",
    "benign_25_mixed_activity.bat",
]

def main():
    for i, launcher_name in enumerate(LAUNCHERS, start=1):
        launcher_path = BENIGN_DIR / launcher_name

        if not launcher_path.exists():
            print(f"Skipping missing file: {launcher_path}")
            continue

        sample_name = launcher_path.stem

        cmd = (
            f'py "{RUN_CAPTURE}" '
            f'--sample "{sample_name}" '
            f'--label benign '
            f'--duration {DURATION} '
            f'--launcher "{launcher_path}" '
            f'--settle 5'
        )

        print("\n" + "=" * 70)
        print(f"[{i}/{len(LAUNCHERS)}] Running {launcher_name}")
        print("=" * 70)

        result = subprocess.run(cmd, shell=True)

        if result.returncode != 0:
            print(f"Run failed for {launcher_name}")
        else:
            print(f"Completed {launcher_name}")

        if i < len(LAUNCHERS):
            print(f"Waiting {PAUSE_BETWEEN_RUNS} seconds before next run...")
            time.sleep(PAUSE_BETWEEN_RUNS)

    print("\nAll benign runs completed.")

if __name__ == "__main__":
    main()