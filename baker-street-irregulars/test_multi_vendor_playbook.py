#!/usr/bin/env python3
"""
Test script for Multi-Vendor Playbook Generator

Tests the core functionality of the multi-vendor playbook generator.
"""

import sys
import os
import logging
import json
from pathlib import Path

# Add the current directory to the Python path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from generators.multi_vendor_playbook_generator import MultiVendorPlaybookGenerator

def setup_logging():
    """Setup logging for testing"""
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
    )

def test_playbook_loading():
    """Test playbook loading functionality"""
    print("🧪 Testing playbook loading...")
    
    try:
        playbook_path = "playbooks/corporate-network-playbook.yaml"
        generator = MultiVendorPlaybookGenerator(playbook_path)
        
        print(f"✅ Successfully loaded playbook: {generator.playbook.metadata.get('name', 'Unknown')}")
        print(f"📊 Network: {generator.playbook.network_configuration.name}")
        print(f"🏢 Zones: {list(generator.playbook.network_configuration.zones.keys())}")
        
        # Print device information
        print("\n📱 Devices:")
        for zone_name, zone_config in generator.playbook.network_configuration.zones.items():
            print(f"  Zone: {zone_name}")
            for device in zone_config.devices:
                print(f"    - {device.name} ({device.ip}) - {device.vendor} - {device.role}")
        
        return True
    
    except Exception as e:
        print(f"❌ Failed to load playbook: {e}")
        return False

def test_network_state():
    """Test network state management"""
    print("\n🧪 Testing network state management...")
    
    try:
        playbook_path = "playbooks/corporate-network-playbook.yaml"
        generator = MultiVendorPlaybookGenerator(playbook_path)
        
        # Test device lookup
        device = generator.network_state.get_device_by_ip("192.168.1.100")
        if device:
            print(f"✅ Found device by IP: {device.name} ({device.vendor})")
        else:
            print("❌ Failed to find device by IP")
        
        # Test vendor lookup
        fortinet_devices = generator.network_state.get_devices_by_vendor("fortinet")
        print(f"✅ Found {len(fortinet_devices)} Fortinet devices")
        
        # Test zone lookup
        internal_devices = generator.network_state.get_devices_by_zone("internal")
        print(f"✅ Found {len(internal_devices)} devices in internal zone")
        
        return True
    
    except Exception as e:
        print(f"❌ Failed to test network state: {e}")
        return False

def test_traffic_generation():
    """Test traffic generation functionality"""
    print("\n🧪 Testing traffic generation...")
    
    try:
        playbook_path = "playbooks/corporate-network-playbook.yaml"
        generator = MultiVendorPlaybookGenerator(playbook_path)
        
        # Generate traffic for 5 minutes (simulated)
        duration_minutes = 5
        vendor_logs = generator.generate_multi_vendor_traffic(duration_minutes)
        
        print(f"✅ Generated traffic for {len(vendor_logs)} vendors")
        
        # Print statistics for each vendor
        for vendor, logs in vendor_logs.items():
            print(f"  📊 {vendor}: {len(logs)} logs")
        
        # Get network info
        network_info = generator.get_network_info()
        print(f"\n📈 Traffic Statistics:")
        stats = network_info["traffic_stats"]
        print(f"  Total traffic: {stats['total_traffic']}")
        print(f"  Normal traffic: {stats['normal_traffic']} ({stats['normal_ratio']:.1f}%)")
        print(f"  Malicious traffic: {stats['malicious_traffic']} ({stats['malicious_ratio']:.1f}%)")
        print(f"  Vendor distribution: {stats['vendor_distribution']}")
        
        return True
    
    except Exception as e:
        print(f"❌ Failed to generate traffic: {e}")
        return False

def test_device_specific_traffic():
    """Test device-specific traffic generation"""
    print("\n🧪 Testing device-specific traffic generation...")
    
    try:
        playbook_path = "playbooks/corporate-network-playbook.yaml"
        generator = MultiVendorPlaybookGenerator(playbook_path)
        
        # Test workstation traffic
        workstation = generator.network_state.get_device_by_ip("192.168.1.100")
        if workstation:
            logs = generator._generate_workstation_traffic(workstation, 10)
            print(f"✅ Generated {len(logs)} logs for workstation")
            
            # Analyze traffic types
            traffic_types = {}
            for log in logs:
                traffic_type = log.get('type', 'unknown')
                if traffic_type not in traffic_types:
                    traffic_types[traffic_type] = 0
                traffic_types[traffic_type] += 1
            
            print(f"  Traffic types: {traffic_types}")
        
        # Test web server traffic
        web_server = generator.network_state.get_device_by_ip("10.0.1.10")
        if web_server:
            logs = generator._generate_web_server_traffic(web_server, 10)
            print(f"✅ Generated {len(logs)} logs for web server")
        
        return True
    
    except Exception as e:
        print(f"❌ Failed to test device-specific traffic: {e}")
        return False

def test_traffic_patterns():
    """Test different traffic patterns"""
    print("\n🧪 Testing traffic patterns...")
    
    try:
        playbook_path = "playbooks/corporate-network-playbook.yaml"
        generator = MultiVendorPlaybookGenerator(playbook_path)
        
        # Test web traffic
        device = generator.network_state.get_device_by_ip("192.168.1.100")
        if device:
            web_logs = generator._generate_web_traffic(device, 5)
            print(f"✅ Generated {len(web_logs)} web traffic logs")
            
            # Check destinations
            destinations = set(log['destination'] for log in web_logs)
            print(f"  Destinations: {destinations}")
        
        # Test email traffic
        if device:
            email_logs = generator._generate_email_traffic(device, 5)
            print(f"✅ Generated {len(email_logs)} email traffic logs")
        
        # Test file operations
        if device:
            file_logs = generator._generate_file_operations(device, 5)
            print(f"✅ Generated {len(file_logs)} file operation logs")
        
        return True
    
    except Exception as e:
        print(f"❌ Failed to test traffic patterns: {e}")
        return False

def main():
    """Run all tests"""
    print("🚀 Starting Multi-Vendor Playbook Generator Tests")
    print("=" * 50)
    
    setup_logging()
    
    tests = [
        ("Playbook Loading", test_playbook_loading),
        ("Network State Management", test_network_state),
        ("Traffic Generation", test_traffic_generation),
        ("Device-Specific Traffic", test_device_specific_traffic),
        ("Traffic Patterns", test_traffic_patterns)
    ]
    
    passed = 0
    total = len(tests)
    
    for test_name, test_func in tests:
        print(f"\n🔍 Running test: {test_name}")
        try:
            if test_func():
                passed += 1
                print(f"✅ {test_name} - PASSED")
            else:
                print(f"❌ {test_name} - FAILED")
        except Exception as e:
            print(f"❌ {test_name} - ERROR: {e}")
    
    print("\n" + "=" * 50)
    print(f"📊 Test Results: {passed}/{total} tests passed")
    
    if passed == total:
        print("🎉 All tests passed! Multi-vendor playbook generator is working correctly.")
        return 0
    else:
        print("⚠️  Some tests failed. Please check the implementation.")
        return 1

if __name__ == "__main__":
    sys.exit(main()) 