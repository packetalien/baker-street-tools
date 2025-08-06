#!/usr/bin/env python3
"""
Debug script to test LestradeDataLoader
"""

import json
import logging
from pathlib import Path
import sys

# Add current directory to path for imports
sys.path.insert(0, str(Path(__file__).parent))

from integration_prototype import LestradeDataLoader

# Setup logging
logging.basicConfig(level=logging.DEBUG, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

def test_data_loading():
    """Test LestradeDataLoader with different paths"""
    print("=== Testing LestradeDataLoader ===")
    
    # Test paths
    test_paths = [
        "data",
        "../lestrade/data", 
        "data/user-patterns.json",
        "data/user-agents.json"
    ]
    
    for path in test_paths:
        print(f"\nTesting path: {path}")
        path_obj = Path(path)
        print(f"  Path exists: {path_obj.exists()}")
        if path_obj.exists():
            print(f"  Is file: {path_obj.is_file()}")
            print(f"  Is directory: {path_obj.is_dir()}")
            if path_obj.is_file():
                try:
                    with open(path_obj, 'r') as f:
                        data = json.load(f)
                        print(f"  JSON loaded successfully, keys: {list(data.keys())}")
                except Exception as e:
                    print(f"  JSON load failed: {e}")
    
    # Test LestradeDataLoader
    print(f"\n=== Testing LestradeDataLoader ===")
    try:
        loader = LestradeDataLoader("data")
        print(f"User profiles loaded: {len(loader.user_profiles)}")
        print(f"User agents loaded: {len(loader.user_agents)}")
        print(f"Categories loaded: {len(loader.categories)}")
        
        if loader.user_profiles:
            print("Sample user profile:")
            profile_name = list(loader.user_profiles.keys())[0]
            print(f"  {profile_name}: {loader.user_profiles[profile_name]['name']}")
        
        if loader.user_agents:
            print("Sample user agent:")
            browser = list(loader.user_agents.keys())[0]
            print(f"  {browser}: {len(loader.user_agents[browser]['versions'])} OS versions")
        
    except Exception as e:
        print(f"LestradeDataLoader failed: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    test_data_loading() 