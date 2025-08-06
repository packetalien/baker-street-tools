"""
Cisco Generator

Generates Cisco ASA and other Cisco device syslog messages based on official documentation.
Supports BSD-style, EMBLEM, and CEF formats.
"""

import random
import json
import logging
from datetime import datetime
from typing import Dict, Any, Optional

from .base_generator import BaseGenerator

logger = logging.getLogger(__name__)


class CiscoGenerator(BaseGenerator):
    """Generates Cisco ASA and other Cisco device syslog messages."""
    
    def __init__(self, data_loader, args):
        """Initialize Cisco generator."""
        logger.debug("Initializing CiscoGenerator")
        super().__init__(data_loader, args)
        self.device_id = f"ASA{random.randint(1000, 9999)}"
        logger.debug(f"CiscoGenerator initialized with device_id: {self.device_id}")
        
    def generate_message(self) -> str:
        """Generate a Cisco syslog message."""
        logger.debug("=== ENTERING generate_message() ===")
        format_type = getattr(self.args, 'format', 'default')
        logger.debug(f"DEBUG: format_type = {format_type}")
        
        logger.debug("DEBUG: About to check format_type conditions")
        if format_type == 'cef':
            logger.debug("DEBUG: Format is CEF, calling _generate_cef_message()")
            result = self._generate_cef_message()
            logger.debug(f"DEBUG: _generate_cef_message() returned: {result}")
            return result
        elif format_type == 'emblem':
            logger.debug("DEBUG: Format is EMBLEM, calling _generate_emblem_message()")
            result = self._generate_emblem_message()
            logger.debug(f"DEBUG: _generate_emblem_message() returned: {result}")
            return result
        else:
            logger.debug("DEBUG: Format is DEFAULT, calling _generate_bsd_message()")
            result = self._generate_bsd_message()
            logger.debug(f"DEBUG: _generate_bsd_message() returned: {result}")
            return result
    
    def _generate_bsd_message(self) -> str:
        """Generate BSD-style syslog message."""
        logger.debug("=== ENTERING _generate_bsd_message() ===")
        logger.debug("DEBUG: Starting BSD message generation")
        
        # Based on Cisco ASA Series Syslog Messages Guide
        logger.debug("DEBUG: Defining message_types list")
        message_types = [
            'ASA-4-106023',
            'ASA-6-106015',
            'ASA-4-106014',
            'ASA-6-302013',
            'ASA-6-302014',
            'ASA-4-313001',
            'ASA-4-313002',
            'ASA-4-313003',
            'ASA-4-313004',
            'ASA-4-313005'
        ]
        logger.debug(f"DEBUG: message_types list created with {len(message_types)} items")
        
        logger.debug("DEBUG: About to call random.choice(message_types)")
        message_type = random.choice(message_types)
        logger.debug(f"DEBUG: random.choice() completed, message_type = {message_type}")
        
        # Generate network information
        logger.debug("DEBUG: About to generate source IP address")
        src_ip = self._generate_ip_address()
        logger.debug(f"DEBUG: Source IP generated: {src_ip}")
        
        logger.debug("DEBUG: About to generate destination IP address")
        dst_ip = self._generate_ip_address()
        logger.debug(f"DEBUG: Destination IP generated: {dst_ip}")
        
        logger.debug("DEBUG: About to generate source port")
        src_port = self._generate_port()
        logger.debug(f"DEBUG: Source port generated: {src_port}")
        
        logger.debug("DEBUG: About to generate destination port")
        dst_port = self._generate_port()
        logger.debug(f"DEBUG: Destination port generated: {dst_port}")
        
        logger.debug(f"DEBUG: All network info generated: src={src_ip}:{src_port}, dst={dst_ip}:{dst_port}")
        
        # Get threat signature data
        logger.debug("DEBUG: About to get threat signatures from data loader")
        logger.debug("DEBUG: Calling self.data_loader.get_data('ipssignatures.txt')")
        threat_signatures = self.data_loader.get_data('ipssignatures.txt')
        logger.debug(f"DEBUG: data_loader.get_data() returned {len(threat_signatures)} items")
        logger.debug(f"DEBUG: threat_signatures type: {type(threat_signatures)}")
        logger.debug(f"DEBUG: threat_signatures content: {threat_signatures}")
        
        logger.debug("DEBUG: About to check if threat_signatures is truthy")
        if threat_signatures:
            logger.debug("DEBUG: threat_signatures is truthy, about to call random.choice()")
            threat = random.choice(threat_signatures)
            logger.debug(f"DEBUG: random.choice() completed, threat = {threat}")
        else:
            logger.debug("DEBUG: threat_signatures is falsy, using default threat")
            threat = "TCP SYN Flood"
            logger.debug(f"DEBUG: Default threat set to: {threat}")
        
        # Generate timestamp
        logger.debug("DEBUG: About to generate timestamp")
        logger.debug("DEBUG: Calling self._generate_timestamp()")
        timestamp = self._generate_timestamp()
        logger.debug(f"DEBUG: _generate_timestamp() returned: {timestamp}")
        
        # Generate priority
        logger.debug("DEBUG: About to generate priority")
        logger.debug("DEBUG: Calling self._generate_priority()")
        priority = self._generate_priority()
        logger.debug(f"DEBUG: _generate_priority() returned: {priority}")
        
        # Build BSD-style message
        logger.debug("DEBUG: About to build BSD-style message")
        logger.debug(f"DEBUG: priority = {priority}")
        logger.debug(f"DEBUG: timestamp = {timestamp}")
        logger.debug(f"DEBUG: self.hostname = {self.hostname}")
        logger.debug(f"DEBUG: message_type = {message_type}")
        logger.debug(f"DEBUG: threat = {threat}")
        logger.debug(f"DEBUG: src_ip = {src_ip}")
        logger.debug(f"DEBUG: src_port = {src_port}")
        logger.debug(f"DEBUG: dst_ip = {dst_ip}")
        logger.debug(f"DEBUG: dst_port = {dst_port}")
        
        # Format: <priority>timestamp hostname %ASA-message_type: message
        logger.debug("DEBUG: About to construct message string")
        message = (
            f"<{priority}>{timestamp} {self.hostname} "
            f"%{message_type}: Deny {threat} from {src_ip}/{src_port} to {dst_ip}/{dst_port}"
        )
        
        logger.debug(f"DEBUG: Message constructed: {message}")
        logger.debug("DEBUG: About to return message")
        logger.debug("=== EXITING _generate_bsd_message() ===")
        return message
    
    def _generate_emblem_message(self) -> str:
        """Generate EMBLEM format message."""
        logger.debug("Generating EMBLEM format Cisco message")
        # Based on Cisco Secure Firewall ASA Syslog Messages Overview
        # EMBLEM format: %ASA-6-302013: Built outbound TCP connection 12345 for outside:192.168.1.100/80 (192.168.1.100/80) to inside:10.0.0.10/49152 (10.0.0.10/49152)
        
        connection_id = random.randint(10000, 99999)
        src_ip = self._generate_ip_address()
        dst_ip = self._generate_ip_address()
        src_port = self._generate_port()
        dst_port = self._generate_port()
        
        logger.debug(f"Generated EMBLEM data: conn_id={connection_id}, src={src_ip}:{src_port}, dst={dst_ip}:{dst_port}")
        
        # EMBLEM format with connection tracking
        message = (
            f"%ASA-6-302013: Built outbound TCP connection {connection_id} for "
            f"outside:{src_ip}/{src_port} ({src_ip}/{src_port}) to "
            f"inside:{dst_ip}/{dst_port} ({dst_ip}/{dst_port})"
        )
        
        logger.debug(f"Generated EMBLEM message: {message}")
        return message
    
    def _generate_cef_message(self) -> str:
        """Generate CEF format message."""
        logger.debug("Generating CEF format Cisco message")
        # Based on Cisco CEF format
        threat_signatures = self.data_loader.get_data('ipssignatures.txt')
        threat = random.choice(threat_signatures) if threat_signatures else "TCP SYN Flood"
        
        src_ip = self._generate_ip_address()
        dst_ip = self._generate_ip_address()
        src_port = self._generate_port()
        dst_port = self._generate_port()
        action = random.choice(['drop', 'alert', 'block'])
        
        logger.debug(f"Generated CEF data: threat={threat}, src={src_ip}:{src_port}, dst={dst_ip}:{dst_port}, action={action}")
        
        # CEF format for Cisco ASA
        cef_message = (
            f"CEF:0|Cisco|ASA|9.8|Security|{threat}|{random.randint(1, 10)}|"
            f"act={action} spt={src_port} dpt={dst_port} dst={dst_ip} src={src_ip} "
            f"deviceExternalId={self.device_id} rt={self._generate_timestamp()} "
            f"msg=Cisco ASA detected {threat} attack"
        )
        
        logger.debug(f"Generated CEF message: {cef_message}")
        return cef_message
    
    def _generate_cyber_vision_message(self) -> str:
        """Generate Cyber Vision specific message."""
        # Based on Cisco Cyber Vision Syslog Log Format
        event_types = [
            'anomaly_detected',
            'protocol_violation',
            'traffic_analysis',
            'asset_discovery',
            'network_segment'
        ]
        
        event_type = random.choice(event_types)
        severity = random.choice(['low', 'medium', 'high', 'critical'])
        
        # Cyber Vision format
        message = (
            f"%CV-4-{random.randint(100000, 999999)}: {event_type} detected on "
            f"asset {self._generate_ip_address()} with severity {severity}. "
            f"Source: {self._generate_ip_address()}, Destination: {self._generate_ip_address()}"
        )
        
        return message
    
    def _generate_access_point_message(self) -> str:
        """Generate wireless access point message."""
        # Based on Cisco System Message Logging Guide
        message_types = [
            'WLC-4-{random.randint(100000, 999999)}',
            'WLC-6-{random.randint(100000, 999999)}',
            'WLC-3-{random.randint(100000, 999999)}'
        ]
        
        message_type = random.choice(message_types)
        client_mac = self._generate_mac_address()
        ap_mac = self._generate_mac_address()
        
        message = (
            f"%{message_type}: Client {client_mac} associated to AP {ap_mac} "
            f"on SSID 'Corporate-WiFi'"
        )
        
        return message
    
    def _generate_mac_address(self) -> str:
        """Generate a random MAC address."""
        return ":".join([f"{random.randint(0, 255):02x}" for _ in range(6)])
    
    def _generate_interface_message(self) -> str:
        """Generate interface status message."""
        interfaces = ['GigabitEthernet0/0', 'GigabitEthernet0/1', 'FastEthernet0/0', 'Serial0/0/0']
        interface = random.choice(interfaces)
        status = random.choice(['up', 'down', 'administratively down'])
        
        return f"%LINK-3-UPDOWN: Interface {interface}, changed state to {status}"
    
    def _generate_routing_message(self) -> str:
        """Generate routing protocol message."""
        protocols = ['OSPF', 'EIGRP', 'BGP', 'RIP']
        protocol = random.choice(protocols)
        neighbor_ip = self._generate_ip_address()
        
        return f"%{protocol}-5-ADJCHANGE: Neighbor {neighbor_ip} on {random.choice(['GigabitEthernet0/0', 'Serial0/0/0'])} is {random.choice(['Up', 'Down'])}" 