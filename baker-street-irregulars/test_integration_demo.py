#!/usr/bin/env python3
"""
Baker Street Tools Integration Demo

Demonstrates the integration between Lestrade (web traffic generator) and 
Baker Street Irregulars (syslog generator) with realistic traffic correlation.

This demo shows:
1. Loading Lestrade data structures
2. Enhanced playbook with user profiles
3. Web traffic generation
4. Syslog event correlation
5. Vendor-specific log mapping

Author: Baker Street Labs Development Team
Version: 1.0.0
"""

import json
import logging
import random
import sys
from datetime import datetime, timedelta
from pathlib import Path

# Add current directory to path for imports
sys.path.insert(0, str(Path(__file__).parent))

from integration_prototype import (
    BakerStreetTrafficOrchestrator, LestradeDataLoader, 
    WebTrafficToSyslogMapper, EnhancedDevice, WebEvent
)

logger = logging.getLogger(__name__)


def setup_logging():
    """Setup logging for the demo"""
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(levelname)s - %(message)s',
        handlers=[
            logging.StreamHandler(),
            logging.FileHandler('integration_demo.log')
        ]
    )


def demo_lestrade_data_loading():
    """Demo loading Lestrade data structures"""
    logger.info("=== Demo: Lestrade Data Loading ===")
    
    try:
        # Load Lestrade data - try multiple possible paths for modularity
        possible_paths = [
            Path("data"),  # Local data directory (this works)
            Path("../lestrade/data"),  # Original Lestrade path
            Path("../../lestrade/data"),  # Alternative Lestrade path
        ]
        
        data_loader = None
        used_path = None
        
        for path in possible_paths:
            logger.info(f"Checking path: {path} (exists: {path.exists()})")
            if path.exists():
                logger.info(f"Found Lestrade data at: {path}")
                try:
                    data_loader = LestradeDataLoader(str(path))
                    used_path = path
                    logger.info(f"Successfully loaded data from: {path}")
                    logger.info(f"Loaded profiles: {len(data_loader.user_profiles)}, agents: {len(data_loader.user_agents)}, categories: {len(data_loader.categories)}")
                    break
                except Exception as e:
                    logger.warning(f"Failed to load data from {path}: {e}")
                    continue
        
        if data_loader is None:
            logger.warning("No Lestrade data found in any expected location")
            logger.info("Creating minimal data loader for demo purposes")
            data_loader = LestradeDataLoader("data")  # Will create defaults
        
        # Display loaded data
        logger.info(f"Loaded {len(data_loader.user_profiles)} user profiles:")
        for profile_name in data_loader.user_profiles.keys():
            logger.info(f"  - {profile_name}")
        
        logger.info(f"Loaded user agents for {len(data_loader.user_agents)} browsers:")
        for browser in data_loader.user_agents.keys():
            logger.info(f"  - {browser}")
        
        logger.info(f"Loaded {len(data_loader.categories)} categories:")
        for category in data_loader.categories.keys():
            logger.info(f"  - {category}")
        
        # Test user profile retrieval
        profile = data_loader.get_user_profile("business_professional")
        if profile:
            logger.info(f"Business professional profile: {profile['name']}")
            logger.info(f"  Primary categories: {profile['primary_categories']}")
            logger.info(f"  Morning pattern: {profile['browsing_patterns']['morning']}")
        
        # Test user agent retrieval
        user_agent = data_loader.get_user_agent("chrome", "windows")
        if user_agent:
            logger.info(f"Chrome Windows user agent: {user_agent[:50]}...")
        
        return data_loader
        
    except Exception as e:
        logger.error(f"Failed to load Lestrade data: {e}")
        return None


def demo_web_traffic_mapping():
    """Demo web traffic to syslog mapping"""
    logger.info("=== Demo: Web Traffic to Syslog Mapping ===")
    
    try:
        # Create test web event
        web_event = WebEvent(
            timestamp=datetime.now(),
            url="https://mail.google.com",
            user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36",
            category="business",
            device_ip="192.168.1.100",
            device_name="workstation-01",
            session_id="session_workstation-01_1234567890"
        )
        
        # Create test device
        device = EnhancedDevice(
            name="workstation-01",
            ip="192.168.1.100",
            vendor="fortinet",
            role="user-workstation",
            user_profile="business_professional",
            browser_type="chrome",
            operating_system="windows"
        )
        
        # Create mapper
        lestrade_path = Path("data")  # Use local data directory
        data_loader = LestradeDataLoader(lestrade_path)
        mapper = WebTrafficToSyslogMapper(data_loader)
        
        # Map web event to syslog
        syslog_events = mapper.map_web_event_to_syslog(web_event, device)
        
        logger.info(f"Generated {len(syslog_events)} syslog events for web event:")
        for event in syslog_events:
            logger.info(f"  {event['vendor']}: {event['message']}")
        
        return mapper
        
    except Exception as e:
        logger.error(f"Failed to demo web traffic mapping: {e}")
        return None


def demo_enhanced_playbook():
    """Demo enhanced playbook with user profiles"""
    logger.info("=== Demo: Enhanced Playbook with User Profiles ===")
    
    try:
        # Create orchestrator with enhanced playbook
        playbook_path = "playbooks/enhanced-corporate-network-playbook.yaml"
        
        # Try to find Lestrade path
        possible_lestrade_paths = [
            "../lestrade",  # Original path
            "data",  # Local data directory
            None  # No Lestrade (standalone mode)
        ]
        
        orchestrator = None
        
        for lestrade_path in possible_lestrade_paths:
            try:
                logger.info(f"Trying Lestrade path: {lestrade_path}")
                orchestrator = BakerStreetTrafficOrchestrator(playbook_path, lestrade_path)
                if orchestrator.lestrade_enabled:
                    logger.info("Successfully created orchestrator with Lestrade integration")
                    break
                else:
                    logger.info("Created orchestrator in standalone mode")
                    break
            except Exception as e:
                logger.warning(f"Failed with path {lestrade_path}: {e}")
                continue
        
        if orchestrator is None:
            logger.error("Failed to create orchestrator with any Lestrade path")
            return None
        
        # Get integration statistics
        stats = orchestrator.get_integration_stats()
        logger.info("Integration Statistics:")
        for key, value in stats.items():
            logger.info(f"  {key}: {value}")
        
        # Show enhanced devices
        logger.info("Enhanced Devices with User Profiles:")
        for zone_name, zone_config in orchestrator.playbook_generator.playbook.network_configuration.zones.items():
            logger.info(f"  Zone: {zone_name}")
            for device in zone_config.devices:
                if hasattr(device, 'user_profile') and device.user_profile:
                    logger.info(f"    {device.name} ({device.ip}): {device.user_profile} - {device.browser_type} on {device.operating_system}")
                else:
                    logger.info(f"    {device.name} ({device.ip}): Server device")
        
        return orchestrator
        
    except Exception as e:
        logger.error(f"Failed to demo enhanced playbook: {e}")
        return None


def demo_coordinated_traffic_generation():
    """Demo coordinated traffic generation"""
    logger.info("=== Demo: Coordinated Traffic Generation ===")
    
    try:
        # Create orchestrator
        playbook_path = "playbooks/enhanced-corporate-network-playbook.yaml"
        
        # Try to find Lestrade path
        possible_lestrade_paths = [
            "../lestrade",  # Original path
            "data",  # Local data directory
            None  # No Lestrade (standalone mode)
        ]
        
        orchestrator = None
        
        for lestrade_path in possible_lestrade_paths:
            try:
                logger.info(f"Trying Lestrade path: {lestrade_path}")
                orchestrator = BakerStreetTrafficOrchestrator(playbook_path, lestrade_path)
                if orchestrator.lestrade_enabled:
                    logger.info("Successfully created orchestrator with Lestrade integration")
                    break
                else:
                    logger.info("Created orchestrator in standalone mode")
                    break
            except Exception as e:
                logger.warning(f"Failed with path {lestrade_path}: {e}")
                continue
        
        if orchestrator is None:
            logger.error("Failed to create orchestrator with any Lestrade path")
            return None
        
        # Generate coordinated traffic
        logger.info("Generating coordinated traffic for 2 minutes...")
        syslog_events = orchestrator.generate_coordinated_traffic(duration_minutes=2)
        
        # Display results
        logger.info("Generated Syslog Events by Vendor:")
        total_events = 0
        for vendor, events in syslog_events.items():
            logger.info(f"  {vendor}: {len(events)} events")
            total_events += len(events)
            
            # Show sample events
            if events:
                sample_event = events[0]
                logger.info(f"    Sample: {sample_event['message']}")
        
        logger.info(f"Total events generated: {total_events}")
        
        # Show event correlation
        logger.info("Event Correlation Analysis:")
        for vendor, events in syslog_events.items():
            if events:
                # Group by device
                device_events = {}
                for event in events:
                    device = event.get('device', 'unknown')
                    if device not in device_events:
                        device_events[device] = []
                    device_events[device].append(event)
                
                logger.info(f"  {vendor} events by device:")
                for device, device_events_list in device_events.items():
                    logger.info(f"    {device}: {len(device_events_list)} events")
        
        return syslog_events
        
    except Exception as e:
        logger.error(f"Failed to demo coordinated traffic generation: {e}")
        return None


def demo_user_behavior_patterns():
    """Demo user behavior patterns and time-based traffic"""
    logger.info("=== Demo: User Behavior Patterns ===")
    
    try:
        # Create test devices with different user profiles
        devices = [
            EnhancedDevice("business-01", "192.168.1.100", "fortinet", "user-workstation", 
                          user_profile="business_professional", browser_type="chrome", operating_system="windows"),
            EnhancedDevice("tech-01", "192.168.1.101", "crowdstrike", "user-workstation",
                          user_profile="tech_enthusiast", browser_type="firefox", operating_system="linux"),
            EnhancedDevice("student-01", "192.168.1.102", "okta", "user-workstation",
                          user_profile="student", browser_type="chrome", operating_system="macos")
        ]
        
        # Create Lestrade interface
        lestrade_path = Path("data")
        lestrade_interface = type('LestradeInterface', (), {
            'lestrade_path': lestrade_path,
            'data_loader': LestradeDataLoader(lestrade_path)
        })()
        
        # Generate web sessions for each device
        logger.info("Generating web sessions for different user profiles:")
        
        for device in devices:
            logger.info(f"\nDevice: {device.name} ({device.user_profile})")
            
            # Generate web session
            web_events = lestrade_interface.data_loader.get_browsing_pattern(device.user_profile, "morning")
            logger.info(f"  Morning browsing pattern: {web_events}")
            
            # Show user agent
            user_agent = lestrade_interface.data_loader.get_user_agent(device.browser_type, device.operating_system)
            if user_agent:
                logger.info(f"  User agent: {user_agent[:50]}...")
            
            # Show typical sites for this profile
            profile = lestrade_interface.data_loader.get_user_profile(device.user_profile)
            if profile:
                logger.info(f"  Primary categories: {profile['primary_categories']}")
                logger.info(f"  Session duration: {profile['session_duration']}")
        
        return devices
        
    except Exception as e:
        logger.error(f"Failed to demo user behavior patterns: {e}")
        return None


def demo_vendor_specific_mapping():
    """Demo vendor-specific web traffic mapping"""
    logger.info("=== Demo: Vendor-Specific Web Traffic Mapping ===")
    
    try:
        # Create test web event
        web_event = WebEvent(
            timestamp=datetime.now(),
            url="https://mail.google.com",
            user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36",
            category="business",
            device_ip="192.168.1.100",
            device_name="workstation-01",
            session_id="session_workstation-01_1234567890"
        )
        
        # Test different vendors
        vendors = ["fortinet", "cisco", "crowdstrike", "okta", "zeek"]
        
        lestrade_path = Path("data")
        data_loader = LestradeDataLoader(lestrade_path)
        mapper = WebTrafficToSyslogMapper(data_loader)
        
        logger.info("Vendor-specific web traffic mapping:")
        
        for vendor in vendors:
            device = EnhancedDevice(
                name="workstation-01",
                ip="192.168.1.100",
                vendor=vendor,
                role="user-workstation",
                user_profile="business_professional",
                browser_type="chrome",
                operating_system="windows"
            )
            
            syslog_events = mapper.map_web_event_to_syslog(web_event, device)
            
            logger.info(f"  {vendor.upper()}:")
            for event in syslog_events:
                logger.info(f"    {event['message']}")
        
        return mapper
        
    except Exception as e:
        logger.error(f"Failed to demo vendor-specific mapping: {e}")
        return None


def main():
    """Main demo function"""
    setup_logging()
    
    logger.info("Baker Street Tools Integration Demo")
    logger.info("===================================")
    
    try:
        # Run all demos
        demo_lestrade_data_loading()
        demo_web_traffic_mapping()
        demo_enhanced_playbook()
        demo_coordinated_traffic_generation()
        demo_user_behavior_patterns()
        demo_vendor_specific_mapping()
        
        logger.info("\n=== Integration Demo Completed Successfully ===")
        logger.info("Key Features Demonstrated:")
        logger.info("  - Lestrade data structure integration")
        logger.info("  - Enhanced playbook with user profiles")
        logger.info("  - Web traffic to syslog mapping")
        logger.info("  - Vendor-specific event correlation")
        logger.info("  - User behavior pattern simulation")
        logger.info("  - Coordinated traffic generation")
        
        logger.info("\nNext Steps:")
        logger.info("  1. Implement real-time event coordination")
        logger.info("  2. Add NTP time synchronization")
        logger.info("  3. Create library architecture")
        logger.info("  4. Develop PowerShell interface")
        logger.info("  5. Add advanced user behavior patterns")
        
        return 0
        
    except Exception as e:
        logger.error(f"Integration demo failed: {e}")
        return 1


if __name__ == "__main__":
    sys.exit(main()) 