#!/usr/bin/env python3
"""
Suricata Generator for Baker Street Irregulars

Generates realistic Suricata IDS/IPS events in JSON/EVE format with proper
alert formatting, signature IDs, classifications, and threat detection patterns.

Suricata Event Format:
{
  "timestamp": "2023-01-01T12:00:00.123456+0000",
  "event_type": "alert",
  "alert": {
    "action": "allowed",
    "gid": 1,
    "signature_id": 2000001,
    "rev": 1,
    "signature": "ET POLICY Suspicious inbound to mySQL port 3306",
    "category": "Attempted Information Leak",
    "severity": 2
  },
  "flow_id": 1234567890,
  "pcap_cnt": 1,
  "vlan": 0,
  "in_iface": "eth0",
  "src_ip": "192.168.1.100",
  "src_port": 12345,
  "dest_ip": "10.0.0.1",
  "dest_port": 3306,
  "protocol": "TCP",
  "app_proto": "mysql"
}
"""

import json
import random
import time
from datetime import datetime, timezone
from typing import Dict, List, Tuple, Any
from generators.base_generator import BaseGenerator


class SuricataGenerator(BaseGenerator):
    """Generates Suricata IDS/IPS events in JSON/EVE format."""

    def __init__(self, data_loader, args):
        """Initialize the Suricata generator."""
        super().__init__(data_loader, args)
        self.app_name = "suricata"
        self._load_suricata_data()

    def _load_suricata_data(self) -> None:
        """Load Suricata-specific data and signatures."""
        # Suricata signature categories and their classifications
        self.signature_categories = {
            "Attempted Information Leak": [
                "ET POLICY Suspicious inbound to mySQL port 3306",
                "ET POLICY Suspicious inbound to PostgreSQL port 5432",
                "ET POLICY Suspicious inbound to MongoDB port 27017",
                "ET POLICY Suspicious inbound to Redis port 6379",
                "ET POLICY Suspicious inbound to Elasticsearch port 9200",
                "ET POLICY Suspicious inbound to SSH port 22",
                "ET POLICY Suspicious inbound to RDP port 3389"
            ],
            "Attempted Administrator Privilege Gain": [
                "ET EXPLOIT Possible SQL Injection Attempt",
                "ET EXPLOIT Possible XSS Attempt",
                "ET EXPLOIT Possible Command Injection",
                "ET EXPLOIT Possible Directory Traversal",
                "ET EXPLOIT Possible File Inclusion",
                "ET EXPLOIT Possible Authentication Bypass"
            ],
            "Attempted Denial of Service": [
                "ET DOS Possible SYN Flood Attack",
                "ET DOS Possible UDP Flood Attack",
                "ET DOS Possible ICMP Flood Attack",
                "ET DOS Possible HTTP Flood Attack",
                "ET DOS Possible Slowloris Attack",
                "ET DOS Possible DDoS Attack"
            ],
            "Attempted User Privilege Gain": [
                "ET WEB_SERVER Possible SQL Injection",
                "ET WEB_SERVER Possible XSS Attack",
                "ET WEB_SERVER Possible CSRF Attack",
                "ET WEB_SERVER Possible Directory Traversal",
                "ET WEB_SERVER Possible File Inclusion",
                "ET WEB_SERVER Possible Authentication Bypass"
            ],
            "Bad Traffic": [
                "ET POLICY Bad Traffic",
                "ET POLICY Malformed Packet",
                "ET POLICY Invalid Protocol",
                "ET POLICY Suspicious Traffic",
                "ET POLICY Anomalous Traffic",
                "ET POLICY Protocol Violation"
            ],
            "Malware": [
                "ET MALWARE Suspicious Trojan Download",
                "ET MALWARE Suspicious Virus Activity",
                "ET MALWARE Suspicious Malware Activity",
                "ET MALWARE Suspicious File Download",
                "ET MALWARE Suspicious Payload",
                "ET MALWARE Suspicious Exploit Kit"
            ],
            "Network Scan": [
                "ET SCAN Port Scan Detected",
                "ET SCAN Host Scan Detected",
                "ET SCAN Service Scan Detected",
                "ET SCAN Vulnerability Scan Detected",
                "ET SCAN Network Reconnaissance",
                "ET SCAN Service Enumeration"
            ],
            "Web Application Attack": [
                "ET WEB_SERVER SQL Injection Attempt",
                "ET WEB_SERVER XSS Attempt",
                "ET WEB_SERVER Directory Traversal Attempt",
                "ET WEB_SERVER File Inclusion Attempt",
                "ET WEB_SERVER Authentication Bypass Attempt"
            ]
        }

        # Suricata signature IDs (Generator ID:Signature ID:Revision)
        self.signature_ids = {
            "Attempted Information Leak": [(1, 2000001, 1), (1, 2000002, 1), (1, 2000003, 1)],
            "Attempted Administrator Privilege Gain": [(1, 2000004, 1), (1, 2000005, 1), (1, 2000006, 1)],
            "Attempted Denial of Service": [(1, 2000007, 1), (1, 2000008, 1), (1, 2000009, 1)],
            "Attempted User Privilege Gain": [(1, 2000010, 1), (1, 2000011, 1), (1, 2000012, 1)],
            "Bad Traffic": [(1, 2000013, 1), (1, 2000014, 1), (1, 2000015, 1)],
            "Malware": [(1, 2000016, 1), (1, 2000017, 1), (1, 2000018, 1)],
            "Network Scan": [(1, 2000019, 1), (1, 2000020, 1), (1, 2000021, 1)],
            "Web Application Attack": [(1, 2000022, 1), (1, 2000023, 1), (1, 2000024, 1)]
        }

        # Severity levels for different classifications
        self.severity_levels = {
            "Attempted Information Leak": 2,
            "Attempted Administrator Privilege Gain": 1,
            "Attempted Denial of Service": 1,
            "Attempted User Privilege Gain": 2,
            "Bad Traffic": 3,
            "Malware": 1,
            "Network Scan": 2,
            "Web Application Attack": 2
        }

        # Common protocols for Suricata events
        self.protocols = ["TCP", "UDP", "ICMP", "HTTP", "HTTPS", "FTP", "SSH", "SMTP", "DNS"]

        # Application protocols
        self.app_protocols = {
            "HTTP": "http",
            "HTTPS": "http",
            "FTP": "ftp",
            "SSH": "ssh",
            "SMTP": "smtp",
            "DNS": "dns",
            "TCP": "tcp",
            "UDP": "udp",
            "ICMP": "icmp"
        }

        # Interface names
        self.interfaces = ["eth0", "eth1", "ens33", "ens37", "eno1", "eno2", "wlan0", "wlan1"]

    def _generate_signature_id(self, classification: str) -> Tuple[int, int, int]:
        """Generate a realistic Suricata signature ID."""
        if classification in self.signature_ids:
            return random.choice(self.signature_ids[classification])
        else:
            # Fallback signature ID
            return (1, random.randint(2000001, 2999999), 1)

    def _generate_alert_message(self, classification: str) -> str:
        """Generate a realistic Suricata alert message."""
        if classification in self.signature_categories:
            return random.choice(self.signature_categories[classification])
        else:
            return "ET POLICY Suspicious activity detected"

    def _generate_protocol(self) -> str:
        """Generate a protocol for the event."""
        return random.choice(self.protocols)

    def _generate_app_protocol(self, protocol: str) -> str:
        """Generate application protocol based on transport protocol."""
        return self.app_protocols.get(protocol, "tcp")

    def _generate_connection_info(self) -> Tuple[str, int, str, int]:
        """Generate source and destination connection information."""
        src_ip = self._generate_ip()
        dst_ip = self._generate_ip()
        src_port = self._generate_port()
        dst_port = self._generate_port()
        return src_ip, src_port, dst_ip, dst_port

    def _generate_flow_id(self) -> int:
        """Generate a realistic flow ID."""
        return random.randint(1000000000, 9999999999)

    def _generate_pcap_cnt(self) -> int:
        """Generate packet count."""
        return random.randint(1, 100)

    def _generate_vlan(self) -> int:
        """Generate VLAN ID (0 for no VLAN)."""
        if random.random() < 0.8:  # 80% chance no VLAN
            return 0
        else:
            return random.randint(1, 4094)

    def _generate_interface(self) -> str:
        """Generate interface name."""
        return random.choice(self.interfaces)

    def _generate_timestamp_eve(self) -> str:
        """Generate RFC 3339 timestamp for EVE format."""
        now = datetime.now(timezone.utc)
        return now.strftime("%Y-%m-%dT%H:%M:%S.%f")[:-3] + "+0000"

    def generate_message(self) -> str:
        """Generate a single Suricata EVE event in JSON format."""
        # Select a random classification
        classification = random.choice(list(self.signature_categories.keys()))
        
        # Generate signature components
        gid, signature_id, rev = self._generate_signature_id(classification)
        alert_message = self._generate_alert_message(classification)
        severity = self.severity_levels.get(classification, 2)
        protocol = self._generate_protocol()
        app_proto = self._generate_app_protocol(protocol)
        
        # Generate connection information
        src_ip, src_port, dst_ip, dst_port = self._generate_connection_info()
        
        # Generate additional fields
        flow_id = self._generate_flow_id()
        pcap_cnt = self._generate_pcap_cnt()
        vlan = self._generate_vlan()
        in_iface = self._generate_interface()
        
        # Build the Suricata EVE event
        event = {
            "timestamp": self._generate_timestamp_eve(),
            "event_type": "alert",
            "alert": {
                "action": "allowed" if random.random() < 0.7 else "blocked",
                "gid": gid,
                "signature_id": signature_id,
                "rev": rev,
                "signature": alert_message,
                "category": classification,
                "severity": severity
            },
            "flow_id": flow_id,
            "pcap_cnt": pcap_cnt,
            "vlan": vlan,
            "in_iface": in_iface,
            "src_ip": src_ip,
            "src_port": src_port,
            "dest_ip": dst_ip,
            "dest_port": dst_port,
            "protocol": protocol,
            "app_proto": app_proto
        }
        
        # Add additional fields for some events
        if random.random() < 0.3:  # 30% chance to include additional fields
            event["http"] = {
                "hostname": f"www.{random.choice(['example', 'test', 'demo'])}.com",
                "http_user_agent": self._generate_user_agent(),
                "http_content_type": "text/html",
                "http_method": random.choice(["GET", "POST", "PUT", "DELETE"]),
                "http_uri": f"/{random.choice(['admin', 'login', 'api', 'test'])}"
            }
        
        if random.random() < 0.2:  # 20% chance to include DNS info
            event["dns"] = {
                "type": "query",
                "id": random.randint(1, 65535),
                "rrname": f"{random.choice(['www', 'mail', 'ftp', 'api'])}.example.com",
                "rrtype": random.choice(["A", "AAAA", "MX", "CNAME"])
            }
        
        # Convert to JSON string
        return json.dumps(event, separators=(',', ':'))

    def _generate_ip(self) -> str:
        """Generate a realistic IP address."""
        # 70% chance for external IP, 30% for internal
        if random.random() < 0.7:
            # External IP ranges
            external_ranges = [
                ("192.168.1.0", "192.168.1.255"),
                ("10.0.0.0", "10.0.255.255"),
                ("172.16.0.0", "172.31.255.255"),
                ("203.0.113.0", "203.0.113.255"),  # TEST-NET-3
                ("198.51.100.0", "198.51.100.255"),  # TEST-NET-2
                ("233.252.0.0", "233.252.0.255")  # TEST-NET-1
            ]
            start_ip, end_ip = random.choice(external_ranges)
            return self._random_ip_in_range(start_ip, end_ip)
        else:
            # Internal IP ranges
            internal_ranges = [
                ("192.168.0.0", "192.168.255.255"),
                ("10.0.0.0", "10.255.255.255"),
                ("172.16.0.0", "172.31.255.255")
            ]
            start_ip, end_ip = random.choice(internal_ranges)
            return self._random_ip_in_range(start_ip, end_ip)

    def _random_ip_in_range(self, start_ip: str, end_ip: str) -> str:
        """Generate a random IP within a given range."""
        # Simplified IP generation - in production, use proper IP range calculation
        parts = start_ip.split('.')
        return f"{parts[0]}.{parts[1]}.{random.randint(0, 255)}.{random.randint(1, 254)}"

    def _generate_port(self) -> int:
        """Generate a realistic port number."""
        # Common ports with higher probability
        common_ports = {
            "HTTP": [80, 8080, 8000],
            "HTTPS": [443, 8443],
            "FTP": [21, 20],
            "SSH": [22],
            "SMTP": [25, 587],
            "DNS": [53],
            "DHCP": [67, 68],
            "RDP": [3389],
            "MySQL": [3306],
            "PostgreSQL": [5432],
            "MongoDB": [27017]
        }
        
        # 60% chance for common port, 40% for random port
        if random.random() < 0.6:
            protocol = random.choice(list(common_ports.keys()))
            return random.choice(common_ports[protocol])
        else:
            return random.randint(1024, 65535) 