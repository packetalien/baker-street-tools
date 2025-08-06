# Syslog Data Simulator

A modular Python script that generates realistic simulated syslog messages for Fortinet, Cisco, CrowdStrike, and Okta vendors based on official documentation.

## Features

- **Modular Design**: Separate generators for each vendor with shared base functionality
- **RFC 5424 Compliance**: Full compliance with syslog standards
- **Multiple Formats**: Support for vendor-specific formats (default, CEF, JSON, CSV)
- **Multiple Outputs**: stdout, file, UDP, and TCP syslog server support
- **Realistic Data**: Based on official vendor documentation and real-world patterns
- **Randomization**: Varied messages with realistic field values
- **No Dependencies**: Uses only standard Python libraries

## Supported Vendors

### Fortinet
- **Formats**: Default, CEF, CSV
- **Based on**: FortiGate Syslog Settings CLI Reference, FortiEDR Syslog Messages Reference
- **Features**: UTM events, IPS signatures, threat detection, device-specific fields

### Cisco
- **Formats**: BSD-style, EMBLEM, CEF
- **Based on**: ASA Series Syslog Messages Guide, Cyber Vision Syslog Log Format
- **Features**: ASA messages, connection tracking, interface status, routing protocols

### CrowdStrike
- **Formats**: RFC 5424, JSON, CEF
- **Based on**: Syslog Logging Guide, Falcon Syslog Parameters
- **Features**: Threat detection, host-based events, cloud events, structured data

### Okta
- **Formats**: Default, JSON
- **Based on**: System Log API Reference, Access Gateway Log Formats
- **Features**: Authentication events, user lifecycle, application events, geographical data

## Installation

No installation required - uses only standard Python libraries:

```bash
# Clone or download the repository
# Ensure you have Python 3.6+ installed
python --version
```

## Usage

### Basic Usage

```bash
# Generate 10 Fortinet messages to stdout
python syslog_simulator.py --vendor fortinet --count 10

# Generate 50 Cisco messages in CEF format
python syslog_simulator.py --vendor cisco --count 50 --format cef

# Generate 100 CrowdStrike messages in JSON format
python syslog_simulator.py --vendor crowdstrike --count 100 --format json

# Generate 25 Okta messages to a file
python syslog_simulator.py --vendor okta --count 25 --output file --file-path okta_logs.txt
```

### Advanced Usage

```bash
# Send UDP syslog messages to a server
python syslog_simulator.py --vendor fortinet --count 100 --output udp --server 192.168.1.100:514

# Send TCP syslog messages with fixed severity
python syslog_simulator.py --vendor cisco --count 50 --output tcp --server 127.0.0.1:514 --severity 4

# Generate high-volume output with verbose logging
python syslog_simulator.py --vendor crowdstrike --count 1000 --format json --output file --file-path logs.jsonl --verbose

# Use fixed facility and severity
python syslog_simulator.py --vendor okta --count 25 --facility 16 --severity 3 --output stdout
```

### Command Line Options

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

## Examples

### Fortinet Examples

```bash
# Default FortiGate format
python syslog_simulator.py --vendor fortinet --count 5

# CEF format
python syslog_simulator.py --vendor fortinet --count 5 --format cef

# CSV format to file
python syslog_simulator.py --vendor fortinet --count 10 --format csv --output file --file-path fortinet.csv
```

### Cisco Examples

```bash
# BSD-style ASA messages
python syslog_simulator.py --vendor cisco --count 5

# EMBLEM format
python syslog_simulator.py --vendor cisco --count 5 --format emblem

# CEF format via UDP
python syslog_simulator.py --vendor cisco --count 20 --format cef --output udp --server 192.168.1.100:514
```

### CrowdStrike Examples

```bash
# RFC 5424 format
python syslog_simulator.py --vendor crowdstrike --count 5

# JSON format
python syslog_simulator.py --vendor crowdstrike --count 5 --format json

# CEF format to file
python syslog_simulator.py --vendor crowdstrike --count 10 --format cef --output file --file-path crowdstrike.txt
```

### Okta Examples

```bash
# Default System Log format
python syslog_simulator.py --vendor okta --count 5

# JSON format
python syslog_simulator.py --vendor okta --count 5 --format json

# High severity events
python syslog_simulator.py --vendor okta --count 10 --severity 2 --output file --file-path okta_high_severity.txt
```

## Output Formats

### Fortinet
- **Default**: FortiGate native format with key-value pairs
- **CEF**: Common Event Format with Fortinet-specific fields
- **CSV**: Comma-separated values format

### Cisco
- **Default**: BSD-style syslog with ASA message codes
- **EMBLEM**: Cisco EMBLEM format for connection tracking
- **CEF**: Common Event Format with Cisco-specific fields

### CrowdStrike
- **Default**: RFC 5424 compliant with structured data
- **JSON**: JSON format with Falcon event data
- **CEF**: Common Event Format with CrowdStrike-specific fields

### Okta
- **Default**: Okta System Log format
- **JSON**: JSON format matching System Log API schema

## Data Sources

The simulator uses data files from the `data/` directory:

- `ports.txt`: Port numbers and services
- `usershosts.txt`: User and host information
- `threatid.txt`: Threat IDs and descriptions
- `crowstrike_threats.txt`: CrowdStrike threat names
- `ipssignatures.txt`: Cisco IPS signatures
- `ips.txt`: IP addresses
- `URIs.txt`: URI paths
- `useragents.txt`: User agent strings
- `webpath.txt`: Web paths

## Architecture

```
syslog_simulator.py          # Main script
├── generators/              # Vendor-specific generators
│   ├── base_generator.py   # Base class with common functionality
│   ├── fortinet_generator.py
│   ├── cisco_generator.py
│   ├── crowdstrike_generator.py
│   └── okta_generator.py
└── utils/                  # Utility modules
    ├── data_loader.py      # Data file loading
    └── output_handler.py   # Output destination handling
```

## Error Handling

The simulator includes comprehensive error handling:

- Invalid command line arguments
- Missing data files
- Network errors for UDP/TCP output
- File permission errors
- Invalid vendor or format combinations

## Logging

Use the `--verbose` flag to enable detailed logging:

```bash
python syslog_simulator.py --vendor fortinet --count 10 --verbose
```

## Performance

The simulator is designed for high-performance generation:

- Efficient data loading with caching
- Minimal memory footprint
- Fast random generation
- Optimized for high-volume output

## Security Considerations

- No external dependencies or network calls
- Uses only standard Python libraries
- Generates realistic but non-harmful data
- No actual authentication or sensitive information

## Troubleshooting

### Common Issues

1. **Import errors**: Ensure you're running from the correct directory
2. **Missing data files**: Check that the `data/` directory exists with required files
3. **Network errors**: Verify server IP and port for UDP/TCP output
4. **Permission errors**: Check file write permissions for file output

### Debug Mode

Enable verbose logging to see detailed information:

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

This project is provided as-is for educational and testing purposes. 