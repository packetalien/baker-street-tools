#!/usr/bin/env python3
"""
OSSEC Generator for Baker Street Irregulars

Generates realistic OSSEC HIDS (Host-based Intrusion Detection System) events
in syslog format with proper alert formatting, rule IDs, and security event patterns.

OSSEC Event Format:
<priority>timestamp hostname ossec: alert_id: rule_id: level: category: srcip: message
"""

import random
import time
from datetime import datetime, timezone
from typing import Dict, List, Tuple
from generators.base_generator import BaseGenerator


class OSSECGenerator(BaseGenerator):
    """Generates OSSEC HIDS syslog messages."""

    def __init__(self, data_loader, args):
        """Initialize the OSSEC generator."""
        super().__init__(data_loader, args)
        self.app_name = "ossec"
        self._load_ossec_data()

    def _load_ossec_data(self) -> None:
        """Load OSSEC-specific data and rules."""
        # OSSEC rule categories and their messages
        self.rule_categories = {
            "File Integrity Monitoring": [
                "File '/etc/passwd' modified",
                "File '/etc/shadow' modified", 
                "File '/etc/ssh/sshd_config' modified",
                "File '/etc/crontab' modified",
                "File '/var/log/auth.log' modified",
                "File '/etc/hosts' modified",
                "File '/etc/resolv.conf' modified",
                "File '/etc/fstab' modified",
                "File '/etc/sudoers' modified",
                "File '/etc/network/interfaces' modified"
            ],
            "Log Analysis": [
                "Multiple failed login attempts",
                "Successful login from new IP",
                "Failed sudo attempt",
                "User account created",
                "User account deleted",
                "Service started",
                "Service stopped",
                "System reboot",
                "Disk space low",
                "Memory usage high"
            ],
            "Rootkit Detection": [
                "Hidden file detected",
                "Hidden process detected",
                "Hidden port detected",
                "Kernel module loaded",
                "Suspicious kernel module",
                "Hidden network connection",
                "Suspicious file permissions",
                "Hidden directory detected"
            ],
            "System Security": [
                "Firewall rule added",
                "Firewall rule removed",
                "Network interface up",
                "Network interface down",
                "DNS query to suspicious domain",
                "Connection to suspicious IP",
                "Large file transfer detected",
                "Suspicious command executed"
            ],
            "Web Application": [
                "SQL injection attempt",
                "XSS attack detected",
                "Directory traversal attempt",
                "File inclusion attempt",
                "Authentication bypass attempt",
                "Suspicious user agent",
                "Large number of requests",
                "Suspicious referer"
            ],
            "Malware Detection": [
                "Suspicious file downloaded",
                "Virus detected",
                "Trojan activity detected",
                "Malware signature match",
                "Suspicious network traffic",
                "Command and control communication",
                "Data exfiltration attempt",
                "Ransomware activity detected"
            ],
            "Network Scan": [
                "Port scan detected",
                "Host scan detected",
                "Service enumeration",
                "Vulnerability scan detected",
                "Network reconnaissance",
                "Brute force attempt",
                "Dictionary attack detected",
                "Credential stuffing attempt"
            ],
            "Authentication Events": [
                "User login successful",
                "User login failed",
                "User logout",
                "Password changed",
                "Account locked",
                "Account unlocked",
                "SSH key added",
                "SSH key removed"
            ]
        }

        # OSSEC rule IDs and levels
        self.rule_ids = {
            "File Integrity Monitoring": [(1001, 10), (1002, 10), (1003, 10), (1004, 10), (1005, 10)],
            "Log Analysis": [(2001, 5), (2002, 5), (2003, 7), (2004, 6), (2005, 6)],
            "Rootkit Detection": [(3001, 12), (3002, 12), (3003, 12), (3004, 12), (3005, 12)],
            "System Security": [(4001, 8), (4002, 8), (4003, 6), (4004, 6), (4005, 7)],
            "Web Application": [(5001, 9), (5002, 9), (5003, 9), (5004, 9), (5005, 9)],
            "Malware Detection": [(6001, 13), (6002, 13), (6003, 13), (6004, 13), (6005, 13)],
            "Network Scan": [(7001, 8), (7002, 8), (7003, 8), (7004, 8), (7005, 8)],
            "Authentication Events": [(8001, 4), (8002, 6), (8003, 4), (8004, 5), (8005, 7)]
        }

        # Alert IDs (unique for each alert)
        self.alert_id_counter = 1000000

        # Common file paths for OSSEC events
        self.file_paths = [
            "/etc/passwd", "/etc/shadow", "/etc/ssh/sshd_config", "/etc/crontab",
            "/var/log/auth.log", "/var/log/syslog", "/var/log/messages",
            "/etc/hosts", "/etc/resolv.conf", "/etc/fstab", "/etc/sudoers",
            "/home/user/.bashrc", "/root/.bash_history", "/tmp/suspicious_file",
            "/var/www/html/index.php", "/var/log/apache2/access.log"
        ]

        # Common user names
        self.usernames = [
            "admin", "root", "user", "test", "demo", "guest", "service",
            "apache", "nginx", "mysql", "postgres", "system", "daemon"
        ]

        # Common IP addresses for OSSEC events
        self.suspicious_ips = [
            "192.168.1.100", "10.0.0.50", "172.16.0.25", "203.0.113.10",
            "198.51.100.20", "233.252.0.15", "8.8.8.8", "1.1.1.1"
        ]

    def _generate_alert_id(self) -> int:
        """Generate a unique alert ID."""
        self.alert_id_counter += 1
        return self.alert_id_counter

    def _generate_rule_id_and_level(self, category: str) -> Tuple[int, int]:
        """Generate rule ID and level for a category."""
        if category in self.rule_ids:
            return random.choice(self.rule_ids[category])
        else:
            # Fallback rule ID and level
            return (random.randint(1000, 9999), random.randint(1, 15))

    def _generate_message(self, category: str) -> str:
        """Generate a realistic OSSEC message."""
        if category in self.rule_categories:
            base_message = random.choice(self.rule_categories[category])
            
            # Add context-specific details
            if "File" in base_message:
                file_path = random.choice(self.file_paths)
                return base_message.replace("File '...'", f"File '{file_path}'")
            elif "User" in base_message:
                username = random.choice(self.usernames)
                return base_message.replace("User", f"User '{username}'")
            elif "IP" in base_message:
                ip = random.choice(self.suspicious_ips)
                return base_message.replace("IP", f"IP {ip}")
            else:
                return base_message
        else:
            return "OSSEC: Suspicious activity detected"

    def _generate_source_ip(self) -> str:
        """Generate source IP for OSSEC events."""
        # 70% chance for suspicious IP, 30% for random IP
        if random.random() < 0.7:
            return random.choice(self.suspicious_ips)
        else:
            return self._generate_ip()

    def _generate_file_path(self) -> str:
        """Generate a realistic file path."""
        return random.choice(self.file_paths)

    def _generate_username(self) -> str:
        """Generate a realistic username."""
        return random.choice(self.usernames)

    def _calculate_priority(self, level: int) -> int:
        """Calculate syslog priority from OSSEC level."""
        # Map OSSEC level (1-15) to syslog priority (0-7)
        # 1-3 = Info (6), 4-6 = Notice (5), 7-9 = Warning (4), 10-12 = Error (3), 13-15 = Critical (2)
        if level <= 3:
            return 6
        elif level <= 6:
            return 5
        elif level <= 9:
            return 4
        elif level <= 12:
            return 3
        else:
            return 2

    def generate_message(self) -> str:
        """Generate a single OSSEC syslog message."""
        # Select a random category
        category = random.choice(list(self.rule_categories.keys()))
        
        # Generate OSSEC components
        alert_id = self._generate_alert_id()
        rule_id, level = self._generate_rule_id_and_level(category)
        message = self._generate_message(category)
        src_ip = self._generate_source_ip()
        
        # Generate RFC 5424 header
        timestamp = self._generate_timestamp()
        priority_code = self._calculate_priority(level)
        
        # Build the OSSEC alert message
        ossec_alert = (
            f"alert_id: {alert_id}: "
            f"rule_id: {rule_id}: "
            f"level: {level}: "
            f"category: {category}: "
            f"srcip: {src_ip}: "
            f"{message}"
        )
        
        # Construct the full syslog message
        message = (
            f"<{priority_code}>1 {timestamp} {self.hostname} {self.app_name}: "
            f"{ossec_alert}"
        )
        
        return message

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