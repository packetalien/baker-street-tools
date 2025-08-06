"""
CrowdStrike Generator

Generates CrowdStrike Falcon syslog messages based on official documentation.
Supports RFC 5424 compliance with UTF-8 encoding and structured data.
"""

import random
import json
from datetime import datetime
from typing import Dict, Any, Optional

from .base_generator import BaseGenerator


class CrowdStrikeGenerator(BaseGenerator):
    """Generates CrowdStrike Falcon syslog messages."""
    
    def __init__(self, data_loader, args):
        """Initialize CrowdStrike generator."""
        super().__init__(data_loader, args)
        self.sensor_id = f"CS{random.randint(100000, 999999)}"
        
    def generate_message(self) -> str:
        """Generate a CrowdStrike syslog message."""
        format_type = getattr(self.args, 'format', 'default')
        
        if format_type == 'json':
            return self._generate_json_message()
        elif format_type == 'cef':
            return self._generate_cef_message()
        else:
            return self._generate_rfc5424_message()
    
    def _generate_rfc5424_message(self) -> str:
        """Generate RFC 5424 compliant message."""
        # Based on CrowdStrike Syslog Logging Guide: The Basics
        # RFC 5424 format: <priority>version timestamp hostname app-name procid msgid structured-data msg
        
        # Generate priority (facility * 8 + severity)
        facility = self._get_fixed_facility() or random.choice([16, 17, 18, 19])  # local0-local3
        severity = self._get_fixed_severity() or random.randint(2, 6)  # critical to informational
        priority = facility * 8 + severity
        
        # Generate timestamp
        timestamp = self._generate_timestamp()
        
        # Generate structured data
        structured_data = self._generate_falcon_structured_data()
        
        # Generate message content
        message_content = self._generate_falcon_message_content()
        
        # Build RFC 5424 message
        rfc5424_message = (
            f"<{priority}>1 {timestamp} {self.hostname} falcon - - "
            f"{structured_data} {message_content}"
        )
        
        return rfc5424_message
    
    def _generate_json_message(self) -> str:
        """Generate JSON format message."""
        # Based on CrowdStrike Centralized Log Management with Syslog
        event_data = self._generate_falcon_event_data()
        
        # Create JSON structure
        json_message = {
            "timestamp": self._generate_timestamp(),
            "hostname": self.hostname,
            "sensor_id": self.sensor_id,
            "event_type": event_data["event_type"],
            "severity": event_data["severity"],
            "detection_name": event_data["detection_name"],
            "process_name": event_data["process_name"],
            "file_path": event_data["file_path"],
            "command_line": event_data["command_line"],
            "user_name": event_data["user_name"],
            "computer_name": event_data["computer_name"],
            "ip_address": event_data["ip_address"],
            "message": event_data["message"]
        }
        
        return json.dumps(json_message)
    
    def _generate_cef_message(self) -> str:
        """Generate CEF format message."""
        # Based on CrowdStrike Falcon Syslog Parameters (IBM QRadar)
        event_data = self._generate_falcon_event_data()
        
        # CEF format for CrowdStrike Falcon
        cef_message = (
            f"CEF:0|CrowdStrike|Falcon|1.0|Threat|{event_data['detection_name']}|"
            f"{self._severity_to_cef(event_data['severity'])}|"
            f"act={event_data['action']} suser={event_data['user_name']} "
            f"shost={event_data['computer_name']} src={event_data['ip_address']} "
            f"fname={event_data['file_path']} msg={event_data['message']}"
        )
        
        return cef_message
    
    def _generate_falcon_structured_data(self) -> str:
        """Generate Falcon-specific structured data."""
        # Based on RFC 5424 structured data format
        sd_elements = []
        
        # Add Falcon-specific structured data
        sd_elements.append(f'[falcon@crowdstrike sensorID="{self.sensor_id}" eventType="detection"]')
        
        # Add severity structured data
        severity = random.choice(['low', 'medium', 'high', 'critical'])
        sd_elements.append(f'[falcon@crowdstrike severity="{severity}"]')
        
        # Add detection info
        detection_id = f"DET-{random.randint(100000, 999999)}"
        sd_elements.append(f'[falcon@crowdstrike detectionID="{detection_id}"]')
        
        return " ".join(sd_elements)
    
    def _generate_falcon_message_content(self) -> str:
        """Generate Falcon message content."""
        # Based on CrowdStrike Syslog Logging Guide: Advanced Concepts
        event_types = [
            'Malware Detected',
            'Suspicious Process Execution',
            'Exploit Attempt',
            'Phishing Attempt',
            'Ransomware Activity',
            'Lateral Movement',
            'Data Exfiltration',
            'Command and Control'
        ]
        
        event_type = random.choice(event_types)
        process_name = random.choice(['explorer.exe', 'svchost.exe', 'winlogon.exe', 'lsass.exe', 'cmd.exe'])
        file_path = f"C:\\Windows\\System32\\{process_name}"
        user_name = self._generate_user_id()
        computer_name = f"WIN-{random.randint(100000, 999999)}"
        ip_address = self._generate_ip_address()
        
        message = (
            f"Falcon Detection: {event_type} detected. "
            f"Process: {process_name} ({file_path}). "
            f"User: {user_name}. "
            f"Computer: {computer_name}. "
            f"IP: {ip_address}"
        )
        
        return message
    
    def _generate_falcon_event_data(self) -> Dict[str, str]:
        """Generate Falcon event data for JSON/CEF formats."""
        event_types = [
            'malware_detected',
            'suspicious_process',
            'exploit_attempt',
            'phishing_attempt',
            'ransomware_activity',
            'lateral_movement',
            'data_exfiltration',
            'command_control'
        ]
        
        detection_names = [
            'Win.Trojan.Ransom',
            'Suspicious Process Execution',
            'Malware Detected: Backdoor',
            'Phishing Attempt',
            'Exploit Attempt: CVE-2023-1234',
            'Lateral Movement via PsExec',
            'Data Exfiltration via FTP',
            'C2 Communication Detected'
        ]
        
        process_names = [
            'explorer.exe',
            'svchost.exe',
            'winlogon.exe',
            'lsass.exe',
            'cmd.exe',
            'powershell.exe',
            'psexec.exe',
            'wmic.exe'
        ]
        
        return {
            "event_type": random.choice(event_types),
            "severity": random.choice(['low', 'medium', 'high', 'critical']),
            "detection_name": random.choice(detection_names),
            "process_name": random.choice(process_names),
            "file_path": f"C:\\Windows\\System32\\{random.choice(process_names)}",
            "command_line": f'"{random.choice(process_names)}" /c "echo test"',
            "user_name": self._generate_user_id(),
            "computer_name": f"WIN-{random.randint(100000, 999999)}",
            "ip_address": self._generate_ip_address(),
            "action": random.choice(['blocked', 'quarantined', 'alerted', 'terminated']),
            "message": f"Falcon detected {random.choice(detection_names)} on {f'WIN-{random.randint(100000, 999999)}'}"
        }
    
    def _severity_to_cef(self, severity: str) -> int:
        """Convert severity string to CEF numeric value."""
        severity_map = {
            'low': 3,
            'medium': 5,
            'high': 7,
            'critical': 9
        }
        return severity_map.get(severity, 5)
    
    def _generate_host_detection_message(self) -> str:
        """Generate host-based detection message."""
        # Based on CrowdStrike Falcon Host syslog format
        detection_types = [
            'Malware Detection',
            'Suspicious Activity',
            'Exploit Attempt',
            'Ransomware Activity'
        ]
        
        detection_type = random.choice(detection_types)
        hostname = f"WIN-{random.randint(100000, 999999)}"
        process = random.choice(['explorer.exe', 'svchost.exe', 'cmd.exe'])
        
        return (
            f"Falcon Host Detection: {detection_type} on {hostname}. "
            f"Process: {process}. "
            f"User: {self._generate_user_id()}. "
            f"IP: {self._generate_ip_address()}"
        )
    
    def _generate_cloud_detection_message(self) -> str:
        """Generate cloud-based detection message."""
        # Based on CrowdStrike cloud detection format
        cloud_events = [
            'Cloud Instance Compromise',
            'Unauthorized Access',
            'Data Breach Attempt',
            'API Abuse'
        ]
        
        event = random.choice(cloud_events)
        instance_id = f"i-{random.randint(1000000000000000000, 9999999999999999999)}"
        region = random.choice(['us-east-1', 'us-west-2', 'eu-west-1', 'ap-southeast-1'])
        
        return (
            f"Falcon Cloud Detection: {event} detected. "
            f"Instance: {instance_id}. "
            f"Region: {region}. "
            f"Account: {random.randint(100000000000, 999999999999)}"
        ) 