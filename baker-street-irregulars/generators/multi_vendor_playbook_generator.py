#!/usr/bin/env python3
"""
Baker Street Irregulars - Multi-Vendor Playbook Generator

Generates realistic multi-vendor traffic based on network-aware playbooks.
Supports multiple vendors simultaneously with realistic traffic patterns.

Author: Baker Street Labs Development Team
Version: 1.0.0
"""

import json
import logging
import random
import yaml
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Any
from dataclasses import dataclass, asdict
from pathlib import Path

logger = logging.getLogger(__name__)


@dataclass
class Device:
    """Network device configuration"""
    name: str
    ip: str
    vendor: str
    role: str
    zone: str = ""


@dataclass
class Zone:
    """Network zone configuration"""
    name: str
    subnet: str
    devices: List[Device]


@dataclass
class NetworkConfiguration:
    """Network topology configuration"""
    name: str
    description: str
    zones: Dict[str, Zone]
    routing: Dict[str, Any]
    services: Dict[str, str]


@dataclass
class TrafficConfiguration:
    """Traffic generation configuration"""
    traffic_ratio: Dict[str, float]
    vendor_distribution: Dict[str, float]
    time_distribution: Dict[str, float]
    normal_patterns: Dict[str, Any]
    malicious_patterns: Dict[str, Any]


@dataclass
class Playbook:
    """Complete playbook configuration"""
    metadata: Dict[str, Any]
    network_configuration: NetworkConfiguration
    traffic_configuration: TrafficConfiguration


class NetworkState:
    """Manages network topology and device states"""
    
    def __init__(self, network_config: NetworkConfiguration):
        self.network_config = network_config
        self.device_states = {}
        self.connection_states = {}
        self._initialize_network()
    
    def _initialize_network(self):
        """Initialize network topology and device states"""
        logger.info("Initializing network state...")
        for zone_name, zone_config in self.network_config.zones.items():
            for device in zone_config.devices:
                device.zone = zone_name
                self.device_states[device.name] = {
                    "ip": device.ip,
                    "vendor": device.vendor,
                    "role": device.role,
                    "zone": zone_name,
                    "status": "online",
                    "last_seen": datetime.now(),
                    "traffic_count": 0
                }
                logger.debug(f"Initialized device: {device.name} ({device.ip}) - {device.vendor}")
        
        logger.info(f"Network initialized with {len(self.device_states)} devices")
    
    def get_device_by_ip(self, ip: str) -> Optional[Device]:
        """Get device information by IP address"""
        for zone_name, zone_config in self.network_config.zones.items():
            for device in zone_config.devices:
                if device.ip == ip:
                    return device
        return None
    
    def get_devices_by_vendor(self, vendor: str) -> List[Device]:
        """Get all devices of a specific vendor"""
        devices = []
        for zone_name, zone_config in self.network_config.zones.items():
            for device in zone_config.devices:
                if device.vendor == vendor:
                    devices.append(device)
        return devices
    
    def get_devices_by_zone(self, zone_name: str) -> List[Device]:
        """Get all devices in a specific zone"""
        if zone_name in self.network_config.zones:
            return self.network_config.zones[zone_name].devices
        return []
    
    def update_device_state(self, device_name: str, **kwargs):
        """Update device state"""
        if device_name in self.device_states:
            self.device_states[device_name].update(kwargs)
            logger.debug(f"Updated device state: {device_name} - {kwargs}")


class TrafficState:
    """Manages traffic generation state"""
    
    def __init__(self):
        self.current_time = datetime.now()
        self.traffic_count = 0
        self.normal_count = 0
        self.malicious_count = 0
        self.vendor_counts = {}
    
    def increment_traffic(self, traffic_type: str, vendor: str):
        """Increment traffic counters"""
        self.traffic_count += 1
        if traffic_type == "normal":
            self.normal_count += 1
        elif traffic_type == "malicious":
            self.malicious_count += 1
        
        if vendor not in self.vendor_counts:
            self.vendor_counts[vendor] = 0
        self.vendor_counts[vendor] += 1
    
    def get_statistics(self) -> Dict[str, Any]:
        """Get current traffic statistics"""
        return {
            "total_traffic": self.traffic_count,
            "normal_traffic": self.normal_count,
            "malicious_traffic": self.malicious_count,
            "vendor_distribution": self.vendor_counts,
            "normal_ratio": (self.normal_count / self.traffic_count * 100) if self.traffic_count > 0 else 0,
            "malicious_ratio": (self.malicious_count / self.traffic_count * 100) if self.traffic_count > 0 else 0
        }


class MultiVendorPlaybookGenerator:
    """Generates multi-vendor traffic based on network-aware playbooks"""
    
    def __init__(self, playbook_path: str, data_loader=None):
        self.playbook_path = playbook_path
        self.data_loader = data_loader
        self.playbook = self._load_playbook(playbook_path)
        self.network_state = NetworkState(self.playbook.network_configuration)
        self.traffic_state = TrafficState()
        logger.info(f"Initialized MultiVendorPlaybookGenerator with playbook: {playbook_path}")
    
    def _load_playbook(self, playbook_path: str) -> Playbook:
        """Load playbook from YAML file"""
        try:
            with open(playbook_path, 'r') as f:
                playbook_data = yaml.safe_load(f)
            
            logger.info(f"Loaded playbook: {playbook_data.get('metadata', {}).get('name', 'Unknown')}")
            
            # Parse network configuration
            network_config = self._parse_network_configuration(playbook_data.get('spec', {}).get('network_configuration', {}))
            
            # Parse traffic configuration
            traffic_config = self._parse_traffic_configuration(playbook_data.get('spec', {}).get('traffic_configuration', {}))
            
            return Playbook(
                metadata=playbook_data.get('metadata', {}),
                network_configuration=network_config,
                traffic_configuration=traffic_config
            )
        
        except Exception as e:
            logger.error(f"Failed to load playbook {playbook_path}: {e}")
            raise
    
    def _parse_network_configuration(self, config_data: Dict) -> NetworkConfiguration:
        """Parse network configuration from playbook data"""
        zones = {}
        
        for zone_name, zone_data in config_data.get('zones', {}).items():
            devices = []
            for device_data in zone_data.get('devices', []):
                device = Device(
                    name=device_data['name'],
                    ip=device_data['ip'],
                    vendor=device_data['vendor'],
                    role=device_data['role']
                )
                devices.append(device)
            
            zone = Zone(
                name=zone_data.get('name', zone_name),
                subnet=zone_data.get('subnet', ''),
                devices=devices
            )
            zones[zone_name] = zone
        
        return NetworkConfiguration(
            name=config_data.get('name', 'Unknown Network'),
            description=config_data.get('description', ''),
            zones=zones,
            routing=config_data.get('routing', {}),
            services=config_data.get('services', {})
        )
    
    def _parse_traffic_configuration(self, config_data: Dict) -> TrafficConfiguration:
        """Parse traffic configuration from playbook data"""
        return TrafficConfiguration(
            traffic_ratio=config_data.get('traffic_ratio', {'normal': 95, 'malicious': 5}),
            vendor_distribution=config_data.get('vendor_distribution', {}),
            time_distribution=config_data.get('time_distribution', {}),
            normal_patterns=config_data.get('normal_traffic_patterns', {}),
            malicious_patterns=config_data.get('malicious_traffic_patterns', {})
        )
    
    def generate_multi_vendor_traffic(self, duration_minutes: int) -> Dict[str, List[Dict]]:
        """Generate traffic for all vendors in the network"""
        logger.info(f"Generating multi-vendor traffic for {duration_minutes} minutes")
        
        vendor_logs = {}
        
        # Generate traffic for each device in the network
        for zone_name, zone_config in self.playbook.network_configuration.zones.items():
            logger.info(f"Generating traffic for zone: {zone_name}")
            
            for device in zone_config.devices:
                vendor = device.vendor
                if vendor not in vendor_logs:
                    vendor_logs[vendor] = []
                
                logger.info(f"Generating traffic for device: {device.name} ({vendor})")
                
                # Generate device-specific traffic
                device_logs = self._generate_device_traffic(
                    device, 
                    duration_minutes,
                    zone_config
                )
                vendor_logs[vendor].extend(device_logs)
        
        # Log statistics
        stats = self.traffic_state.get_statistics()
        logger.info(f"Traffic generation complete. Statistics: {stats}")
        
        return vendor_logs
    
    def _generate_device_traffic(self, device: Device, duration: int, zone_config: Zone) -> List[Dict]:
        """Generate traffic specific to a device"""
        logs = []
        
        # Determine device role and generate appropriate traffic
        if device.role == "web-server":
            logs.extend(self._generate_web_server_traffic(device, duration))
        elif device.role == "file-server":
            logs.extend(self._generate_file_server_traffic(device, duration))
        elif device.role == "user-workstation":
            logs.extend(self._generate_workstation_traffic(device, duration))
        elif device.role == "admin-workstation":
            logs.extend(self._generate_admin_traffic(device, duration))
        elif device.role == "mail-server":
            logs.extend(self._generate_mail_server_traffic(device, duration))
        else:
            # Default traffic for unknown roles
            logs.extend(self._generate_default_traffic(device, duration))
        
        logger.debug(f"Generated {len(logs)} logs for device {device.name}")
        return logs
    
    def _generate_workstation_traffic(self, device: Device, duration: int) -> List[Dict]:
        """Generate realistic workstation traffic"""
        logs = []
        
        # Web browsing (40% of workstation traffic)
        web_logs = self._generate_web_traffic(device, int(duration * 0.4))
        logs.extend(web_logs)
        
        # Email communication (25%)
        email_logs = self._generate_email_traffic(device, int(duration * 0.25))
        logs.extend(email_logs)
        
        # File operations (15%)
        file_logs = self._generate_file_operations(device, int(duration * 0.15))
        logs.extend(file_logs)
        
        # Authentication (10%)
        auth_logs = self._generate_authentication_traffic(device, int(duration * 0.10))
        logs.extend(auth_logs)
        
        # System maintenance (10%)
        maintenance_logs = self._generate_maintenance_traffic(device, int(duration * 0.10))
        logs.extend(maintenance_logs)
        
        return logs
    
    def _generate_web_traffic(self, device: Device, count: int) -> List[Dict]:
        """Generate web browsing traffic"""
        logs = []
        business_sites = [
            "office.com", "google.com", "linkedin.com", "salesforce.com",
            "zoom.us", "teams.microsoft.com", "slack.com", "github.com"
        ]
        
        for _ in range(count):
            site = random.choice(business_sites)
            log_entry = {
                "timestamp": datetime.now().isoformat(),
                "device": device.name,
                "vendor": device.vendor,
                "type": "web_traffic",
                "source_ip": device.ip,
                "destination": site,
                "protocol": "HTTPS",
                "port": 443,
                "traffic_type": "normal"
            }
            logs.append(log_entry)
            self.traffic_state.increment_traffic("normal", device.vendor)
        
        return logs
    
    def _generate_email_traffic(self, device: Device, count: int) -> List[Dict]:
        """Generate email traffic"""
        logs = []
        email_servers = ["smtp.gmail.com", "outlook.office365.com", "mail.company.com"]
        
        for _ in range(count):
            server = random.choice(email_servers)
            log_entry = {
                "timestamp": datetime.now().isoformat(),
                "device": device.name,
                "vendor": device.vendor,
                "type": "email_traffic",
                "source_ip": device.ip,
                "destination": server,
                "protocol": "SMTP",
                "port": 587,
                "traffic_type": "normal"
            }
            logs.append(log_entry)
            self.traffic_state.increment_traffic("normal", device.vendor)
        
        return logs
    
    def _generate_file_operations(self, device: Device, count: int) -> List[Dict]:
        """Generate file operation traffic"""
        logs = []
        file_servers = ["192.168.1.10", "10.0.1.20", "files.company.com"]
        
        for _ in range(count):
            server = random.choice(file_servers)
            log_entry = {
                "timestamp": datetime.now().isoformat(),
                "device": device.name,
                "vendor": device.vendor,
                "type": "file_operation",
                "source_ip": device.ip,
                "destination": server,
                "protocol": "SMB",
                "port": 445,
                "traffic_type": "normal"
            }
            logs.append(log_entry)
            self.traffic_state.increment_traffic("normal", device.vendor)
        
        return logs
    
    def _generate_authentication_traffic(self, device: Device, count: int) -> List[Dict]:
        """Generate authentication traffic"""
        logs = []
        auth_servers = ["auth.company.com", "sso.company.com", "ldap.company.com"]
        
        for _ in range(count):
            server = random.choice(auth_servers)
            log_entry = {
                "timestamp": datetime.now().isoformat(),
                "device": device.name,
                "vendor": device.vendor,
                "type": "authentication",
                "source_ip": device.ip,
                "destination": server,
                "protocol": "LDAP",
                "port": 389,
                "traffic_type": "normal"
            }
            logs.append(log_entry)
            self.traffic_state.increment_traffic("normal", device.vendor)
        
        return logs
    
    def _generate_maintenance_traffic(self, device: Device, count: int) -> List[Dict]:
        """Generate system maintenance traffic"""
        logs = []
        update_servers = ["update.microsoft.com", "update.company.com", "wsus.company.com"]
        
        for _ in range(count):
            server = random.choice(update_servers)
            log_entry = {
                "timestamp": datetime.now().isoformat(),
                "device": device.name,
                "vendor": device.vendor,
                "type": "maintenance",
                "source_ip": device.ip,
                "destination": server,
                "protocol": "HTTPS",
                "port": 443,
                "traffic_type": "normal"
            }
            logs.append(log_entry)
            self.traffic_state.increment_traffic("normal", device.vendor)
        
        return logs
    
    def _generate_web_server_traffic(self, device: Device, duration: int) -> List[Dict]:
        """Generate web server traffic"""
        logs = []
        # Web servers generate incoming traffic
        for _ in range(duration):
            log_entry = {
                "timestamp": datetime.now().isoformat(),
                "device": device.name,
                "vendor": device.vendor,
                "type": "web_server",
                "source_ip": f"192.168.{random.randint(1, 255)}.{random.randint(1, 254)}",
                "destination": device.ip,
                "protocol": "HTTP",
                "port": 80,
                "traffic_type": "normal"
            }
            logs.append(log_entry)
            self.traffic_state.increment_traffic("normal", device.vendor)
        
        return logs
    
    def _generate_file_server_traffic(self, device: Device, duration: int) -> List[Dict]:
        """Generate file server traffic"""
        logs = []
        # File servers handle file operations
        for _ in range(duration):
            log_entry = {
                "timestamp": datetime.now().isoformat(),
                "device": device.name,
                "vendor": device.vendor,
                "type": "file_server",
                "source_ip": f"192.168.{random.randint(1, 255)}.{random.randint(1, 254)}",
                "destination": device.ip,
                "protocol": "SMB",
                "port": 445,
                "traffic_type": "normal"
            }
            logs.append(log_entry)
            self.traffic_state.increment_traffic("normal", device.vendor)
        
        return logs
    
    def _generate_admin_traffic(self, device: Device, duration: int) -> List[Dict]:
        """Generate admin workstation traffic"""
        logs = []
        # Admin workstations have elevated access
        for _ in range(duration):
            log_entry = {
                "timestamp": datetime.now().isoformat(),
                "device": device.name,
                "vendor": device.vendor,
                "type": "admin_traffic",
                "source_ip": device.ip,
                "destination": f"192.168.{random.randint(1, 255)}.{random.randint(1, 254)}",
                "protocol": "RDP",
                "port": 3389,
                "traffic_type": "normal"
            }
            logs.append(log_entry)
            self.traffic_state.increment_traffic("normal", device.vendor)
        
        return logs
    
    def _generate_mail_server_traffic(self, device: Device, duration: int) -> List[Dict]:
        """Generate mail server traffic"""
        logs = []
        # Mail servers handle email traffic
        for _ in range(duration):
            log_entry = {
                "timestamp": datetime.now().isoformat(),
                "device": device.name,
                "vendor": device.vendor,
                "type": "mail_server",
                "source_ip": f"192.168.{random.randint(1, 255)}.{random.randint(1, 254)}",
                "destination": device.ip,
                "protocol": "SMTP",
                "port": 25,
                "traffic_type": "normal"
            }
            logs.append(log_entry)
            self.traffic_state.increment_traffic("normal", device.vendor)
        
        return logs
    
    def _generate_default_traffic(self, device: Device, duration: int) -> List[Dict]:
        """Generate default traffic for unknown device roles"""
        logs = []
        for _ in range(duration):
            log_entry = {
                "timestamp": datetime.now().isoformat(),
                "device": device.name,
                "vendor": device.vendor,
                "type": "default_traffic",
                "source_ip": device.ip,
                "destination": f"192.168.{random.randint(1, 255)}.{random.randint(1, 254)}",
                "protocol": "TCP",
                "port": random.randint(1024, 65535),
                "traffic_type": "normal"
            }
            logs.append(log_entry)
            self.traffic_state.increment_traffic("normal", device.vendor)
        
        return logs
    
    def get_network_info(self) -> Dict[str, Any]:
        """Get network information for debugging"""
        return {
            "network_name": self.playbook.network_configuration.name,
            "zones": list(self.playbook.network_configuration.zones.keys()),
            "devices": {
                device.name: {
                    "ip": device.ip,
                    "vendor": device.vendor,
                    "role": device.role,
                    "zone": device.zone
                }
                for zone in self.playbook.network_configuration.zones.values()
                for device in zone.devices
            },
            "traffic_stats": self.traffic_state.get_statistics()
        } 