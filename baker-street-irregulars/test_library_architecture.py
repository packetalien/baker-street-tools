#!/usr/bin/env python3
"""
Test Library Architecture

Comprehensive testing of the Baker Street library architecture
and component management system.

Author: Baker Street Labs Development Team
Version: 1.0.0
"""

import logging
import sys
import time
from pathlib import Path

# Add current directory to path for imports
sys.path.insert(0, str(Path(__file__).parent))

from library_architecture import (
    BakerStreetLibrary, BakerStreetComponent, EventBus, 
    ConfigurationManager, DataManager, TrafficEvent
)
from ntp_synchronizer import create_time_coordinator

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.StreamHandler(),
        logging.FileHandler('library_architecture_test.log')
    ]
)
logger = logging.getLogger(__name__)

def test_event_bus():
    """Test event bus functionality"""
    logger.info("=== Testing Event Bus ===")
    
    # Create event bus
    event_bus = EventBus()
    
    # Test event history
    events_received = []
    
    def test_callback(event):
        events_received.append(event)
        logger.info(f"Received event: {event['type']} - {event['data']}")
    
    # Subscribe to events
    event_bus.subscribe("test_event", test_callback)
    event_bus.subscribe("traffic_event", test_callback)
    
    # Publish events
    event_bus.publish("test_event", {"message": "Hello World", "count": 1})
    event_bus.publish("traffic_event", {"source": "test", "type": "syslog"})
    event_bus.publish("test_event", {"message": "Goodbye", "count": 2})
    
    # Check results
    logger.info(f"Events received: {len(events_received)}")
    logger.info(f"Event history: {len(event_bus.get_event_history())}")
    
    # Test event filtering
    test_events = event_bus.get_event_history("test_event")
    logger.info(f"Test events: {len(test_events)}")
    
    return len(events_received) == 3

def test_configuration_manager():
    """Test configuration manager"""
    logger.info("=== Testing Configuration Manager ===")
    
    # Create configuration manager
    config_manager = ConfigurationManager()
    
    # Test configuration loading (mock)
    test_config = {
        "test_component": {
            "enabled": True,
            "interval": 60,
            "servers": ["server1", "server2"]
        }
    }
    
    # Simulate loading config
    config_manager._configs["test_component"] = test_config["test_component"]
    
    # Test getting config
    config = config_manager.get_config("test_component")
    logger.info(f"Loaded config: {config}")
    
    # Test config update
    config_manager.update_config("test_component", {"enabled": False})
    updated_config = config_manager.get_config("test_component")
    logger.info(f"Updated config: {updated_config}")
    
    return config is not None and updated_config["enabled"] == False

def test_data_manager():
    """Test data manager"""
    logger.info("=== Testing Data Manager ===")
    
    # Create data manager
    data_manager = DataManager()
    
    # Register test loader
    def test_loader(file_path):
        return {"test_data": "value", "count": 42}
    
    data_manager.register_loader("test", test_loader)
    
    # Test data loading
    try:
        data = data_manager.load_data("test", "test_file.json")
        logger.info(f"Loaded data: {data}")
        
        # Test caching
        cached_data = data_manager.get_cached_data("test", "test_file.json")
        logger.info(f"Cached data: {cached_data}")
        
        return data is not None and cached_data is not None
    except Exception as e:
        logger.error(f"Data loading test failed: {e}")
        return False

def test_component_lifecycle():
    """Test component lifecycle management"""
    logger.info("=== Testing Component Lifecycle ===")
    
    # Create a test component
    class TestComponent(BakerStreetComponent):
        def __init__(self, name: str):
            super().__init__(name)
            self._started = False
        
        def initialize(self) -> bool:
            self._initialized = True
            logger.info(f"Initialized {self.name}")
            return True
        
        def start(self) -> bool:
            if not self._initialized:
                return False
            self._started = True
            logger.info(f"Started {self.name}")
            return True
        
        def stop(self) -> bool:
            self._started = False
            logger.info(f"Stopped {self.name}")
            return True
        
        def get_status(self) -> dict:
            return {
                "name": self.name,
                "initialized": self._initialized,
                "started": self._started
            }
    
    # Test component
    component = TestComponent("test_component")
    
    # Test lifecycle
    if not component.initialize():
        logger.error("Component initialization failed")
        return False
    
    if not component.start():
        logger.error("Component start failed")
        return False
    
    status = component.get_status()
    logger.info(f"Component status: {status}")
    
    if not component.stop():
        logger.error("Component stop failed")
        return False
    
    return component.is_healthy()

def test_traffic_generators():
    """Test traffic generators"""
    logger.info("=== Testing Traffic Generators ===")
    
    # Create library
    library = BakerStreetLibrary()
    
    # Set up time coordinator
    time_coordinator = create_time_coordinator()
    library.set_time_coordinator(time_coordinator)
    
    # Create generators
    syslog_gen = library.create_syslog_generator("syslog_generator")
    web_gen = library.create_web_traffic_generator("web_generator")
    
    # Test initialization
    if not library.initialize_all():
        logger.error("Failed to initialize generators")
        return False
    
    # Test status
    status = library.get_library_status()
    logger.info(f"Library status: {status}")
    
    # Test event generation
    events = syslog_gen.generate_syslog("fortinet", 3)
    logger.info(f"Generated {len(events)} syslog events")
    
    # Test web session generation
    web_events = web_gen.generate_web_session("business_professional", 60)
    logger.info(f"Generated {len(web_events)} web events")
    
    # Stop library
    library.stop_all()
    
    return len(events) == 3 and len(web_events) >= 0

def test_orchestrator():
    """Test traffic orchestrator"""
    logger.info("=== Testing Traffic Orchestrator ===")
    
    # Create library
    library = BakerStreetLibrary()
    
    # Set up time coordinator
    time_coordinator = create_time_coordinator()
    library.set_time_coordinator(time_coordinator)
    
    # Create generators
    syslog_gen = library.create_syslog_generator("syslog_generator")
    web_gen = library.create_web_traffic_generator("web_generator")
    
    # Create orchestrator
    orchestrator = library.create_orchestrator()
    orchestrator.register_generator(syslog_gen)
    orchestrator.register_generator(web_gen)
    
    # Test orchestrator lifecycle
    if not orchestrator.initialize():
        logger.error("Orchestrator initialization failed")
        return False
    
    if not orchestrator.start():
        logger.error("Orchestrator start failed")
        return False
    
    # Test status
    status = orchestrator.get_status()
    logger.info(f"Orchestrator status: {status}")
    
    # Stop orchestrator
    if not orchestrator.stop():
        logger.error("Orchestrator stop failed")
        return False
    
    return status["generator_count"] == 2

def test_library_integration():
    """Test full library integration"""
    logger.info("=== Testing Library Integration ===")
    
    # Create library
    library = BakerStreetLibrary()
    
    # Set up time coordinator
    time_coordinator = create_time_coordinator()
    library.set_time_coordinator(time_coordinator)
    
    # Create components
    syslog_gen = library.create_syslog_generator("syslog_generator")
    web_gen = library.create_web_traffic_generator("web_generator")
    orchestrator = library.create_orchestrator()
    
    # Register generators with orchestrator
    orchestrator.register_generator(syslog_gen)
    orchestrator.register_generator(web_gen)
    
    # Test full lifecycle
    if not library.initialize_all():
        logger.error("Library initialization failed")
        return False
    
    if not library.start_all():
        logger.error("Library start failed")
        return False
    
    # Get status
    status = library.get_library_status()
    logger.info(f"Full library status: {status}")
    
    # Test event bus
    event_count = len(library.event_bus.get_event_history())
    logger.info(f"Event bus history: {event_count} events")
    
    # Stop library
    if not library.stop_all():
        logger.error("Library stop failed")
        return False
    
    return status["component_count"] >= 3

def main():
    """Main test function"""
    logger.info("Baker Street Library Architecture Test")
    logger.info("=====================================")
    
    tests = [
        ("Event Bus", test_event_bus),
        ("Configuration Manager", test_configuration_manager),
        ("Data Manager", test_data_manager),
        ("Component Lifecycle", test_component_lifecycle),
        ("Traffic Generators", test_traffic_generators),
        ("Orchestrator", test_orchestrator),
        ("Library Integration", test_library_integration)
    ]
    
    results = []
    
    for test_name, test_func in tests:
        logger.info(f"\n{'='*50}")
        logger.info(f"Running: {test_name}")
        logger.info(f"{'='*50}")
        
        try:
            result = test_func()
            results.append((test_name, result))
            if result:
                logger.info(f"[SUCCESS] {test_name} completed")
            else:
                logger.error(f"[FAILED] {test_name} failed")
        except Exception as e:
            logger.error(f"[FAILED] {test_name} failed with exception: {e}")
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
        logger.info("[SUCCESS] All library architecture tests passed")
        return 0
    else:
        logger.error(f"[FAILED] {total - passed} tests failed")
        return 1

if __name__ == "__main__":
    sys.exit(main()) 