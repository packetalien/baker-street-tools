#!/usr/bin/env python3
"""
pfSense Generator for Baker Street Irregulars

Generates realistic pfSense firewall logs including filterlog, NAT events,
DHCP events, and VPN events.

pfSense Log Format:
- filterlog: rule_number,subrule_number,anchor_name,rule_number,interface,action,dir,af,proto,proto_flags,length,ttl,tos,ecn_id,id,offset,flags,flags_offset,seq,ack,window,urp,options,data
- dhcpd: DHCPREQUEST for IP from MAC via interface
- openvpn: OpenVPN connection events
"""

import random
import logging
from datetime import datetime, timezone
from typing import Dict, List, Tuple, Any
from generators.base_generator import BaseGenerator


class PfSenseGenerator(BaseGenerator):
    """Generates pfSense firewall logs."""

    def __init__(self, data_loader, args):
        """Initialize the pfSense generator."""
        super().__init__(data_loader, args)
        self.app_name = "pfsense"
        self.logger = logging.getLogger(__name__)
        self.logger.debug("PfSenseGenerator: Initializing pfSense generator")
        self._load_pfsense_data()
        self.logger.debug("PfSenseGenerator: pfSense data loaded successfully")

    def _load_pfsense_data(self) -> None:
        """Load pfSense-specific data and configurations."""
        self.logger.debug("PfSenseGenerator: Loading pfSense-specific data")
        
        # pfSense log types
        self.log_types = {
            "filterlog": "Firewall rule matches",
            "dhcpd": "DHCP events",
            "openvpn": "VPN events",
            "natlog": "NAT events",
            "system": "System events"
        }

        # Interface names
        self.interfaces = [
            "em0", "em1", "em2", "em3", "igb0", "igb1", "igb2", "igb3",
            "re0", "re1", "re2", "re3", "bge0", "bge1", "bge2", "bge3",
            "wan", "lan", "opt1", "opt2", "opt3", "opt4", "opt5"
        ]

        # Actions
        self.actions = ["match", "block", "pass", "reject"]

        # Directions
        self.directions = ["in", "out"]

        # Address families
        self.address_families = ["4", "6"]  # IPv4, IPv6

        # Protocols
        self.protocols = {
            "tcp": "6",
            "udp": "17",
            "icmp": "1",
            "icmpv6": "58",
            "esp": "50",
            "ah": "51"
        }

        # Protocol flags
        self.proto_flags = {
            "tcp": ["S", "A", "F", "R", "P", "U"],
            "udp": ["0"],
            "icmp": ["0"],
            "icmpv6": ["0"]
        }

        # TCP flags
        self.tcp_flags = {
            "S": "SYN",
            "A": "ACK",
            "F": "FIN",
            "R": "RST",
            "P": "PSH",
            "U": "URG"
        }

        # DHCP message types
        self.dhcp_messages = [
            "DHCPDISCOVER", "DHCPOFFER", "DHCPREQUEST", "DHCPACK",
            "DHCPNAK", "DHCPDECLINE", "DHCPRELEASE", "DHCPINFORM"
        ]

        # OpenVPN events
        self.openvpn_events = [
            "OpenVPN 2.4.7 x86_64-portbld-freebsd11.2 [SSL (OpenSSL)] [LZO] [LZ4] [MH/RECVDA] [AEAD] built on Dec 15 2018",
            "TLS: Initial packet from",
            "TLS Error: TLS handshake failed",
            "Peer Connection Initiated with",
            "Data Channel Encrypt: Cipher 'AES-256-GCM' initialized with 256 bit key",
            "Data Channel Decrypt: Cipher 'AES-256-GCM' initialized with 256 bit key",
            "SENT CONTROL",
            "RECEIVED CONTROL",
            "Connection established",
            "Connection terminated"
        ]

        # NAT actions
        self.nat_actions = [
            "NAT", "REDIRECT", "BINAT", "NAT64", "NAT46"
        ]

        # System events
        self.system_events = [
            "System boot",
            "Interface up",
            "Interface down",
            "Configuration changed",
            "Service started",
            "Service stopped",
            "Update available",
            "Backup completed"
        ]
        
        self.logger.debug("PfSenseGenerator: Data loading completed")

    def _generate_rule_number(self) -> str:
        """Generate a rule number."""
        rule_num = str(random.randint(1, 9999))
        self.logger.debug(f"PfSenseGenerator: Generated rule number: {rule_num}")
        return rule_num

    def _generate_subrule_number(self) -> str:
        """Generate a subrule number."""
        subrule_num = str(random.randint(0, 9))
        self.logger.debug(f"PfSenseGenerator: Generated subrule number: {subrule_num}")
        return subrule_num

    def _generate_anchor_name(self) -> str:
        """Generate an anchor name."""
        anchors = ["", "nat", "rdr", "binat", "quick", "pass", "block"]
        anchor = random.choice(anchors)
        self.logger.debug(f"PfSenseGenerator: Generated anchor name: {anchor}")
        return anchor

    def _generate_interface(self) -> str:
        """Generate an interface name."""
        interface = random.choice(self.interfaces)
        self.logger.debug(f"PfSenseGenerator: Generated interface: {interface}")
        return interface

    def _generate_action(self) -> str:
        """Generate an action."""
        action = random.choice(self.actions)
        self.logger.debug(f"PfSenseGenerator: Generated action: {action}")
        return action

    def _generate_direction(self) -> str:
        """Generate a direction."""
        direction = random.choice(self.directions)
        self.logger.debug(f"PfSenseGenerator: Generated direction: {direction}")
        return direction

    def _generate_address_family(self) -> str:
        """Generate an address family."""
        af = random.choice(self.address_families)
        self.logger.debug(f"PfSenseGenerator: Generated address family: {af}")
        return af

    def _generate_protocol(self) -> Tuple[str, str]:
        """Generate a protocol and its number."""
        protocol = random.choice(list(self.protocols.keys()))
        proto_num = self.protocols[protocol]
        self.logger.debug(f"PfSenseGenerator: Generated protocol: {protocol} ({proto_num})")
        return protocol, proto_num

    def _generate_proto_flags(self, protocol: str) -> str:
        """Generate protocol flags."""
        if protocol in self.proto_flags:
            flags = random.choice(self.proto_flags[protocol])
        else:
            flags = "0"
        self.logger.debug(f"PfSenseGenerator: Generated proto flags: {flags}")
        return flags

    def _generate_packet_length(self) -> str:
        """Generate packet length."""
        length = str(random.randint(20, 1500))
        self.logger.debug(f"PfSenseGenerator: Generated packet length: {length}")
        return length

    def _generate_ttl(self) -> str:
        """Generate TTL."""
        ttl = str(random.randint(32, 255))
        self.logger.debug(f"PfSenseGenerator: Generated TTL: {ttl}")
        return ttl

    def _generate_tos(self) -> str:
        """Generate TOS."""
        tos = str(random.randint(0, 255))
        self.logger.debug(f"PfSenseGenerator: Generated TOS: {tos}")
        return tos

    def _generate_ecn_id(self) -> str:
        """Generate ECN ID."""
        ecn_id = str(random.randint(0, 3))
        self.logger.debug(f"PfSenseGenerator: Generated ECN ID: {ecn_id}")
        return ecn_id

    def _generate_packet_id(self) -> str:
        """Generate packet ID."""
        packet_id = str(random.randint(1, 65535))
        self.logger.debug(f"PfSenseGenerator: Generated packet ID: {packet_id}")
        return packet_id

    def _generate_offset(self) -> str:
        """Generate offset."""
        offset = str(random.randint(0, 8192))
        self.logger.debug(f"PfSenseGenerator: Generated offset: {offset}")
        return offset

    def _generate_tcp_flags(self, protocol: str) -> str:
        """Generate TCP flags."""
        if protocol == "tcp":
            # Generate realistic TCP flag combinations
            flag_combinations = ["S", "SA", "A", "FA", "R", "RA", "PA", "FA"]
            flags = random.choice(flag_combinations)
        else:
            flags = "0"
        self.logger.debug(f"PfSenseGenerator: Generated TCP flags: {flags}")
        return flags

    def _generate_flags_offset(self) -> str:
        """Generate flags offset."""
        flags_offset = str(random.randint(0, 65535))
        self.logger.debug(f"PfSenseGenerator: Generated flags offset: {flags_offset}")
        return flags_offset

    def _generate_sequence(self) -> str:
        """Generate sequence number."""
        seq = str(random.randint(1000000000, 9999999999))
        self.logger.debug(f"PfSenseGenerator: Generated sequence: {seq}")
        return seq

    def _generate_ack(self) -> str:
        """Generate ACK number."""
        ack = str(random.randint(0, 9999999999))
        self.logger.debug(f"PfSenseGenerator: Generated ACK: {ack}")
        return ack

    def _generate_window(self) -> str:
        """Generate window size."""
        window = str(random.randint(1024, 65535))
        self.logger.debug(f"PfSenseGenerator: Generated window: {window}")
        return window

    def _generate_urp(self) -> str:
        """Generate URP."""
        urp = str(random.randint(0, 65535))
        self.logger.debug(f"PfSenseGenerator: Generated URP: {urp}")
        return urp

    def _generate_options(self) -> str:
        """Generate options."""
        options = ""
        self.logger.debug(f"PfSenseGenerator: Generated options: {options}")
        return options

    def _generate_data(self) -> str:
        """Generate data."""
        data = ""
        self.logger.debug(f"PfSenseGenerator: Generated data: {data}")
        return data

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
            ip = self._random_ip_in_range(start_ip, end_ip)
        else:
            # Internal IP ranges
            internal_ranges = [
                ("192.168.0.0", "192.168.255.255"),
                ("10.0.0.0", "10.255.255.255"),
                ("172.16.0.0", "172.31.255.255")
            ]
            start_ip, end_ip = random.choice(internal_ranges)
            ip = self._random_ip_in_range(start_ip, end_ip)
        
        self.logger.debug(f"PfSenseGenerator: Generated IP: {ip}")
        return ip

    def _random_ip_in_range(self, start_ip: str, end_ip: str) -> str:
        """Generate a random IP within a given range."""
        # Simplified IP generation - in production, use proper IP range calculation
        parts = start_ip.split('.')
        ip = f"{parts[0]}.{parts[1]}.{random.randint(0, 255)}.{random.randint(1, 254)}"
        self.logger.debug(f"PfSenseGenerator: Generated IP in range {start_ip}-{end_ip}: {ip}")
        return ip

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
            port = random.choice(common_ports[protocol])
        else:
            port = random.randint(1024, 65535)
        
        self.logger.debug(f"PfSenseGenerator: Generated port: {port}")
        return port

    def _generate_mac_address(self) -> str:
        """Generate a MAC address."""
        mac_parts = []
        for _ in range(6):
            mac_parts.append(f"{random.randint(0, 255):02x}")
        mac = ":".join(mac_parts)
        self.logger.debug(f"PfSenseGenerator: Generated MAC address: {mac}")
        return mac

    def _generate_dhcp_ip(self) -> str:
        """Generate a DHCP IP address."""
        # Common DHCP ranges
        dhcp_ranges = [
            ("192.168.1.100", "192.168.1.200"),
            ("192.168.0.100", "192.168.0.200"),
            ("10.0.0.100", "10.0.0.200"),
            ("172.16.0.100", "172.16.0.200")
        ]
        start_ip, end_ip = random.choice(dhcp_ranges)
        parts = start_ip.split('.')
        ip = f"{parts[0]}.{parts[1]}.{parts[2]}.{random.randint(100, 200)}"
        self.logger.debug(f"PfSenseGenerator: Generated DHCP IP: {ip}")
        return ip

    def generate_filterlog(self) -> str:
        """Generate a filterlog entry."""
        self.logger.debug("PfSenseGenerator: Starting filterlog generation")
        
        rule_number = self._generate_rule_number()
        subrule_number = self._generate_subrule_number()
        anchor_name = self._generate_anchor_name()
        rule_number_full = self._generate_rule_number()
        interface = self._generate_interface()
        action = self._generate_action()
        direction = self._generate_direction()
        address_family = self._generate_address_family()
        protocol, proto_num = self._generate_protocol()
        proto_flags = self._generate_proto_flags(protocol)
        length = self._generate_packet_length()
        ttl = self._generate_ttl()
        tos = self._generate_tos()
        ecn_id = self._generate_ecn_id()
        packet_id = self._generate_packet_id()
        offset = self._generate_offset()
        flags = self._generate_tcp_flags(protocol)
        flags_offset = self._generate_flags_offset()
        sequence = self._generate_sequence()
        ack = self._generate_ack()
        window = self._generate_window()
        urp = self._generate_urp()
        options = self._generate_options()
        data = self._generate_data()

        # Generate source and destination IPs and ports
        src_ip = self._generate_ip()
        dst_ip = self._generate_ip()
        src_port = str(self._generate_port())
        dst_port = str(self._generate_port())

        filterlog_entry = f"filterlog: {rule_number},{subrule_number},{anchor_name},{rule_number_full},{interface},{action},{direction},{address_family},{proto_num},{proto_flags},{length},{ttl},{tos},{ecn_id},{packet_id},{offset},{flags},{flags_offset},{sequence},{ack},{window},{urp},{options},{data},{src_ip},{dst_ip},{src_port},{dst_port}"

        self.logger.debug(f"PfSenseGenerator: Generated filterlog entry: {filterlog_entry}")
        return filterlog_entry

    def generate_dhcpd(self) -> str:
        """Generate a DHCP event."""
        self.logger.debug("PfSenseGenerator: Starting dhcpd generation")
        
        dhcp_message = random.choice(self.dhcp_messages)
        ip_address = self._generate_dhcp_ip()
        mac_address = self._generate_mac_address()
        interface = self._generate_interface()

        dhcp_entry = f"dhcpd: {dhcp_message} for {ip_address} from {mac_address} via {interface}"

        self.logger.debug(f"PfSenseGenerator: Generated dhcpd entry: {dhcp_entry}")
        return dhcp_entry

    def generate_openvpn(self) -> str:
        """Generate an OpenVPN event."""
        self.logger.debug("PfSenseGenerator: Starting openvpn generation")
        
        openvpn_event = random.choice(self.openvpn_events)
        
        # Add some context to the event
        if "Initial packet from" in openvpn_event:
            client_ip = self._generate_ip()
            openvpn_entry = f"openvpn: {openvpn_event} {client_ip}:{random.randint(1000, 65535)}"
        elif "Peer Connection Initiated with" in openvpn_event:
            peer_ip = self._generate_ip()
            openvpn_entry = f"openvpn: {openvpn_event} {peer_ip}:{random.randint(1000, 65535)}"
        else:
            openvpn_entry = f"openvpn: {openvpn_event}"

        self.logger.debug(f"PfSenseGenerator: Generated openvpn entry: {openvpn_entry}")
        return openvpn_entry

    def generate_natlog(self) -> str:
        """Generate a NAT event."""
        self.logger.debug("PfSenseGenerator: Starting natlog generation")
        
        nat_action = random.choice(self.nat_actions)
        src_ip = self._generate_ip()
        dst_ip = self._generate_ip()
        src_port = str(self._generate_port())
        dst_port = str(self._generate_port())
        interface = self._generate_interface()

        nat_entry = f"natlog: {nat_action} {src_ip}:{src_port} -> {dst_ip}:{dst_port} via {interface}"

        self.logger.debug(f"PfSenseGenerator: Generated natlog entry: {nat_entry}")
        return nat_entry

    def generate_system(self) -> str:
        """Generate a system event."""
        self.logger.debug("PfSenseGenerator: Starting system event generation")
        
        system_event = random.choice(self.system_events)
        
        # Add some context to system events
        if "Interface" in system_event:
            interface = self._generate_interface()
            system_entry = f"system: {system_event} {interface}"
        elif "Service" in system_event:
            services = ["sshd", "ntpd", "unbound", "dnsmasq", "openvpn", "snort", "suricata"]
            service = random.choice(services)
            system_entry = f"system: {system_event} {service}"
        else:
            system_entry = f"system: {system_event}"

        self.logger.debug(f"PfSenseGenerator: Generated system entry: {system_entry}")
        return system_entry

    def generate_message(self) -> str:
        """Generate a single pfSense log entry."""
        self.logger.debug("PfSenseGenerator: Starting message generation")
        
        # Randomly select log type with filterlog being most common
        log_type_weights = {
            "filterlog": 0.6,  # 60% chance - most common
            "dhcpd": 0.15,     # 15% chance
            "openvpn": 0.1,    # 10% chance
            "natlog": 0.1,     # 10% chance
            "system": 0.05     # 5% chance
        }
        
        log_type = random.choices(
            list(log_type_weights.keys()),
            weights=list(log_type_weights.values())
        )[0]
        
        self.logger.debug(f"PfSenseGenerator: Selected log type: {log_type}")
        
        if log_type == "filterlog":
            result = self.generate_filterlog()
        elif log_type == "dhcpd":
            result = self.generate_dhcpd()
        elif log_type == "openvpn":
            result = self.generate_openvpn()
        elif log_type == "natlog":
            result = self.generate_natlog()
        elif log_type == "system":
            result = self.generate_system()
        else:
            # Fallback to filterlog
            self.logger.warning(f"PfSenseGenerator: Unknown log type {log_type}, falling back to filterlog")
            result = self.generate_filterlog()
        
        self.logger.debug(f"PfSenseGenerator: Final generated message length: {len(result)}")
        return result 