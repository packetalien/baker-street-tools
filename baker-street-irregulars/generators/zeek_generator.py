#!/usr/bin/env python3
"""
Zeek Generator for Baker Street Irregulars

Generates realistic Zeek (formerly Bro) network security monitoring logs in various
formats including conn.log, http.log, dns.log, ssl.log, and files.log.

Zeek Log Format (TSV with headers):
#fields	ts	uid	id.orig_h	id.orig_p	id.resp_h	id.resp_p	proto	service	duration	orig_bytes	resp_bytes	conn_state	local_orig	local_resp	missed_bytes	history	orig_pkts	orig_ip_bytes	resp_pkts	resp_ip_bytes	tunnel_parents
"""

import random
import time
import logging
from datetime import datetime, timezone
from typing import Dict, List, Tuple, Any
from generators.base_generator import BaseGenerator


class ZeekGenerator(BaseGenerator):
    """Generates Zeek network security monitoring logs."""

    def __init__(self, data_loader, args):
        """Initialize the Zeek generator."""
        super().__init__(data_loader, args)
        self.app_name = "zeek"
        self.logger = logging.getLogger(__name__)
        self.logger.debug("ZeekGenerator: Initializing Zeek generator")
        self._load_zeek_data()
        self.logger.debug("ZeekGenerator: Zeek data loaded successfully")

    def _load_zeek_data(self) -> None:
        """Load Zeek-specific data and configurations."""
        self.logger.debug("ZeekGenerator: Loading Zeek-specific data")
        
        # Zeek log types and their field definitions
        self.log_types = {
            "conn": {
                "fields": ["ts", "uid", "id.orig_h", "id.orig_p", "id.resp_h", "id.resp_p", 
                          "proto", "service", "duration", "orig_bytes", "resp_bytes", 
                          "conn_state", "local_orig", "local_resp", "missed_bytes", 
                          "history", "orig_pkts", "orig_ip_bytes", "resp_pkts", "resp_ip_bytes", "tunnel_parents"],
                "types": ["time", "string", "addr", "port", "addr", "port", "enum", "string", 
                         "interval", "count", "count", "string", "bool", "bool", "count", 
                         "string", "count", "count", "count", "count", "set[string]"]
            },
            "http": {
                "fields": ["ts", "uid", "id.orig_h", "id.orig_p", "id.resp_h", "id.resp_p", 
                          "trans_depth", "method", "host", "uri", "referrer", "version", 
                          "user_agent", "request_body_len", "response_body_len", "status_code", 
                          "status_msg", "info_code", "info_msg", "tags", "username", "password", 
                          "proxied", "orig_fuids", "orig_filenames", "orig_mime_types", 
                          "resp_fuids", "resp_filenames", "resp_mime_types"],
                "types": ["time", "string", "addr", "port", "addr", "port", "count", "string", 
                         "string", "string", "string", "string", "string", "count", "count", 
                         "count", "string", "count", "string", "set[string]", "string", "string", 
                         "set[string]", "vector[string]", "vector[string]", "vector[string]", 
                         "vector[string]", "vector[string]", "vector[string]"]
            },
            "dns": {
                "fields": ["ts", "uid", "id.orig_h", "id.orig_p", "id.resp_h", "id.resp_p", 
                          "proto", "trans_id", "rtt", "query", "qclass", "qtype_name", "qtype", 
                          "rcode", "rcode_name", "AA", "TC", "RD", "RA", "Z", "answers", "TTLs", "rejected"],
                "types": ["time", "string", "addr", "port", "addr", "port", "enum", "count", 
                         "interval", "string", "count", "string", "count", "count", "string", 
                         "bool", "bool", "bool", "bool", "count", "vector[string]", "vector[interval]", "bool"]
            },
            "ssl": {
                "fields": ["ts", "uid", "id.orig_h", "id.orig_p", "id.resp_h", "id.resp_p", 
                          "version", "cipher", "curve", "server_name", "resumed", "last_alert", 
                          "next_protocol", "established", "cert_chain_fuids", "client_cert_chain_fuids", 
                          "subject", "issuer", "client_subject", "client_issuer", "validation_status"],
                "types": ["time", "string", "addr", "port", "addr", "port", "string", "string", 
                         "string", "string", "bool", "string", "string", "bool", "vector[string]", 
                         "vector[string]", "string", "string", "string", "string", "string"]
            },
            "files": {
                "fields": ["ts", "fuid", "tx_hosts", "rx_hosts", "conn_uids", "source", "depth", 
                          "analyzers", "mime_type", "filename", "duration", "local_orig", "is_orig", 
                          "seen_bytes", "total_bytes", "missing_bytes", "overflow_bytes", "timedout", 
                          "parent_fuid", "md5", "sha1", "sha256", "extracted", "extracted_cutoff", 
                          "extracted_size", "reassembled", "reassembled_at", "reassembled_from"],
                "types": ["time", "string", "set[addr]", "set[addr]", "set[string]", "string", "count", 
                         "set[string]", "string", "string", "interval", "bool", "bool", "count", 
                         "count", "count", "count", "bool", "string", "string", "string", "string", 
                         "string", "bool", "count", "bool", "time", "vector[string]"]
            }
        }

        # Common protocols
        self.protocols = ["tcp", "udp", "icmp"]

        # Common services
        self.services = {
            "tcp": ["http", "https", "ssh", "ftp", "smtp", "pop3", "imap", "dns", "dhcp", "ntp", "telnet"],
            "udp": ["dns", "dhcp", "ntp", "snmp", "tftp", "syslog"],
            "icmp": ["icmp"]
        }

        # Connection states
        self.conn_states = ["S0", "S1", "SF", "REJ", "S2", "S3", "RSTO", "RSTR", "RSTOS0", "RSTRH", "SH", "SHR", "OTH"]

        # HTTP methods
        self.http_methods = ["GET", "POST", "PUT", "DELETE", "HEAD", "OPTIONS", "PATCH", "TRACE", "CONNECT"]

        # HTTP status codes and messages
        self.http_status = {
            200: "OK", 201: "Created", 301: "Moved Permanently", 302: "Found", 304: "Not Modified",
            400: "Bad Request", 401: "Unauthorized", 403: "Forbidden", 404: "Not Found", 500: "Internal Server Error",
            502: "Bad Gateway", 503: "Service Unavailable"
        }

        # DNS query types
        self.dns_qtypes = {
            "A": 1, "AAAA": 28, "CNAME": 5, "MX": 15, "NS": 2, "PTR": 12, "SOA": 6, "TXT": 16,
            "SRV": 33, "NAPTR": 35, "CAA": 257
        }

        # SSL/TLS versions
        self.ssl_versions = ["TLSv10", "TLSv11", "TLSv12", "TLSv13", "SSLv2", "SSLv3"]

        # SSL ciphers
        self.ssl_ciphers = [
            "TLS_ECDHE_RSA_WITH_AES_256_GCM_SHA384",
            "TLS_ECDHE_RSA_WITH_AES_128_GCM_SHA256",
            "TLS_ECDHE_RSA_WITH_AES_256_CBC_SHA384",
            "TLS_ECDHE_RSA_WITH_AES_128_CBC_SHA256",
            "TLS_RSA_WITH_AES_256_GCM_SHA384",
            "TLS_RSA_WITH_AES_128_GCM_SHA256"
        ]

        # MIME types
        self.mime_types = [
            "text/html", "text/plain", "application/json", "application/xml", "image/jpeg",
            "image/png", "image/gif", "application/pdf", "application/zip", "application/octet-stream"
        ]

        # File extensions
        self.file_extensions = [".html", ".txt", ".json", ".xml", ".jpg", ".png", ".gif", ".pdf", ".zip", ".exe", ".dll"]

        # Common hostnames
        self.hostnames = [
            "www.google.com", "www.facebook.com", "www.amazon.com", "www.microsoft.com",
            "www.github.com", "www.stackoverflow.com", "www.reddit.com", "www.wikipedia.org",
            "www.youtube.com", "www.twitter.com", "www.linkedin.com", "www.netflix.com"
        ]

        # Common URIs
        self.uris = [
            "/", "/index.html", "/api/v1/users", "/login", "/logout", "/search", "/profile",
            "/admin", "/dashboard", "/api/data", "/download", "/upload", "/status"
        ]

        # User agents
        self.user_agents = [
            "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36",
            "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36",
            "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36",
            "Mozilla/5.0 (iPhone; CPU iPhone OS 14_7_1 like Mac OS X) AppleWebKit/605.1.15",
            "Mozilla/5.0 (Android 11; Mobile; rv:68.0) Gecko/68.0 Firefox/88.0"
        ]
        
        self.logger.debug("ZeekGenerator: Data loading completed")

    def _generate_uid(self) -> str:
        """Generate a unique connection ID."""
        uid = f"C{random.randint(1000000000, 9999999999)}"
        self.logger.debug(f"ZeekGenerator: Generated UID: {uid}")
        return uid

    def _generate_fuid(self) -> str:
        """Generate a unique file ID."""
        fuid = f"F{random.randint(1000000000, 9999999999)}"
        self.logger.debug(f"ZeekGenerator: Generated FUID: {fuid}")
        return fuid

    def _generate_timestamp_zeek(self) -> str:
        """Generate Zeek timestamp format."""
        now = datetime.now(timezone.utc)
        timestamp = str(now.timestamp())
        self.logger.debug(f"ZeekGenerator: Generated timestamp: {timestamp}")
        return timestamp

    def _generate_protocol(self) -> str:
        """Generate a protocol."""
        protocol = random.choice(self.protocols)
        self.logger.debug(f"ZeekGenerator: Generated protocol: {protocol}")
        return protocol

    def _generate_service(self, protocol: str) -> str:
        """Generate a service based on protocol."""
        if protocol in self.services:
            service = random.choice(self.services[protocol])
        else:
            service = "-"
        self.logger.debug(f"ZeekGenerator: Generated service: {service} for protocol: {protocol}")
        return service

    def _generate_conn_state(self) -> str:
        """Generate a connection state."""
        conn_state = random.choice(self.conn_states)
        self.logger.debug(f"ZeekGenerator: Generated conn_state: {conn_state}")
        return conn_state

    def _generate_duration(self) -> str:
        """Generate connection duration."""
        duration = random.uniform(0.1, 300.0)  # 0.1 to 300 seconds
        duration_str = str(duration)
        self.logger.debug(f"ZeekGenerator: Generated duration: {duration_str}")
        return duration_str

    def _generate_bytes(self) -> str:
        """Generate byte count."""
        bytes_count = str(random.randint(0, 1000000))
        self.logger.debug(f"ZeekGenerator: Generated bytes: {bytes_count}")
        return bytes_count

    def _generate_packets(self) -> str:
        """Generate packet count."""
        packets = str(random.randint(1, 1000))
        self.logger.debug(f"ZeekGenerator: Generated packets: {packets}")
        return packets

    def _generate_http_method(self) -> str:
        """Generate HTTP method."""
        method = random.choice(self.http_methods)
        self.logger.debug(f"ZeekGenerator: Generated HTTP method: {method}")
        return method

    def _generate_host(self) -> str:
        """Generate hostname."""
        host = random.choice(self.hostnames)
        self.logger.debug(f"ZeekGenerator: Generated host: {host}")
        return host

    def _generate_uri(self) -> str:
        """Generate URI."""
        uri = random.choice(self.uris)
        self.logger.debug(f"ZeekGenerator: Generated URI: {uri}")
        return uri

    def _generate_user_agent(self) -> str:
        """Generate user agent."""
        user_agent = random.choice(self.user_agents)
        self.logger.debug(f"ZeekGenerator: Generated user agent: {user_agent}")
        return user_agent

    def _generate_status_code(self) -> Tuple[str, str]:
        """Generate HTTP status code and message."""
        status_code = random.choice(list(self.http_status.keys()))
        status_msg = self.http_status[status_code]
        self.logger.debug(f"ZeekGenerator: Generated status code: {status_code}, message: {status_msg}")
        return str(status_code), status_msg

    def _generate_dns_query(self) -> str:
        """Generate DNS query."""
        query_types = list(self.dns_qtypes.keys())
        query_type = random.choice(query_types)
        domain = random.choice(self.hostnames)
        query = f"{domain}"
        self.logger.debug(f"ZeekGenerator: Generated DNS query: {query}")
        return query

    def _generate_dns_qtype(self) -> Tuple[str, str]:
        """Generate DNS query type."""
        qtype_name = random.choice(list(self.dns_qtypes.keys()))
        qtype = str(self.dns_qtypes[qtype_name])
        self.logger.debug(f"ZeekGenerator: Generated DNS qtype: {qtype_name} ({qtype})")
        return qtype_name, qtype

    def _generate_ssl_version(self) -> str:
        """Generate SSL/TLS version."""
        version = random.choice(self.ssl_versions)
        self.logger.debug(f"ZeekGenerator: Generated SSL version: {version}")
        return version

    def _generate_ssl_cipher(self) -> str:
        """Generate SSL cipher."""
        cipher = random.choice(self.ssl_ciphers)
        self.logger.debug(f"ZeekGenerator: Generated SSL cipher: {cipher}")
        return cipher

    def _generate_mime_type(self) -> str:
        """Generate MIME type."""
        mime_type = random.choice(self.mime_types)
        self.logger.debug(f"ZeekGenerator: Generated MIME type: {mime_type}")
        return mime_type

    def _generate_filename(self) -> str:
        """Generate filename."""
        base_name = f"file_{random.randint(1, 1000)}"
        extension = random.choice(self.file_extensions)
        filename = f"{base_name}{extension}"
        self.logger.debug(f"ZeekGenerator: Generated filename: {filename}")
        return filename

    def _generate_hash(self, algorithm: str) -> str:
        """Generate hash value."""
        if algorithm == "md5":
            hash_value = f"{random.randint(10000000000000000000000000000000, 99999999999999999999999999999999):032x}"
        elif algorithm == "sha1":
            hash_value = f"{random.randint(1000000000000000000000000000000000000000, 9999999999999999999999999999999999999999):040x}"
        elif algorithm == "sha256":
            hash_value = f"{random.randint(1000000000000000000000000000000000000000000000000000000000000000, 9999999999999999999999999999999999999999999999999999999999999999):064x}"
        else:
            hash_value = "-"
        self.logger.debug(f"ZeekGenerator: Generated {algorithm} hash: {hash_value}")
        return hash_value

    def generate_conn_log(self) -> str:
        """Generate a conn.log entry."""
        self.logger.debug("ZeekGenerator: Starting conn.log generation")
        
        ts = self._generate_timestamp_zeek()
        uid = self._generate_uid()
        orig_h = self._generate_ip()
        orig_p = str(self._generate_port())
        resp_h = self._generate_ip()
        resp_p = str(self._generate_port())
        proto = self._generate_protocol()
        service = self._generate_service(proto)
        duration = self._generate_duration()
        orig_bytes = self._generate_bytes()
        resp_bytes = self._generate_bytes()
        conn_state = self._generate_conn_state()
        local_orig = "T" if random.random() < 0.7 else "F"
        local_resp = "T" if random.random() < 0.3 else "F"
        missed_bytes = "0"
        history = random.choice(["S", "SA", "SRA", "SR", "S", "A", "R", "F", "FRA", "FA"])
        orig_pkts = self._generate_packets()
        orig_ip_bytes = str(int(orig_pkts) * random.randint(40, 1500))
        resp_pkts = self._generate_packets()
        resp_ip_bytes = str(int(resp_pkts) * random.randint(40, 1500))
        tunnel_parents = "-"

        fields = [ts, uid, orig_h, orig_p, resp_h, resp_p, proto, service, duration,
                 orig_bytes, resp_bytes, conn_state, local_orig, local_resp, missed_bytes,
                 history, orig_pkts, orig_ip_bytes, resp_pkts, resp_ip_bytes, tunnel_parents]

        result = "\t".join(fields)
        self.logger.debug(f"ZeekGenerator: Generated conn.log entry: {result}")
        return result

    def generate_conn_log_header(self) -> str:
        """Generate conn.log header."""
        fields = ["ts", "uid", "id.orig_h", "id.orig_p", "id.resp_h", "id.resp_p", 
                 "proto", "service", "duration", "orig_bytes", "resp_bytes", 
                 "conn_state", "local_orig", "local_resp", "missed_bytes", 
                 "history", "orig_pkts", "orig_ip_bytes", "resp_pkts", "resp_ip_bytes", "tunnel_parents"]
        return "#fields\t" + "\t".join(fields)

    def generate_http_log(self) -> str:
        """Generate an http.log entry."""
        self.logger.debug("ZeekGenerator: Starting http.log generation")
        
        ts = self._generate_timestamp_zeek()
        uid = self._generate_uid()
        orig_h = self._generate_ip()
        orig_p = str(self._generate_port())
        resp_h = self._generate_ip()
        resp_p = str(self._generate_port())
        trans_depth = str(random.randint(1, 5))
        method = self._generate_http_method()
        host = self._generate_host()
        uri = self._generate_uri()
        referrer = "-"
        version = "1.1"
        user_agent = self._generate_user_agent()
        request_body_len = self._generate_bytes()
        response_body_len = self._generate_bytes()
        status_code, status_msg = self._generate_status_code()
        info_code = "-"
        info_msg = "-"
        tags = "-"
        username = "-"
        password = "-"
        proxied = "-"
        orig_fuids = "-"
        orig_filenames = "-"
        orig_mime_types = "-"
        resp_fuids = "-"
        resp_filenames = "-"
        resp_mime_types = "-"

        fields = [ts, uid, orig_h, orig_p, resp_h, resp_p, trans_depth, method, host, uri,
                 referrer, version, user_agent, request_body_len, response_body_len, status_code,
                 status_msg, info_code, info_msg, tags, username, password, proxied, orig_fuids,
                 orig_filenames, orig_mime_types, resp_fuids, resp_filenames, resp_mime_types]

        result = "\t".join(fields)
        self.logger.debug(f"ZeekGenerator: Generated http.log entry: {result}")
        return result

    def generate_dns_log(self) -> str:
        """Generate a dns.log entry."""
        self.logger.debug("ZeekGenerator: Starting dns.log generation")
        
        ts = self._generate_timestamp_zeek()
        uid = self._generate_uid()
        orig_h = self._generate_ip()
        orig_p = str(self._generate_port())
        resp_h = self._generate_ip()
        resp_p = str(self._generate_port())
        proto = random.choice(["udp", "tcp"])
        trans_id = str(random.randint(1, 65535))
        rtt = str(random.uniform(0.001, 1.0))
        query = self._generate_dns_query()
        qclass = "1"
        qtype_name, qtype = self._generate_dns_qtype()
        rcode = str(random.randint(0, 5))
        rcode_name = random.choice(["NOERROR", "FORMERR", "SERVFAIL", "NXDOMAIN", "NOTIMP", "REFUSED"])
        AA = "T" if random.random() < 0.8 else "F"
        TC = "F"
        RD = "T"
        RA = "T"
        Z = "0"
        answers = "-"
        TTLs = "-"
        rejected = "F"

        fields = [ts, uid, orig_h, orig_p, resp_h, resp_p, proto, trans_id, rtt, query,
                 qclass, qtype_name, qtype, rcode, rcode_name, AA, TC, RD, RA, Z, answers, TTLs, rejected]

        result = "\t".join(fields)
        self.logger.debug(f"ZeekGenerator: Generated dns.log entry: {result}")
        return result

    def generate_ssl_log(self) -> str:
        """Generate an ssl.log entry."""
        self.logger.debug("ZeekGenerator: Starting ssl.log generation")
        
        ts = self._generate_timestamp_zeek()
        uid = self._generate_uid()
        orig_h = self._generate_ip()
        orig_p = str(self._generate_port())
        resp_h = self._generate_ip()
        resp_p = str(self._generate_port())
        version = self._generate_ssl_version()
        cipher = self._generate_ssl_cipher()
        curve = "-"
        server_name = self._generate_host()
        resumed = "F"
        last_alert = "-"
        next_protocol = "-"
        established = "T"
        cert_chain_fuids = "-"
        client_cert_chain_fuids = "-"
        subject = f"CN={server_name}"
        issuer = f"CN=DigiCert Inc,O=DigiCert Inc,C=US"
        client_subject = "-"
        client_issuer = "-"
        validation_status = "ok"

        fields = [ts, uid, orig_h, orig_p, resp_h, resp_p, version, cipher, curve, server_name,
                 resumed, last_alert, next_protocol, established, cert_chain_fuids, client_cert_chain_fuids,
                 subject, issuer, client_subject, client_issuer, validation_status]

        result = "\t".join(fields)
        self.logger.debug(f"ZeekGenerator: Generated ssl.log entry: {result}")
        return result

    def generate_files_log(self) -> str:
        """Generate a files.log entry."""
        self.logger.debug("ZeekGenerator: Starting files.log generation")
        
        ts = self._generate_timestamp_zeek()
        fuid = self._generate_fuid()
        tx_hosts = f"{{{self._generate_ip()}}}"
        rx_hosts = f"{{{self._generate_ip()}}}"
        conn_uids = f"{{{self._generate_uid()}}}"
        source = random.choice(["HTTP", "FTP", "SMTP", "POP3", "IMAP"])
        depth = str(random.randint(0, 10))
        analyzers = "MD5,SHA1"
        mime_type = self._generate_mime_type()
        filename = self._generate_filename()
        duration = self._generate_duration()
        local_orig = "T" if random.random() < 0.7 else "F"
        is_orig = "T" if random.random() < 0.5 else "F"
        seen_bytes = self._generate_bytes()
        total_bytes = str(int(seen_bytes) + random.randint(0, 1000))
        missing_bytes = "0"
        overflow_bytes = "0"
        timedout = "F"
        parent_fuid = "-"
        md5 = self._generate_hash("md5")
        sha1 = self._generate_hash("sha1")
        sha256 = self._generate_hash("sha256")
        extracted = "-"
        extracted_cutoff = "F"
        extracted_size = "0"
        reassembled = "F"
        reassembled_at = "-"
        reassembled_from = "-"

        fields = [ts, fuid, tx_hosts, rx_hosts, conn_uids, source, depth, analyzers, mime_type,
                 filename, duration, local_orig, is_orig, seen_bytes, total_bytes, missing_bytes,
                 overflow_bytes, timedout, parent_fuid, md5, sha1, sha256, extracted, extracted_cutoff,
                 extracted_size, reassembled, reassembled_at, reassembled_from]

        result = "\t".join(fields)
        self.logger.debug(f"ZeekGenerator: Generated files.log entry: {result}")
        return result

    def generate_message(self) -> str:
        """Generate a single Zeek log entry."""
        self.logger.debug("ZeekGenerator: Starting message generation")
        
        # For Zeek, we should generate one log type consistently
        # Let's use conn.log as the default since it's the most common
        log_type = "conn"  # Fixed to conn.log for consistency
        self.logger.debug(f"ZeekGenerator: Using log type: {log_type}")
        
        if log_type == "conn":
            result = self.generate_conn_log()
        elif log_type == "http":
            result = self.generate_http_log()
        elif log_type == "dns":
            result = self.generate_dns_log()
        elif log_type == "ssl":
            result = self.generate_ssl_log()
        elif log_type == "files":
            result = self.generate_files_log()
        else:
            # Fallback to conn log
            self.logger.warning(f"ZeekGenerator: Unknown log type {log_type}, falling back to conn")
            result = self.generate_conn_log()
        
        self.logger.debug(f"ZeekGenerator: Final generated message length: {len(result)}")
        return result

    def _generate_ip(self) -> str:
        """Generate a realistic IP address."""
        # 70% chance for external IP, 30% for internal
        if random.random() < 0.7:
            # External IP ranges
            external_ranges = [
                ("192.168.1.0", "192.168.1.255"),
                ("10.0.0.0", "10.0.255.255"),
                ("172.16.0.0", "172.31.255.255"),
                ("203.0.113.0", "203.0.113.255"),  # TEST-NET-3
                ("198.51.100.0", "198.51.100.255"),  # TEST-NET-2
                ("233.252.0.0", "233.252.0.255")  # TEST-NET-1
            ]
            start_ip, end_ip = random.choice(external_ranges)
            ip = self._random_ip_in_range(start_ip, end_ip)
        else:
            # Internal IP ranges
            internal_ranges = [
                ("192.168.0.0", "192.168.255.255"),
                ("10.0.0.0", "10.255.255.255"),
                ("172.16.0.0", "172.31.255.255")
            ]
            start_ip, end_ip = random.choice(internal_ranges)
            ip = self._random_ip_in_range(start_ip, end_ip)
        
        self.logger.debug(f"ZeekGenerator: Generated IP: {ip}")
        return ip

    def _random_ip_in_range(self, start_ip: str, end_ip: str) -> str:
        """Generate a random IP within a given range."""
        # Simplified IP generation - in production, use proper IP range calculation
        parts = start_ip.split('.')
        ip = f"{parts[0]}.{parts[1]}.{random.randint(0, 255)}.{random.randint(1, 254)}"
        self.logger.debug(f"ZeekGenerator: Generated IP in range {start_ip}-{end_ip}: {ip}")
        return ip

    def _generate_port(self) -> int:
        """Generate a realistic port number."""
        # Common ports with higher probability
        common_ports = {
            "HTTP": [80, 8080, 8000],
            "HTTPS": [443, 8443],
            "FTP": [21, 20],
            "SSH": [22],
            "SMTP": [25, 587],
            "DNS": [53],
            "DHCP": [67, 68],
            "RDP": [3389],
            "MySQL": [3306],
            "PostgreSQL": [5432],
            "MongoDB": [27017]
        }
        
        # 60% chance for common port, 40% for random port
        if random.random() < 0.6:
            protocol = random.choice(list(common_ports.keys()))
            port = random.choice(common_ports[protocol])
        else:
            port = random.randint(1024, 65535)
        
        self.logger.debug(f"ZeekGenerator: Generated port: {port}")
        return port 