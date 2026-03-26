from pathlib import Path
from datetime import datetime
lab = Path(r"C:\LabSamples\04_mixed_interpreter_runner")
lab.mkdir(parents=True, exist_ok=True)
with open(lab / "mixed.log", "a", encoding="utf-8") as f:
    f.write(f"[{datetime.now().isoformat()}] python helper ran\n")
