# Baker Street Irregulars - Intelligence Gathering System

> *"The Baker Street Irregulars are a group of street urchins who serve as Holmes' eyes and ears throughout London. Here, we've recreated their intelligence network for the digital age."*

## 🎯 **Overview**

The Baker Street Irregulars represent our syslog traffic management system - a network of intelligence gatherers that collect and process security information from various vendors and sources. Just as Holmes' Irregulars brought him information from every corner of London, our system gathers intelligence from every corner of the network.

## 🕵️ **Components**

### **Street Intelligence Network (Syslog Traffic)**
- **Purpose**: Collects intelligence reports from various security vendors
- **Function**: Processes and forwards syslog messages to The Strand Magazine
- **Theme**: Like the Irregulars' network of informants across London

### **Vendor Intelligence Sources**
- **Fortinet Irregulars**: Network security intelligence
- **Cisco Irregulars**: Network infrastructure intelligence  
- **CrowdStrike Irregulars**: Endpoint security intelligence
- **Okta Irregulars**: Identity and access intelligence
- **Snort Irregulars**: Intrusion detection intelligence
- **Suricata Irregulars**: Network threat intelligence
- **Zeek Irregulars**: Network protocol intelligence

### **Intelligence Processing**
- **Port Mapping**: Each vendor has dedicated intelligence channels
- **Message Formatting**: Standardized intelligence report format
- **Traffic Management**: Coordinated intelligence gathering operations

## 📊 **Current Intelligence Operations**

✅ **Active Intelligence Sources:**
- **Port 5140**: Fortinet intelligence channel
- **Port 5141**: Cisco intelligence channel
- **Port 5142**: CrowdStrike intelligence channel
- **Port 5143**: Okta intelligence channel
- **Port 5144**: Snort intelligence channel
- **Port 5145**: Suricata intelligence channel
- **Port 5146**: Zeek intelligence channel
- **Port 5147**: pfSense intelligence channel
- **Port 5148**: OSSEC intelligence channel

## 🚀 **Quick Start**

### **Deploy The Irregulars**
```bash
cd baker-street-tools/baker-street-irregulars
docker-compose up -d
```

### **Generate Intelligence Traffic**
```bash
# Send sample intelligence from all sources
python3 scripts/traffic-manager.py --sample --count 10

# Send intelligence from specific vendor
python3 scripts/traffic-manager.py --vendor fortinet --count 5

# Continuous intelligence gathering
python3 scripts/traffic-manager.py --continuous 60
```

### **Test Intelligence Channels**
```bash
# Test Fortinet intelligence channel
echo "Fortinet intelligence report" | nc -u localhost 5140

# Test Cisco intelligence channel  
echo "Cisco intelligence report" | nc -u localhost 5141
```

## 📋 **Configuration**

### **Port Mapping**
- **Location**: `baker-street-irregulars/config/port-mapping.yaml`
- **Vendors**: 9 different intelligence sources
- **Formats**: CEF, JSON, Syslog, Custom

### **Traffic Manager**
- **Location**: `baker-street-irregulars/scripts/traffic-manager.py`
- **Features**: Realistic message generation, vendor simulation
- **Modes**: Sample, burst, continuous, vendor-specific

### **Vendor Configurations**
- **Location**: `baker-street-irregulars/config/vendor-configs/`
- **Templates**: Pre-configured message formats for each vendor
- **Customization**: Easy to add new vendors and formats

## 🔧 **Troubleshooting**

### **Common Issues**
1. **No Traffic**: Check Docker container status
2. **Port Conflicts**: Verify port availability
3. **Message Format**: Check vendor configuration files
4. **Connection Issues**: Verify network connectivity

### **Diagnostic Commands**
```bash
# Check Irregulars status
docker ps | grep irregulars

# Test intelligence channels
for port in {5140..5148}; do
    echo "Testing port $port" | nc -u localhost $port
done

# Verify intelligence flow
curl -s http://localhost:9200/_cat/indices | grep '.ds-'
```

## 📚 **Documentation**

- **[Deployment Guide](deployment.md)**: Setting up The Irregulars
- **[Vendor Configurations](vendor-configs.md)**: Configuring intelligence sources
- **[Traffic Generator](traffic-generator.md)**: Using the traffic manager
- **[Integration Guide](../strand-magazine/README.md)**: Connecting to The Strand Magazine

## 🎭 **Doyle's Legacy**

This system honors the Baker Street Irregulars from Arthur Conan Doyle's stories. Just as Holmes relied on his network of street informants, our system relies on a network of security intelligence sources to gather comprehensive threat information.

*"The street Arabs of London are the most reliable intelligence network in the world."* - Sherlock Holmes

---

**Next**: [The Strand Magazine](../strand-magazine/README.md) - Intelligence Analysis System 