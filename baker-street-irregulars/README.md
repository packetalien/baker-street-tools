# Baker Street Irregulars

A sophisticated syslog traffic generator inspired by the street children who aided Sherlock Holmes in gathering intelligence. This tool generates realistic simulated syslog messages for multiple security vendors, providing comprehensive network traffic simulation for testing and development environments.

## Overview

Baker Street Irregulars is a modular Python-based syslog simulator that generates authentic log messages for:

- **Fortinet** - UTM events, IPS signatures, threat detection
- **Cisco** - ASA messages, connection tracking, interface status
- **CrowdStrike** - Threat detection, host-based events, cloud events
- **Okta** - Authentication events, user lifecycle, application events

## Features

### 🕵️ **Intelligence Gathering**
- RFC 5424 compliant syslog generation
- Multiple output formats (default, CEF, JSON, CSV)
- Realistic data based on official vendor documentation
- Randomized but authentic field values

### 🎯 **Multi-Vendor Support**
- **Fortinet**: FortiGate native, CEF, and CSV formats
- **Cisco**: BSD-style, EMBLEM, and CEF formats  
- **CrowdStrike**: RFC 5424, JSON, and CEF formats
- **Okta**: System Log and JSON formats

### 📡 **Output Destinations**
- Standard output (stdout)
- File output with configurable paths
- UDP syslog server transmission
- TCP syslog server transmission

### 🔧 **Configuration**
- JSON-based configuration
- Configurable broker IP and port
- Severity and facility level control
- Verbose logging options

## Quick Start

```bash
# Generate 10 Fortinet messages to stdout
python syslog_simulator.py --vendor fortinet --count 10

# Send 50 Cisco messages in CEF format via UDP
python syslog_simulator.py --vendor cisco --count 50 --format cef --output udp --server 192.168.1.100:514

# Generate 100 CrowdStrike messages in JSON format to file
python syslog_simulator.py --vendor crowdstrike --count 100 --format json --output file --file-path logs.jsonl
```

## Architecture

```
baker-street-irregulars/
├── generators/              # Vendor-specific generators
│   ├── base_generator.py   # Base class with common functionality
│   ├── fortinet_generator.py
│   ├── cisco_generator.py
│   ├── crowdstrike_generator.py
│   └── okta_generator.py
├── utils/                  # Utility modules
│   └── output_handler.py   # Output destination handling
├── data/                   # Data files for realistic generation
│   ├── ips.txt            # IP addresses and signatures
│   ├── ports.txt          # Port numbers and services
│   ├── useragents.txt     # User agent strings
│   └── ...                # Additional data files
├── config.json            # Configuration settings
└── README_syslog_simulator.md  # Detailed documentation
```

## Configuration

Edit `config.json` to set your broker settings:

```json
{
    "broker_ip": "192.168.1.100",
    "broker_port": "514"
}
```

## Command Line Options

| Option | Description | Required | Default |
|--------|-------------|----------|---------|
| `--vendor` | Vendor to generate messages for | Yes | - |
| `--count` | Number of messages to generate | No | 10 |
| `--format` | Output format (default, cef, json, csv) | No | default |
| `--output` | Output destination (stdout, file, udp, tcp) | No | stdout |
| `--file-path` | Path for file output | No* | - |
| `--server` | IP:port for UDP/TCP output | No* | - |
| `--severity` | Fixed severity level (0-7) | No | random |
| `--facility` | Fixed facility (0-23) | No | random |
| `--verbose` | Enable verbose logging | No | False |

*Required when using file, udp, or tcp output

## Data Sources

The tool uses realistic data from the `data/` directory:

- **ips.txt**: IP addresses and threat signatures
- **ports.txt**: Port numbers and associated services
- **useragents.txt**: Browser and application user agents
- **usershostsips.txt**: User and host information
- **threatid.txt**: Threat IDs and descriptions
- **crowstrike_threats.txt**: CrowdStrike threat names
- **ipssignatures.txt**: Cisco IPS signatures
- **URIs.txt**: URI paths for web requests
- **webpath.txt**: Web paths for directory traversal

## Security Considerations

- ✅ No external dependencies or network calls
- ✅ Uses only standard Python libraries
- ✅ Generates realistic but non-harmful data
- ✅ No actual authentication or sensitive information
- ✅ Designed for testing and development environments

## Performance

The tool is optimized for high-performance generation:

- Efficient data loading with caching
- Minimal memory footprint
- Fast random generation
- Optimized for high-volume output

## Troubleshooting

### Common Issues

1. **Import errors**: Ensure you're running from the correct directory
2. **Missing data files**: Check that the `data/` directory exists with required files
3. **Network errors**: Verify server IP and port for UDP/TCP output
4. **Permission errors**: Check file write permissions for file output

### Debug Mode

Enable verbose logging for detailed information:

```bash
python syslog_simulator.py --vendor fortinet --count 5 --verbose
```

## Contributing

To add support for additional vendors:

1. Create a new generator class in `generators/`
2. Inherit from `BaseGenerator`
3. Implement the `generate_message()` method
4. Add the generator to the main script's generator mapping
5. Update documentation

## License

This project is provided as-is for educational and testing purposes within the Baker Street Labs ecosystem.

---

*"The game is afoot!" - Sherlock Holmes*

*Baker Street Irregulars: Gathering intelligence through syslog simulation.* 