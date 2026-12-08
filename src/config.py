# src/config.py
import json
import os

def load_config(config_path="config.json"):
    """Loads the configuration from a JSON file."""
    if not os.path.exists(config_path):
        raise FileNotFoundError(f"Config file not found at {config_path}")
        
    with open(config_path, 'r') as f:
        config = json.load(f)
        
    return config

if __name__ == "__main__":
    # Quick test
    cfg = load_config()
    print("Config loaded successfully:")
    print(cfg)