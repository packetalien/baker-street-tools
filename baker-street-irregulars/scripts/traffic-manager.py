#!/usr/bin/env python3
"""
Syslog Traffic Manager for Baker Street Labs
Enhanced syslog generator with port mapping and vendor-specific processing
"""

import argparse
import json
import socket
import time
import logging
import yaml
from typing import Dict, Any, List
from datetime import datetime
import random
import sys

class SyslogTrafficManager:
    """Manages syslog traffic generation with vendor-specific port mapping"""
    
    def __init__(self, config_file: str):
        """Initialize the traffic manager with configuration"""
        self.config = self.load_config(config_file)
        self.port_mapping = self.config.get('vendors', {})
        self.setup_logging()
        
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
        log_file = log_config.get('file_path', './syslog-manager.log')
        
        # Create log directory if it doesn't exist
        import os
        log_dir = os.path.dirname(log_file)
        if log_dir and not os.path.exists(log_dir):
            try:
                os.makedirs(log_dir, exist_ok=True)
            except PermissionError:
                # Fallback to current directory if no permission
                log_file = './syslog-manager.log'
        
        logging.basicConfig(
            level=getattr(logging, log_config.get('level', 'INFO').upper()),
            format=log_config.get('format', '%(asctime)s - %(levelname)s - %(message)s'),
            handlers=[
                logging.FileHandler(log_file),
                logging.StreamHandler()
            ]
        )
        self.logger = logging.getLogger(__name__)
    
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
    
    def send_sample_message(self, vendor: str, count: int = 1):
        """Send sample message for specified vendor"""
        if vendor not in self.port_mapping:
            raise ValueError(f"Vendor {vendor} not configured")
        
        sample_message = self.port_mapping[vendor].get('sample_message', '')
        if not sample_message:
            self.logger.warning(f"No sample message configured for {vendor}")
            return
        
        self.send_syslog(vendor, sample_message, count)
    
    def send_all_vendors_sample(self, count: int = 1):
        """Send sample messages for all configured vendors"""
        for vendor in self.port_mapping.keys():
            self.logger.info(f"Sending sample messages for {vendor}")
            self.send_sample_message(vendor, count)
    
    def generate_realistic_message(self, vendor: str) -> str:
        """Generate realistic syslog message for vendor"""
        timestamp = datetime.now().strftime("%b %d %H:%M:%S")
        
        if vendor == 'fortinet':
            return f"CEF:0|Fortinet|FortiGate|v6.4.0|0000000013|virus:av|6|src=192.168.1.{random.randint(100,200)} dst=10.0.0.{random.randint(1,50)} spt={random.randint(1024,65535)} dpt=80 proto=tcp act=blocked cn1=0 cn2=0 cs1=test cs2=test cs3=test cs4=test cs5=test cs6=test rt={timestamp}"
        
        elif vendor == 'cisco':
            return f"CEF:0|Cisco|ASA|9.8.2|106015|Deny TCP (no connection) from 192.168.1.{random.randint(100,200)}/{random.randint(1024,65535)} to 10.0.0.{random.randint(1,50)}/80"
        
        elif vendor == 'crowdstrike':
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
        
        elif vendor == 'snort':
            return f"[**] [{random.randint(1,9999)}:{random.randint(1000000,9999999)}:{random.randint(1,10)}] ICMP test detected [**] [Classification: (null)] [Priority: {random.randint(0,3)}] {{ICMP}} 192.168.1.{random.randint(100,200)} -> 10.0.0.{random.randint(1,50)}"
        
        elif vendor == 'suricata':
            return json.dumps({
                "timestamp": datetime.now().isoformat() + "+0000",
                "event_type": "alert",
                "alert": {
                    "signature": "ET MALWARE Suspicious User-Agent",
                    "signature_id": random.randint(2000000,2999999),
                    "gid": 1,
                    "rev": 1,
                    "category": "Malware",
                    "severity": random.randint(1,3)
                },
                "flow_id": random.randint(1000000000,9999999999),
                "in_iface": "eth0",
                "src_ip": f"192.168.1.{random.randint(100,200)}",
                "src_port": random.randint(1024,65535),
                "dest_ip": f"10.0.0.{random.randint(1,50)}",
                "dest_port": 80,
                "proto": "TCP",
                "app_proto": "http"
            })
        
        elif vendor == 'zeek':
            return json.dumps({
                "ts": time.time(),
                "uid": f"C{random.randint(1000000000,9999999999)}abcdef",
                "id.orig_h": f"192.168.1.{random.randint(100,200)}",
                "id.orig_p": random.randint(1024,65535),
                "id.resp_h": f"10.0.0.{random.randint(1,50)}",
                "id.resp_p": 80,
                "proto": "tcp",
                "service": "http",
                "duration": random.uniform(0.1, 10.0),
                "orig_bytes": random.randint(100, 10000),
                "resp_bytes": random.randint(100, 10000),
                "conn_state": "SF",
                "local_orig": False,
                "local_resp": False,
                "missed_bytes": 0,
                "history": "ShAdDafF",
                "orig_pkts": random.randint(1, 100),
                "orig_ip_bytes": random.randint(100, 10000),
                "resp_pkts": random.randint(1, 100),
                "resp_ip_bytes": random.randint(100, 10000)
            })
        
        elif vendor == 'pfsense':
            return f"{timestamp} pfSense filterlog: {random.randint(0,999)},,{random.randint(0,999)},0,em0,match,block,in,4,0x0,,64,0,0,DF,6,tcp,60,192.168.1.{random.randint(100,200)},10.0.0.{random.randint(1,50)},{random.randint(1024,65535)},80,0,S,{random.randint(1000000000,9999999999)},{random.randint(1000000000,9999999999)},65535,0,"
        
        elif vendor == 'ossec':
            return f"{timestamp} hostname ossec: Alert Level: {random.randint(1,15)}; Rule: {random.randint(1000,9999)}; Location: (local) 192.168.1.{random.randint(100,200)}->/var/log/auth.log; srcip: 192.168.1.{random.randint(100,200)}; {timestamp} hostname sshd[{random.randint(1000,9999)}]: Failed password for invalid user admin from 192.168.1.{random.randint(100,200)} port {random.randint(1024,65535)} ssh2"
        
        else:
            return f"{timestamp} {vendor} test message from 192.168.1.{random.randint(100,200)}"
    
    def generate_traffic_burst(self, vendor: str, count: int = 10, interval: float = 1.0):
        """Generate a burst of traffic for specified vendor"""
        self.logger.info(f"Generating {count} messages for {vendor} over {interval} seconds")
        
        for i in range(count):
            message = self.generate_realistic_message(vendor)
            self.send_syslog(vendor, message, 1, 0)
            time.sleep(interval / count)
    
    def generate_all_vendors_burst(self, count: int = 5, interval: float = 30.0):
        """Generate traffic burst for all vendors"""
        self.logger.info(f"Generating traffic burst for all vendors: {count} messages each over {interval} seconds")
        
        for vendor in self.port_mapping.keys():
            self.generate_traffic_burst(vendor, count, interval / len(self.port_mapping))
    
    def continuous_traffic(self, duration: int = 300, interval: float = 10.0):
        """Generate continuous traffic for specified duration"""
        self.logger.info(f"Generating continuous traffic for {duration} seconds with {interval}s intervals")
        
        start_time = time.time()
        while time.time() - start_time < duration:
            for vendor in self.port_mapping.keys():
                message = self.generate_realistic_message(vendor)
                self.send_syslog(vendor, message, 1, 0)
            time.sleep(interval)
    
    def list_vendors(self):
        """List all configured vendors and their ports"""
        print("\nConfigured Vendors:")
        print("-" * 50)
        for vendor, config in self.port_mapping.items():
            print(f"{vendor:12} | Port: {config['port']:4} | Format: {config['format']:8} | Module: {config.get('filebeat_module', 'custom')}")
        print("-" * 50)

def main():
    """Main function for command line interface"""
    parser = argparse.ArgumentParser(description='Baker Street Labs Syslog Traffic Manager')
    parser.add_argument('--config', default='config/port_mapping.yaml', help='Configuration file path')
    parser.add_argument('--vendor', help='Target vendor for syslog messages')
    parser.add_argument('--count', type=int, default=1, help='Number of messages to send')
    parser.add_argument('--message', help='Custom message to send')
    parser.add_argument('--sample', action='store_true', help='Send sample message for vendor')
    parser.add_argument('--all-samples', action='store_true', help='Send sample messages for all vendors')
    parser.add_argument('--burst', action='store_true', help='Generate traffic burst')
    parser.add_argument('--continuous', type=int, help='Generate continuous traffic for N seconds')
    parser.add_argument('--list', action='store_true', help='List configured vendors')
    parser.add_argument('--interval', type=float, default=1.0, help='Interval between messages (seconds)')
    
    args = parser.parse_args()
    
    # Initialize traffic manager
    manager = SyslogTrafficManager(args.config)
    
    if args.list:
        manager.list_vendors()
        return
    
    if args.all_samples:
        manager.send_all_vendors_sample(args.count)
        return
    
    if not args.vendor:
        print("Error: --vendor is required for sending messages")
        parser.print_help()
        return
    
    if args.sample:
        manager.send_sample_message(args.vendor, args.count)
    elif args.burst:
        manager.generate_traffic_burst(args.vendor, args.count, args.interval)
    elif args.continuous:
        manager.continuous_traffic(args.continuous, args.interval)
    elif args.message:
        manager.send_syslog(args.vendor, args.message, args.count)
    else:
        # Generate realistic message
        message = manager.generate_realistic_message(args.vendor)
        manager.send_syslog(args.vendor, message, args.count)

if __name__ == "__main__":
    main() 