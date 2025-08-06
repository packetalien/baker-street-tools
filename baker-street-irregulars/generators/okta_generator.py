"""
Okta Generator

Generates Okta System Log messages based on official Okta documentation.
Supports System Log API event schemas and Access Gateway log formats.
"""

import random
import json
import logging
from datetime import datetime
from typing import Dict, Any, Optional

from .base_generator import BaseGenerator

logger = logging.getLogger(__name__)


class OktaGenerator(BaseGenerator):
    """Generates Okta System Log messages."""
    
    def __init__(self, data_loader, args):
        """Initialize Okta generator."""
        logger.debug("Initializing OktaGenerator")
        super().__init__(data_loader, args)
        self.org_id = f"00o{random.randint(10000000000000000000, 99999999999999999999)}"
        logger.debug(f"OktaGenerator initialized with org_id: {self.org_id}")
        
    def generate_message(self) -> str:
        """Generate an Okta syslog message."""
        format_type = getattr(self.args, 'format', 'default')
        logger.debug(f"Generating Okta message in format: {format_type}")
        
        if format_type == 'json':
            logger.debug("Generating JSON format message")
            return self._generate_json_message()
        else:
            logger.debug("Generating default format message")
            return self._generate_default_message()
    
    def _generate_default_message(self) -> str:
        """Generate default Okta System Log format."""
        logger.debug("Generating default Okta System Log message")
        # Based on Okta System Log API Reference
        event_type = random.choice([
            'user.session.start',
            'user.session.end',
            'user.authentication.auth',
            'user.authentication.auth_fail',
            'user.authentication.mfa',
            'user.authentication.mfa_fail',
            'user.lifecycle.create',
            'user.lifecycle.update',
            'user.lifecycle.delete',
            'application.lifecycle.create',
            'application.lifecycle.update',
            'application.lifecycle.delete'
        ])
        
        logger.debug(f"Selected event type: {event_type}")
        
        # Generate user info
        user_id = f"00u{random.randint(10000000000000000000, 99999999999999999999)}"
        user_name = self._generate_user_id()
        logger.debug(f"Generated user info: id={user_id}, name={user_name}")
        
        # Generate client info
        client_ip = self._generate_ip_address()
        user_agent = self._generate_user_agent()
        logger.debug(f"Generated client info: ip={client_ip}, user_agent={user_agent}")
        
        # Generate timestamp
        timestamp = self._generate_timestamp()
        
        # Build message
        message = (
            f"Okta System Log: {event_type} - "
            f"User: {user_name} ({user_id}) - "
            f"IP: {client_ip} - "
            f"User-Agent: {user_agent} - "
            f"Timestamp: {timestamp}"
        )
        
        logger.debug(f"Generated default Okta message: {message}")
        return message
    
    def _generate_json_message(self) -> str:
        """Generate JSON format message."""
        logger.debug("Generating JSON format Okta message")
        # Based on Okta System Log API (Management)
        event_data = self._generate_okta_event_data()
        logger.debug(f"Generated event data: {event_data}")
        
        # Create JSON structure
        json_message = {
            "version": "1.0.0",
            "severity": event_data["severity"],
            "client": {
                "userAgent": event_data["user_agent"],
                "ipAddress": event_data["client_ip"],
                "geographicalContext": {
                    "country": event_data["country"],
                    "state": event_data["state"],
                    "city": event_data["city"]
                }
            },
            "actor": {
                "id": event_data["user_id"],
                "type": "User",
                "alternateId": event_data["user_name"],
                "displayName": event_data["display_name"]
            },
            "target": event_data["target"],
            "eventType": event_data["event_type"],
            "outcome": event_data["outcome"],
            "published": event_data["timestamp"],
            "requestUri": event_data["request_uri"],
            "uuid": event_data["uuid"]
        }
        
        json_string = json.dumps(json_message)
        logger.debug(f"Generated JSON Okta message: {json_string}")
        return json_string
    
    def _generate_okta_event_data(self) -> Dict[str, str]:
        """Generate Okta event data for JSON format."""
        logger.debug("Generating Okta event data")
        event_types = [
            'user.session.start',
            'user.session.end',
            'user.authentication.auth',
            'user.authentication.auth_fail',
            'user.authentication.mfa',
            'user.authentication.mfa_fail',
            'user.lifecycle.create',
            'user.lifecycle.update',
            'user.lifecycle.delete'
        ]
        
        outcomes = ['SUCCESS', 'FAILURE', 'UNKNOWN']
        countries = ['US', 'CA', 'GB', 'DE', 'FR', 'AU', 'JP']
        states = ['CA', 'NY', 'TX', 'FL', 'IL', 'PA', 'OH']
        cities = ['San Francisco', 'New York', 'Austin', 'Miami', 'Chicago', 'Philadelphia', 'Columbus']
        
        event_data = {
            "event_type": random.choice(event_types),
            "severity": random.choice(['INFO', 'WARN', 'ERROR']),
            "user_id": f"00u{random.randint(10000000000000000000, 99999999999999999999)}",
            "user_name": self._generate_user_id(),
            "display_name": f"{random.choice(['John', 'Jane', 'Mike', 'Sarah'])} {random.choice(['Smith', 'Johnson', 'Williams', 'Brown'])}",
            "client_ip": self._generate_ip_address(),
            "user_agent": self._generate_user_agent(),
            "country": random.choice(countries),
            "state": random.choice(states),
            "city": random.choice(cities),
            "outcome": random.choice(outcomes),
            "timestamp": self._generate_timestamp(),
            "request_uri": f"/api/v1/users/{f'00u{random.randint(10000000000000000000, 99999999999999999999)}'}",
            "uuid": f"{random.randint(10000000000000000000, 99999999999999999999)}",
            "target": {
                "id": f"00u{random.randint(10000000000000000000, 99999999999999999999)}",
                "type": "User",
                "alternateId": self._generate_user_id()
            }
        }
        
        logger.debug(f"Generated Okta event data with event_type: {event_data['event_type']}, user_id: {event_data['user_id']}")
        return event_data
    
    def _generate_access_gateway_message(self) -> str:
        """Generate Access Gateway log message."""
        # Based on Okta Access Gateway Log Formats
        categories = ['auth', 'IdP', 'proxy', 'session']
        category = random.choice(categories)
        
        if category == 'auth':
            return self._generate_auth_message()
        elif category == 'IdP':
            return self._generate_idp_message()
        elif category == 'proxy':
            return self._generate_proxy_message()
        else:
            return self._generate_session_message()
    
    def _generate_auth_message(self) -> str:
        """Generate authentication log message."""
        auth_events = [
            'User authentication successful',
            'User authentication failed',
            'MFA challenge initiated',
            'MFA challenge completed',
            'Password reset requested'
        ]
        
        event = random.choice(auth_events)
        user = self._generate_user_id()
        ip = self._generate_ip_address()
        
        return f"OAG Auth: {event} - User: {user} - IP: {ip}"
    
    def _generate_idp_message(self) -> str:
        """Generate IdP log message."""
        idp_events = [
            'SAML assertion sent',
            'SAML assertion received',
            'OIDC token issued',
            'OIDC token validated'
        ]
        
        event = random.choice(idp_events)
        app = random.choice(['Salesforce', 'Office 365', 'Slack', 'Zoom'])
        
        return f"OAG IdP: {event} - Application: {app}"
    
    def _generate_proxy_message(self) -> str:
        """Generate proxy log message."""
        proxy_events = [
            'Request proxied successfully',
            'Request blocked by policy',
            'Resource accessed',
            'Session timeout'
        ]
        
        event = random.choice(proxy_events)
        resource = random.choice(['/api/data', '/admin/panel', '/user/profile', '/reports'])
        
        return f"OAG Proxy: {event} - Resource: {resource}"
    
    def _generate_session_message(self) -> str:
        """Generate session log message."""
        session_events = [
            'Session created',
            'Session extended',
            'Session expired',
            'Session terminated'
        ]
        
        event = random.choice(session_events)
        session_id = f"sess_{random.randint(10000000000000000000, 99999999999999999999)}"
        
        return f"OAG Session: {event} - Session ID: {session_id}" 