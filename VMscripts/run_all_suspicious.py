from pathlib import Path
import subprocess
import time

SCRIPTS_DIR = Path(r"C:\Users\Capstone\Desktop\MalwareAnalysis\Scripts")
SUSPICIOUS_DIR = Path(r"C:\Users\Capstone\Desktop\MalwareAnalysis\safe_capstone_samples")
RUN_CAPTURE = SCRIPTS_DIR / "run_capture.py"

DURATION = 120
PAUSE_BETWEEN_RUNS = 30

LAUNCHERS = [
    "01_burst_process_launcher.bat",
    "02_repeated_shell_wrapper.bat",
    "03_deep_process_tree.bat",
    "04_mixed_interpreter_runner.bat",
    "05_rapid_process_churn.bat",
    "06_system_info_collector.bat",
    "07_process_lister.bat",
    "08_network_config_collector.bat",
    "09_user_group_enumerator.bat",
    "10_directory_inventory_scanner.bat",
    "11_mass_file_creator.ps1",
    "12_rename_storm.ps1",
    "13_copy_fan_out.ps1",
    "14_extension_changer.ps1",
    "15_archive_churn.ps1",
    "16_long_commandline_runner.bat",
    "17_base64_string_processor.ps1",
    "18_env_variable_heavy.bat",
    "19_looping_powershell_utility.ps1",
    "20_helper_drop_simulation.bat",
    "21_localhost_connector.ps1",
    "22_test_web_requester.ps1",
    "23_dns_heavy_script.ps1",
    "24_upload_simulator.ps1",
    "25_beacon_style_timer.ps1",
]


def main():
    for i, launcher_name in enumerate(LAUNCHERS, start=1):
        launcher_path = SUSPICIOUS_DIR / launcher_name

        if not launcher_path.exists():
            print(f"Skipping missing file: {launcher_path}")
            continue

        base_name = launcher_path.stem
        sample_name = f"malware_{base_name}"

        cmd = (
            f'py "{RUN_CAPTURE}" '
            f'--sample "{sample_name}" '
            f'--label malware '
            f'--duration {DURATION} '
            f'--launcher "{launcher_path}" '
            f'--settle 5'
        )

        print("\n" + "=" * 70)
        print(f"[{i}/{len(LAUNCHERS)}] Running {launcher_name}")
        print(f"Sample name -> {sample_name}")
        print("=" * 70)

        result = subprocess.run(cmd, shell=True)

        if result.returncode != 0:
            print(f"Run failed for {launcher_name}")
        else:
            print(f"Completed {launcher_name}")

        if i < len(LAUNCHERS):
            print(f"Waiting {PAUSE_BETWEEN_RUNS} seconds before next run...")
            time.sleep(PAUSE_BETWEEN_RUNS)

    print("\nAll suspicious runs completed.")


if __name__ == "__main__":
    main()
