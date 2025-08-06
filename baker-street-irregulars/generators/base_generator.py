"""
Base Generator Class

Provides common functionality for all vendor-specific syslog generators.
Implements RFC 5424 compliance and shared utilities.
"""

import random
import socket
import time
from abc import ABC, abstractmethod
from datetime import datetime, timezone
from typing import Dict, Any, Optional, List
import logging

logger = logging.getLogger(__name__)


class BaseGenerator(ABC):
    """Base class for all vendor-specific syslog generators."""
    
    # RFC 5424 severity levels
    SEVERITY_LEVELS = {
        0: "emergency",
        1: "alert", 
        2: "critical",
        3: "error",
        4: "warning",
        5: "notice",
        6: "informational",
        7: "debug"
    }
    
    # RFC 5424 facilities
    FACILITIES = {
        0: "kern",
        1: "user",
        2: "mail",
        3: "daemon",
        4: "auth",
        5: "syslog",
        6: "lpr",
        7: "news",
        8: "uucp",
        9: "cron",
        10: "authpriv",
        11: "ftp",
        16: "local0",
        17: "local1",
        18: "local2",
        19: "local3",
        20: "local4",
        21: "local5",
        22: "local6",
        23: "local7"
    }
    
    def __init__(self, data_loader, args):
        """Initialize the base generator."""
        logger.debug(f"Initializing {self.__class__.__name__}")
        self.data_loader = data_loader
        self.args = args
        self.hostname = self._generate_hostname()
        self.app_name = self._get_app_name()
        logger.debug(f"Base generator initialized with hostname: {self.hostname}, app_name: {self.app_name}")
        
    def _generate_hostname(self) -> str:
        """Generate a realistic hostname."""
        logger.debug("Generating hostname")
        prefixes = ['fw', 'router', 'switch', 'gateway', 'firewall', 'asa', 'fortigate']
        suffixes = ['prod', 'test', 'dev', 'corp', 'dmz', 'internal', 'external']
        hostname = f"{random.choice(prefixes)}-{random.choice(suffixes)}-{random.randint(1, 999)}"
        logger.debug(f"Generated hostname: {hostname}")
        return hostname
    
    def _get_app_name(self) -> str:
        """Get the application name for this vendor."""
        app_name = self.__class__.__name__.replace('Generator', '').lower()
        logger.debug(f"App name determined: {app_name}")
        return app_name
    
    def _generate_timestamp(self) -> str:
        """Generate RFC 5424 compliant timestamp."""
        logger.debug("DEBUG: === ENTERING _generate_timestamp() ===")
        logger.debug("DEBUG: About to call datetime.now(timezone.utc)")
        now = datetime.now(timezone.utc)
        logger.debug(f"DEBUG: datetime.now() returned: {now}")
        logger.debug("DEBUG: About to format timestamp string")
        timestamp = now.strftime("%Y-%m-%dT%H:%M:%S.%f")[:-3] + "Z"
        logger.debug(f"DEBUG: Timestamp formatted: {timestamp}")
        logger.debug("DEBUG: === EXITING _generate_timestamp() ===")
        return timestamp
    
    def _generate_priority(self, facility: Optional[int] = None, severity: Optional[int] = None) -> int:
        """Generate RFC 5424 priority value."""
        logger.debug("DEBUG: === ENTERING _generate_priority() ===")
        logger.debug(f"DEBUG: Input parameters - facility={facility}, severity={severity}")
        
        logger.debug("DEBUG: About to check if facility is None")
        if facility is None:
            logger.debug("DEBUG: facility is None, about to select random facility")
            logger.debug("DEBUG: About to call random.choice(list(self.FACILITIES.keys()))")
            facility = random.choice(list(self.FACILITIES.keys()))
            logger.debug(f"DEBUG: Random facility selected: {facility}")
        else:
            logger.debug(f"DEBUG: facility is not None, using provided value: {facility}")
            
        logger.debug("DEBUG: About to check if severity is None")
        if severity is None:
            logger.debug("DEBUG: severity is None, about to generate random severity")
            logger.debug("DEBUG: About to call random.randint(0, 7)")
            severity = random.randint(0, 7)
            logger.debug(f"DEBUG: Random severity selected: {severity}")
        else:
            logger.debug(f"DEBUG: severity is not None, using provided value: {severity}")
            
        logger.debug("DEBUG: About to calculate priority")
        priority = facility * 8 + severity
        logger.debug(f"DEBUG: Priority calculated: {priority} (facility={facility}, severity={severity})")
        logger.debug("DEBUG: === EXITING _generate_priority() ===")
        return priority
    
    def _generate_ip_address(self) -> str:
        """Generate a random IP address."""
        logger.debug("Generating IP address")
        # Generate realistic IP ranges
        ip_ranges = [
            (10, 0, 0, 0, 10, 255, 255, 255),  # Private class A
            (172, 16, 0, 0, 172, 31, 255, 255),  # Private class B
            (192, 168, 0, 0, 192, 168, 255, 255),  # Private class C
            (203, 0, 113, 0, 203, 0, 113, 255),  # TEST-NET-3
        ]
        
        start_range = random.choice(ip_ranges)
        ip_address = f"{random.randint(start_range[0], start_range[4])}." \
                    f"{random.randint(start_range[1], start_range[5])}." \
                    f"{random.randint(start_range[2], start_range[6])}." \
                    f"{random.randint(start_range[3], start_range[7])}"
        logger.debug(f"Generated IP address: {ip_address}")
        return ip_address
    
    def _generate_port(self) -> int:
        """Generate a random port number."""
        logger.debug("Generating port number")
        # Common ports with higher probability
        common_ports = [80, 443, 22, 21, 25, 53, 110, 143, 993, 995, 3389, 1433, 3306]
        if random.random() < 0.7:
            port = random.choice(common_ports)
            logger.debug(f"Selected common port: {port}")
        else:
            port = random.randint(1024, 65535)
            logger.debug(f"Selected random port: {port}")
        return port
    
    def _generate_user_agent(self) -> str:
        """Generate a random user agent string."""
        logger.debug("Generating user agent")
        user_agents = [
            "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36",
            "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36",
            "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36",
            "curl/7.68.0",
            "Python-urllib/3.8",
            "Wget/1.20.3"
        ]
        user_agent = random.choice(user_agents)
        logger.debug(f"Selected user agent: {user_agent}")
        return user_agent
    
    def _generate_user_id(self) -> str:
        """Generate a random user ID."""
        logger.debug("Generating user ID")
        users = ['admin', 'user', 'service', 'guest', 'test', 'demo', 'support']
        domains = ['corp.com', 'test.local', 'example.org', 'company.net']
        user_id = f"{random.choice(users)}@{random.choice(domains)}"
        logger.debug(f"Generated user ID: {user_id}")
        return user_id
    
    def _generate_session_id(self) -> str:
        """Generate a random session ID."""
        logger.debug("Generating session ID")
        session_id = f"{random.randint(1000000, 9999999)}"
        logger.debug(f"Generated session ID: {session_id}")
        return session_id
    
    def _generate_message_id(self) -> str:
        """Generate a random message ID."""
        logger.debug("Generating message ID")
        message_id = f"MSG-{random.randint(100000, 999999)}"
        logger.debug(f"Generated message ID: {message_id}")
        return message_id
    
    def _format_rfc5424_header(self, priority: int, timestamp: str, hostname: str, 
                               app_name: str, proc_id: str = "-", msg_id: str = "-") -> str:
        """Format RFC 5424 compliant header."""
        logger.debug(f"Formatting RFC 5424 header: priority={priority}, timestamp={timestamp}, hostname={hostname}")
        header = f"<{priority}>1 {timestamp} {hostname} {app_name} {proc_id} {msg_id}"
        logger.debug(f"Generated RFC 5424 header: {header}")
        return header
    
    def _get_severity_name(self, severity: int) -> str:
        """Get severity level name."""
        severity_name = self.SEVERITY_LEVELS.get(severity, "unknown")
        logger.debug(f"Severity {severity} mapped to: {severity_name}")
        return severity_name
    
    def _get_facility_name(self, facility: int) -> str:
        """Get facility name."""
        facility_name = self.FACILITIES.get(facility, "unknown")
        logger.debug(f"Facility {facility} mapped to: {facility_name}")
        return facility_name
    
    def _generate_structured_data(self) -> str:
        """Generate RFC 5424 structured data."""
        logger.debug("Generating structured data")
        # Example structured data
        sd_elements = []
        
        # Add some common structured data
        if random.random() < 0.5:
            sd_elements.append('[exampleSDID@32473 iut="3" eventSource="Application" eventID="1011"]')
            logger.debug("Added exampleSDID structured data")
        
        if random.random() < 0.3:
            sd_elements.append('[examplePriority@32473 class="high"]')
            logger.debug("Added examplePriority structured data")
            
        structured_data = " ".join(sd_elements) if sd_elements else "-"
        logger.debug(f"Generated structured data: {structured_data}")
        return structured_data
    
    def _get_fixed_severity(self) -> Optional[int]:
        """Get fixed severity from args or None for random."""
        severity = self.args.severity if hasattr(self.args, 'severity') and self.args.severity is not None else None
        logger.debug(f"Fixed severity from args: {severity}")
        return severity
    
    def _get_fixed_facility(self) -> Optional[int]:
        """Get fixed facility from args or None for random."""
        facility = self.args.facility if hasattr(self.args, 'facility') and self.args.facility is not None else None
        logger.debug(f"Fixed facility from args: {facility}")
        return facility
    
    @abstractmethod
    def generate_message(self) -> str:
        """Generate a syslog message. Must be implemented by subclasses."""
        pass
    
    def _get_data_list(self, filename: str) -> List[str]:
        """Get data from a file, with fallback to empty list."""
        logger.debug(f"Getting data from file: {filename}")
        try:
            data = self.data_loader.get_data(filename)
            logger.debug(f"Successfully loaded {len(data)} entries from {filename}")
            return data
        except Exception as e:
            logger.warning(f"Could not load {filename}: {e}")
            return [] 