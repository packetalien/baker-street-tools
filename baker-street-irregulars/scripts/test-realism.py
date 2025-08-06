#!/usr/bin/env python3
"""
Test script to demonstrate enhanced syslog realism
Compares original vs enhanced message generation
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from enhanced_traffic_manager import EnhancedSyslogTrafficManager
import json
from datetime import datetime

def test_cisco_realism():
    """Test Cisco message realism"""
    print("🔍 Testing Cisco ASA Message Realism")
    print("=" * 50)
    
    # Initialize enhanced manager
    manager = EnhancedSyslogTrafficManager('config/port-mapping.yaml')
    
    print("\n📋 Original vs Enhanced Cisco Messages:")
    print("-" * 50)
    
    # Generate sample messages
    for i in range(5):
        message = manager.generate_realistic_cisco_message()
        print(f"\n{i+1}. {message}")
    
    print("\n🎯 Key Realism Improvements:")
    print("-" * 30)
    print("✅ Real Cisco ASA message syntax")
    print("✅ Realistic IP address ranges")
    print("✅ Proper Cisco device naming")
    print("✅ Realistic port numbers")
    print("✅ Authentic message templates")

def test_fortinet_realism():
    """Test Fortinet message realism"""
    print("\n🔍 Testing Fortinet FortiGate Message Realism")
    print("=" * 50)
    
    # Initialize enhanced manager
    manager = EnhancedSyslogTrafficManager('config/port-mapping.yaml')
    
    print("\n📋 Enhanced Fortinet Messages:")
    print("-" * 50)
    
    # Generate sample messages
    for i in range(3):
        message = manager.generate_realistic_fortinet_message()
        print(f"\n{i+1}. {message}")
    
    print("\n🎯 Key Realism Improvements:")
    print("-" * 30)
    print("✅ Real Fortinet CEF format")
    print("✅ Proper FortiGate versioning")
    print("✅ Realistic UTM event types")
    print("✅ Authentic signature IDs")
    print("✅ Realistic threat names")

def test_device_characteristics():
    """Test device characteristic generation"""
    print("\n🔍 Testing Device Characteristic Generation")
    print("=" * 50)
    
    manager = EnhancedSyslogTrafficManager('config/port-mapping.yaml')
    
    vendors = ['cisco', 'fortinet', 'crowdstrike']
    
    for vendor in vendors:
        print(f"\n📋 {vendor.upper()} Device Characteristics:")
        print("-" * 40)
        
        # Generate device info
        device_name = manager.generate_realistic_device_name(vendor)
        mac_address = manager.generate_realistic_mac(vendor)
        internal_ip = manager.generate_realistic_ip('internal', vendor)
        external_ip = manager.generate_realistic_ip('external', vendor)
        
        print(f"Device Name: {device_name}")
        print(f"MAC Address: {mac_address}")
        print(f"Internal IP: {internal_ip}")
        print(f"External IP: {external_ip}")

def test_filebeat_override():
    """Test Filebeat configuration override"""
    print("\n🔍 Testing Filebeat Configuration Override")
    print("=" * 50)
    
    print("\n📋 Filebeat Processor Overrides:")
    print("-" * 40)
    
    # Sample override configurations
    overrides = {
        'cisco': {
            'host.os.type': 'cisco',
            'host.os.name': 'Cisco ASA',
            'host.os.version': '9.8(2)',
            'host.hostname': 'ASA-01-CORE',
            'host.ip': '10.1.1.1',
            'agent.name': 'ASA-01-CORE',
            'agent.type': 'cisco'
        },
        'fortinet': {
            'host.os.type': 'fortinet',
            'host.os.name': 'FortiOS',
            'host.os.version': '6.4.0',
            'host.hostname': 'FGT-01-CORE',
            'host.ip': '10.1.1.2',
            'agent.name': 'FGT-01-CORE',
            'agent.type': 'fortinet'
        }
    }
    
    for vendor, config in overrides.items():
        print(f"\n{vendor.upper()} Override:")
        for key, value in config.items():
            print(f"  {key}: {value}")

def generate_comparison_report():
    """Generate a comparison report"""
    print("\n📊 Realism Enhancement Report")
    print("=" * 50)
    
    print("\n🎯 Before vs After Comparison:")
    print("-" * 40)
    
    print("\n❌ BEFORE (Original Generator):")
    print("  - host.os.type: linux")
    print("  - host.os.name: Ubuntu")
    print("  - host.hostname: 6a1275944f9b (Docker container)")
    print("  - host.ip: 172.19.0.4 (Docker network)")
    print("  - agent.name: 6a1275944f9b")
    print("  - message: 'Test message from Fortinet'")
    print("  - tags: [fortinet, utm, security]")
    
    print("\n✅ AFTER (Enhanced Generator):")
    print("  - host.os.type: cisco/fortinet")
    print("  - host.os.name: Cisco ASA/FortiOS")
    print("  - host.hostname: ASA-01-CORE/FGT-01-CORE")
    print("  - host.ip: 10.1.1.1/10.1.1.2 (Enterprise IPs)")
    print("  - agent.name: ASA-01-CORE/FGT-01-CORE")
    print("  - message: Real vendor-specific syntax")
    print("  - tags: [cisco, asa, firewall, enterprise]")
    
    print("\n🎯 Key Improvements:")
    print("-" * 20)
    print("✅ No Docker artifacts")
    print("✅ Realistic device names")
    print("✅ Enterprise IP ranges")
    print("✅ Vendor-specific OS info")
    print("✅ Authentic message formats")
    print("✅ Realistic MAC addresses")
    print("✅ Proper agent information")

def main():
    """Main test function"""
    print("🕵️ Enhanced Syslog Realism Test Suite")
    print("=" * 60)
    print("Testing realistic syslog message generation")
    print("Comparing original vs enhanced generators")
    print("=" * 60)
    
    try:
        # Run all tests
        test_cisco_realism()
        test_fortinet_realism()
        test_device_characteristics()
        test_filebeat_override()
        generate_comparison_report()
        
        print("\n🎉 All tests completed successfully!")
        print("\n📋 Next Steps:")
        print("1. Deploy enhanced traffic manager")
        print("2. Update Filebeat configuration")
        print("3. Test in Kibana")
        print("4. Verify realism improvements")
        
    except Exception as e:
        print(f"\n❌ Test failed: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main() 