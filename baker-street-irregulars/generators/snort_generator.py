#!/usr/bin/env python3
"""
Snort Generator for Baker Street Irregulars

Generates realistic Snort IDS/IPS syslog messages with proper alert formatting,
signature IDs, classifications, and threat detection patterns.

Snort Alert Format:
<priority>timestamp hostname snort signature_id - [msg:"Alert Message"] [classification:Category] [priority:X] {PROTOCOL} src_ip:port -> dst_ip:port
"""

import random
import time
from typing import Dict, List, Tuple
from generators.base_generator import BaseGenerator


class SnortGenerator(BaseGenerator):
    """Generates Snort IDS/IPS syslog messages."""

    def __init__(self, data_loader, args):
        """Initialize the Snort generator."""
        super().__init__(data_loader, args)
        self.app_name = "snort"
        self._load_snort_data()

    def _load_snort_data(self) -> None:
        """Load Snort-specific data and signatures."""
        # Snort signature categories and their classifications
        self.signature_categories = {
            "Attempted Information Leak": [
                "ICMP PING NMAP", "ICMP PING SWEEP", "ICMP PING BROADCAST",
                "ICMP PING NMAP -D", "ICMP PING SWEEP -D", "ICMP PING BROADCAST -D"
            ],
            "Attempted Administrator Privilege Gain": [
                "SHELLCODE x86 NOOP", "SHELLCODE x86 NOOP -D", "SHELLCODE x86 NOOP -D",
                "SHELLCODE x86 NOOP -D", "SHELLCODE x86 NOOP -D", "SHELLCODE x86 NOOP -D"
            ],
            "Attempted Denial of Service": [
                "DoS attack", "DDoS attack", "SYN flood", "UDP flood",
                "ICMP flood", "HTTP flood", "Slowloris attack"
            ],
            "Attempted User Privilege Gain": [
                "SQL injection", "XSS attack", "CSRF attack", "Directory traversal",
                "File inclusion", "Command injection", "Authentication bypass"
            ],
            "Bad Traffic": [
                "Bad traffic", "Malformed packet", "Invalid protocol",
                "Suspicious traffic", "Anomalous traffic", "Protocol violation"
            ],
            "Malware": [
                "Trojan download", "Virus detected", "Malware activity",
                "Suspicious file", "Malicious payload", "Exploit kit"
            ],
            "Network Scan": [
                "Port scan", "Host scan", "Service scan", "Vulnerability scan",
                "Network reconnaissance", "Service enumeration"
            ],
            "Web Application Attack": [
                "SQL injection attempt", "XSS attempt", "Directory traversal attempt",
                "File inclusion attempt", "Authentication bypass attempt"
            ]
        }

        # Snort signature IDs (Generator ID:Signature ID:Revision)
        self.signature_ids = {
            "Attempted Information Leak": [(1, 1000001, 1), (1, 1000002, 1), (1, 1000003, 1)],
            "Attempted Administrator Privilege Gain": [(1, 1000004, 1), (1, 1000005, 1), (1, 1000006, 1)],
            "Attempted Denial of Service": [(1, 1000007, 1), (1, 1000008, 1), (1, 1000009, 1)],
            "Attempted User Privilege Gain": [(1, 1000010, 1), (1, 1000011, 1), (1, 1000012, 1)],
            "Bad Traffic": [(1, 1000013, 1), (1, 1000014, 1), (1, 1000015, 1)],
            "Malware": [(1, 1000016, 1), (1, 1000017, 1), (1, 1000018, 1)],
            "Network Scan": [(1, 1000019, 1), (1, 1000020, 1), (1, 1000021, 1)],
            "Web Application Attack": [(1, 1000022, 1), (1, 1000023, 1), (1, 1000024, 1)]
        }

        # Priority levels for different classifications
        self.priority_levels = {
            "Attempted Information Leak": 2,
            "Attempted Administrator Privilege Gain": 1,
            "Attempted Denial of Service": 1,
            "Attempted User Privilege Gain": 2,
            "Bad Traffic": 3,
            "Malware": 1,
            "Network Scan": 2,
            "Web Application Attack": 2
        }

        # Common protocols for Snort alerts
        self.protocols = ["TCP", "UDP", "ICMP", "HTTP", "HTTPS", "FTP", "SSH", "SMTP", "DNS"]

    def _generate_signature_id(self, classification: str) -> str:
        """Generate a realistic Snort signature ID."""
        if classification in self.signature_ids:
            gen_id, sig_id, rev = random.choice(self.signature_ids[classification])
            return f"{gen_id}:{sig_id}:{rev}"
        else:
            # Fallback signature ID
            return f"1:{random.randint(1000001, 9999999)}:1"

    def _generate_alert_message(self, classification: str) -> str:
        """Generate a realistic Snort alert message."""
        if classification in self.signature_categories:
            return random.choice(self.signature_categories[classification])
        else:
            return "Suspicious activity detected"

    def _generate_protocol(self) -> str:
        """Generate a protocol for the alert."""
        return random.choice(self.protocols)

    def _generate_connection_info(self) -> Tuple[str, str, str, str]:
        """Generate source and destination connection information."""
        src_ip = self._generate_ip()
        dst_ip = self._generate_ip()
        src_port = self._generate_port()
        dst_port = self._generate_port()
        return src_ip, src_port, dst_ip, dst_port

    def _generate_packet_info(self) -> str:
        """Generate additional packet information."""
        packet_size = random.randint(60, 1500)
        ttl = random.randint(32, 255)
        tos = random.randint(0, 255)
        return f"{packet_size}, {ttl}, {tos}"

    def generate_message(self) -> str:
        """Generate a single Snort syslog message."""
        # Select a random classification
        classification = random.choice(list(self.signature_categories.keys()))
        
        # Generate signature components
        signature_id = self._generate_signature_id(classification)
        alert_message = self._generate_alert_message(classification)
        priority = self.priority_levels.get(classification, 2)
        protocol = self._generate_protocol()
        
        # Generate connection information
        src_ip, src_port, dst_ip, dst_port = self._generate_connection_info()
        
        # Generate RFC 5424 header
        timestamp = self._generate_timestamp()
        priority_code = self._calculate_priority(priority)
        
        # Build the Snort alert message
        snort_alert = (
            f"[msg:\"{alert_message}\"] "
            f"[classification:{classification}] "
            f"[priority:{priority}] "
            f"{{{protocol}}} "
            f"{src_ip}:{src_port} -> {dst_ip}:{dst_port}"
        )
        
        # Add packet information for some alerts
        if random.random() < 0.3:  # 30% chance to include packet info
            packet_info = self._generate_packet_info()
            snort_alert += f" ({packet_info})"
        
        # Construct the full syslog message
        message = (
            f"<{priority_code}>1 {timestamp} {self.hostname} {self.app_name} "
            f"{signature_id} - {snort_alert}"
        )
        
        return message

    def _calculate_priority(self, snort_priority: int) -> int:
        """Calculate syslog priority from Snort priority."""
        # Map Snort priority (1-3) to syslog priority (0-7)
        # 1 = Critical (1), 2 = Warning (4), 3 = Info (6)
        priority_map = {1: 1, 2: 4, 3: 6}
        return priority_map.get(snort_priority, 4)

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

    def _generate_port(self) -> str:
        """Generate a realistic port number."""
        # Common ports for different protocols
        common_ports = {
            "HTTP": ["80", "8080", "8000"],
            "HTTPS": ["443", "8443"],
            "FTP": ["21", "20"],
            "SSH": ["22"],
            "SMTP": ["25", "587"],
            "DNS": ["53"],
            "DHCP": ["67", "68"],
            "RDP": ["3389"],
            "MySQL": ["3306"],
            "PostgreSQL": ["5432"],
            "MongoDB": ["27017"]
        }
        
        # 60% chance for common port, 40% for random port
        if random.random() < 0.6:
            protocol = random.choice(list(common_ports.keys()))
            return random.choice(common_ports[protocol])
        else:
            return str(random.randint(1024, 65535)) 