#!/usr/bin/env python3
"""
Baker Street Irregulars - Enhanced Multi-Vendor Syslog Traffic Generator

An enhanced version of the syslog simulator that supports multi-vendor playbook generation
with network-aware traffic patterns and realistic timing.

Usage:
    python syslog_simulator_enhanced.py --playbook corporate-network.yaml --duration 60
    python syslog_simulator_enhanced.py --playbook corporate-network.yaml --vendors fortinet,crowdstrike --duration 30
    python syslog_simulator_enhanced.py --playbook ransomware-scenario.yaml --scenario-phase lateral-movement --duration 45
"""

import argparse
import json
import logging
import os
import sys
from typing import Dict, Any, List

# Add the current directory to the Python path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from generators.multi_vendor_playbook_generator import MultiVendorPlaybookGenerator
from generators.base_generator import BaseGenerator
from generators.fortinet_generator import FortinetGenerator
from generators.cisco_generator import CiscoGenerator
from generators.crowdstrike_generator import CrowdStrikeGenerator
from generators.okta_generator import OktaGenerator
from generators.snort_generator import SnortGenerator
from generators.suricata_generator import SuricataGenerator
from generators.ossec_generator import OSSECGenerator
from generators.zeek_generator import ZeekGenerator
from generators.pfsense_generator import PfSenseGenerator
from utils.output_handler import OutputHandler


class DataLoader:
    """Loads and caches data files for realistic generation."""
    
    def __init__(self, data_dir: str = "data"):
        """Initialize the data loader."""
        self.data_dir = data_dir
        self._cache = {}
        self._load_all_data()
    
    def _load_all_data(self) -> None:
        """Load all data files into cache."""
        data_files = [
            'ips.txt', 'ports.txt', 'useragents.txt', 'usershostsips.txt',
            'threatid.txt', 'crowstrike_threats.txt', 'ipssignatures.txt',
            'URIs.txt', 'webpath.txt'
        ]
        
        for filename in data_files:
            filepath = os.path.join(self.data_dir, filename)
            if os.path.exists(filepath):
                try:
                    with open(filepath, 'r', encoding='utf-8') as f:
                        self._cache[filename] = [line.strip() for line in f if line.strip()]
                    logging.debug(f"Loaded {len(self._cache[filename])} items from {filename}")
                except Exception as e:
                    logging.warning(f"Failed to load {filename}: {e}")
                    self._cache[filename] = []
            else:
                logging.warning(f"Data file not found: {filepath}")
                self._cache[filename] = []
    
    def get_data(self, filename: str) -> list:
        """Get data from cache."""
        return self._cache.get(filename, [])


def setup_logging(verbose: bool = False) -> None:
    """Setup logging configuration."""
    level = logging.DEBUG if verbose else logging.INFO
    logging.basicConfig(
        level=level,
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
        handlers=[
            logging.StreamHandler(sys.stdout)
        ]
    )


def load_config() -> Dict[str, Any]:
    """Load configuration from config.json."""
    config_file = "config.json"
    if os.path.exists(config_file):
        try:
            with open(config_file, 'r') as f:
                return json.load(f)
        except Exception as e:
            logging.warning(f"Failed to load config.json: {e}")
    
    # Default configuration
    return {
        "broker_ip": "192.168.1.100",
        "broker_port": "514"
    }


def get_generator(vendor: str, data_loader: DataLoader, args: argparse.Namespace) -> BaseGenerator:
    """Get the appropriate generator for the specified vendor."""
    generators = {
        'fortinet': FortinetGenerator,
        'cisco': CiscoGenerator,
        'crowdstrike': CrowdStrikeGenerator,
        'okta': OktaGenerator,
        'snort': SnortGenerator,
        'suricata': SuricataGenerator,
        'ossec': OSSECGenerator,
        'zeek': ZeekGenerator,
        'pfsense': PfSenseGenerator
    }

    if vendor not in generators:
        raise ValueError(f"Unsupported vendor: {vendor}. Supported vendors: {', '.join(generators.keys())}")

    return generators[vendor](data_loader, args)


def parse_arguments() -> argparse.Namespace:
    """Parse command line arguments with multi-vendor support."""
    parser = argparse.ArgumentParser(
        description="Baker Street Irregulars - Enhanced Multi-Vendor Traffic Generator",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Generate traffic for all vendors in playbook
  python syslog_simulator_enhanced.py --playbook corporate-network.yaml --duration 60

  # Generate traffic for specific vendors only
  python syslog_simulator_enhanced.py --playbook corporate-network.yaml --vendors fortinet,crowdstrike --duration 30

  # Generate traffic with custom network configuration
  python syslog_simulator_enhanced.py --playbook custom-network.yaml --network-config network.json --duration 120

  # Generate traffic for specific scenario
  python syslog_simulator_enhanced.py --playbook ransomware-scenario.yaml --scenario-phase lateral-movement --duration 45

  # Generate traffic with custom ratios
  python syslog_simulator_enhanced.py --playbook test-scenario.yaml --normal-ratio 90 --malicious-ratio 10 --duration 30

  # Legacy single vendor mode
  python syslog_simulator_enhanced.py --vendor fortinet --count 10
        """
    )

    # Playbook mode arguments
    parser.add_argument(
        '--playbook',
        help='Path to playbook YAML file for multi-vendor traffic generation'
    )
    
    parser.add_argument(
        '--vendors',
        help='Comma-separated list of vendors to generate traffic for (default: all in playbook)'
    )
    
    parser.add_argument(
        '--network-config',
        help='Path to custom network configuration JSON file'
    )
    
    parser.add_argument(
        '--duration',
        type=int,
        default=60,
        help='Duration in minutes for playbook mode (default: 60)'
    )
    
    parser.add_argument(
        '--scenario-phase',
        choices=['reconnaissance', 'initial-access', 'lateral-movement', 'data-exfiltration'],
        help='Specific scenario phase to focus on'
    )
    
    parser.add_argument(
        '--normal-ratio',
        type=float,
        default=95.0,
        help='Percentage of normal traffic (default: 95.0)'
    )
    
    parser.add_argument(
        '--malicious-ratio',
        type=float,
        default=5.0,
        help='Percentage of malicious traffic (default: 5.0)'
    )

    # Legacy single vendor mode arguments
    parser.add_argument(
        '--vendor',
        choices=['fortinet', 'cisco', 'crowdstrike', 'okta', 'snort', 'suricata', 'ossec', 'zeek', 'pfsense'],
        help='Vendor to generate messages for (legacy mode)'
    )
    
    parser.add_argument(
        '--count',
        type=int,
        default=10,
        help='Number of messages to generate (legacy mode)'
    )

    # Common arguments
    parser.add_argument(
        '--format',
        choices=['default', 'cef', 'json', 'csv', 'leef', 'welf', 'json-ld', 'xml', 'tsv'],
        default='default',
        help='Output format'
    )
    
    parser.add_argument(
        '--output',
        choices=['stdout', 'file', 'udp', 'tcp'],
        default='stdout',
        help='Output destination'
    )
    
    parser.add_argument(
        '--file-path',
        help='File path for file output'
    )
    
    parser.add_argument(
        '--server',
        help='Server address for UDP/TCP output (format: host:port)'
    )
    
    parser.add_argument(
        '--severity',
        type=int,
        choices=[0, 1, 2, 3, 4, 5, 6, 7],
        default=4,
        help='Syslog severity level (0=emergency, 7=debug)'
    )
    
    parser.add_argument(
        '--facility',
        type=int,
        choices=list(range(24)),
        default=1,
        help='Syslog facility (0=kern, 1=user, etc.)'
    )
    
    parser.add_argument(
        '--verbose',
        action='store_true',
        help='Enable verbose logging'
    )

    return parser.parse_args()


def validate_arguments(args: argparse.Namespace) -> None:
    """Validate command line arguments."""
    if args.playbook:
        # Playbook mode
        if not os.path.exists(args.playbook):
            raise ValueError(f"Playbook file not found: {args.playbook}")
        
        if args.vendor:
            raise ValueError("Cannot use --vendor with --playbook. Use --vendors instead.")
        
        if args.count:
            raise ValueError("Cannot use --count with --playbook. Use --duration instead.")
    
    else:
        # Legacy single vendor mode
        if not args.vendor:
            raise ValueError("Must specify either --playbook or --vendor")
        
        if args.vendors:
            raise ValueError("Cannot use --vendors without --playbook")
        
        if args.duration != 60:
            raise ValueError("Cannot use --duration without --playbook")
    
    if args.output == 'file' and not args.file_path:
        raise ValueError("--file-path is required when --output is 'file'")
    
    if args.output in ['udp', 'tcp'] and not args.server:
        raise ValueError("--server is required when --output is 'udp' or 'tcp'")


def run_playbook_mode(args: argparse.Namespace, data_loader: DataLoader) -> None:
    """Run in playbook mode with multi-vendor traffic generation."""
    logging.info(f"Starting playbook mode with playbook: {args.playbook}")
    
    # Initialize playbook generator
    playbook_generator = MultiVendorPlaybookGenerator(args.playbook, data_loader)
    
    # Filter vendors if specified
    if args.vendors:
        vendor_list = [v.strip() for v in args.vendors.split(',')]
        logging.info(f"Filtering to vendors: {vendor_list}")
    
    # Generate traffic
    vendor_logs = playbook_generator.generate_multi_vendor_traffic(args.duration)
    
    # Get network info for display
    network_info = playbook_generator.get_network_info()
    stats = network_info["traffic_stats"]
    
    print(f"\n📊 Playbook Traffic Generation Complete")
    print(f"Network: {network_info['network_name']}")
    print(f"Duration: {args.duration} minutes")
    print(f"Total traffic: {stats['total_traffic']}")
    print(f"Normal traffic: {stats['normal_traffic']} ({stats['normal_ratio']:.1f}%)")
    print(f"Malicious traffic: {stats['malicious_traffic']} ({stats['malicious_ratio']:.1f}%)")
    print(f"Vendor distribution: {stats['vendor_distribution']}")
    
    # Convert to vendor-specific syslog messages
    output_handler = OutputHandler(args.output, args.file_path, args.server)
    
    for vendor, logs in vendor_logs.items():
        if args.vendors and vendor not in vendor_list:
            continue
        
        logging.info(f"Converting {len(logs)} logs for vendor: {vendor}")
        
        # Get vendor generator
        try:
            generator = get_generator(vendor, data_loader, args)
        except ValueError as e:
            logging.warning(f"Skipping vendor {vendor}: {e}")
            continue
        
        # Convert traffic logs to syslog messages
        for log_entry in logs:
            try:
                # Create a mock syslog message based on the traffic log
                message = f"{log_entry['type']}: {log_entry['source_ip']} -> {log_entry['destination']} ({log_entry['protocol']}:{log_entry['port']})"
                
                # Generate syslog message using vendor generator
                syslog_message = generator.generate_message()
                
                # Send the message
                output_handler.send_message(syslog_message)
                
            except Exception as e:
                logging.error(f"Failed to process log entry for {vendor}: {e}")
    
    logging.info("Playbook mode completed successfully")


def run_legacy_mode(args: argparse.Namespace, data_loader: DataLoader) -> None:
    """Run in legacy single vendor mode."""
    logging.info(f"Starting legacy mode for vendor: {args.vendor}")
    
    # Get generator
    generator = get_generator(args.vendor, data_loader, args)
    
    # Setup output handler
    output_handler = OutputHandler(args.output, args.file_path, args.server)
    
    # Generate messages
    for i in range(args.count):
        try:
            message = generator.generate_message()
            output_handler.send_message(message)
            logging.debug(f"Generated message {i+1}/{args.count}")
        except Exception as e:
            logging.error(f"Failed to generate message {i+1}: {e}")
    
    logging.info(f"Legacy mode completed: {args.count} messages for {args.vendor}")


def main():
    """Main function."""
    try:
        # Parse arguments
        args = parse_arguments()
        
        # Setup logging
        setup_logging(args.verbose)
        
        # Validate arguments
        validate_arguments(args)
        
        # Load configuration
        config = load_config()
        
        # Load data
        data_loader = DataLoader()
        
        # Run appropriate mode
        if args.playbook:
            run_playbook_mode(args, data_loader)
        else:
            run_legacy_mode(args, data_loader)
        
        print("✅ Traffic generation completed successfully!")
        
    except KeyboardInterrupt:
        print("\n⚠️  Operation cancelled by user")
        sys.exit(1)
    except Exception as e:
        print(f"❌ Error: {e}")
        if args.verbose:
            import traceback
            traceback.print_exc()
        sys.exit(1)


if __name__ == "__main__":
    main() 