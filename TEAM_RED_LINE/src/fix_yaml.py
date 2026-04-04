# fix_yaml.py
import yaml
import os

YAML_PATH = "dataset/Barrel-Detection-6/data.yaml"

# Read current contents
with open(YAML_PATH, "r") as f:
    content = f.read()
print("BEFORE fix:")
print(content)
print("-"*40)

# Build correct absolute paths
base = os.path.abspath("dataset/Barrel-Detection-6")

data = {
    "path": base,
    "train": os.path.join(base, "train", "images"),
    "val":   os.path.join(base, "valid", "images"),
    "test":  os.path.join(base, "test",  "images"),
    "nc":    1,
    "names": ["barrel"]
}

with open(YAML_PATH, "w") as f:
    yaml.dump(data, f, default_flow_style=False)

print("AFTER fix:")
with open(YAML_PATH, "r") as f:
    print(f.read())

print("[OK] data.yaml fixed successfully.")