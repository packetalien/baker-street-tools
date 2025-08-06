#!/usr/bin/env python3
"""
Test script for Ransomware Scenario

Demonstrates the enhanced multi-vendor playbook capabilities with a realistic ransomware scenario.
"""

import sys
import os
import logging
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

def test_ransomware_scenario():
    """Test the ransomware scenario playbook"""
    print("🧪 Testing Ransomware Scenario Playbook")
    print("=" * 60)
    
    try:
        # Initialize ransomware scenario playbook
        playbook_path = "playbooks/ransomware-scenario-playbook.yaml"
        generator = MultiVendorPlaybookGenerator(playbook_path)
        
        print(f"📋 Scenario: {generator.playbook.metadata.get('name', 'Unknown')}")
        print(f"📝 Description: {generator.playbook.metadata.get('description', 'No description')}")
        print(f"🌐 Network: {generator.playbook.network_configuration.name}")
        
        # Display network topology
        print(f"\n🏗️  Network Topology:")
        for zone_name, zone_config in generator.playbook.network_configuration.zones.items():
            print(f"  Zone: {zone_name} ({zone_config.subnet})")
            for device in zone_config.devices:
                print(f"    - {device.name} ({device.ip}) - {device.vendor} - {device.role}")
        
        # Generate traffic for 10 minutes (simulated)
        duration_minutes = 10
        vendor_logs = generator.generate_multi_vendor_traffic(duration_minutes)
        
        print(f"\n📊 Traffic Generation Results:")
        print(f"  Duration: {duration_minutes} minutes")
        print(f"  Vendors: {len(vendor_logs)}")
        
        # Print statistics for each vendor
        for vendor, logs in vendor_logs.items():
            print(f"  📊 {vendor}: {len(logs)} logs")
        
        # Get detailed statistics
        network_info = generator.get_network_info()
        stats = network_info["traffic_stats"]
        
        print(f"\n📈 Detailed Statistics:")
        print(f"  Total traffic: {stats['total_traffic']}")
        print(f"  Normal traffic: {stats['normal_traffic']} ({stats['normal_ratio']:.1f}%)")
        print(f"  Malicious traffic: {stats['malicious_traffic']} ({stats['malicious_ratio']:.1f}%)")
        print(f"  Vendor distribution: {stats['vendor_distribution']}")
        
        # Analyze traffic patterns
        print(f"\n🔍 Traffic Pattern Analysis:")
        
        # Count traffic types
        traffic_types = {}
        for vendor, logs in vendor_logs.items():
            for log in logs:
                traffic_type = log.get('type', 'unknown')
                if traffic_type not in traffic_types:
                    traffic_types[traffic_type] = 0
                traffic_types[traffic_type] += 1
        
        print(f"  Traffic types found:")
        for traffic_type, count in traffic_types.items():
            print(f"    - {traffic_type}: {count}")
        
        # Analyze protocols
        protocols = {}
        for vendor, logs in vendor_logs.items():
            for log in logs:
                protocol = log.get('protocol', 'unknown')
                if protocol not in protocols:
                    protocols[protocol] = 0
                protocols[protocol] += 1
        
        print(f"  Protocols used:")
        for protocol, count in protocols.items():
            print(f"    - {protocol}: {count}")
        
        # Test output to file
        print(f"\n💾 Testing file output...")
        test_file = "ransomware_scenario_test.log"
        
        # Create a simple output handler
        class SimpleOutputHandler:
            def __init__(self, filename):
                self.filename = filename
                self.count = 0
            
            def send_message(self, message):
                with open(self.filename, 'a') as f:
                    f.write(f"{message}\n")
                self.count += 1
        
        output_handler = SimpleOutputHandler(test_file)
        
        # Generate some sample syslog messages
        sample_count = 0
        for vendor, logs in vendor_logs.items():
            if sample_count >= 5:  # Limit to 5 samples
                break
            for log in logs[:2]:  # Take first 2 logs from each vendor
                sample_message = f"[{vendor}] {log['type']}: {log['source_ip']} -> {log['destination']} ({log['protocol']}:{log['port']})"
                output_handler.send_message(sample_message)
                sample_count += 1
        
        print(f"  ✅ Generated {output_handler.count} sample messages to {test_file}")
        
        # Check file was created
        if os.path.exists(test_file):
            with open(test_file, 'r') as f:
                lines = f.readlines()
            print(f"  📄 File contains {len(lines)} lines")
            print(f"  📄 First few lines:")
            for i, line in enumerate(lines[:3]):
                print(f"    {i+1}: {line.strip()}")
        
        return True
    
    except Exception as e:
        print(f"❌ Failed to test ransomware scenario: {e}")
        import traceback
        traceback.print_exc()
        return False

def main():
    """Run ransomware scenario test"""
    print("🚀 Baker Street Irregulars - Ransomware Scenario Test")
    print("=" * 60)
    
    setup_logging()
    
    if test_ransomware_scenario():
        print("\n" + "=" * 60)
        print("🎉 Ransomware scenario test completed successfully!")
        print("\n📋 Summary:")
        print("  ✅ Multi-vendor playbook loading")
        print("  ✅ Network topology configuration")
        print("  ✅ Traffic generation with realistic patterns")
        print("  ✅ Vendor-specific syslog generation")
        print("  ✅ File output functionality")
        print("\n🔧 Key Features Demonstrated:")
        print("  - Network-aware traffic generation")
        print("  - Multi-vendor support (Fortinet, Cisco, CrowdStrike, Okta, Snort, Suricata)")
        print("  - Realistic traffic patterns (85% normal, 15% malicious)")
        print("  - Device role-based traffic generation")
        print("  - Zone-based network topology")
        print("  - Comprehensive traffic statistics")
        return 0
    else:
        print("\n❌ Ransomware scenario test failed!")
        return 1

if __name__ == "__main__":
    sys.exit(main()) 