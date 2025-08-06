#!/usr/bin/env python3
"""
Baker Street Irregulars - NTP Synchronizer

Provides time synchronization across all traffic generation components
to ensure coordinated events with accurate timestamps.

Author: Baker Street Labs Development Team
Version: 1.0.0
"""

import logging
import socket
import struct
import time
from datetime import datetime, timedelta
from typing import Optional, Tuple, Dict, Any
from dataclasses import dataclass
import threading
import queue

logger = logging.getLogger(__name__)

@dataclass
class NTPConfig:
    """NTP configuration settings"""
    primary_server: str = "pool.ntp.org"
    secondary_servers: list = None
    sync_interval: int = 300  # seconds
    timeout: int = 5  # seconds
    max_retries: int = 3
    drift_threshold: float = 1.0  # seconds
    enabled: bool = True

    def __post_init__(self):
        if self.secondary_servers is None:
            self.secondary_servers = ["time.google.com", "time.windows.com", "time.apple.com"]

@dataclass
class TimeSyncState:
    """Time synchronization state"""
    last_sync: Optional[datetime] = None
    current_offset: float = 0.0
    drift_rate: float = 0.0
    sync_quality: str = "unknown"
    server_used: str = ""
    error_count: int = 0
    is_synchronized: bool = False

class NTPSynchronizer:
    """
    NTP time synchronization for coordinated traffic generation.
    
    Provides accurate time synchronization across multiple components
    to ensure realistic event correlation and timing.
    """
    
    def __init__(self, config: NTPConfig):
        """Initialize NTP synchronizer"""
        self.config = config
        self.state = TimeSyncState()
        self._sync_lock = threading.Lock()
        self._event_queue = queue.Queue()
        self._sync_thread = None
        self._running = False
        
        logger.info(f"Initialized NTP Synchronizer with primary server: {config.primary_server}")
        
    def start_sync_thread(self):
        """Start background synchronization thread"""
        if self._sync_thread is None or not self._sync_thread.is_alive():
            self._running = True
            self._sync_thread = threading.Thread(target=self._sync_loop, daemon=True)
            self._sync_thread.start()
            logger.info("Started NTP synchronization thread")
            
    def stop_sync_thread(self):
        """Stop background synchronization thread"""
        self._running = False
        if self._sync_thread and self._sync_thread.is_alive():
            self._sync_thread.join(timeout=5)
            logger.info("Stopped NTP synchronization thread")
    
    def _sync_loop(self):
        """Background synchronization loop"""
        while self._running:
            try:
                self.sync_time()
                time.sleep(self.config.sync_interval)
            except Exception as e:
                logger.error(f"NTP sync loop error: {e}")
                time.sleep(60)  # Wait before retry
    
    def sync_time(self) -> bool:
        """Synchronize time with NTP server"""
        with self._sync_lock:
            logger.debug("Starting NTP time synchronization")
            
            # Try primary server first
            if self._sync_with_server(self.config.primary_server):
                return True
            
            # Try secondary servers
            for server in self.config.secondary_servers:
                if self._sync_with_server(server):
                    return True
            
            logger.error("All NTP servers failed")
            self.state.error_count += 1
            return False
    
    def _sync_with_server(self, server: str) -> bool:
        """Synchronize with specific NTP server"""
        try:
            logger.debug(f"Attempting sync with {server}")
            
            # Create UDP socket
            sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
            sock.settimeout(self.config.timeout)
            
            # Connect to NTP server
            sock.connect((server, 123))
            
            # Send NTP request
            ntp_request = self._create_ntp_request()
            sock.send(ntp_request)
            
            # Receive response
            response = sock.recv(1024)
            sock.close()
            
            # Parse response
            offset, delay, quality = self._parse_ntp_response(response)
            
            # Update state
            self.state.current_offset = offset
            self.state.last_sync = datetime.now()
            self.state.server_used = server
            self.state.sync_quality = quality
            self.state.is_synchronized = True
            self.state.error_count = 0
            
            logger.info(f"NTP sync successful with {server}: offset={offset:.3f}s, quality={quality}")
            return True
            
        except Exception as e:
            logger.warning(f"NTP sync failed with {server}: {e}")
            return False
    
    def _create_ntp_request(self) -> bytes:
        """Create NTP request packet"""
        # NTP v3 request packet
        request = bytearray(48)
        request[0] = 0x1B  # LI=0, Version=3, Mode=3 (client)
        return bytes(request)
    
    def _parse_ntp_response(self, response: bytes) -> Tuple[float, float, str]:
        """Parse NTP response packet"""
        if len(response) < 48:
            raise ValueError("Invalid NTP response length")
        
        # Extract timestamps
        transmit_time = struct.unpack('!Q', response[40:48])[0]
        receive_time = struct.unpack('!Q', response[32:40])[0]
        originate_time = struct.unpack('!Q', response[24:32])[0]
        
        # Convert to seconds
        transmit_sec = (transmit_time >> 32) + (transmit_time & 0xFFFFFFFF) / 2**32
        receive_sec = (receive_time >> 32) + (receive_time & 0xFFFFFFFF) / 2**32
        originate_sec = (originate_time >> 32) + (originate_time & 0xFFFFFFFF) / 2**32
        
        # Calculate offset and delay
        delay = (transmit_sec - originate_sec) - (receive_sec - originate_sec)
        offset = ((receive_sec - originate_sec) + (transmit_sec - originate_sec)) / 2
        
        # Determine quality
        if abs(offset) < 0.1:
            quality = "excellent"
        elif abs(offset) < 1.0:
            quality = "good"
        elif abs(offset) < 5.0:
            quality = "fair"
        else:
            quality = "poor"
        
        return offset, delay, quality
    
    def get_synchronized_time(self) -> datetime:
        """Get current time with NTP offset applied"""
        with self._sync_lock:
            if not self.state.is_synchronized:
                logger.warning("NTP not synchronized, using local time")
                return datetime.now()
            
            current_time = datetime.now()
            adjusted_time = current_time + timedelta(seconds=self.state.current_offset)
            return adjusted_time
    
    def get_timestamp(self) -> str:
        """Get synchronized timestamp string"""
        sync_time = self.get_synchronized_time()
        return sync_time.strftime("%Y-%m-%dT%H:%M:%S.%fZ")
    
    def get_unix_timestamp(self) -> float:
        """Get synchronized Unix timestamp"""
        sync_time = self.get_synchronized_time()
        return sync_time.timestamp()
    
    def is_sync_healthy(self) -> bool:
        """Check if synchronization is healthy"""
        if not self.state.is_synchronized:
            return False
        
        if self.state.last_sync is None:
            return False
        
        # Check if sync is recent
        time_since_sync = (datetime.now() - self.state.last_sync).total_seconds()
        if time_since_sync > self.config.sync_interval * 2:
            logger.warning("NTP sync is stale")
            return False
        
        # Check offset threshold
        if abs(self.state.current_offset) > self.config.drift_threshold:
            logger.warning(f"NTP offset too large: {self.state.current_offset:.3f}s")
            return False
        
        return True
    
    def get_sync_status(self) -> Dict[str, Any]:
        """Get synchronization status"""
        return {
            "is_synchronized": self.state.is_synchronized,
            "is_healthy": self.is_sync_healthy(),
            "last_sync": self.state.last_sync.isoformat() if self.state.last_sync else None,
            "current_offset": self.state.current_offset,
            "server_used": self.state.server_used,
            "sync_quality": self.state.sync_quality,
            "error_count": self.state.error_count,
            "synchronized_time": self.get_synchronized_time().isoformat()
        }

class TimeCoordinator:
    """
    Coordinates time across multiple traffic generation components.
    
    Ensures all components use synchronized time for realistic
    event correlation and timing.
    """
    
    def __init__(self, ntp_config: NTPConfig):
        """Initialize time coordinator"""
        self.ntp_sync = NTPSynchronizer(ntp_config)
        self._component_times = {}
        self._time_lock = threading.Lock()
        
        logger.info("Initialized Time Coordinator")
    
    def register_component(self, component_name: str):
        """Register a component for time coordination"""
        with self._time_lock:
            self._component_times[component_name] = {
                "last_sync": None,
                "offset": 0.0,
                "sync_count": 0
            }
            logger.info(f"Registered component: {component_name}")
    
    def get_coordinated_time(self, component_name: str) -> datetime:
        """Get coordinated time for a specific component"""
        sync_time = self.ntp_sync.get_synchronized_time()
        
        with self._time_lock:
            if component_name in self._component_times:
                self._component_times[component_name]["last_sync"] = sync_time
                self._component_times[component_name]["sync_count"] += 1
        
        return sync_time
    
    def get_coordinated_timestamp(self, component_name: str) -> str:
        """Get coordinated timestamp for a component"""
        return self.get_coordinated_time(component_name).strftime("%Y-%m-%dT%H:%M:%S.%fZ")
    
    def get_coordinated_unix_timestamp(self, component_name: str) -> float:
        """Get coordinated Unix timestamp for a component"""
        return self.get_coordinated_time(component_name).timestamp()
    
    def start_synchronization(self):
        """Start NTP synchronization"""
        self.ntp_sync.start_sync_thread()
        logger.info("Started time synchronization")
    
    def stop_synchronization(self):
        """Stop NTP synchronization"""
        self.ntp_sync.stop_sync_thread()
        logger.info("Stopped time synchronization")
    
    def get_coordination_status(self) -> Dict[str, Any]:
        """Get time coordination status"""
        ntp_status = self.ntp_sync.get_sync_status()
        
        return {
            "ntp_status": ntp_status,
            "component_count": len(self._component_times),
            "components": self._component_times,
            "overall_healthy": ntp_status["is_healthy"]
        }

def create_time_coordinator(config: Optional[NTPConfig] = None) -> TimeCoordinator:
    """Create a time coordinator with default or custom configuration"""
    if config is None:
        config = NTPConfig()
    
    coordinator = TimeCoordinator(config)
    coordinator.start_synchronization()
    
    return coordinator

# Example usage and testing
if __name__ == "__main__":
    import logging
    
    # Setup logging
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(levelname)s - %(message)s'
    )
    
    # Create time coordinator
    coordinator = create_time_coordinator()
    
    # Register components
    coordinator.register_component("lestrade")
    coordinator.register_component("baker_street_irregulars")
    coordinator.register_component("elastic_stack")
    
    # Test coordinated time
    for i in range(5):
        lestrade_time = coordinator.get_coordinated_timestamp("lestrade")
        irregulars_time = coordinator.get_coordinated_timestamp("baker_street_irregulars")
        
        print(f"Lestrade time: {lestrade_time}")
        print(f"Irregulars time: {irregulars_time}")
        print(f"Status: {coordinator.get_coordination_status()}")
        print("-" * 50)
        
        time.sleep(2)
    
    # Stop synchronization
    coordinator.stop_synchronization() 