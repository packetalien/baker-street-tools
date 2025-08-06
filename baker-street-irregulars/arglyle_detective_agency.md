# Argyle Detective Agency
## Baker Street Tools Integration Guide

*"When you have eliminated the impossible, whatever remains, however improbable, must be the truth." - Sherlock Holmes*

---

## Table of Contents

1. [Overview](#overview)
2. [Architecture](#architecture)
3. [Installation & Setup](#installation--setup)
4. [Configuration](#configuration)
5. [Usage Guide](#usage-guide)
6. [Integration Modes](#integration-modes)
7. [Advanced Features](#advanced-features)
8. [Troubleshooting](#troubleshooting)
9. [API Reference](#api-reference)
10. [Examples](#examples)

---

## Overview

The **Argyle Detective Agency** is an integrated cyber range traffic simulation platform that combines **Baker Street Irregulars** (syslog generator) with **Lestrade** (web traffic generator) to create realistic, coordinated security event scenarios.

### Key Features

- **Multi-Vendor Syslog Generation**: Support for Fortinet, Cisco, CrowdStrike, Okta, Snort, Suricata, OSSEC, Zeek, pfSense
- **Realistic Web Traffic Simulation**: Human-like browsing patterns with user profiles
- **Coordinated Event Generation**: Time-synchronized web and syslog events
- **Modular Architecture**: Can run standalone or integrated
- **Playbook-Driven Scenarios**: YAML-based network and traffic configuration
- **Vendor-Specific Mapping**: Web traffic converted to appropriate vendor logs

### Components

1. **Baker Street Irregulars**: Core syslog generation engine
2. **Lestrade**: Web traffic simulation with user behavior patterns
3. **Integration Prototype**: Coordinated traffic orchestration
4. **NTP Synchronizer**: Time synchronization across components
5. **Library Architecture**: Modular, extensible framework

---

## Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                    Argyle Detective Agency                 │
├─────────────────────────────────────────────────────────────┤
│  ┌─────────────────┐    ┌─────────────────┐              │
│  │   Lestrade      │    │ Baker Street    │              │
│  │  (Web Traffic)  │◄──►│  Irregulars     │              │
│  │                 │    │  (Syslog Gen)   │              │
│  └─────────────────┘    └─────────────────┘              │
│           │                       │                       │
│           ▼                       ▼                       │
│  ┌─────────────────┐    ┌─────────────────┐              │
│  │ User Profiles   │    │ Vendor Configs  │              │
│  │ User Agents     │    │ Network Topo    │              │
│  │ Browsing Patt.  │    │ Traffic Rules   │              │
│  └─────────────────┘    └─────────────────┘              │
│           │                       │                       │
│           └───────────────────────┼───────────────────────┘
│                                   ▼                       │
│                    ┌─────────────────────────┐            │
│                    │   Traffic Orchestrator  │            │
│                    │                         │            │
│                    │ • Coordinated Events    │            │
│                    │ • Time Synchronization │            │
│                    │ • Vendor Mapping       │            │
│                    │ • Event Correlation    │            │
│                    └─────────────────────────┘            │
│                                   │                       │
│                                   ▼                       │
│                    ┌─────────────────────────┐            │
│                    │     Output Formats      │            │
│                    │                         │            │
│                    │ • Syslog (RFC 5424)    │            │
│                    │ • JSON                  │            │
│                    │ • CEF                   │            │
│                    │ • CSV/TSV              │            │
│                    │ • LEEF/WELF            │            │
│                    └─────────────────────────┘            │
└─────────────────────────────────────────────────────────────┘
```

---

## Installation & Setup

### Prerequisites

- **Python 3.8+**
- **Git**
- **SSH access** (for remote deployment)
- **Docker** (optional, for containerized deployment)

### Local Installation

1. **Clone the Repository**
   ```bash
   git clone <repository-url>
   cd mothership/baker-street-tools/baker-street-irregulars
   ```

2. **Install Dependencies**
   ```bash
   pip install -r requirements.txt
   # Or install manually:
   pip install pyyaml requests datetime pathlib
   ```

3. **Verify Installation**
   ```bash
   python3 test_integration_demo.py
   ```

### Remote Deployment (SSH Server)

1. **Deploy to Remote Server**
   ```bash
   # Copy files to remote server
   scp -r . packetmonk@172.16.254.103:/home/packetmonk/baker-street-irregulars/
   
   # SSH to server and verify
   ssh packetmonk@172.16.254.103
   cd /home/packetmonk/baker-street-irregulars
   python3 test_integration_demo.py
   ```

2. **Install Dependencies on Remote Server**
   ```bash
   sudo apt update
   sudo apt install python3-pip python3-yaml
   pip3 install pyyaml
   ```

### Data Files Setup

1. **Lestrade Data Files**
   ```bash
   # Ensure data files are in the correct location
   ls -la data/
   # Should show:
   # user-patterns.json
   # user-agents.json
   ```

2. **Playbook Configuration**
   ```bash
   # Verify playbook files
   ls -la playbooks/
   # Should show:
   # enhanced-corporate-network-playbook.yaml
   ```

---

## Configuration

### 1. Network Playbook Configuration

Create a YAML playbook defining your network topology:

```yaml
apiVersion: baker-street-labs/v1
kind: MultiVendorTrafficPlaybook
metadata:
  name: corporate-network-playbook
  description: "Corporate network with integrated web traffic"

spec:
  network_configuration:
    name: "corporate-network"
    description: "Corporate network with realistic user behavior"

    zones:
      dmz:
        name: "DMZ Zone"
        subnet: "10.0.1.0/24"
        devices:
          - name: "web-server-01"
            ip: "10.0.1.10"
            vendor: "fortinet"
            role: "web-server"

      internal:
        name: "Internal Network"
        subnet: "192.168.1.0/24"
        devices:
          - name: "workstation-01"
            ip: "192.168.1.100"
            vendor: "fortinet"
            role: "user-workstation"
            user_profile: "business_professional"
            browser_type: "chrome"
            operating_system: "windows"

  traffic_configuration:
    traffic_ratio:
      normal: 95
      malicious: 5
    time_distribution:
      morning: 30
      afternoon: 40
      evening: 20
      night: 10
    vendor_distribution:
      fortinet: 40
      cisco: 25
      crowdstrike: 20
      okta: 15

  lestrade_integration:
    enabled: true
    user_agent_correlation: true
    time_synchronization: true
```

### 2. User Profile Configuration

Define user behavior patterns in `data/user-patterns.json`:

```json
{
  "user_profiles": {
    "business_professional": {
      "name": "Business Professional",
      "description": "Corporate user with business-focused browsing",
      "primary_categories": ["business", "finance", "technology"],
      "browsing_patterns": {
        "morning": ["business", "news", "finance"],
        "afternoon": ["business", "technology", "shopping"],
        "evening": ["entertainment", "news", "sports"]
      }
    },
    "tech_enthusiast": {
      "name": "Tech Enthusiast",
      "description": "Technology-focused user",
      "primary_categories": ["technology", "gaming", "social_media"],
      "browsing_patterns": {
        "morning": ["technology", "news", "social_media"],
        "afternoon": ["technology", "entertainment", "gaming"],
        "evening": ["entertainment", "technology", "social_media"]
      }
    }
  },
  "categories": {
    "business": {
      "sites": [
        {"url": "mail.google.com", "weight": 30},
        {"url": "office.com", "weight": 25}
      ]
    },
    "technology": {
      "sites": [
        {"url": "github.com", "weight": 40},
        {"url": "stackoverflow.com", "weight": 35}
      ]
    }
  }
}
```

### 3. User Agent Configuration

Configure browser and OS combinations in `data/user-agents.json`:

```json
{
  "browsers": {
    "chrome": {
      "versions": {
        "windows": [
          "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
        ],
        "macos": [
          "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
        ]
      }
    },
    "firefox": {
      "versions": {
        "windows": [
          "Mozilla/5.0 (Windows NT 10.0; Win64; x64; rv:121.0) Gecko/20100101 Firefox/121.0"
        ]
      }
    }
  }
}
```

---

## Usage Guide

### 1. Basic Integration Demo

Run the comprehensive integration demo:

```bash
python3 test_integration_demo.py
```

This will demonstrate:
- Lestrade data loading
- Web traffic to syslog mapping
- Enhanced playbook functionality
- Coordinated traffic generation
- User behavior patterns
- Vendor-specific mapping

### 2. Standalone Syslog Generation

Generate syslog events without web traffic integration:

```bash
# Basic syslog generation
python3 syslog_simulator.py --vendor fortinet --count 10 --output stdout

# Multi-vendor playbook generation
python3 test_multi_vendor_playbook.py

# Specific vendor testing
python3 syslog_simulator.py --vendor snort --count 5 --output file --file-path snort_test.log
```

### 3. Integrated Traffic Generation

Generate coordinated web and syslog traffic:

```python
#!/usr/bin/env python3
from integration_prototype import BakerStreetTrafficOrchestrator

# Create orchestrator with Lestrade integration
orchestrator = BakerStreetTrafficOrchestrator(
    playbook_path="playbooks/enhanced-corporate-network-playbook.yaml",
    lestrade_path="data"  # Path to Lestrade data
)

# Generate coordinated traffic
syslog_events = orchestrator.generate_coordinated_traffic(duration_minutes=10)

# Display results
for vendor, events in syslog_events.items():
    print(f"{vendor}: {len(events)} events")
```

### 4. Custom Web Traffic Generation

Generate web traffic with specific user profiles:

```python
from integration_prototype import LestradeDataLoader, EnhancedDevice, WebEvent

# Load Lestrade data
data_loader = LestradeDataLoader("data")

# Create device with user profile
device = EnhancedDevice(
    name="workstation-01",
    ip="192.168.1.100",
    vendor="fortinet",
    role="user-workstation",
    user_profile="business_professional",
    browser_type="chrome",
    operating_system="windows"
)

# Get browsing pattern
pattern = data_loader.get_browsing_pattern("business_professional", "morning")
print(f"Morning browsing pattern: {pattern}")

# Get user agent
user_agent = data_loader.get_user_agent("chrome", "windows")
print(f"User agent: {user_agent}")
```

### 5. Vendor-Specific Mapping

Convert web events to vendor-specific syslog:

```python
from integration_prototype import WebTrafficToSyslogMapper, WebEvent, EnhancedDevice
from datetime import datetime

# Create web event
web_event = WebEvent(
    timestamp=datetime.now(),
    url="https://mail.google.com",
    user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36",
    category="business",
    device_ip="192.168.1.100",
    device_name="workstation-01",
    session_id="session_123"
)

# Create device
device = EnhancedDevice(
    name="workstation-01",
    ip="192.168.1.100",
    vendor="fortinet",
    role="user-workstation"
)

# Create mapper
data_loader = LestradeDataLoader("data")
mapper = WebTrafficToSyslogMapper(data_loader)

# Map web event to syslog
syslog_events = mapper.map_web_event_to_syslog(web_event, device)

for event in syslog_events:
    print(f"{event['vendor']}: {event['message']}")
```

---

## Integration Modes

### 1. Standalone Mode (Syslog Only)

When Lestrade integration is not available or disabled:

```python
# Create orchestrator without Lestrade
orchestrator = BakerStreetTrafficOrchestrator(
    playbook_path="playbooks/corporate-network-playbook.yaml",
    lestrade_path=None  # No Lestrade integration
)

# Generate syslog-only traffic
syslog_events = orchestrator.generate_coordinated_traffic(duration_minutes=5)
```

**Features:**
- Multi-vendor syslog generation
- Network topology awareness
- Traffic ratio configuration
- Time-based distribution

### 2. Integrated Mode (Web + Syslog)

When Lestrade integration is enabled:

```python
# Create orchestrator with Lestrade
orchestrator = BakerStreetTrafficOrchestrator(
    playbook_path="playbooks/enhanced-corporate-network-playbook.yaml",
    lestrade_path="data"  # Lestrade data path
)

# Generate coordinated traffic
syslog_events = orchestrator.generate_coordinated_traffic(duration_minutes=10)
```

**Features:**
- Realistic web traffic simulation
- User behavior patterns
- Vendor-specific web traffic mapping
- Time-synchronized events
- Event correlation

### 3. Modular Mode (Selective Integration)

Choose which components to enable:

```python
# Custom integration setup
from integration_prototype import LestradeDataLoader, BakerStreetTrafficOrchestrator

# Load Lestrade data manually
data_loader = LestradeDataLoader("data")

# Create orchestrator with custom configuration
orchestrator = BakerStreetTrafficOrchestrator(
    playbook_path="playbooks/custom-playbook.yaml",
    lestrade_path="data"
)

# Check integration status
stats = orchestrator.get_integration_stats()
print(f"Lestrade enabled: {stats['lestrade_enabled']}")
print(f"Available user profiles: {stats['available_user_profiles']}")
```

---

## Advanced Features

### 1. NTP Time Synchronization

Synchronize time across all components:

```python
from ntp_synchronizer import create_time_coordinator, NTPConfig

# Create time coordinator
config = NTPConfig(
    primary_server="pool.ntp.org",
    sync_interval=300,
    timeout=5
)
coordinator = create_time_coordinator(config)

# Register components
coordinator.register_component("lestrade")
coordinator.register_component("baker_street_irregulars")

# Get synchronized time
sync_time = coordinator.get_coordinated_timestamp("lestrade")
print(f"Synchronized time: {sync_time}")
```

### 2. Library Architecture

Use the modular library architecture:

```python
from library_architecture import BakerStreetLibrary, create_time_coordinator

# Create library instance
library = BakerStreetLibrary()

# Create components
syslog_gen = library.create_syslog_generator("fortinet_gen")
web_gen = library.create_web_traffic_generator("lestrade_gen")
orchestrator = library.create_orchestrator()

# Initialize all components
library.initialize_all()
```

### 3. Custom Vendor Support

Add support for new vendors:

```python
# Extend WebTrafficToSyslogMapper
class CustomVendorMapper(WebTrafficToSyslogMapper):
    def _generate_custom_vendor_log(self, web_event: WebEvent, device: EnhancedDevice) -> List[Dict]:
        return [{
            "timestamp": web_event.timestamp.strftime("%Y-%m-%d %H:%M:%S"),
            "device": device.name,
            "vendor": "custom_vendor",
            "severity": "info",
            "facility": "local0",
            "message": f"Custom log: {web_event.url} accessed by {device.name}"
        }]

# Use custom mapper
custom_mapper = CustomVendorMapper(data_loader)
syslog_events = custom_mapper.map_web_event_to_syslog(web_event, device)
```

### 4. Event Correlation

Correlate events across vendors and time:

```python
# Generate correlated events
orchestrator = BakerStreetTrafficOrchestrator(playbook_path, lestrade_path)
syslog_events = orchestrator.generate_coordinated_traffic(duration_minutes=5)

# Analyze event correlation
for vendor, events in syslog_events.items():
    print(f"\n{vendor.upper()} Events:")
    
    # Group by device
    device_events = {}
    for event in events:
        device = event.get('device', 'unknown')
        if device not in device_events:
            device_events[device] = []
        device_events[device].append(event)
    
    # Show correlation
    for device, device_events_list in device_events.items():
        print(f"  {device}: {len(device_events_list)} events")
        for event in device_events_list[:3]:  # Show first 3
            print(f"    {event['message']}")
```

---

## Troubleshooting

### Common Issues

1. **"Loaded 0 user profiles" Error**
   ```bash
   # Check data file paths
   ls -la data/
   
   # Verify JSON format
   python3 -c "import json; json.load(open('data/user-patterns.json'))"
   
   # Use debug script
   python3 debug_data_loading.py
   ```

2. **"Cannot choose from an empty sequence" Error**
   ```python
   # Check available profiles
   data_loader = LestradeDataLoader("data")
   print(f"Available profiles: {list(data_loader.user_profiles.keys())}")
   
   # Use fallback profiles
   available_profiles = ["business_professional", "tech_enthusiast"]
   ```

3. **Path Issues on Remote Server**
   ```bash
   # Check file locations
   ssh packetmonk@172.16.254.103 "find /home/packetmonk -name '*.json'"
   
   # Copy missing files
   scp data/user-patterns.json packetmonk@172.16.254.103:/home/packetmonk/baker-street-irregulars/data/
   scp data/user-agents.json packetmonk@172.16.254.103:/home/packetmonk/baker-street-irregulars/data/
   ```

4. **Import Errors**
   ```bash
   # Check Python path
   python3 -c "import sys; print(sys.path)"
   
   # Add current directory to path
   export PYTHONPATH="${PYTHONPATH}:$(pwd)"
   ```

### Debug Commands

```bash
# Test Lestrade data loading
python3 debug_data_loading.py

# Test integration demo
python3 test_integration_demo.py

# Test NTP synchronization
python3 test_ntp_synchronization.py

# Test library architecture
python3 test_library_architecture.py

# Check file permissions
ls -la data/ playbooks/

# Verify JSON syntax
python3 -c "import json; json.load(open('data/user-patterns.json')); print('JSON valid')"
```

### Log Analysis

```bash
# Check integration demo logs
tail -f integration_demo.log

# Check NTP sync logs
tail -f ntp_sync_test.log

# Check library architecture logs
tail -f library_architecture_test.log
```

---

## API Reference

### Core Classes

#### `BakerStreetTrafficOrchestrator`

Main orchestrator for coordinated traffic generation.

```python
class BakerStreetTrafficOrchestrator:
    def __init__(self, playbook_path: str, lestrade_path: str = None)
    def generate_coordinated_traffic(self, duration_minutes: int = 10) -> Dict[str, List[Dict]]
    def get_integration_stats(self) -> Dict[str, Any]
```

#### `LestradeDataLoader`

Loads and manages Lestrade data structures.

```python
class LestradeDataLoader:
    def __init__(self, lestrade_data_path: str)
    def get_user_profile(self, profile_name: str) -> Optional[Dict]
    def get_user_agent(self, browser: str, os: str) -> Optional[str]
    def get_browsing_pattern(self, profile_name: str, time_of_day: str) -> List[str]
```

#### `WebTrafficToSyslogMapper`

Maps web traffic events to vendor-specific syslog messages.

```python
class WebTrafficToSyslogMapper:
    def __init__(self, data_loader)
    def map_web_event_to_syslog(self, web_event: WebEvent, device: EnhancedDevice) -> List[Dict]
```

#### `EnhancedDevice`

Enhanced device with Lestrade integration.

```python
class EnhancedDevice(Device):
    def __init__(self, name: str, ip: str, vendor: str, role: str, zone: str = "",
                 user_profile: Optional[str] = None, browser_type: str = "chrome",
                 operating_system: str = "windows")
```

### Data Structures

#### `WebEvent`

Web traffic event from Lestrade.

```python
@dataclass
class WebEvent:
    timestamp: datetime
    url: str
    user_agent: str
    category: str
    device_ip: str
    device_name: str
    session_id: str
    request_method: str = "GET"
    response_code: int = 200
```

#### `LestradeUserProfile`

Lestrade user profile data structure.

```python
@dataclass
class LestradeUserProfile:
    name: str
    description: str
    primary_categories: List[str]
    secondary_categories: List[str]
    occasional_categories: List[str]
    browsing_patterns: Dict[str, List[str]]
    session_duration: Dict[str, int]
    sites_per_session: Dict[str, int]
```

---

## Examples

### Example 1: Basic Integration Setup

```python
#!/usr/bin/env python3
"""
Basic integration setup example
"""

from integration_prototype import BakerStreetTrafficOrchestrator

def main():
    # Create orchestrator
    orchestrator = BakerStreetTrafficOrchestrator(
        playbook_path="playbooks/enhanced-corporate-network-playbook.yaml",
        lestrade_path="data"
    )
    
    # Get integration statistics
    stats = orchestrator.get_integration_stats()
    print("Integration Statistics:")
    for key, value in stats.items():
        print(f"  {key}: {value}")
    
    # Generate coordinated traffic
    syslog_events = orchestrator.generate_coordinated_traffic(duration_minutes=5)
    
    # Display results
    print("\nGenerated Events:")
    for vendor, events in syslog_events.items():
        print(f"  {vendor}: {len(events)} events")
        if events:
            print(f"    Sample: {events[0]['message']}")

if __name__ == "__main__":
    main()
```

### Example 2: Custom User Profile

```python
#!/usr/bin/env python3
"""
Custom user profile example
"""

from integration_prototype import LestradeDataLoader, EnhancedDevice, WebEvent
from datetime import datetime

def create_custom_profile():
    # Load data
    data_loader = LestradeDataLoader("data")
    
    # Create custom device
    device = EnhancedDevice(
        name="security-analyst-01",
        ip="192.168.1.200",
        vendor="crowdstrike",
        role="user-workstation",
        user_profile="tech_enthusiast",
        browser_type="firefox",
        operating_system="linux"
    )
    
    # Create web event
    web_event = WebEvent(
        timestamp=datetime.now(),
        url="https://github.com/security-tools",
        user_agent="Mozilla/5.0 (X11; Linux x86_64; rv:121.0) Gecko/20100101 Firefox/121.0",
        category="technology",
        device_ip=device.ip,
        device_name=device.name,
        session_id="session_security_analyst_001"
    )
    
    # Get browsing pattern
    pattern = data_loader.get_browsing_pattern("tech_enthusiast", "morning")
    print(f"Morning pattern: {pattern}")
    
    # Get user agent
    user_agent = data_loader.get_user_agent("firefox", "linux")
    print(f"User agent: {user_agent}")
    
    return device, web_event

if __name__ == "__main__":
    device, web_event = create_custom_profile()
    print(f"Device: {device.name} ({device.user_profile})")
    print(f"Web event: {web_event.url}")
```

### Example 3: Multi-Vendor Correlation

```python
#!/usr/bin/env python3
"""
Multi-vendor event correlation example
"""

from integration_prototype import BakerStreetTrafficOrchestrator
from datetime import datetime, timedelta

def correlate_events():
    # Create orchestrator
    orchestrator = BakerStreetTrafficOrchestrator(
        playbook_path="playbooks/enhanced-corporate-network-playbook.yaml",
        lestrade_path="data"
    )
    
    # Generate events for different time periods
    time_periods = ["morning", "afternoon", "evening"]
    
    for period in time_periods:
        print(f"\n=== {period.upper()} PERIOD ===")
        
        # Simulate time of day
        current_time = datetime.now()
        if period == "morning":
            current_time = current_time.replace(hour=9, minute=0)
        elif period == "afternoon":
            current_time = current_time.replace(hour=14, minute=0)
        else:
            current_time = current_time.replace(hour=19, minute=0)
        
        # Generate events
        syslog_events = orchestrator.generate_coordinated_traffic(duration_minutes=2)
        
        # Analyze correlation
        for vendor, events in syslog_events.items():
            print(f"\n{vendor.upper()} Events ({len(events)}):")
            
            # Group by device
            device_events = {}
            for event in events:
                device = event.get('device', 'unknown')
                if device not in device_events:
                    device_events[device] = []
                device_events[device].append(event)
            
            # Show correlation
            for device, device_events_list in device_events.items():
                print(f"  {device}: {len(device_events_list)} events")
                for event in device_events_list[:2]:  # Show first 2
                    print(f"    {event['message']}")

if __name__ == "__main__":
    correlate_events()
```

---

## Conclusion

The **Argyle Detective Agency** provides a comprehensive, modular platform for generating realistic cyber range traffic scenarios. By combining Baker Street Irregulars' syslog generation capabilities with Lestrade's web traffic simulation, it creates coordinated, vendor-specific security events that accurately reflect real-world network behavior.

The system's modular architecture allows for flexible deployment in various environments, from standalone syslog generation to fully integrated web traffic correlation. The extensive configuration options and API provide the flexibility needed for complex cyber range scenarios while maintaining ease of use for basic deployments.

For additional support, documentation, or feature requests, please refer to the project repository or contact the development team.

---

*"The game is afoot!" - Sherlock Holmes*

*Baker Street Tools: Coordinated intelligence gathering for cyber range simulation.* 