# Syslog Traffic Management Plan - Baker Street Labs

## 🎯 **Overview**

This plan implements a dual-mode syslog traffic management system for Baker Street Labs:
1. **Broker VM Mode**: Simulates Palo Alto Networks Cortex Broker VM
2. **Filebeat Mode**: Direct Filebeat integration with vendor-specific modules

## 📊 **Current Status**

### ✅ **Elastic Stack Status**
- **Elasticsearch**: ✅ Running (port 9200) - Cluster Health: GREEN
- **Kibana**: ✅ Running (port 5601) - Accessible
- **Filebeat Modules Available**: ✅ cisco, crowdstrike, fortinet, okta, snort, suricata, zeek

### 🔍 **Vendor Support Analysis**
- **Supported by Filebeat**: cisco, crowdstrike, fortinet, okta, snort, suricata, zeek
- **Custom Parsing Needed**: pfSense, OSSEC (no native Filebeat modules)

## 🏗️ **Architecture Design**

### **Mode 1: Broker VM Simulation**
```
┌─────────────────┐    ┌─────────────────┐    ┌─────────────────┐
│   Syslog Gen    │───▶│  Broker VM      │───▶│   Elasticsearch │
│   (Baker Street │    │  (Cortex Sim)   │    │   + Kibana      │
│   Irregulars)   │    │  Port: 5000     │    │                 │
└─────────────────┘    └─────────────────┘    └─────────────────┘
```

### **Mode 2: Filebeat Direct Integration**
```
┌─────────────────┐    ┌─────────────────┐    ┌─────────────────┐
│   Syslog Gen    │───▶│   Filebeat      │───▶│   Elasticsearch │
│   (Baker Street │    │   (Vendor       │    │   + Kibana      │
│   Irregulars)   │    │   Modules)      │    │                 │
└─────────────────┘    └─────────────────┘    └─────────────────┘
```

## 📋 **Implementation Plan**

### **Phase 1: Port Mapping & Configuration**

#### **Syslog Port Mapping**
```yaml
vendors:
  fortinet:
    port: 5140
    format: cef
    filebeat_module: fortinet
  cisco:
    port: 5141
    format: cef
    filebeat_module: cisco
  crowdstrike:
    port: 5142
    format: json
    filebeat_module: crowdstrike
  okta:
    port: 5143
    format: json
    filebeat_module: okta
  snort:
    port: 5144
    format: default
    filebeat_module: snort
  suricata:
    port: 5145
    format: eve
    filebeat_module: suricata
  zeek:
    port: 5146
    format: json
    filebeat_module: zeek
  pfsense:
    port: 5147
    format: default
    custom_parsing: true
  ossec:
    port: 5148
    format: default
    custom_parsing: true
```

### **Phase 2: Configuration Files**

#### **1. Broker VM Mode (`broker_config.json`)**
```json
{
  "broker_mode": true,
  "broker_port": 5000,
  "elasticsearch_url": "http://172.16.254.103:9200",
  "vendors": {
    "fortinet": {"port": 5140, "format": "cef"},
    "cisco": {"port": 5141, "format": "cef"},
    "crowdstrike": {"port": 5142, "format": "json"},
    "okta": {"port": 5143, "format": "json"},
    "snort": {"port": 5144, "format": "default"},
    "suricata": {"port": 5145, "format": "eve"},
    "zeek": {"port": 5146, "format": "json"},
    "pfsense": {"port": 5147, "format": "default"},
    "ossec": {"port": 5148, "format": "default"}
  },
  "log_retention_days": 30,
  "batch_size": 1000,
  "flush_interval_seconds": 10
}
```

#### **2. Filebeat Mode (`filebeat_config.json`)**
```json
{
  "filebeat_mode": true,
  "filebeat_modules": {
    "fortinet": {"enabled": true, "port": 5140},
    "cisco": {"enabled": true, "port": 5141},
    "crowdstrike": {"enabled": true, "port": 5142},
    "okta": {"enabled": true, "port": 5143},
    "snort": {"enabled": true, "port": 5144},
    "suricata": {"enabled": true, "port": 5145},
    "zeek": {"enabled": true, "port": 5146}
  },
  "custom_parsers": {
    "pfsense": {"enabled": true, "port": 5147, "grok_pattern": "custom"},
    "ossec": {"enabled": true, "port": 5148, "grok_pattern": "custom"}
  },
  "elasticsearch_url": "http://172.16.254.103:9200",
  "kibana_url": "http://172.16.254.103:5601"
}
```

### **Phase 3: Implementation Steps**

#### **Step 1: Create Configuration Directory**
```bash
mkdir -p ~/syslog-config
mkdir -p ~/filebeat-config
mkdir -p ~/broker-config
```

#### **Step 2: Deploy Filebeat Container**
```yaml
# docker-compose.yml for Filebeat
version: '3.8'
services:
  filebeat:
    image: docker.elastic.co/beats/filebeat:8.11.0
    container_name: filebeat-syslog
    user: root
    volumes:
      - ./filebeat-config/filebeat.yml:/usr/share/filebeat/filebeat.yml:ro
      - /var/lib/docker/containers:/var/lib/docker/containers:ro
      - /var/log/docker:/var/log/docker:ro
    ports:
      - "5140-5148:5140-5148/udp"
    networks:
      - elastic
    depends_on:
      - elasticsearch

networks:
  elastic:
    external: true
```

#### **Step 3: Create Filebeat Configuration**
```yaml
# filebeat.yml
filebeat.inputs:
- type: udp
  host: "0.0.0.0:5140"
  fields:
    vendor: fortinet
    type: syslog
  fields_under_root: true

- type: udp
  host: "0.0.0.0:5141"
  fields:
    vendor: cisco
    type: syslog
  fields_under_root: true

# ... (additional inputs for each vendor)

processors:
- module: fortinet
- module: cisco
- module: crowdstrike
- module: okta
- module: snort
- module: suricata
- module: zeek

output.elasticsearch:
  hosts: ["elasticsearch:9200"]
  indices:
    - index: "fortinet-%{+yyyy.MM.dd}"
      when.equals:
        vendor: fortinet
    - index: "cisco-%{+yyyy.MM.dd}"
      when.equals:
        vendor: cisco
    # ... (additional indices for each vendor)

setup.kibana:
  host: "kibana:5601"
```

### **Phase 4: Baker Street Irregulars Integration**

#### **Enhanced Syslog Generator**
```python
# Enhanced syslog_simulator.py with port mapping
import argparse
import json
import socket
import time
from typing import Dict, Any

class SyslogTrafficManager:
    def __init__(self, config_file: str):
        self.config = self.load_config(config_file)
        self.port_mapping = self.config.get('vendors', {})
        
    def load_config(self, config_file: str) -> Dict[str, Any]:
        with open(config_file, 'r') as f:
            return json.load(f)
    
    def send_syslog(self, vendor: str, message: str, count: int = 1):
        if vendor not in self.port_mapping:
            raise ValueError(f"Vendor {vendor} not configured")
            
        port = self.port_mapping[vendor]['port']
        sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        
        for i in range(count):
            sock.sendto(message.encode(), ('127.0.0.1', port))
            time.sleep(0.1)  # Prevent overwhelming
        
        sock.close()
        print(f"Sent {count} {vendor} messages to port {port}")

# Usage
if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--config", default="filebeat_config.json")
    parser.add_argument("--vendor", required=True)
    parser.add_argument("--count", type=int, default=10)
    parser.add_argument("--message", required=True)
    
    args = parser.parse_args()
    
    manager = SyslogTrafficManager(args.config)
    manager.send_syslog(args.vendor, args.message, args.count)
```

## 🎯 **Next Steps**

### **Immediate Actions**
1. ✅ **Verify Elastic Stack Status** - COMPLETED
2. ✅ **Check Filebeat Modules** - COMPLETED
3. 🔄 **Create Configuration Files** - IN PROGRESS
4. 🔄 **Deploy Filebeat Container** - PENDING
5. 🔄 **Test Syslog Traffic Flow** - PENDING

### **Testing Plan**
1. **Deploy Filebeat container**
2. **Create test syslog messages for each vendor**
3. **Verify data ingestion in Elasticsearch**
4. **Create Kibana dashboards for each vendor**
5. **Test both Broker VM and Filebeat modes**

### **Success Metrics**
- [ ] All 9 vendors sending syslog traffic
- [ ] Data visible in Elasticsearch indices
- [ ] Kibana dashboards operational
- [ ] Custom parsing working for pfSense and OSSEC
- [ ] Port mapping correctly configured

## 📁 **File Structure**
```
baker-street-tools/
├── syslog_traffic_plan.md          # This plan
├── config/
│   ├── broker_config.json          # Broker VM mode config
│   ├── filebeat_config.json        # Filebeat mode config
│   └── port_mapping.yaml          # Port mapping configuration
├── docker/
│   └── filebeat-compose.yml       # Filebeat deployment
└── scripts/
    ├── deploy_filebeat.sh         # Deployment script
    └── test_syslog_traffic.py    # Traffic testing script
```

---

**Status**: Ready for implementation
**Priority**: High
**Estimated Time**: 2-3 hours 