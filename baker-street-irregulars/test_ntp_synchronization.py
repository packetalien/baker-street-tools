#!/usr/bin/env python3
"""
Test NTP Synchronization Component

Comprehensive testing of the NTP synchronization functionality
for coordinated traffic generation.

Author: Baker Street Labs Development Team
Version: 1.0.0
"""

import logging
import time
import sys
from datetime import datetime
from pathlib import Path

# Add current directory to path for imports
sys.path.insert(0, str(Path(__file__).parent))

from ntp_synchronizer import NTPConfig, TimeCoordinator, create_time_coordinator

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.StreamHandler(),
        logging.FileHandler('ntp_sync_test.log')
    ]
)
logger = logging.getLogger(__name__)

def test_ntp_config():
    """Test NTP configuration"""
    logger.info("=== Testing NTP Configuration ===")
    
    # Test default configuration
    config = NTPConfig()
    logger.info(f"Default primary server: {config.primary_server}")
    logger.info(f"Secondary servers: {config.secondary_servers}")
    logger.info(f"Sync interval: {config.sync_interval}s")
    logger.info(f"Timeout: {config.timeout}s")
    logger.info(f"Drift threshold: {config.drift_threshold}s")
    
    # Test custom configuration
    custom_config = NTPConfig(
        primary_server="time.google.com",
        sync_interval=60,
        timeout=3,
        drift_threshold=0.5
    )
    logger.info(f"Custom primary server: {custom_config.primary_server}")
    logger.info(f"Custom sync interval: {custom_config.sync_interval}s")
    
    return True

def test_time_coordinator():
    """Test time coordinator functionality"""
    logger.info("=== Testing Time Coordinator ===")
    
    # Create time coordinator
    coordinator = create_time_coordinator()
    
    # Register components
    components = ["lestrade", "baker_street_irregulars", "elastic_stack"]
    for component in components:
        coordinator.register_component(component)
    
    # Test coordinated time
    logger.info("Testing coordinated time across components:")
    for i in range(3):
        times = {}
        for component in components:
            times[component] = coordinator.get_coordinated_timestamp(component)
        
        logger.info(f"Iteration {i+1}:")
        for component, timestamp in times.items():
            logger.info(f"  {component}: {timestamp}")
        
        # Check if times are synchronized
        timestamps = list(times.values())
        if len(set(timestamps)) == 1:
            logger.info("  [SUCCESS] All timestamps synchronized")
        else:
            logger.warning("  [WARNING] Timestamps not synchronized")
        
        time.sleep(1)
    
    # Get coordination status
    status = coordinator.get_coordination_status()
    logger.info("Coordination status:")
    logger.info(f"  Overall healthy: {status['overall_healthy']}")
    logger.info(f"  Component count: {status['component_count']}")
    logger.info(f"  NTP synchronized: {status['ntp_status']['is_synchronized']}")
    logger.info(f"  Sync quality: {status['ntp_status']['sync_quality']}")
    
    # Stop synchronization
    coordinator.stop_synchronization()
    
    return True

def test_ntp_sync_accuracy():
    """Test NTP synchronization accuracy"""
    logger.info("=== Testing NTP Sync Accuracy ===")
    
    # Create coordinator with short sync interval for testing
    config = NTPConfig(sync_interval=10, timeout=3)
    coordinator = create_time_coordinator(config)
    
    # Wait for initial sync
    logger.info("Waiting for initial NTP synchronization...")
    time.sleep(5)
    
    # Test accuracy over time
    logger.info("Testing accuracy over 30 seconds:")
    start_time = time.time()
    samples = []
    
    for i in range(10):
        # Get coordinated time
        sync_time = coordinator.get_coordinated_time("test_component")
        local_time = datetime.now()
        
        # Calculate difference
        time_diff = abs((sync_time - local_time).total_seconds())
        samples.append(time_diff)
        
        logger.info(f"Sample {i+1}:")
        logger.info(f"  Local time: {local_time}")
        logger.info(f"  Sync time: {sync_time}")
        logger.info(f"  Difference: {time_diff:.3f}s")
        
        time.sleep(3)
    
    # Calculate statistics
    avg_diff = sum(samples) / len(samples)
    max_diff = max(samples)
    min_diff = min(samples)
    
    logger.info("Accuracy statistics:")
    logger.info(f"  Average difference: {avg_diff:.3f}s")
    logger.info(f"  Maximum difference: {max_diff:.3f}s")
    logger.info(f"  Minimum difference: {min_diff:.3f}s")
    
    # Evaluate accuracy
    if avg_diff < 1.0:
        logger.info("  [SUCCESS] Excellent accuracy (< 1s average)")
    elif avg_diff < 5.0:
        logger.info("  [GOOD] Good accuracy (< 5s average)")
    else:
        logger.warning("  [WARNING] Poor accuracy (> 5s average)")
    
    coordinator.stop_synchronization()
    return True

def test_multi_component_sync():
    """Test synchronization across multiple components"""
    logger.info("=== Testing Multi-Component Synchronization ===")
    
    # Create coordinator
    coordinator = create_time_coordinator()
    
    # Register multiple components
    components = [
        "lestrade_web_traffic",
        "baker_street_syslog",
        "elastic_logstash",
        "kibana_dashboard",
        "filebeat_collector"
    ]
    
    for component in components:
        coordinator.register_component(component)
    
    # Simulate coordinated event generation
    logger.info("Simulating coordinated event generation:")
    
    for event_id in range(5):
        logger.info(f"Event {event_id + 1}:")
        
        # Generate events with coordinated timestamps
        events = []
        for component in components:
            timestamp = coordinator.get_coordinated_timestamp(component)
            events.append({
                "component": component,
                "timestamp": timestamp,
                "event_id": event_id + 1
            })
        
        # Log events
        for event in events:
            logger.info(f"  {event['component']}: {event['timestamp']}")
        
        # Check synchronization
        timestamps = [event['timestamp'] for event in events]
        if len(set(timestamps)) == 1:
            logger.info("  [SUCCESS] All events synchronized")
        else:
            logger.warning("  [WARNING] Events not synchronized")
        
        time.sleep(2)
    
    # Get final status
    status = coordinator.get_coordination_status()
    logger.info("Final coordination status:")
    logger.info(f"  Components registered: {status['component_count']}")
    logger.info(f"  NTP healthy: {status['overall_healthy']}")
    logger.info(f"  Sync quality: {status['ntp_status']['sync_quality']}")
    
    coordinator.stop_synchronization()
    return True

def test_error_handling():
    """Test error handling in NTP synchronization"""
    logger.info("=== Testing Error Handling ===")
    
    # Create coordinator with invalid server
    config = NTPConfig(
        primary_server="invalid.ntp.server",
        secondary_servers=["also.invalid"],
        sync_interval=5,
        timeout=1
    )
    
    coordinator = create_time_coordinator(config)
    
    # Test behavior with invalid servers
    logger.info("Testing with invalid NTP servers:")
    
    for i in range(3):
        try:
            time_coord = coordinator.get_coordinated_time("test_component")
            logger.info(f"  Iteration {i+1}: Got time {time_coord}")
        except Exception as e:
            logger.error(f"  Iteration {i+1}: Error {e}")
        
        time.sleep(2)
    
    # Check status
    status = coordinator.get_coordination_status()
    logger.info(f"Status with invalid servers: {status['ntp_status']['is_synchronized']}")
    
    coordinator.stop_synchronization()
    return True

def main():
    """Main test function"""
    logger.info("Baker Street NTP Synchronization Test")
    logger.info("=====================================")
    
    tests = [
        ("NTP Configuration", test_ntp_config),
        ("Time Coordinator", test_time_coordinator),
        ("NTP Sync Accuracy", test_ntp_sync_accuracy),
        ("Multi-Component Sync", test_multi_component_sync),
        ("Error Handling", test_error_handling)
    ]
    
    results = []
    
    for test_name, test_func in tests:
        logger.info(f"\n{'='*50}")
        logger.info(f"Running: {test_name}")
        logger.info(f"{'='*50}")
        
        try:
            result = test_func()
            results.append((test_name, result))
            logger.info(f"[SUCCESS] {test_name} completed")
        except Exception as e:
            logger.error(f"[FAILED] {test_name} failed: {e}")
            results.append((test_name, False))
    
    # Summary
    logger.info(f"\n{'='*50}")
    logger.info("Test Summary")
    logger.info(f"{'='*50}")
    
    passed = sum(1 for _, result in results if result)
    total = len(results)
    
    for test_name, result in results:
        status = "PASSED" if result else "FAILED"
        logger.info(f"  {test_name}: {status}")
    
    logger.info(f"\nOverall: {passed}/{total} tests passed")
    
    if passed == total:
        logger.info("[SUCCESS] All NTP synchronization tests passed")
        return 0
    else:
        logger.error(f"[FAILED] {total - passed} tests failed")
        return 1

if __name__ == "__main__":
    sys.exit(main()) 