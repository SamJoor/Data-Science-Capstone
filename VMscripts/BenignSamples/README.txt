Benign launcher pack with auto-close wrappers for unattended Windows VM testing.

Use:
1. Keep all files together in one folder in the VM.
2. Run one launcher per capture window, or call them from your automation script.
3. The GUI/browser launchers now auto-close after a short delay.
4. Some files call matching .ps1 files, so do not separate the .bat and .ps1 files.

Notes:
- benign_05_open_explorer.bat kills explorer.exe and restarts it. That can briefly reset the desktop/taskbar.
- benign_18, benign_19, and benign_25 assume msedge.exe works on your VM.
- benign_24_task_create_delete.bat and benign_23_registry_test.bat may raise persistence-like telemetry even though they are benign.
- If any specific app stays open on your VM, increase the timeout before taskkill or add another taskkill target.
