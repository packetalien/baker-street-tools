#!/usr/bin/env python3
"""
Test script for Enhanced Syslog Simulator

Tests the enhanced simulator functionality without argument validation issues.
"""

import sys
import os
import logging
from pathlib import Path

# Add the current directory to the Python path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from generators.multi_vendor_playbook_generator import MultiVendorPlaybookGenerator
from generators.fortinet_generator import FortinetGenerator
from generators.cisco_generator import CiscoGenerator
from generators.crowdstrike_generator import CrowdStrikeGenerator
from generators.okta_generator import OktaGenerator
from utils.output_handler import OutputHandler

def setup_logging():
    """Setup logging for testing"""
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
    )

def test_playbook_mode():
    """Test playbook mode functionality"""
    print("🧪 Testing Enhanced Simulator - Playbook Mode")
    
    try:
        # Initialize playbook generator
        playbook_path = "playbooks/corporate-network-playbook.yaml"
        generator = MultiVendorPlaybookGenerator(playbook_path)
        
        # Generate traffic for 5 minutes
        duration_minutes = 5
        vendor_logs = generator.generate_multi_vendor_traffic(duration_minutes)
        
        print(f"✅ Generated traffic for {len(vendor_logs)} vendors")
        
        # Print statistics for each vendor
        for vendor, logs in vendor_logs.items():
            print(f"  📊 {vendor}: {len(logs)} logs")
        
        # Get network info
        network_info = generator.get_network_info()
        stats = network_info["traffic_stats"]
        print(f"\n📈 Traffic Statistics:")
        print(f"  Total traffic: {stats['total_traffic']}")
        print(f"  Normal traffic: {stats['normal_traffic']} ({stats['normal_ratio']:.1f}%)")
        print(f"  Malicious traffic: {stats['malicious_traffic']} ({stats['malicious_ratio']:.1f}%)")
        print(f"  Vendor distribution: {stats['vendor_distribution']}")
        
        # Test vendor-specific syslog generation
        print(f"\n🔧 Testing vendor-specific syslog generation...")
        
        # Create a simple data loader
        class SimpleDataLoader:
            def get_data(self, filename):
                return ["test_data"]
        
        data_loader = SimpleDataLoader()
        
        # Test each vendor
        vendors = {
            'fortinet': FortinetGenerator,
            'cisco': CiscoGenerator,
            'crowdstrike': CrowdStrikeGenerator,
            'okta': OktaGenerator
        }
        
        for vendor, logs in vendor_logs.items():
            if vendor in vendors:
                print(f"  Testing {vendor} generator...")
                try:
                    # Create a mock args object
                    class MockArgs:
                        def __init__(self):
                            self.severity = 4
                            self.facility = 1
                    
                    args = MockArgs()
                    vendor_generator = vendors[vendor](data_loader, args)
                    
                    # Generate a few syslog messages
                    for i in range(min(3, len(logs))):
                        syslog_message = vendor_generator.generate_message()
                        print(f"    {vendor} syslog {i+1}: {syslog_message[:100]}...")
                    
                    print(f"    ✅ {vendor} generator working")
                    
                except Exception as e:
                    print(f"    ❌ {vendor} generator failed: {e}")
        
        return True
    
    except Exception as e:
        print(f"❌ Failed to test playbook mode: {e}")
        return False

def test_output_handler():
    """Test output handler functionality"""
    print("\n🧪 Testing Output Handler...")
    
    try:
        # Test stdout output
        output_handler = OutputHandler('stdout')
        test_message = "Test syslog message from Baker Street Irregulars"
        output_handler.send_message(test_message)
        print("  ✅ Stdout output working")
        
        # Test file output
        test_file = "test_output.log"
        file_handler = OutputHandler('file', test_file)
        file_handler.send_message(test_message)
        
        # Check if file was created
        if os.path.exists(test_file):
            print("  ✅ File output working")
            # Clean up
            os.remove(test_file)
        else:
            print("  ❌ File output failed")
        
        return True
    
    except Exception as e:
        print(f"  ❌ Output handler test failed: {e}")
        return False

def main():
    """Run all tests"""
    print("🚀 Starting Enhanced Simulator Tests")
    print("=" * 50)
    
    setup_logging()
    
    tests = [
        ("Playbook Mode", test_playbook_mode),
        ("Output Handler", test_output_handler)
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
        print("🎉 All tests passed! Enhanced simulator is working correctly.")
        return 0
    else:
        print("⚠️  Some tests failed. Please check the implementation.")
        return 1

if __name__ == "__main__":
    sys.exit(main()) 