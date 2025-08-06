#!/usr/bin/env python3
"""
Baker Street Tools Integration Prototype

Demonstrates integration between Lestrade (web traffic generator) and 
Baker Street Irregulars (syslog generator) for coordinated traffic simulation.

This prototype shows:
1. Import of Lestrade data structures
2. Enhanced playbook system with user profiles
3. Web traffic to syslog mapping
4. User agent correlation
5. Event coordination framework

Author: Baker Street Labs Development Team
Version: 1.0.0
"""

import json
import logging
import random
import subprocess
import sys
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Any
from dataclasses import dataclass, asdict
from pathlib import Path
import yaml

# Add current directory to path for imports
sys.path.insert(0, str(Path(__file__).parent))

from generators.multi_vendor_playbook_generator import (
    MultiVendorPlaybookGenerator, Device, Zone, NetworkConfiguration, 
    TrafficConfiguration, Playbook, NetworkState, TrafficState
)

logger = logging.getLogger(__name__)


@dataclass
class LestradeUserProfile:
    """Lestrade user profile data structure"""
    name: str
    description: str
    primary_categories: List[str]
    secondary_categories: List[str]
    occasional_categories: List[str]
    browsing_patterns: Dict[str, List[str]]
    session_duration: Dict[str, int]
    sites_per_session: Dict[str, int]


@dataclass
class LestradeUserAgent:
    """Lestrade user agent data structure"""
    browser: str
    operating_system: str
    user_agent_string: str


@dataclass
class WebEvent:
    """Web traffic event from Lestrade"""
    timestamp: datetime
    url: str
    user_agent: str
    category: str
    device_ip: str
    device_name: str
    session_id: str
    request_method: str = "GET"
    response_code: int = 200


class LestradeDataLoader:
    """Loads and manages Lestrade data structures"""
    
    def __init__(self, lestrade_data_path: str):
        self.lestrade_data_path = Path(lestrade_data_path)
        self.user_profiles = {}
        self.user_agents = {}
        self.categories = {}
        self._load_lestrade_data()
    
    def _load_lestrade_data(self):
        """Load Lestrade data files"""
        logger.info("Loading Lestrade data structures...")
        
        # Load user patterns
        patterns_file = self.lestrade_data_path / "user-patterns.json"
        if patterns_file.exists():
            try:
                with open(patterns_file, 'r') as f:
                    data = json.load(f)
                    self.user_profiles = data.get("user_profiles", {})
                    self.categories = data.get("categories", {})
                    logger.info(f"Loaded {len(self.user_profiles)} user profiles")
            except Exception as e:
                logger.warning(f"Failed to load user patterns: {e}")
                self._create_default_user_profiles()
        else:
            logger.warning(f"User patterns file not found: {patterns_file}")
            self._create_default_user_profiles()
        
        # Load user agents
        agents_file = self.lestrade_data_path / "user-agents.json"
        if agents_file.exists():
            try:
                with open(agents_file, 'r') as f:
                    data = json.load(f)
                    self.user_agents = data.get("browsers", {})
                    logger.info(f"Loaded user agents for {len(self.user_agents)} browsers")
            except Exception as e:
                logger.warning(f"Failed to load user agents: {e}")
                self._create_default_user_agents()
        else:
            logger.warning(f"User agents file not found: {agents_file}")
            self._create_default_user_agents()
    
    def _create_default_user_profiles(self):
        """Create default user profiles when data files are not available"""
        logger.info("Creating default user profiles")
        self.user_profiles = {
            "business_professional": {
                "name": "Business Professional",
                "description": "Corporate user with business-focused browsing",
                "primary_categories": ["business", "finance", "technology"],
                "secondary_categories": ["news", "shopping"],
                "occasional_categories": ["entertainment", "travel"],
                "browsing_patterns": {
                    "morning": ["business", "news", "finance"],
                    "afternoon": ["business", "technology", "shopping"],
                    "evening": ["entertainment", "news", "sports"],
                    "weekend": ["entertainment", "shopping", "travel"]
                },
                "session_duration": {"morning": 45, "afternoon": 60, "evening": 30, "weekend": 90},
                "sites_per_session": {"morning": 8, "afternoon": 12, "evening": 5, "weekend": 15}
            },
            "tech_enthusiast": {
                "name": "Tech Enthusiast",
                "description": "Technology-focused user with technical browsing",
                "primary_categories": ["technology", "business", "news"],
                "secondary_categories": ["entertainment", "shopping"],
                "occasional_categories": ["finance", "travel"],
                "browsing_patterns": {
                    "morning": ["technology", "news", "business"],
                    "afternoon": ["technology", "entertainment", "shopping"],
                    "evening": ["entertainment", "technology", "news"],
                    "weekend": ["entertainment", "technology", "shopping"]
                },
                "session_duration": {"morning": 60, "afternoon": 90, "evening": 45, "weekend": 120},
                "sites_per_session": {"morning": 15, "afternoon": 20, "evening": 10, "weekend": 25}
            }
        }
        self.categories = {
            "business": {"sites": [{"url": "mail.google.com", "weight": 30}, {"url": "office.com", "weight": 25}]},
            "technology": {"sites": [{"url": "github.com", "weight": 40}, {"url": "stackoverflow.com", "weight": 35}]},
            "news": {"sites": [{"url": "cnn.com", "weight": 30}, {"url": "bbc.com", "weight": 25}]},
            "entertainment": {"sites": [{"url": "youtube.com", "weight": 40}, {"url": "netflix.com", "weight": 30}]}
        }
        logger.info(f"Created {len(self.user_profiles)} default user profiles")
    
    def _create_default_user_agents(self):
        """Create default user agents when data files are not available"""
        logger.info("Creating default user agents")
        self.user_agents = {
            "chrome": {
                "versions": {
                    "windows": ["Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"],
                    "macos": ["Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"],
                    "linux": ["Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"]
                }
            },
            "firefox": {
                "versions": {
                    "windows": ["Mozilla/5.0 (Windows NT 10.0; Win64; x64; rv:121.0) Gecko/20100101 Firefox/121.0"],
                    "macos": ["Mozilla/5.0 (Macintosh; Intel Mac OS X 10.15; rv:121.0) Gecko/20100101 Firefox/121.0"],
                    "linux": ["Mozilla/5.0 (X11; Linux x86_64; rv:121.0) Gecko/20100101 Firefox/121.0"]
                }
            }
        }
        logger.info(f"Created default user agents for {len(self.user_agents)} browsers")
    
    def get_user_profile(self, profile_name: str) -> Optional[Dict]:
        """Get user profile by name"""
        return self.user_profiles.get(profile_name)
    
    def get_user_agent(self, browser: str, os: str) -> Optional[str]:
        """Get user agent string for browser/OS combination"""
        browser_data = self.user_agents.get(browser, {})
        versions = browser_data.get("versions", {})
        os_agents = versions.get(os, [])
        return random.choice(os_agents) if os_agents else None
    
    def get_category_sites(self, category: str) -> List[Dict]:
        """Get sites for a specific category"""
        category_data = self.categories.get(category, {})
        return category_data.get("sites", [])
    
    def get_browsing_pattern(self, profile_name: str, time_of_day: str) -> List[str]:
        """Get browsing pattern for user profile and time of day"""
        profile = self.get_user_profile(profile_name)
        if profile:
            patterns = profile.get("browsing_patterns", {})
            return patterns.get(time_of_day, [])
        return []


class EnhancedDevice(Device):
    """Enhanced device with Lestrade integration"""
    
    def __init__(self, name: str, ip: str, vendor: str, role: str, zone: str = "",
                 user_profile: Optional[str] = None, browser_type: str = "chrome",
                 operating_system: str = "windows"):
        super().__init__(name, ip, vendor, role, zone)
        self.user_profile = user_profile
        self.browser_type = browser_type
        self.operating_system = operating_system
        self.current_session_id = None
        self.last_activity = None


class WebTrafficToSyslogMapper:
    """Maps web traffic events to vendor-specific syslog messages"""
    
    def __init__(self, data_loader):
        self.data_loader = data_loader
    
    def map_web_event_to_syslog(self, web_event: WebEvent, device: EnhancedDevice) -> List[Dict]:
        """Map web event to vendor-specific syslog messages"""
        syslog_events = []
        
        # Generate vendor-specific syslog based on device vendor
        if device.vendor == "fortinet":
            syslog_events.extend(self._generate_fortinet_web_log(web_event, device))
        elif device.vendor == "cisco":
            syslog_events.extend(self._generate_cisco_web_log(web_event, device))
        elif device.vendor == "crowdstrike":
            syslog_events.extend(self._generate_crowdstrike_web_log(web_event, device))
        elif device.vendor == "okta":
            syslog_events.extend(self._generate_okta_web_log(web_event, device))
        elif device.vendor == "zeek":
            syslog_events.extend(self._generate_zeek_web_log(web_event, device))
        
        return syslog_events
    
    def _generate_fortinet_web_log(self, web_event: WebEvent, device: EnhancedDevice) -> List[Dict]:
        """Generate Fortinet web filtering logs"""
        logs = []
        
        # Web filtering log
        log_entry = {
            "timestamp": web_event.timestamp.strftime("%Y-%m-%d %H:%M:%S"),
            "device": device.name,
            "vendor": "fortinet",
            "severity": "info",
            "facility": "local0",
            "message": f"Web filtering: {web_event.url} allowed for user {device.name}",
            "details": {
                "url": web_event.url,
                "category": web_event.category,
                "user_agent": web_event.user_agent,
                "session_id": web_event.session_id
            }
        }
        logs.append(log_entry)
        
        # Add threat detection for suspicious sites
        if any(keyword in web_event.url.lower() for keyword in ["malware", "phishing", "suspicious"]):
            threat_log = {
                "timestamp": web_event.timestamp.strftime("%Y-%m-%d %H:%M:%S"),
                "device": device.name,
                "vendor": "fortinet",
                "severity": "warning",
                "facility": "local0",
                "message": f"Web threat detected: {web_event.url} blocked for user {device.name}",
                "details": {
                    "url": web_event.url,
                    "threat_type": "malware",
                    "action": "blocked",
                    "session_id": web_event.session_id
                }
            }
            logs.append(threat_log)
        
        return logs
    
    def _generate_cisco_web_log(self, web_event: WebEvent, device: EnhancedDevice) -> List[Dict]:
        """Generate Cisco web security logs"""
        logs = []
        
        # Web security log
        log_entry = {
            "timestamp": web_event.timestamp.strftime("%Y-%m-%d %H:%M:%S"),
            "device": device.name,
            "vendor": "cisco",
            "severity": "info",
            "facility": "local0",
            "message": f"Web request: {web_event.url} from {device.ip}",
            "details": {
                "url": web_event.url,
                "source_ip": device.ip,
                "user_agent": web_event.user_agent,
                "response_code": web_event.response_code
            }
        }
        logs.append(log_entry)
        
        return logs
    
    def _generate_crowdstrike_web_log(self, web_event: WebEvent, device: EnhancedDevice) -> List[Dict]:
        """Generate CrowdStrike endpoint detection logs"""
        logs = []
        
        # Browser activity log
        log_entry = {
            "timestamp": web_event.timestamp.strftime("%Y-%m-%d %H:%M:%S"),
            "device": device.name,
            "vendor": "crowdstrike",
            "severity": "info",
            "facility": "local0",
            "message": f"Browser activity: {web_event.url} accessed by {device.name}",
            "details": {
                "url": web_event.url,
                "browser": device.browser_type,
                "user_agent": web_event.user_agent,
                "session_id": web_event.session_id
            }
        }
        logs.append(log_entry)
        
        return logs
    
    def _generate_okta_web_log(self, web_event: WebEvent, device: EnhancedDevice) -> List[Dict]:
        """Generate Okta authentication logs"""
        logs = []
        
        # Only generate auth logs for specific sites
        auth_sites = ["mail.google.com", "office.com", "salesforce.com", "slack.com"]
        if any(site in web_event.url for site in auth_sites):
            log_entry = {
                "timestamp": web_event.timestamp.strftime("%Y-%m-%d %H:%M:%S"),
                "device": device.name,
                "vendor": "okta",
                "severity": "info",
                "facility": "local0",
                "message": f"SSO authentication: {web_event.url} accessed by {device.name}",
                "details": {
                    "url": web_event.url,
                    "auth_method": "sso",
                    "user_agent": web_event.user_agent,
                    "session_id": web_event.session_id
                }
            }
            logs.append(log_entry)
        
        return logs
    
    def _generate_zeek_web_log(self, web_event: WebEvent, device: EnhancedDevice) -> List[Dict]:
        """Generate Zeek network traffic logs"""
        logs = []
        
        # HTTP log entry
        log_entry = {
            "timestamp": web_event.timestamp.strftime("%Y-%m-%d %H:%M:%S"),
            "device": device.name,
            "vendor": "zeek",
            "severity": "info",
            "facility": "local0",
            "message": f"HTTP request: {web_event.url} from {device.ip}",
            "details": {
                "url": web_event.url,
                "source_ip": device.ip,
                "user_agent": web_event.user_agent,
                "method": web_event.request_method,
                "status_code": web_event.response_code
            }
        }
        logs.append(log_entry)
        
        return logs


class LestradeInterface:
    """Interface to Lestrade PowerShell scripts"""
    
    def __init__(self, lestrade_path: str):
        self.lestrade_path = Path(lestrade_path)
        self.data_loader = LestradeDataLoader(self.lestrade_path / "data")
    
    def generate_web_session(self, device: EnhancedDevice, session_duration: int = 300) -> List[WebEvent]:
        """Generate a web browsing session for a device"""
        events = []
        
        if not device.user_profile:
            logger.warning(f"No user profile for device {device.name}")
            return events
        
        # Get user profile and browsing pattern
        profile = self.data_loader.get_user_profile(device.user_profile)
        if not profile:
            logger.warning(f"User profile {device.user_profile} not found")
            return events
        
        # Determine time of day for browsing pattern
        current_hour = datetime.now().hour
        if 6 <= current_hour < 12:
            time_of_day = "morning"
        elif 12 <= current_hour < 18:
            time_of_day = "afternoon"
        elif 18 <= current_hour < 22:
            time_of_day = "evening"
        else:
            time_of_day = "evening"
        
        # Get browsing categories for this time
        categories = self.data_loader.get_browsing_pattern(device.user_profile, time_of_day)
        
        # Generate session
        session_id = f"session_{device.name}_{int(datetime.now().timestamp())}"
        start_time = datetime.now()
        
        for category in categories[:3]:  # Limit to 3 categories per session
            sites = self.data_loader.get_category_sites(category)
            if sites:
                # Select random site from category
                site = random.choice(sites)
                url = site["url"]
                
                # Generate user agent
                user_agent = self.data_loader.get_user_agent(device.browser_type, device.operating_system)
                if not user_agent:
                    user_agent = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"
                
                # Create web event
                event = WebEvent(
                    timestamp=start_time + timedelta(seconds=len(events) * 30),  # 30s intervals
                    url=url,
                    user_agent=user_agent,
                    category=category,
                    device_ip=device.ip,
                    device_name=device.name,
                    session_id=session_id
                )
                events.append(event)
        
        logger.info(f"Generated {len(events)} web events for device {device.name}")
        return events
    
    def execute_lestrade_script(self, script_name: str, parameters: Dict[str, Any]) -> List[WebEvent]:
        """Execute Lestrade PowerShell script and capture output"""
        script_path = self.lestrade_path / f"{script_name}.ps1"
        
        if not script_path.exists():
            logger.error(f"Lestrade script not found: {script_path}")
            return []
        
        # Build PowerShell command
        cmd = ["powershell", "-ExecutionPolicy", "Bypass", "-File", str(script_path)]
        for key, value in parameters.items():
            cmd.extend([f"-{key}", str(value)])
        
        try:
            # Execute PowerShell script
            result = subprocess.run(cmd, capture_output=True, text=True, timeout=60)
            
            if result.returncode == 0:
                logger.info(f"Lestrade script {script_name} executed successfully")
                # Parse output and convert to WebEvent objects
                return self._parse_lestrade_output(result.stdout)
            else:
                logger.error(f"Lestrade script failed: {result.stderr}")
                return []
                
        except subprocess.TimeoutExpired:
            logger.error(f"Lestrade script {script_name} timed out")
            return []
        except Exception as e:
            logger.error(f"Error executing Lestrade script: {e}")
            return []
    
    def _parse_lestrade_output(self, output: str) -> List[WebEvent]:
        """Parse Lestrade script output into WebEvent objects"""
        events = []
        # This would parse the actual output format from Lestrade scripts
        # For now, return empty list as placeholder
        return events


class BakerStreetTrafficOrchestrator:
    """Main orchestrator for coordinated traffic generation"""
    
    def __init__(self, playbook_path: str, lestrade_path: str = None):
        self.playbook_generator = MultiVendorPlaybookGenerator(playbook_path, None)
        self.lestrade_interface = None
        self.web_mapper = None
        self.event_queue = []
        self.lestrade_enabled = False
        
        # Initialize Lestrade integration if path provided
        if lestrade_path:
            try:
                self.lestrade_interface = LestradeInterface(lestrade_path)
                self.web_mapper = WebTrafficToSyslogMapper(self.lestrade_interface.data_loader)
                self.lestrade_enabled = True
                logger.info("Lestrade integration enabled")
                
                # Enhance devices with Lestrade data
                self._enhance_devices_with_lestrade()
            except Exception as e:
                logger.warning(f"Lestrade integration failed: {e}")
                logger.info("Continuing without Lestrade integration")
        else:
            logger.info("No Lestrade path provided - running in syslog-only mode")
    
    def _enhance_devices_with_lestrade(self):
        """Enhance playbook devices with Lestrade user profiles"""
        if not self.lestrade_enabled or not self.lestrade_interface:
            logger.info("Lestrade not available - skipping device enhancement")
            return
            
        logger.info("Enhancing devices with Lestrade user profiles...")
        
        # Get available user profiles
        available_profiles = list(self.lestrade_interface.data_loader.user_profiles.keys())
        
        if not available_profiles:
            logger.warning("No user profiles available for device enhancement")
            # Create default profiles if none available
            available_profiles = ["business_professional", "tech_enthusiast"]
            logger.info(f"Using default profiles: {available_profiles}")
        
        # Enhance each device with user profile
        for zone_name, zone_config in self.playbook_generator.playbook.network_configuration.zones.items():
            for device in zone_config.devices:
                # Convert to EnhancedDevice
                enhanced_device = EnhancedDevice(
                    name=device.name,
                    ip=device.ip,
                    vendor=device.vendor,
                    role=device.role,
                    zone=device.zone
                )
                
                # Assign user profile based on device role
                if device.role == "user-workstation":
                    if available_profiles:
                        enhanced_device.user_profile = random.choice(available_profiles)
                    else:
                        enhanced_device.user_profile = "business_professional"  # Default fallback
                    enhanced_device.browser_type = random.choice(["chrome", "firefox", "edge"])
                    enhanced_device.operating_system = random.choice(["windows", "macos", "linux"])
                elif device.role == "admin-workstation":
                    enhanced_device.user_profile = "business_professional"
                    enhanced_device.browser_type = "chrome"
                    enhanced_device.operating_system = "windows"
                else:
                    # Server devices don't need user profiles
                    enhanced_device.user_profile = None
                
                # Replace device in zone
                device_index = zone_config.devices.index(device)
                zone_config.devices[device_index] = enhanced_device
        
        logger.info("Device enhancement completed")
    
    def generate_coordinated_traffic(self, duration_minutes: int = 10) -> Dict[str, List[Dict]]:
        """Generate coordinated web traffic and syslog events"""
        logger.info(f"Generating coordinated traffic for {duration_minutes} minutes...")
        
        all_syslog_events = {}
        
        if self.lestrade_enabled and self.lestrade_interface and self.web_mapper:
            # Integrated mode: Generate web traffic and convert to syslog
            logger.info("Running in integrated mode with Lestrade")
            
            # Generate traffic for each device
            for zone_name, zone_config in self.playbook_generator.playbook.network_configuration.zones.items():
                for device in zone_config.devices:
                    if isinstance(device, EnhancedDevice) and device.user_profile:
                        # Generate web session for this device
                        web_events = self.lestrade_interface.generate_web_session(device)
                        
                        # Convert web events to syslog events
                        device_syslog_events = []
                        for web_event in web_events:
                            syslog_events = self.web_mapper.map_web_event_to_syslog(web_event, device)
                            device_syslog_events.extend(syslog_events)
                        
                        # Add to vendor-specific collections
                        vendor = device.vendor
                        if vendor not in all_syslog_events:
                            all_syslog_events[vendor] = []
                        all_syslog_events[vendor].extend(device_syslog_events)
                        
                        logger.info(f"Generated {len(device_syslog_events)} syslog events for {device.name} ({vendor})")
        else:
            # Standalone mode: Generate syslog only using playbook generator
            logger.info("Running in standalone mode (syslog only)")
            
            # Use the existing playbook generator for syslog generation
            syslog_events = self.playbook_generator.generate_traffic(duration_minutes=duration_minutes)
            
            # Organize by vendor
            for event in syslog_events:
                vendor = event.get("vendor", "unknown")
                if vendor not in all_syslog_events:
                    all_syslog_events[vendor] = []
                all_syslog_events[vendor].append(event)
        
        logger.info(f"Coordinated traffic generation completed. Total events: {sum(len(events) for events in all_syslog_events.values())}")
        return all_syslog_events
    
    def get_integration_stats(self) -> Dict[str, Any]:
        """Get statistics about the integration"""
        stats = {
            "total_devices": 0,
            "devices_with_profiles": 0,
            "lestrade_enabled": self.lestrade_enabled,
            "available_user_profiles": 0,
            "available_user_agents": 0,
            "available_categories": 0,
            "supported_vendors": []
        }
        
        # Get Lestrade stats if available
        if self.lestrade_enabled and self.lestrade_interface and self.lestrade_interface.data_loader:
            stats["available_user_profiles"] = len(self.lestrade_interface.data_loader.user_profiles)
            stats["available_user_agents"] = len(self.lestrade_interface.data_loader.user_agents)
            stats["available_categories"] = len(self.lestrade_interface.data_loader.categories)
        
        # Get device stats
        for zone_name, zone_config in self.playbook_generator.playbook.network_configuration.zones.items():
            for device in zone_config.devices:
                stats["total_devices"] += 1
                if isinstance(device, EnhancedDevice) and device.user_profile:
                    stats["devices_with_profiles"] += 1
        
        # Get supported vendors
        vendors = set()
        for zone_name, zone_config in self.playbook_generator.playbook.network_configuration.zones.items():
            for device in zone_config.devices:
                vendors.add(device.vendor)
        stats["supported_vendors"] = list(vendors)
        
        return stats


def main():
    """Main function to demonstrate integration"""
    logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
    
    # Paths
    playbook_path = "playbooks/corporate-network-playbook.yaml"
    lestrade_path = "../lestrade"
    
    try:
        # Create orchestrator
        orchestrator = BakerStreetTrafficOrchestrator(playbook_path, lestrade_path)
        
        # Get integration statistics
        stats = orchestrator.get_integration_stats()
        logger.info("Integration Statistics:")
        for key, value in stats.items():
            logger.info(f"  {key}: {value}")
        
        # Generate coordinated traffic
        syslog_events = orchestrator.generate_coordinated_traffic(duration_minutes=5)
        
        # Display results
        logger.info("Generated Syslog Events by Vendor:")
        for vendor, events in syslog_events.items():
            logger.info(f"  {vendor}: {len(events)} events")
            
            # Show sample events
            if events:
                sample_event = events[0]
                logger.info(f"    Sample: {sample_event['message']}")
        
        logger.info("Integration prototype completed successfully!")
        
    except Exception as e:
        logger.error(f"Integration prototype failed: {e}")
        return 1
    
    return 0


if __name__ == "__main__":
    sys.exit(main()) 