#!/usr/bin/env python3
"""
Baker Street Irregulars - Syslog Traffic Generator

A sophisticated syslog traffic generator inspired by the street children who aided 
Sherlock Holmes in gathering intelligence. This tool generates realistic simulated 
syslog messages for multiple security vendors.

Usage:
    python syslog_simulator.py --vendor fortinet --count 10
    python syslog_simulator.py --vendor cisco --count 50 --format cef --output udp --server 192.168.1.100:514
    python syslog_simulator.py --vendor crowdstrike --count 100 --format json --output file --file-path logs.jsonl
"""

import argparse
import json
import logging
import os
import sys
from typing import Dict, Any

# Add the current directory to the Python path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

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
    """Parse command line arguments."""
    parser = argparse.ArgumentParser(
        description="Baker Street Irregulars - Syslog Traffic Generator",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
              python syslog_simulator.py --vendor fortinet --count 10
              python syslog_simulator.py --vendor cisco --count 50 --format cef --output udp --server 192.168.1.100:514
              python syslog_simulator.py --vendor crowdstrike --count 100 --format json --output file --file-path logs.jsonl
              python syslog_simulator.py --vendor okta --count 25 --severity 2 --output file --file-path okta_high_severity.txt
              python syslog_simulator.py --vendor snort --count 50 --output file --file-path snort_alerts.txt
              python syslog_simulator.py --vendor suricata --count 50 --output file --file-path suricata_alerts.json
              python syslog_simulator.py --vendor ossec --count 50 --output file --file-path ossec_alerts.txt
              python syslog_simulator.py --vendor zeek --count 50 --output file --file-path zeek_logs.tsv
              python syslog_simulator.py --vendor pfsense --count 50 --output file --file-path pfsense_logs.txt
        """
    )
    
    parser.add_argument(
        '--vendor',
        required=True,
                        choices=['fortinet', 'cisco', 'crowdstrike', 'okta', 'snort', 'suricata', 'ossec', 'zeek', 'pfsense'],
        help='Vendor to generate messages for'
    )
    
    parser.add_argument(
        '--count',
        type=int,
        default=10,
        help='Number of messages to generate (default: 10)'
    )
    
    parser.add_argument(
        '--format',
        choices=['default', 'cef', 'json', 'csv'],
        default='default',
        help='Output format (default: default)'
    )
    
    parser.add_argument(
        '--output',
        choices=['stdout', 'file', 'udp', 'tcp'],
        default='stdout',
        help='Output destination (default: stdout)'
    )
    
    parser.add_argument(
        '--file-path',
        help='Path for file output (required when output is file)'
    )
    
    parser.add_argument(
        '--server',
        help='IP:port for UDP/TCP output (required when output is udp or tcp)'
    )
    
    parser.add_argument(
        '--severity',
        type=int,
        choices=range(8),
        help='Fixed severity level (0-7, default: random)'
    )
    
    parser.add_argument(
        '--facility',
        type=int,
        choices=range(24),
        help='Fixed facility (0-23, default: random)'
    )
    
    parser.add_argument(
        '--verbose',
        action='store_true',
        help='Enable verbose logging'
    )
    
    return parser.parse_args()


def validate_arguments(args: argparse.Namespace) -> None:
    """Validate command line arguments."""
    if args.output == 'file' and not args.file_path:
        raise ValueError("--file-path is required when output is 'file'")
    
    if args.output in ['udp', 'tcp'] and not args.server:
        raise ValueError("--server is required when output is 'udp' or 'tcp'")
    
    if args.server and ':' not in args.server:
        raise ValueError("--server must be in format 'ip:port'")
    
    if args.count < 1:
        raise ValueError("--count must be at least 1")


def main():
    """Main function."""
    try:
        # Parse and validate arguments
        args = parse_arguments()
        validate_arguments(args)
        
        # Setup logging
        setup_logging(args.verbose)
        logger = logging.getLogger(__name__)
        
        logger.info("Baker Street Irregulars - Syslog Traffic Generator")
        logger.info(f"Vendor: {args.vendor}")
        logger.info(f"Count: {args.count}")
        logger.info(f"Format: {args.format}")
        logger.info(f"Output: {args.output}")
        
        # Load configuration
        config = load_config()
        logger.debug(f"Configuration loaded: {config}")
        
        # Initialize data loader
        data_loader = DataLoader()
        logger.debug("Data loader initialized")
        
        # Get generator
        generator = get_generator(args.vendor, data_loader, args)
        logger.debug(f"Generator initialized: {generator.__class__.__name__}")
        
        # Setup output handler
        output_handler = OutputHandler(
            output_type=args.output,
            file_path=args.file_path,
            server=args.server
        )
        logger.debug("Output handler initialized")
        
        # Generate and send messages
        logger.info(f"Generating {args.count} {args.vendor} messages...")
        
        with output_handler:
            for i in range(args.count):
                try:
                    message = generator.generate_message()
                    output_handler.send_message(message)
                    
                    if args.verbose and (i + 1) % 10 == 0:
                        logger.info(f"Generated {i + 1}/{args.count} messages")
                        
                except Exception as e:
                    logger.error(f"Error generating message {i + 1}: {e}")
                    continue
        
        logger.info(f"Successfully generated {args.count} {args.vendor} messages")
        
    except KeyboardInterrupt:
        logger.info("Interrupted by user")
        sys.exit(1)
    except Exception as e:
        logger.error(f"Error: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main() 