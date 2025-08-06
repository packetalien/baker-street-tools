"""
Fortinet Generator

Generates FortiGate syslog messages based on official Fortinet documentation.
Supports default, CEF, and CSV formats.
"""

import random
import json
from datetime import datetime
from typing import Dict, Any, Optional

from .base_generator import BaseGenerator


class FortinetGenerator(BaseGenerator):
    """Generates Fortinet FortiGate syslog messages."""
    
    def __init__(self, data_loader, args):
        """Initialize Fortinet generator."""
        super().__init__(data_loader, args)
        self.device_id = f"FG{random.randint(100000, 999999)}"
        self.policy_id = random.randint(1, 100)
        
    def generate_message(self) -> str:
        """Generate a Fortinet syslog message."""
        format_type = getattr(self.args, 'format', 'default')
        
        if format_type == 'cef':
            return self._generate_cef_message()
        elif format_type == 'csv':
            return self._generate_csv_message()
        else:
            return self._generate_default_message()
    
    def _generate_default_message(self) -> str:
        """Generate default FortiGate syslog format."""
        # Based on FortiGate Syslog Settings CLI Reference
        event_type = random.choice(['utm', 'virus', 'ips', 'webfilter', 'dnsfilter'])
        subtype = self._get_subtype_for_event(event_type)
        
        # Generate source and destination info
        src_ip = self._generate_ip_address()
        dst_ip = self._generate_ip_address()
        src_port = self._generate_port()
        dst_port = self._generate_port()
        
        # Get threat data
        threat_data = self.data_loader.get_threat_data()
        threat = random.choice(threat_data) if threat_data else {'id': '10001', 'description': 'HTTP.URI.SQL.Injection'}
        
        # Generate timestamp
        now = datetime.now()
        date_str = now.strftime("%Y-%m-%d")
        time_str = now.strftime("%H:%M:%S")
        
        # Generate log ID
        log_id = f"{random.randint(1000000000, 9999999999)}"
        
        # Generate severity
        severity = random.choice(['low', 'medium', 'high', 'critical'])
        
        # Generate action
        action = random.choice(['pass', 'block', 'drop', 'quarantine'])
        
        # Build the message
        message = (
            f'date={date_str} time={time_str} devname="{self.hostname}" devid="{self.device_id}" '
            f'logid="{log_id}" type="{event_type}" subtype="{subtype}" eventtype="signature" '
            f'level="alert" severity="{severity}" srcip="{src_ip}" dstip="{dst_ip}" '
            f'srcport="{src_port}" dstport="{dst_port}" action="{action}" '
            f'policyid="{self.policy_id}" sessionid="{self._generate_session_id()}" '
            f'attack="{threat["description"]}" attackid="{threat["id"]}" '
            f'msg="IPS: Detected {threat["description"]} attack"'
        )
        
        return message
    
    def _generate_cef_message(self) -> str:
        """Generate CEF format message."""
        # Based on FortiGate CEF Syslog Format documentation
        threat_data = self.data_loader.get_threat_data()
        threat = random.choice(threat_data) if threat_data else {'id': '10001', 'description': 'HTTP.URI.SQL.Injection'}
        
        src_ip = self._generate_ip_address()
        dst_ip = self._generate_ip_address()
        src_port = self._generate_port()
        dst_port = self._generate_port()
        action = random.choice(['block', 'pass', 'drop'])
        
        # CEF format: CEF:Version|Device Vendor|Device Product|Device Version|Device Event Class ID|Name|Severity|Extension
        cef_message = (
            f"CEF:0|Fortinet|FortiGate|6.4|Threat|{threat['description']}|{random.randint(1, 10)}|"
            f"act={action} spt={src_port} dpt={dst_port} dst={dst_ip} src={src_ip} "
            f"deviceExternalId={self.device_id} rt={self._generate_timestamp()} "
            f"msg=FortiGate detected {threat['description']} attack"
        )
        
        return cef_message
    
    def _generate_csv_message(self) -> str:
        """Generate CSV format message."""
        # Based on FortiGate CSV format
        now = datetime.now()
        date_str = now.strftime("%Y-%m-%d")
        time_str = now.strftime("%H:%M:%S")
        
        src_ip = self._generate_ip_address()
        dst_ip = self._generate_ip_address()
        src_port = self._generate_port()
        dst_port = self._generate_port()
        
        threat_data = self.data_loader.get_threat_data()
        threat = random.choice(threat_data) if threat_data else {'id': '10001', 'description': 'HTTP.URI.SQL.Injection'}
        
        # CSV format: date,time,devname,devid,logid,type,subtype,eventtype,level,severity,srcip,dstip,srcport,dstport,action,policyid,sessionid,attack,attackid,msg
        csv_message = (
            f"{date_str},{time_str},{self.hostname},{self.device_id},"
            f"{random.randint(1000000000, 9999999999)},utm,ips,signature,alert,"
            f"{random.choice(['low', 'medium', 'high', 'critical'])},{src_ip},{dst_ip},"
            f"{src_port},{dst_port},{random.choice(['pass', 'block', 'drop'])},"
            f"{self.policy_id},{self._generate_session_id()},{threat['description']},"
            f"{threat['id']},IPS: Detected {threat['description']} attack"
        )
        
        return csv_message
    
    def _get_subtype_for_event(self, event_type: str) -> str:
        """Get appropriate subtype for event type."""
        subtypes = {
            'utm': random.choice(['ips', 'webfilter', 'dnsfilter', 'antispam']),
            'virus': 'virus',
            'ips': 'signature',
            'webfilter': 'webfilter',
            'dnsfilter': 'dnsfilter'
        }
        return subtypes.get(event_type, 'signature')
    
    def _generate_fortiedr_message(self) -> str:
        """Generate FortiEDR specific message."""
        # Based on FortiEDR Syslog Messages Reference
        event_types = [
            'malware_detected',
            'suspicious_activity',
            'threat_blocked',
            'process_created',
            'file_accessed'
        ]
        
        event_type = random.choice(event_types)
        severity = random.choice(['low', 'medium', 'high', 'critical'])
        
        # FortiEDR specific fields
        message = (
            f'date={datetime.now().strftime("%Y-%m-%d")} time={datetime.now().strftime("%H:%M:%S")} '
            f'devname="{self.hostname}" devid="{self.device_id}" '
            f'logid="{random.randint(1000000000, 9999999999)}" type="fortiedr" '
            f'subtype="{event_type}" eventtype="detection" level="alert" severity="{severity}" '
            f'srcip="{self._generate_ip_address()}" dstip="{self._generate_ip_address()}" '
            f'action="{random.choice(["block", "quarantine", "alert"])}" '
            f'msg="FortiEDR: {event_type} detected"'
        )
        
        return message 