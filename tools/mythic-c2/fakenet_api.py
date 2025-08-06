#!/usr/bin/env python3
"""
Baker Street Labs - API-Driven FakeNet System
"The Great Library" - Dynamic DNS Manipulation for Threat Simulation

This modern FakeNet system provides a REST API for real-time DNS record manipulation,
enabling dynamic threat simulation scenarios in the Baker Street Labs cyber range.

Author: Baker Street Labs Development Team
Version: 2.0.0
"""

import os
import json
import logging
import threading
import time
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Any
from dataclasses import dataclass, asdict
from flask import Flask, request, jsonify, Response
from flask_cors import CORS
from flask_limiter import Limiter
from flask_limiter.util import get_remote_address
import dns.resolver
import dns.zone
import dns.query
import dns.update
import dns.tsig
import dns.tsigkeyring
from werkzeug.security import check_password_hash, generate_password_hash
import redis
import yaml
import argparse
import signal
import sys

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('/var/log/fakenet/api.log'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

@dataclass
class DNSRecord:
    """DNS Record Data Structure"""
    name: str
    record_type: str
    value: str
    ttl: int
    malicious: bool = False
    created_at: datetime = None
    expires_at: Optional[datetime] = None
    description: str = ""
    
    def __post_init__(self):
        if self.created_at is None:
            self.created_at = datetime.now()
        if self.expires_at is None and self.malicious:
            self.expires_at = self.created_at + timedelta(minutes=5)
        elif self.expires_at is None:
            self.expires_at = self.created_at + timedelta(hours=1)

@dataclass
class ThreatScenario:
    """Threat Scenario Configuration"""
    name: str
    description: str
    dns_records: List[Dict[str, Any]]
    duration: int  # minutes
    active: bool = False
    created_at: datetime = None
    
    def __post_init__(self):
        if self.created_at is None:
            self.created_at = datetime.now()

class FakeNetAPI:
    """Modern API-Driven FakeNet System"""
    
    def __init__(self, config_file: str = "/etc/fakenet/fakenet.conf"):
        self.config = self._load_config(config_file)
        self.app = Flask(__name__)
        self.setup_flask()
        self.dns_records: Dict[str, DNSRecord] = {}
        self.threat_scenarios: Dict[str, ThreatScenario] = {}
        self.redis_client = self._setup_redis()
        self.running = True
        self.lock = threading.Lock()
        
        # Load initial DNS records
        self._load_dns_records()
        
        # Start background tasks
        self._start_background_tasks()
        
        # Setup signal handlers
        signal.signal(signal.SIGTERM, self._signal_handler)
        signal.signal(signal.SIGINT, self._signal_handler)
    
    def _load_config(self, config_file: str) -> Dict[str, Any]:
        """Load configuration from file"""
        try:
            with open(config_file, 'r') as f:
                config = yaml.safe_load(f)
            logger.info(f"Configuration loaded from {config_file}")
            return config
        except Exception as e:
            logger.error(f"Failed to load config: {e}")
            return self._get_default_config()
    
    def _get_default_config(self) -> Dict[str, Any]:
        """Default configuration"""
        return {
            'api': {
                'host': '0.0.0.0',
                'port': 8080,
                'debug': True
            },
            'dns': {
                'bind_address': '0.0.0.0',
                'bind_port': 53,
                'zone_file': '/var/lib/bind/fakenet.zone'
            },
            'logging': {
                'level': 'info',
                'file': '/var/log/fakenet/api.log'
            },
            'security': {
                'api_key_required': True,
                'rate_limit': 100
            },
            'zones': {
                'default_ttl': 300,
                'malicious_ttl': 60,
                'benign_ttl': 3600
            }
        }
    
    def _setup_redis(self) -> Optional[redis.Redis]:
        """Setup Redis connection for caching"""
        try:
            redis_host = os.getenv('REDIS_HOST', 'localhost')
            redis_port = int(os.getenv('REDIS_PORT', 6379))
            return redis.Redis(host=redis_host, port=redis_port, decode_responses=True)
        except Exception as e:
            logger.warning(f"Redis connection failed: {e}")
            return None
    
    def setup_flask(self):
        """Setup Flask application with security and rate limiting"""
        CORS(self.app)
        
        # Rate limiting
        self.limiter = Limiter(
            self.app,
            key_func=get_remote_address,
            default_limits=["200 per day", "50 per hour"]
        )
        
        # API key validation
        self.api_key = os.getenv('API_SECRET_KEY', 'bakerstreetlabs-secret-key')
        
        # Setup routes
        self._setup_routes()
    
    def _setup_routes(self):
        """Setup API routes"""
        
        @self.app.route('/health', methods=['GET'])
        def health_check():
            """Health check endpoint"""
            return jsonify({
                'status': 'healthy',
                'timestamp': datetime.now().isoformat(),
                'version': '2.0.0',
                'service': 'Baker Street Labs FakeNet API'
            })
        
        @self.app.route('/api/v1/dns/records', methods=['GET'])
        @self.limiter.limit("100 per minute")
        def get_dns_records():
            """Get all DNS records"""
            try:
                records = []
                with self.lock:
                    for record_id, record in self.dns_records.items():
                        if record.expires_at and record.expires_at > datetime.now():
                            records.append(asdict(record))
                
                return jsonify({
                    'status': 'success',
                    'records': records,
                    'count': len(records)
                })
            except Exception as e:
                logger.error(f"Error getting DNS records: {e}")
                return jsonify({'error': str(e)}), 500
        
        @self.app.route('/api/v1/dns/records', methods=['POST'])
        @self.limiter.limit("50 per minute")
        def create_dns_record():
            """Create a new DNS record"""
            try:
                if not self._validate_api_key():
                    return jsonify({'error': 'Invalid API key'}), 401
                
                data = request.get_json()
                required_fields = ['name', 'record_type', 'value']
                
                for field in required_fields:
                    if field not in data:
                        return jsonify({'error': f'Missing required field: {field}'}), 400
                
                record = DNSRecord(
                    name=data['name'],
                    record_type=data['record_type'],
                    value=data['value'],
                    ttl=data.get('ttl', self.config['zones']['default_ttl']),
                    malicious=data.get('malicious', False),
                    description=data.get('description', '')
                )
                
                record_id = f"{record.name}_{record.record_type}"
                
                with self.lock:
                    self.dns_records[record_id] = record
                    self._update_dns_zone()
                
                # Cache in Redis if available
                if self.redis_client:
                    self.redis_client.setex(
                        f"dns_record:{record_id}",
                        300,
                        json.dumps(asdict(record))
                    )
                
                logger.info(f"Created DNS record: {record_id}")
                return jsonify({
                    'status': 'success',
                    'record': asdict(record),
                    'id': record_id
                }), 201
                
            except Exception as e:
                logger.error(f"Error creating DNS record: {e}")
                return jsonify({'error': str(e)}), 500
        
        @self.app.route('/api/v1/dns/records/<record_id>', methods=['DELETE'])
        @self.limiter.limit("50 per minute")
        def delete_dns_record(record_id):
            """Delete a DNS record"""
            try:
                if not self._validate_api_key():
                    return jsonify({'error': 'Invalid API key'}), 401
                
                with self.lock:
                    if record_id in self.dns_records:
                        del self.dns_records[record_id]
                        self._update_dns_zone()
                        
                        # Remove from Redis cache
                        if self.redis_client:
                            self.redis_client.delete(f"dns_record:{record_id}")
                        
                        logger.info(f"Deleted DNS record: {record_id}")
                        return jsonify({'status': 'success', 'message': 'Record deleted'})
                    else:
                        return jsonify({'error': 'Record not found'}), 404
                        
            except Exception as e:
                logger.error(f"Error deleting DNS record: {e}")
                return jsonify({'error': str(e)}), 500
        
        @self.app.route('/api/v1/threat-scenarios', methods=['GET'])
        @self.limiter.limit("100 per minute")
        def get_threat_scenarios():
            """Get all threat scenarios"""
            try:
                scenarios = []
                with self.lock:
                    for scenario_id, scenario in self.threat_scenarios.items():
                        scenarios.append(asdict(scenario))
                
                return jsonify({
                    'status': 'success',
                    'scenarios': scenarios,
                    'count': len(scenarios)
                })
            except Exception as e:
                logger.error(f"Error getting threat scenarios: {e}")
                return jsonify({'error': str(e)}), 500
        
        @self.app.route('/api/v1/threat-scenarios', methods=['POST'])
        @self.limiter.limit("20 per minute")
        def create_threat_scenario():
            """Create a new threat scenario"""
            try:
                if not self._validate_api_key():
                    return jsonify({'error': 'Invalid API key'}), 401
                
                data = request.get_json()
                required_fields = ['name', 'description', 'dns_records', 'duration']
                
                for field in required_fields:
                    if field not in data:
                        return jsonify({'error': f'Missing required field: {field}'}), 400
                
                scenario = ThreatScenario(
                    name=data['name'],
                    description=data['description'],
                    dns_records=data['dns_records'],
                    duration=data['duration']
                )
                
                scenario_id = scenario.name.lower().replace(' ', '_')
                
                with self.lock:
                    self.threat_scenarios[scenario_id] = scenario
                
                logger.info(f"Created threat scenario: {scenario_id}")
                return jsonify({
                    'status': 'success',
                    'scenario': asdict(scenario),
                    'id': scenario_id
                }), 201
                
            except Exception as e:
                logger.error(f"Error creating threat scenario: {e}")
                return jsonify({'error': str(e)}), 500
        
        @self.app.route('/api/v1/threat-scenarios/<scenario_id>/activate', methods=['POST'])
        @self.limiter.limit("10 per minute")
        def activate_threat_scenario(scenario_id):
            """Activate a threat scenario"""
            try:
                if not self._validate_api_key():
                    return jsonify({'error': 'Invalid API key'}), 401
                
                with self.lock:
                    if scenario_id not in self.threat_scenarios:
                        return jsonify({'error': 'Scenario not found'}), 404
                    
                    scenario = self.threat_scenarios[scenario_id]
                    scenario.active = True
                    
                    # Add DNS records for the scenario
                    for record_data in scenario.dns_records:
                        record = DNSRecord(
                            name=record_data['name'],
                            record_type=record_data['record_type'],
                            value=record_data['value'],
                            ttl=record_data.get('ttl', self.config['zones']['malicious_ttl']),
                            malicious=True,
                            description=f"Threat scenario: {scenario.name}"
                        )
                        
                        record_id = f"{record.name}_{record.record_type}"
                        self.dns_records[record_id] = record
                    
                    self._update_dns_zone()
                    
                    # Schedule deactivation
                    threading.Timer(
                        scenario.duration * 60,
                        self._deactivate_scenario,
                        args=[scenario_id]
                    ).start()
                
                logger.info(f"Activated threat scenario: {scenario_id}")
                return jsonify({
                    'status': 'success',
                    'message': f'Scenario {scenario_id} activated',
                    'duration_minutes': scenario.duration
                })
                
            except Exception as e:
                logger.error(f"Error activating threat scenario: {e}")
                return jsonify({'error': str(e)}), 500
        
        @self.app.route('/api/v1/dns/flush', methods=['POST'])
        @self.limiter.limit("5 per minute")
        def flush_dns_records():
            """Flush all DNS records"""
            try:
                if not self._validate_api_key():
                    return jsonify({'error': 'Invalid API key'}), 401
                
                with self.lock:
                    self.dns_records.clear()
                    self._update_dns_zone()
                    
                    # Clear Redis cache
                    if self.redis_client:
                        for key in self.redis_client.scan_iter("dns_record:*"):
                            self.redis_client.delete(key)
                
                logger.info("Flushed all DNS records")
                return jsonify({
                    'status': 'success',
                    'message': 'All DNS records flushed'
                })
                
            except Exception as e:
                logger.error(f"Error flushing DNS records: {e}")
                return jsonify({'error': str(e)}), 500
    
    def _validate_api_key(self) -> bool:
        """Validate API key from request headers"""
        api_key = request.headers.get('X-API-Key')
        return api_key == self.api_key
    
    def _load_dns_records(self):
        """Load DNS records from zone file"""
        try:
            zone_file = self.config['dns']['zone_file']
            if os.path.exists(zone_file):
                zone = dns.zone.from_file(zone_file, origin='fakenet.local.')
                for name, node in zone.nodes.items():
                    for rdataset in node.rdatasets:
                        for rdata in rdataset:
                            record = DNSRecord(
                                name=str(name),
                                record_type=dns.rdatatype.to_text(rdataset.rdtype),
                                value=str(rdata),
                                ttl=rdataset.ttl,
                                malicious=False
                            )
                            record_id = f"{record.name}_{record.record_type}"
                            self.dns_records[record_id] = record
                
                logger.info(f"Loaded {len(self.dns_records)} DNS records from zone file")
        except Exception as e:
            logger.warning(f"Could not load DNS records from zone file: {e}")
    
    def _update_dns_zone(self):
        """Update DNS zone file with current records"""
        try:
            zone_file = self.config['dns']['zone_file']
            zone_content = self._generate_zone_content()
            
            with open(zone_file, 'w') as f:
                f.write(zone_content)
            
            # Reload DNS server
            self._reload_dns_server()
            
            logger.info("Updated DNS zone file")
        except Exception as e:
            logger.error(f"Error updating DNS zone file: {e}")
    
    def _generate_zone_content(self) -> str:
        """Generate DNS zone file content"""
        zone_content = """$TTL 300
@ IN SOA fakenet.local. admin.fakenet.local. (
    2023121901 ; serial
    3600       ; refresh
    1800       ; retry
    1209600    ; expire
    300        ; minimum
)

@ IN NS ns1.fakenet.local.
@ IN A 172.21.25.40

; API-driven FakeNet records
"""
        
        current_time = datetime.now()
        for record_id, record in self.dns_records.items():
            if record.expires_at and record.expires_at > current_time:
                zone_content += f"{record.name} IN {record.record_type} {record.value}\n"
        
        return zone_content
    
    def _reload_dns_server(self):
        """Reload BIND DNS server"""
        try:
            os.system("systemctl reload bind9")
            logger.info("DNS server reloaded")
        except Exception as e:
            logger.error(f"Error reloading DNS server: {e}")
    
    def _deactivate_scenario(self, scenario_id: str):
        """Deactivate a threat scenario"""
        try:
            with self.lock:
                if scenario_id in self.threat_scenarios:
                    scenario = self.threat_scenarios[scenario_id]
                    scenario.active = False
                    
                    # Remove DNS records for this scenario
                    records_to_remove = []
                    for record_id, record in self.dns_records.items():
                        if record.description.startswith(f"Threat scenario: {scenario.name}"):
                            records_to_remove.append(record_id)
                    
                    for record_id in records_to_remove:
                        del self.dns_records[record_id]
                    
                    self._update_dns_zone()
                    logger.info(f"Deactivated threat scenario: {scenario_id}")
        except Exception as e:
            logger.error(f"Error deactivating scenario {scenario_id}: {e}")
    
    def _start_background_tasks(self):
        """Start background maintenance tasks"""
        def cleanup_expired_records():
            while self.running:
                try:
                    current_time = datetime.now()
                    expired_records = []
                    
                    with self.lock:
                        for record_id, record in self.dns_records.items():
                            if record.expires_at and record.expires_at <= current_time:
                                expired_records.append(record_id)
                    
                    if expired_records:
                        with self.lock:
                            for record_id in expired_records:
                                del self.dns_records[record_id]
                            self._update_dns_zone()
                        
                        logger.info(f"Cleaned up {len(expired_records)} expired DNS records")
                    
                    time.sleep(60)  # Check every minute
                except Exception as e:
                    logger.error(f"Error in cleanup task: {e}")
                    time.sleep(60)
        
        cleanup_thread = threading.Thread(target=cleanup_expired_records, daemon=True)
        cleanup_thread.start()
        logger.info("Started background cleanup task")
    
    def _signal_handler(self, signum, frame):
        """Handle shutdown signals"""
        logger.info("Received shutdown signal, cleaning up...")
        self.running = False
        sys.exit(0)
    
    def run(self):
        """Run the FakeNet API server"""
        host = self.config['api']['host']
        port = self.config['api']['port']
        debug = self.config['api']['debug']
        
        logger.info(f"Starting FakeNet API server on {host}:{port}")
        self.app.run(host=host, port=port, debug=debug)

def main():
    """Main entry point"""
    parser = argparse.ArgumentParser(description='Baker Street Labs FakeNet API')
    parser.add_argument('--config', default='/etc/fakenet/fakenet.conf',
                       help='Configuration file path')
    parser.add_argument('--debug', action='store_true',
                       help='Enable debug mode')
    
    args = parser.parse_args()
    
    if args.debug:
        logging.getLogger().setLevel(logging.DEBUG)
    
    try:
        api = FakeNetAPI(args.config)
        api.run()
    except KeyboardInterrupt:
        logger.info("Shutting down FakeNet API server...")
    except Exception as e:
        logger.error(f"Fatal error: {e}")
        sys.exit(1)

if __name__ == '__main__':
    main() 