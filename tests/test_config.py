# tests/test_config.py
from src.config import load_config
import os

def test_load_config(tmp_path):
    # Create a temporary config file for testing
    test_config_file = tmp_path / "test_config.json"
    test_config_file.write_text('{"pipeline": {"chunk_size": 5000}}')
    
    # Load it
    config = load_config(str(test_config_file))
    
    # Check if it read correctly
    assert config["pipeline"]["chunk_size"] == 5000