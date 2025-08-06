# Mycroft - User Traffic Generator

## 🕵️ Overview

*"The game is afoot, and realistic user traffic is our weapon of choice."*

Mycroft is a sophisticated user traffic generator designed for cybersecurity training and demo environments. Named after Sherlock Holmes' brother Mycroft, this tool simulates realistic user behavior to populate cyber range environments with authentic traffic patterns for security product testing and validation.

## 🎯 Purpose

Mycroft serves as a critical component in the Baker Street Labs cyber range infrastructure by:

- **Simulating Realistic User Activity**: Generates authentic email traffic patterns
- **Populating Cyber Range Environments**: Creates baseline traffic for security testing
- **Testing XSIAM Data Ingestion**: Validates security analytics platform capabilities
- **Enabling Security Product Validation**: Provides realistic data for product testing

## 🏗️ Architecture

### Directory Structure

```
mycroft/
├── legacy/              # Original PowerShell implementation
│   └── outlook-activity.ps1
├── functions/           # Modular PowerShell functions (planned)
├── demos/              # Demonstration scripts and examples (planned)
├── data/               # Configuration data and user profiles (planned)
├── README.md           # This documentation
└── mycroft-migration-state.yaml  # Migration tracking
```

### Core Components

#### Legacy Implementation (`legacy/outlook-activity.ps1`)

**Purpose**: PowerShell script for simulating realistic email activity using Microsoft Outlook.

**Key Features**:
- Automated email sending and reading operations
- Configurable user simulation parameters
- Integration with Microsoft Outlook COM objects
- XSIAM data ingestion testing capabilities
- Realistic timing and behavior patterns

**Parameters**:
- `UserCount`: Number of users to simulate (1-50, default: 10)
- `EmailsPerRecipient`: Emails per recipient in initial batch (1-100, default: 25)
- `ReadEmailCount`: Emails to read per cycle (1-20, default: 5)
- `ReplyCount`: Emails to reply to per cycle (1-10, default: 1)
- `CycleCount`: Number of read/reply cycles (1-100, default: 45)
- `InitialMessage`: Content for initial batch emails
- `ReplyMessage`: Content for reply emails

#### Planned Components

**Functions Directory** (`functions/`):
- Modular PowerShell functions for traffic generation
- Reusable components for different scenarios
- Configuration management utilities
- Integration with other Baker Street Labs tools

**Demos Directory** (`demos/`):
- Example scripts for common scenarios
- Tutorial demonstrations
- Integration examples with other tools
- Best practices and usage patterns

**Data Directory** (`data/`):
- User profile configurations
- Email template libraries
- Behavior pattern definitions
- Scenario-specific data sets

## 🚀 Quick Start

### Prerequisites

- **Microsoft Outlook**: Installed and configured with email accounts
- **PowerShell 5.1+**: For script execution
- **Windows Environment**: For Outlook COM object integration
- **Email Accounts**: Configured for sending/receiving emails

### Basic Usage

```powershell
# Navigate to Mycroft directory
cd baker-street-tools/mycroft/legacy

# Run with default settings
.\outlook-activity.ps1

# Run with custom parameters
.\outlook-activity.ps1 -UserCount 5 -CycleCount 10 -ReadEmailCount 3
```

### Advanced Configuration

```powershell
# Custom email content and behavior
.\outlook-activity.ps1 `
    -UserCount 15 `
    -EmailsPerRecipient 50 `
    -CycleCount 30 `
    -InitialMessage "Security awareness training email" `
    -ReplyMessage "Thank you for the security update"
```

## 🔧 Configuration

### User Configuration

The script includes predefined user accounts:

```powershell
$script:Users = @(
    "user1@example.com",
    "user2@example.com",
    "user3@example.com",
    # ... additional users
)
```

### Email Behavior Patterns

**Initial Batch**:
- Sends specified number of emails to each recipient
- Creates baseline traffic for monitoring
- Establishes communication patterns

**Read/Reply Cycles**:
- Reads specified number of emails per cycle
- Replies to subset of emails
- Maintains realistic timing intervals

### Integration with Baker Street Labs

**XSIAM Data Ingestion Testing**:
- Generates traffic for security analytics validation
- Tests data collection and processing capabilities
- Validates alert generation and response

**Cyber Range Population**:
- Creates realistic baseline traffic
- Enables security product testing
- Supports threat simulation scenarios

## 📊 Monitoring and Validation

### Traffic Generation Metrics

- **Email Volume**: Number of emails sent/received
- **User Activity**: Per-user traffic patterns
- **Timing Patterns**: Realistic intervals between actions
- **Content Patterns**: Message content and structure

### XSIAM Integration Validation

- **Data Ingestion**: Verify traffic appears in XSIAM
- **Alert Generation**: Test security product responses
- **Analytics Processing**: Validate data processing capabilities
- **Dashboard Population**: Confirm data visualization

## 🔒 Security Considerations

### Safe Usage

- **Isolated Environment**: Use in controlled cyber range environments
- **Test Accounts**: Use dedicated test email accounts
- **Monitoring**: Track generated traffic for analysis
- **Cleanup**: Remove test data after validation

### Best Practices

- **Gradual Scaling**: Start with small user counts and increase
- **Realistic Patterns**: Maintain authentic timing and behavior
- **Documentation**: Record all test scenarios and results
- **Validation**: Verify traffic appears in monitoring systems

## 🧪 Testing Scenarios

### Basic Traffic Generation

```powershell
# Minimal traffic for initial testing
.\outlook-activity.ps1 -UserCount 2 -CycleCount 5
```

### XSIAM Validation

```powershell
# Higher volume for analytics testing
.\outlook-activity.ps1 -UserCount 10 -CycleCount 20 -EmailsPerRecipient 50
```

### Security Product Testing

```powershell
# Sustained traffic for product validation
.\outlook-activity.ps1 -UserCount 15 -CycleCount 45 -ReadEmailCount 10
```

## 🔄 Migration Status

### Completed

- ✅ **Tool Migration**: Moved from external repository to Baker Street Labs
- ✅ **Code Integration**: Integrated outlook-activity.ps1 into legacy directory
- ✅ **Documentation**: Created comprehensive documentation
- ✅ **State Tracking**: Established migration state file

### In Progress

- 🔄 **Documentation Integration**: Updating Baker Street Labs documentation
- 🔄 **Testing**: Validating functionality in cyber range environment
- 🔄 **Planning**: Designing modular function architecture

### Planned

- 📋 **Modular Functions**: Develop reusable PowerShell functions
- 📋 **Demonstration Scripts**: Create example scenarios
- 📋 **Configuration Data**: Add user profiles and templates
- 📋 **Enhanced Features**: Additional traffic generation capabilities

## 📚 Documentation

### Related Documentation

- **Baker Street Tools README**: Overview of all tools in the suite
- **Main Project README**: Complete Baker Street Labs documentation
- **Migration State**: Detailed migration tracking and planning
- **Changes Log**: Complete audit trail of integration

### API Documentation

- **PowerShell Functions**: Detailed function documentation
- **Parameter Reference**: Complete parameter descriptions
- **Integration Guide**: How to integrate with other tools
- **Troubleshooting**: Common issues and solutions

## 🎯 Future Development

### Short-term Goals

1. **Modular Architecture**: Develop reusable PowerShell functions
2. **Enhanced Configuration**: Add user profiles and behavior patterns
3. **Integration Testing**: Validate with other Baker Street Labs tools
4. **Documentation Enhancement**: Create comprehensive guides

### Long-term Vision

1. **Multi-Platform Support**: Extend beyond Outlook to other platforms
2. **Advanced Patterns**: Implement sophisticated user behavior models
3. **Web Interface**: Create management dashboard
4. **API Integration**: RESTful API for remote control

## 🤝 Contributing

### Development Guidelines

- **Follow Baker Street Labs Standards**: Maintain consistency with other tools
- **Documentation First**: Document all changes and additions
- **Testing Required**: Validate all functionality before integration
- **Security Focus**: Maintain security best practices

### Integration Process

1. **Analysis**: Understand tool functionality and requirements
2. **Documentation**: Create comprehensive documentation
3. **Testing**: Validate in cyber range environment
4. **Integration**: Merge into Baker Street Labs framework

---

*"The game is afoot, and Mycroft ensures the traffic flows as naturally as the Thames."*

**Baker Street Labs** - Where every investigation becomes a masterpiece of digital forensics. 