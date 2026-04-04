# upload_model.py
# Run this script to encode your best.pt as base64 and set it as a Railway env var
# This is the easiest way to include your model without Git LFS

import base64
import os

MODEL_PATH = "runs/detect/runs/train/barrel_model/weights/best.pt"

# Also check alternate paths
alt_paths = [
    "runs/train/barrel_model/weights/best.pt",
    "runs/detect/runs/train/barrel_model/weights/best.pt",
    "runs/detect/runs/train/barrel_model2/weights/best.pt",
    "runs/detect/runs/train/barrel_model3/weights/best.pt",
    "model/best.pt",
]

found = None
for p in alt_paths:
    if os.path.exists(p):
        found = p
        break

if not found:
    print("[ERROR] best.pt not found in any expected location.")
    print("Searched:")
    for p in alt_paths:
        print(f"  {p}")
else:
    size_mb = os.path.getsize(found) / 1e6
    print(f"[OK] Found model: {found} ({size_mb:.1f} MB)")
    
    # Copy to model/ folder for deployment
    import shutil
    os.makedirs("model", exist_ok=True)
    shutil.copy2(found, "model/best.pt")
    print("[OK] Copied to model/best.pt")
    print()
    print("Next steps:")
    print("  git add model/best.pt")
    print("  git commit -m 'Add trained model weights'")
    print("  git push")
    print()
    print("NOTE: If best.pt is >100MB, use Git LFS:")
    print("  git lfs install")
    print("  git lfs track '*.pt'")
    print("  git add .gitattributes")
    print("  git add model/best.pt")
    print("  git commit -m 'Add model via LFS'")
    print("  git push")
