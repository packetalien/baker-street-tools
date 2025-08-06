# The Strand Magazine - Elastic Stack Intelligence System

> *"The Strand Magazine was the premier publication for detective stories and intelligence gathering in Victorian London. Here, we've recreated that venerable institution for the digital age."*

## 🎯 **Overview**

The Strand Magazine represents our Elastic Stack implementation - a comprehensive intelligence gathering and analysis system inspired by Arthur Conan Doyle's literary universe. Just as The Strand Magazine published Sherlock Holmes' cases, our system catalogues and displays intelligence from various sources.

## 🏛️ **Components**

### **The Strand Index (Elasticsearch)**
- **Purpose**: Catalogues all intelligence reports and case files
- **Function**: Stores and indexes syslog data from various vendors
- **Theme**: Like the magazine's index of all published stories

### **The Strand Reading Room (Kibana)**
- **Purpose**: Displays intelligence in an organized, searchable format
- **Function**: Dashboard and visualization interface for syslog data
- **Theme**: Like the reading room where subscribers perused the latest issues

### **The Strand Newsboy (Filebeat)**
- **Purpose**: Collects and delivers intelligence from the streets
- **Function**: Syslog traffic collection and processing
- **Theme**: Like the newsboys who delivered fresh intelligence to Baker Street

## 📊 **Current Intelligence Status**

✅ **Active Case Files:**
- **Fortinet Case Files**: 43+ intelligence reports
- **Cisco Case Files**: 22+ intelligence reports  
- **CrowdStrike Case Files**: 8+ intelligence reports
- **Total Intelligence**: 73+ reports catalogued

## 🚀 **Quick Start**

### **Access The Strand Reading Room**
1. **Navigate to**: `http://172.16.254.103:5601`
2. **Create Index Pattern**: `.ds-*` (if not exists)
3. **Select Time Field**: `@timestamp`
4. **Access Discover**: View all intelligence reports

### **Deploy The Strand Magazine**
```bash
cd baker-street-tools/strand-magazine
docker-compose up -d
```

### **Generate Intelligence Traffic**
```bash
cd baker-street-tools/baker-street-irregulars
python3 scripts/traffic-manager.py --sample --count 10
```

## 📋 **Configuration**

### **Filebeat Configuration**
- **Location**: `strand-magazine/config/filebeat.yml`
- **Ports**: 5140-5148 (UDP syslog listeners)
- **Vendors**: Fortinet, Cisco, CrowdStrike, Okta, Snort, Suricata, Zeek

### **Dashboard Configuration**
- **Location**: `strand-magazine/dashboards/`
- **Templates**: Irregulars Overview, Vendor Analysis

## 🔧 **Troubleshooting**

### **Common Issues**
1. **No Data Visible**: Create index pattern `.ds-*`
2. **Filebeat Unhealthy**: Check Docker logs and configuration
3. **Connection Issues**: Verify Elasticsearch and Kibana status

### **Diagnostic Commands**
```bash
# Check Strand Magazine status
docker ps | grep -E '(elastic|kibana|filebeat)'

# Verify intelligence data
curl -s http://localhost:9200/_cat/indices | grep '.ds-'

# Test data access
python3 strand-magazine/scripts/test-data-access.py
```

## 📚 **Documentation**

- **[Deployment Guide](deployment.md)**: Setting up The Strand Magazine
- **[Configuration Guide](configuration.md)**: Customizing the system
- **[Troubleshooting Guide](troubleshooting.md)**: Resolving issues
- **[Dashboard Guide](dashboard-guide.md)**: Using The Strand Reading Room

## 🎭 **Doyle's Legacy**

This system honors Arthur Conan Doyle's vision of organized intelligence gathering. Just as Holmes had his Baker Street Irregulars and his index of cases, we have our digital equivalent - a comprehensive system for cataloguing and analyzing security intelligence.

*"The game is afoot!"* - Sherlock Holmes

---

**Next**: [Baker Street Irregulars](../baker-street-irregulars/README.md) - Intelligence Gathering System 