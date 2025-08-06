#!/usr/bin/env python3
"""
Enhanced Syslog Traffic Manager for Baker Street Labs
Realistic syslog generator with vendor-specific device characteristics and message formats
"""

import argparse
import json
import socket
import time
import logging
import yaml
import random
import ipaddress
from typing import Dict, Any, List
from datetime import datetime
import sys

class EnhancedSyslogTrafficManager:
    """Enhanced traffic manager with realistic device characteristics and message formats"""
    
    def __init__(self, config_file: str):
        """Initialize the enhanced traffic manager with configuration"""
        self.config = self.load_config(config_file)
        self.port_mapping = self.config.get('vendors', {})
        self.setup_logging()
        self.setup_vendor_profiles()
        
    def load_config(self, config_file: str) -> Dict[str, Any]:
        """Load configuration from YAML or JSON file"""
        try:
            with open(config_file, 'r') as f:
                if config_file.endswith('.yaml') or config_file.endswith('.yml'):
                    return yaml.safe_load(f)
                else:
                    return json.load(f)
        except FileNotFoundError:
            print(f"Configuration file {config_file} not found")
            sys.exit(1)
        except Exception as e:
            print(f"Error loading configuration: {e}")
            sys.exit(1)
    
    def setup_logging(self):
        """Setup logging configuration"""
        log_config = self.config.get('logging', {})
        log_file = log_config.get('file_path', './enhanced-syslog-manager.log')
        
        # Create log directory if it doesn't exist
        import os
        log_dir = os.path.dirname(log_file)
        if log_dir and not os.path.exists(log_dir):
            try:
                os.makedirs(log_dir, exist_ok=True)
            except PermissionError:
                # Fallback to current directory if no permission
                log_file = './enhanced-syslog-manager.log'
        
        # Handle different logging formats
        log_format = log_config.get('format', 'default')
        if log_format == 'json':
            format_string = '%(asctime)s - %(levelname)s - %(message)s'
        else:
            format_string = '%(asctime)s - %(levelname)s - %(message)s'
            
        logging.basicConfig(
            level=getattr(logging, log_config.get('level', 'INFO').upper()),
            format=format_string,
            handlers=[
                logging.FileHandler(log_file),
                logging.StreamHandler()
            ]
        )
        self.logger = logging.getLogger(__name__)
    
    def setup_vendor_profiles(self):
        """Setup realistic vendor device profiles"""
        self.vendor_profiles = {
            'cisco': {
                'device_names': [
                    'ASA-01-CORE', 'ASA-02-CORE', 'ASA-DMZ-01', 'ASA-DMZ-02',
                    'FWSM-PRIMARY', 'FWSM-SECONDARY', 'ASA-EDGE-01', 'ASA-EDGE-02',
                    'ROUTER-DC1', 'ROUTER-DC2', 'SWITCH-ACCESS-01', 'SWITCH-ACCESS-02'
                ],
                'os_info': {
                    'type': 'cisco',
                    'name': 'Cisco ASA',
                    'version': '9.8(2)',
                    'family': 'cisco',
                    'platform': 'ASA',
                    'codename': 'ASA',
                    'architecture': 'x86_64'
                },
                'network_ranges': {
                    'internal': ['10.0.0.0/8', '172.16.0.0/12', '192.168.0.0/16'],
                    'external': ['203.0.113.0/24', '198.51.100.0/24', '192.0.2.0/24'],
                    'dmz': ['10.1.1.0/24', '10.2.2.0/24']
                },
                'mac_prefixes': ['00:1B:63', '00:1C:58', '00:1D:45', '00:1E:7D'],
                'message_templates': {
                    'connection_denied': [
                        '%ASA-6-106015: Deny TCP (no connection) from {src_ip}/{src_port} to {dst_ip}/{dst_port}',
                        '%ASA-4-106023: Deny tcp src outside:{src_ip}/{src_port} dst inside:{dst_ip}/{dst_port} by access-group "OUTSIDE_IN" [0x0, 0x0]',
                        '%ASA-3-313001: Denied by ACL {src_ip}, {src_port} -> {dst_ip}, {dst_port}'
                    ],
                    'connection_allowed': [
                        '%ASA-6-106100: access-list OUTSIDE_IN permitted tcp outside/{src_ip}({src_port}) -> inside/{dst_ip}/{dst_port} hit-cnt 1 first hit [0x0, 0x0]',
                        '%ASA-6-302013: Built outbound TCP connection {conn_id} for outside:{src_ip}/{src_port} (192.168.1.1/{src_port}) to inside/{dst_ip}/{dst_port} ({dst_ip}/{dst_port})'
                    ],
                    'threat_detection': [
                        '%ASA-4-400004: IPS:signature {sig_id} {sig_name} from {src_ip} to {dst_ip}',
                        '%ASA-4-400005: IPS:signature {sig_id} {sig_name} from {src_ip} to {dst_ip} (blocked)',
                        '%ASA-4-400006: IPS:signature {sig_id} {sig_name} from {src_ip} to {dst_ip} (permitted)'
                    ],
                    'interface_status': [
                        '%ASA-5-411001: Line protocol on Interface GigabitEthernet0/0, changed state to up',
                        '%ASA-5-411002: Line protocol on Interface GigabitEthernet0/1, changed state to down',
                        '%ASA-6-411003: Interface GigabitEthernet0/0, changed state to up'
                    ]
                }
            },
            'fortinet': {
                'device_names': [
                    'FGT-01-CORE', 'FGT-02-CORE', 'FGT-DMZ-01', 'FGT-DMZ-02',
                    'FGT-EDGE-01', 'FGT-EDGE-02', 'FGT-WAN-01', 'FGT-WAN-02'
                ],
                'os_info': {
                    'type': 'fortinet',
                    'name': 'FortiOS',
                    'version': '6.4.0',
                    'family': 'fortinet',
                    'platform': 'FortiGate',
                    'codename': 'FortiOS',
                    'architecture': 'x86_64'
                },
                'network_ranges': {
                    'internal': ['10.0.0.0/8', '172.16.0.0/12', '192.168.0.0/16'],
                    'external': ['203.0.113.0/24', '198.51.100.0/24', '192.0.2.0/24'],
                    'dmz': ['10.1.1.0/24', '10.2.2.0/24']
                },
                'mac_prefixes': ['00:09:0F', '00:0C:29', '00:0D:60', '00:0E:0C'],
                'message_templates': {
                    'utm_events': [
                        'CEF:0|Fortinet|FortiGate|v6.4.0|0000000013|virus:av|6|src={src_ip} dst={dst_ip} spt={src_port} dpt={dst_port} proto=tcp act=blocked cn1=0 cn2=0 cs1=test cs2=test cs3=test cs4=test cs5=test cs6=test rt={timestamp}',
                        'CEF:0|Fortinet|FortiGate|v6.4.0|0000000014|ips:dos|6|src={src_ip} dst={dst_ip} spt={src_port} dpt={dst_port} proto=tcp act=blocked cn1=0 cn2=0 cs1=test cs2=test cs3=test cs4=test cs5=test cs6=test rt={timestamp}',
                        'CEF:0|Fortinet|FortiGate|v6.4.0|0000000015|webfilter:url|6|src={src_ip} dst={dst_ip} spt={src_port} dpt={dst_port} proto=tcp act=blocked cn1=0 cn2=0 cs1=test cs2=test cs3=test cs4=test cs5=test cs6=test rt={timestamp}'
                    ],
                    'threat_detection': [
                        'CEF:0|Fortinet|FortiGate|v6.4.0|0000000016|virus:av|6|src={src_ip} dst={dst_ip} spt={src_port} dpt={dst_port} proto=tcp act=blocked cn1=0 cn2=0 cs1=Malware.BadThing cs2=test cs3=test cs4=test cs5=test cs6=test rt={timestamp}',
                        'CEF:0|Fortinet|FortiGate|v6.4.0|0000000017|ips:dos|6|src={src_ip} dst={dst_ip} spt={src_port} dpt={dst_port} proto=tcp act=blocked cn1=0 cn2=0 cs1=ET.MALWARE cs2=test cs3=test cs4=test cs5=test cs6=test rt={timestamp}'
                    ]
                }
            }
        }
    
    def generate_realistic_ip(self, network_type: str, vendor: str = 'cisco') -> str:
        """Generate realistic IP address for given network type and vendor"""
        profile = self.vendor_profiles.get(vendor, self.vendor_profiles['cisco'])
        ranges = profile['network_ranges'].get(network_type, profile['network_ranges']['internal'])
        
        # Select a random range
        network_range = random.choice(ranges)
        network = ipaddress.IPv4Network(network_range, strict=False)
        
        # Generate random IP within the range
        network_address = int(network.network_address)
        broadcast_address = int(network.broadcast_address)
        
        # Avoid network and broadcast addresses
        random_ip = random.randint(network_address + 1, broadcast_address - 1)
        return str(ipaddress.IPv4Address(random_ip))
    
    def generate_realistic_mac(self, vendor: str = 'cisco') -> str:
        """Generate realistic MAC address for vendor"""
        profile = self.vendor_profiles.get(vendor, self.vendor_profiles['cisco'])
        prefix = random.choice(profile['mac_prefixes'])
        
        # Generate random suffix
        suffix = ':'.join([f'{random.randint(0, 255):02x}' for _ in range(3)])
        return f"{prefix}:{suffix}"
    
    def generate_realistic_device_name(self, vendor: str = 'cisco') -> str:
        """Generate realistic device name for vendor"""
        profile = self.vendor_profiles.get(vendor, self.vendor_profiles['cisco'])
        return random.choice(profile['device_names'])
    
    def generate_realistic_cisco_message(self) -> str:
        """Generate realistic Cisco ASA syslog message"""
        profile = self.vendor_profiles['cisco']
        
        # Generate realistic IP addresses
        src_ip = self.generate_realistic_ip('external', 'cisco')
        dst_ip = self.generate_realistic_ip('internal', 'cisco')
        src_port = random.randint(1024, 65535)
        dst_port = random.choice([80, 443, 22, 21, 25, 53])
        
        # Select message type and template
        msg_type = random.choice(list(profile['message_templates'].keys()))
        template = random.choice(profile['message_templates'][msg_type])
        
        # Fill template with realistic data
        message = template.format(
            src_ip=src_ip,
            dst_ip=dst_ip,
            src_port=src_port,
            dst_port=dst_port,
            conn_id=random.randint(1000000, 9999999),
            sig_id=random.randint(1000, 9999),
            sig_name=random.choice(['ET MALWARE', 'ET TROJAN', 'ET EXPLOIT', 'ET ATTACK']),
            timestamp=datetime.now().strftime("%b %d %H:%M:%S")
        )
        
        return message
    
    def generate_realistic_fortinet_message(self) -> str:
        """Generate realistic Fortinet FortiGate syslog message"""
        profile = self.vendor_profiles['fortinet']
        
        # Generate realistic IP addresses
        src_ip = self.generate_realistic_ip('external', 'fortinet')
        dst_ip = self.generate_realistic_ip('internal', 'fortinet')
        src_port = random.randint(1024, 65535)
        dst_port = random.choice([80, 443, 22, 21, 25, 53])
        
        # Select message type and template
        msg_type = random.choice(list(profile['message_templates'].keys()))
        template = random.choice(profile['message_templates'][msg_type])
        
        # Fill template with realistic data
        message = template.format(
            src_ip=src_ip,
            dst_ip=dst_ip,
            src_port=src_port,
            dst_port=dst_port,
            timestamp=datetime.now().strftime("%b %d %H:%M:%S")
        )
        
        return message
    
    def generate_realistic_message(self, vendor: str) -> str:
        """Generate realistic syslog message for vendor"""
        if vendor == 'cisco':
            return self.generate_realistic_cisco_message()
        elif vendor == 'fortinet':
            return self.generate_realistic_fortinet_message()
        else:
            # Fallback to original implementation for other vendors
            return self.generate_fallback_message(vendor)
    
    def generate_fallback_message(self, vendor: str) -> str:
        """Fallback message generation for vendors not yet enhanced"""
        timestamp = datetime.now().strftime("%b %d %H:%M:%S")
        
        if vendor == 'crowdstrike':
            return json.dumps({
                "timestamp": datetime.now().isoformat() + "Z",
                "eventType": "DetectionSummaryEvent",
                "aid": f"{random.randint(1000000000,9999999999)}abcdef",
                "ComputerName": f"DESKTOP-{random.randint(100,999)}",
                "UserName": f"user{random.randint(1,100)}",
                "DetectName": "Malware.BadThing",
                "Severity": random.randint(1,5)
            })
        
        elif vendor == 'okta':
            return json.dumps({
                "actor": {
                    "id": f"00u{random.randint(1000000,9999999)}",
                    "type": "User",
                    "alternateId": f"user{random.randint(1,100)}@company.com"
                },
                "client": {
                    "userAgent": {
                        "browser": "CHROME",
                        "os": "WINDOWS"
                    },
                    "ipAddress": f"192.168.1.{random.randint(100,200)}"
                },
                "eventId": f"evt{random.randint(1000000000,9999999999)}",
                "eventType": "user.session.start",
                "outcome": {"result": "SUCCESS"},
                "published": datetime.now().isoformat() + ".000Z",
                "target": [{
                    "id": f"00u{random.randint(1000000,9999999)}",
                    "type": "User",
                    "alternateId": f"user{random.randint(1,100)}@company.com"
                }]
            })
        
        else:
            return f"Test message from {vendor} at {timestamp}"
    
    def send_syslog(self, vendor: str, message: str, count: int = 1, delay: float = 0.1):
        """Send syslog message to specified vendor port"""
        if vendor not in self.port_mapping:
            raise ValueError(f"Vendor {vendor} not configured")
            
        port = self.port_mapping[vendor]['port']
        sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        
        try:
            for i in range(count):
                sock.sendto(message.encode(), ('127.0.0.1', port))
                self.logger.info(f"Sent {vendor} message {i+1}/{count} to port {port}")
                time.sleep(delay)  # Prevent overwhelming
        except Exception as e:
            self.logger.error(f"Error sending {vendor} message: {e}")
        finally:
            sock.close()
    
    def generate_traffic_burst(self, vendor: str, count: int = 10, interval: float = 1.0):
        """Generate burst of realistic traffic for vendor"""
        self.logger.info(f"Generating {count} realistic {vendor} messages")
        
        for i in range(count):
            message = self.generate_realistic_message(vendor)
            self.send_syslog(vendor, message, 1, 0.1)
            time.sleep(interval)
    
    def generate_all_vendors_burst(self, count: int = 5, interval: float = 30.0):
        """Generate burst of realistic traffic for all vendors"""
        for vendor in self.port_mapping.keys():
            self.logger.info(f"Generating realistic traffic for {vendor}")
            self.generate_traffic_burst(vendor, count, interval)
    
    def continuous_traffic(self, duration: int = 300, interval: float = 10.0):
        """Generate continuous realistic traffic"""
        self.logger.info(f"Starting continuous realistic traffic for {duration} seconds")
        
        start_time = time.time()
        while time.time() - start_time < duration:
            vendor = random.choice(list(self.port_mapping.keys()))
            message = self.generate_realistic_message(vendor)
            self.send_syslog(vendor, message, 1, 0.1)
            time.sleep(interval)
    
    def list_vendors(self):
        """List all configured vendors"""
        print("Configured vendors:")
        for vendor, config in self.port_mapping.items():
            print(f"  - {vendor}: {config.get('description', 'No description')}")

def main():
    """Main function"""
    parser = argparse.ArgumentParser(description='Enhanced Syslog Traffic Manager')
    parser.add_argument('--config', default='config/port-mapping.yaml', help='Configuration file')
    parser.add_argument('--vendor', help='Specific vendor to generate traffic for')
    parser.add_argument('--count', type=int, default=10, help='Number of messages to generate')
    parser.add_argument('--interval', type=float, default=1.0, help='Interval between messages')
    parser.add_argument('--continuous', action='store_true', help='Generate continuous traffic')
    parser.add_argument('--duration', type=int, default=300, help='Duration for continuous traffic')
    parser.add_argument('--list', action='store_true', help='List configured vendors')
    
    args = parser.parse_args()
    
    try:
        manager = EnhancedSyslogTrafficManager(args.config)
        
        if args.list:
            manager.list_vendors()
            return
        
        if args.continuous:
            manager.continuous_traffic(args.duration, args.interval)
        elif args.vendor:
            manager.generate_traffic_burst(args.vendor, args.count, args.interval)
        else:
            manager.generate_all_vendors_burst(args.count, args.interval)
            
    except Exception as e:
        print(f"Error: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main() 