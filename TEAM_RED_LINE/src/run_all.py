# run_all.py — runs the full pipeline in order
import subprocess
import sys

steps = [
    ("Fixing dataset YAML",        ["python", "fix_yaml.py"]),
    ("Training YOLO on barrels",   ["python", "train.py"]),
    ("Running final tracker",      ["python", "tracker_v2.py"]),
    ("Generating evaluation report",["python", "evaluate.py"]),
]

for name, cmd in steps:
    print(f"\n{'='*55}")
    print(f"  STEP: {name}")
    print(f"{'='*55}")
    result = subprocess.run(cmd)
    if result.returncode != 0:
        print(f"[ERROR] Step failed: {name}")
        print("Fix the error above and re-run this step manually.")
        sys.exit(1)

print("\n ALL STEPS COMPLETE — check runs/ folder for outputs")