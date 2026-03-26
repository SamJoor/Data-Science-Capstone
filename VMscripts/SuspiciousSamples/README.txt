Safe Capstone Samples
======================

Purpose
-------
These files are SAFE, non-destructive Windows lab samples intended to generate Sysmon telemetry for an academic malware-detection capstone WITHOUT using live malware.

Labeling
--------
Use these as:
- suspicious_emulated = 1

Do NOT describe them as real malware. Suggested wording:
"controlled, non-destructive suspicious behavior emulation samples executed in an isolated Windows VM"

Requirements
------------
- Windows VM
- Sysmon installed and logging
- PowerShell available
- Optional: Python for sample 04 (it falls back gracefully if Python is unavailable)

How to run
----------
1. Copy this folder into your VM.
2. Open Command Prompt or PowerShell as a normal user inside the VM.
3. Create the working folder if needed:
   mkdir C:\LabSamples
4. Run ONE numbered sample at a time.
5. Let it run to completion (most self-limit to around 90-120 seconds).
6. Export Sysmon logs after each run.
7. Clean C:\LabSamples between runs if you want cleaner outputs.

Safety boundaries
-----------------
These samples do NOT:
- create persistence
- modify startup items, services, or scheduled tasks
- disable security controls
- steal credentials
- exfiltrate data
- encrypt or destroy files
- download and execute remote content

Notes
-----
- Network-related samples use localhost or benign public names.
- Samples 21, 22, 24, and 25 are most useful if you start a simple local listener/server on 127.0.0.1, but they remain harmless even if nothing is listening.
- All file writes stay under C:\LabSamples.

Suggested local listeners (optional)
------------------------------------
HTTP listener:
  python -m http.server 8080

TCP listener:
  ncat -l 9001

Execution policy tip
--------------------
If PowerShell blocks a script, run it like:
  powershell -NoProfile -ExecutionPolicy Bypass -File .\11_mass_file_creator.ps1
