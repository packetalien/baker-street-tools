# Baker Street Tools 🕵️‍♂️

> **Advanced Security Operations and Traffic Analysis Toolkit**
> 
> A comprehensive collection of tools for security operations, traffic analysis, and threat intelligence gathering. This repository serves as the operational toolkit for Baker Street Labs security operations.

## 🎯 Repository Overview

**Baker Street Tools** is a modular security operations toolkit designed for enterprise-grade security analysis, traffic generation, and threat intelligence operations. This repository contains the core operational tools that support security teams in their daily activities.

### 🏗️ Architecture Philosophy

- **Modular Design**: Each tool is self-contained and can operate independently
- **Enterprise Focus**: Designed for production security operations environments
- **Comprehensive Documentation**: Verbose documentation for every component
- **Cross-Platform Support**: Windows, Linux, and macOS compatibility
- **Docker Integration**: Containerized deployment for consistency

## 📋 Repository Structure

```
baker-street-tools/
├── README.md                    # This comprehensive documentation
├── CHANGELOG.md                 # Detailed change history
├── CHANGES.md                   # Operational changes and updates
├── STATE.yaml                   # Current operational state
├── FIXES.md                     # Bug fixes and resolutions
├── .ansible-lint                # Ansible linting configuration
├── elastic-installer.sh         # Elasticsearch installation script
├── elastic-docker-installer.sh  # Docker-based Elasticsearch setup
├── service_map.yaml            # Service architecture mapping
├── syslog_traffic_plan.md      # Traffic generation planning
├── deployment_plan.md          # Deployment strategy
├── kubernetes_architecture.md  # K8s deployment architecture
├── roadmap.md                  # Long-term development roadmap
├── roadmap_v2.md              # Updated roadmap (version 2)
├── roadmap_v3.md              # Current roadmap (version 3)
├── integration_summary.md      # Integration overview
├── integration_analysis.md     # Detailed integration analysis
├── REPOSITORY_UPDATE_SUMMARY.md # Repository update tracking
├── README_v2.md               # Alternative documentation format
├── scripts/                    # Operational scripts
├── config/                     # Configuration files
├── tools/                      # Utility tools
├── docker/                     # Docker configurations
├── strand-magazine/           # Kibana deployment tools
├── dashboards/                # Kibana dashboard configurations
├── deployment/                # Deployment automation
├── docs/                      # Documentation
├── baker-street-irregulars/   # Traffic generation tools
├── mycroft/                   # AI/ML components
├── lestrade/                  # Traffic analysis tools
├── jupyter/                   # Jupyter notebooks
├── argule_ca/                 # Certificate authority tools
└── mythic_c2/                # Command & control tools
```

## 🚀 Key Components

### 🔍 **Baker Street Irregulars** (`baker-street-irregulars/`)
**Traffic Generation and Simulation Tools**
- **Purpose**: Generate realistic network traffic for testing and analysis
- **Components**:
  - `syslog_simulator_enhanced.py`: Enhanced syslog traffic generation
  - `test_integration_validation.py`: Integration testing framework
  - Traffic pattern generators for various protocols
  - Realistic device simulation (Cisco, Fortinet, etc.)

### 📊 **Strand Magazine** (`strand-magazine/`)
**Kibana Deployment and Dashboard Management**
- **Purpose**: Deploy and manage Kibana dashboards for data visualization
- **Components**:
  - Dashboard import/export tools
  - Kibana configuration management
  - Elasticsearch index management
  - Dashboard automation scripts

### 🕵️‍♂️ **Lestrade** (`lestrade/`)
**Traffic Analysis and Investigation Tools**
- **Purpose**: Analyze network traffic and investigate security incidents
- **Components**:
  - Traffic pattern analysis
  - Anomaly detection
  - Forensic analysis tools
  - Incident response automation

### 🤖 **Mycroft** (`mycroft/`)
**AI/ML and Automation Components**
- **Purpose**: Intelligent automation and machine learning capabilities
- **Components**:
  - Automated threat detection
  - Pattern recognition
  - Predictive analytics
  - Intelligent response systems

### 📓 **Jupyter** (`jupyter/`)
**Data Analysis and Research Notebooks**
- **Purpose**: Interactive data analysis and research
- **Components**:
  - Traffic analysis notebooks
  - Threat intelligence research
  - Statistical analysis tools
  - Visualization notebooks

### 🔐 **Argule CA** (`argule_ca/`)
**Certificate Authority and PKI Tools**
- **Purpose**: Manage certificates and public key infrastructure
- **Components**:
  - Certificate generation
  - PKI management
  - SSL/TLS configuration
  - Certificate validation tools

### 🎯 **Mythic C2** (`mythic_c2/`)
**Command & Control Framework**
- **Purpose**: Advanced command and control operations
- **Components**:
  - C2 infrastructure management
  - Agent deployment tools
  - Command execution frameworks
  - Operational security tools

## 🛠️ Installation and Setup

### Prerequisites
- Python 3.8+
- Docker and Docker Compose
- Git
- PowerShell (Windows) or Bash (Linux/macOS)

### Quick Start
```bash
# Clone the repository
git clone https://github.com/packetalien/baker-street-tools.git
cd baker-street-tools

# Install dependencies
pip install -r requirements.txt

# Set up Elasticsearch (choose one)
# Option 1: Native installation
./elastic-installer.sh

# Option 2: Docker installation
./elastic-docker-installer.sh

# Start traffic generation
python scripts/syslog_traffic_manager.py --config config/port-mapping.yaml
```

## 📈 Operational Status

### Current State
- **Elasticsearch**: Operational with enhanced syslog realism
- **Kibana**: Deployed with comprehensive dashboards
- **Traffic Generation**: Enhanced multi-vendor support
- **Analysis Tools**: Fully functional with AI integration

### Recent Updates
- Enhanced syslog realism with enterprise-grade traffic generation
- Multi-vendor support (Cisco, Fortinet, CrowdStrike, Okta, etc.)
- Docker artifact elimination and realistic device characteristics
- Comprehensive testing and validation framework

## 🔧 Configuration

### Environment Variables
```bash
# Elasticsearch Configuration
ELASTICSEARCH_URL=http://localhost:9200
ELASTICSEARCH_USERNAME=elastic
ELASTICSEARCH_PASSWORD=your_password

# Kibana Configuration
KIBANA_URL=http://localhost:5601
KIBANA_USERNAME=elastic
KIBANA_PASSWORD=your_password

# Traffic Generation
TRAFFIC_VENDOR=cisco
TRAFFIC_DURATION=3600
TRAFFIC_INTENSITY=medium
```

### Configuration Files
- `config/port-mapping.yaml`: Port configuration for traffic generation
- `config/filebeat.yml`: Filebeat configuration for log ingestion
- `docker/filebeat-compose.yml`: Docker Compose for Filebeat

## 📊 Monitoring and Analytics

### Key Metrics
- **Traffic Volume**: Messages per second generated
- **Vendor Distribution**: Breakdown by vendor type
- **Realism Score**: Quality assessment of generated traffic
- **System Performance**: Resource utilization and response times

### Dashboards
- **Syslog Overview**: Real-time traffic monitoring
- **Vendor Analysis**: Vendor-specific traffic patterns
- **Performance Metrics**: System health and performance
- **Security Events**: Threat detection and alerts

## 🧪 Testing and Validation

### Test Suites
- **Integration Tests**: End-to-end functionality validation
- **Realism Tests**: Quality assessment of generated traffic
- **Performance Tests**: Load and stress testing
- **Security Tests**: Vulnerability and penetration testing

### Validation Commands
```bash
# Test traffic generation
python scripts/test_integration_validation.py

# Validate Kibana connectivity
python scripts/test_kibana_connectivity.py

# Test dashboard functionality
python scripts/test_dashboard_import.py
```

## 🔄 Development Workflow

### Code Standards
- **Documentation**: Comprehensive inline and external documentation
- **Testing**: Unit and integration tests for all components
- **Version Control**: Semantic versioning with detailed changelogs
- **Code Review**: Peer review process for all changes

### Contribution Guidelines
1. Fork the repository
2. Create a feature branch
3. Implement changes with comprehensive documentation
4. Add tests for new functionality
5. Submit a pull request with detailed description

## 📚 Documentation

### Core Documentation
- `README.md`: This comprehensive overview
- `CHANGELOG.md`: Detailed version history
- `CHANGES.md`: Operational change tracking
- `STATE.yaml`: Current operational state
- `FIXES.md`: Bug fixes and resolutions

### Component Documentation
- `baker-street-irregulars/README.md`: Traffic generation documentation
- `strand-magazine/README.md`: Kibana deployment guide
- `lestrade/README.md`: Traffic analysis documentation
- `mycroft/README.md`: AI/ML component guide

### Architecture Documentation
- `kubernetes_architecture.md`: K8s deployment architecture
- `deployment_plan.md`: Deployment strategy
- `service_map.yaml`: Service architecture mapping
- `roadmap_v3.md`: Current development roadmap

## 🤝 Integration

### External Dependencies
- **Elasticsearch**: Data storage and search
- **Kibana**: Data visualization and dashboards
- **Filebeat**: Log ingestion and processing
- **Docker**: Containerization and deployment

### API Endpoints
- **Elasticsearch API**: Data ingestion and querying
- **Kibana API**: Dashboard management
- **Filebeat API**: Log processing configuration

## 🔒 Security Considerations

### Operational Security
- **Network Isolation**: Secure network segmentation
- **Access Control**: Role-based access management
- **Audit Logging**: Comprehensive activity logging
- **Encryption**: Data encryption in transit and at rest

### Compliance
- **Data Privacy**: GDPR and privacy compliance
- **Security Standards**: ISO 27001 alignment
- **Audit Requirements**: Comprehensive audit trails
- **Incident Response**: Automated incident handling

## 🚨 Troubleshooting

### Common Issues
1. **Elasticsearch Connection**: Check network connectivity and credentials
2. **Kibana Access**: Verify URL and authentication
3. **Traffic Generation**: Validate configuration files
4. **Docker Issues**: Check container status and logs

### Debug Commands
```bash
# Check Elasticsearch status
curl -X GET "localhost:9200/_cluster/health"

# Verify Kibana connectivity
curl -X GET "localhost:5601/api/status"

# Test traffic generation
python scripts/enhanced_traffic_manager.py --test

# Check Docker containers
docker ps -a
```

## 📞 Support and Community

### Getting Help
- **Documentation**: Comprehensive guides and tutorials
- **Issues**: GitHub Issues for bug reports and feature requests
- **Discussions**: GitHub Discussions for community support
- **Wiki**: Additional documentation and examples

### Contributing
We welcome contributions from the security community! Please see our contributing guidelines for details on how to submit pull requests, report issues, and contribute to the project.

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 🙏 Acknowledgments

- **Baker Street Labs**: For the original concept and framework
- **Security Community**: For feedback and contributions
- **Open Source Projects**: For the tools and libraries that make this possible

---

**Baker Street Tools** - Advanced Security Operations Toolkit  
*"When you have eliminated the impossible, whatever remains, however improbable, must be the truth."* - Sherlock Holmes

---

*Last Updated: January 2025*  
*Version: 2.0.0*  
*Status: Production Ready* 