#!/usr/bin/env python3
import yaml
from pathlib import Path

print("=" * 80)
print("DEBUGGING config.yaml")
print("=" * 80)

config_file = "config.yaml"

if not Path(config_file).exists():
    print(f"❌ File not found: {config_file}")
else:
    print(f"✓ File exists: {config_file}")
    
    print("\n1. RAW FILE CONTENT:")
    with open(config_file, 'r', encoding='utf-8') as f:
        raw = f.read()
    print(repr(raw))
    
    print("\n2. PARSED YAML:")
    with open(config_file, 'r', encoding='utf-8') as f:
        config = yaml.safe_load(f)
    print(config)
    
    if isinstance(config, dict):
        print("\n3. KEYS FOUND:")
        for key in config.keys():
            print(f"  - '{key}': {config[key]}")
    else:
        print(f"\n❌ PROBLEM: Config is {type(config)}, not dict!")

print("\n" + "=" * 80)