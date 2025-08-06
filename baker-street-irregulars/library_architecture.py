#!/usr/bin/env python3
"""
Baker Street Irregulars - Library Architecture

Defines the modular library architecture for the Baker Street tools.
This provides a clean, extensible foundation for all components.

Author: Baker Street Labs Development Team
Version: 1.0.0
"""

import logging
from abc import ABC, abstractmethod
from typing import Dict, List, Optional, Any, Union
from dataclasses import dataclass, field
from datetime import datetime
from pathlib import Path
import json
import yaml

logger = logging.getLogger(__name__)

# ============================================================================
# Core Library Architecture
# ============================================================================

class BakerStreetComponent(ABC):
    """
    Abstract base class for all Baker Street components.
    
    Provides common functionality and interface for all components
    in the Baker Street ecosystem.
    """
    
    def __init__(self, name: str, config: Dict[str, Any] = None):
        """Initialize component"""
        self.name = name
        self.config = config or {}
        self._initialized = False
        self._logger = logging.getLogger(f"baker_street.{name}")
        
    @abstractmethod
    def initialize(self) -> bool:
        """Initialize the component"""
        pass
    
    @abstractmethod
    def start(self) -> bool:
        """Start the component"""
        pass
    
    @abstractmethod
    def stop(self) -> bool:
        """Stop the component"""
        pass
    
    @abstractmethod
    def get_status(self) -> Dict[str, Any]:
        """Get component status"""
        pass
    
    def is_healthy(self) -> bool:
        """Check if component is healthy"""
        return self._initialized

class EventBus:
    """
    Central event bus for inter-component communication.
    
    Provides publish/subscribe pattern for coordinated event handling
    across all Baker Street components.
    """
    
    def __init__(self):
        """Initialize event bus"""
        self._subscribers: Dict[str, List[callable]] = {}
        self._event_history: List[Dict[str, Any]] = []
        self._max_history = 1000
        
    def subscribe(self, event_type: str, callback: callable):
        """Subscribe to an event type"""
        if event_type not in self._subscribers:
            self._subscribers[event_type] = []
        self._subscribers[event_type].append(callback)
        logger.info(f"Subscribed {callback.__name__} to {event_type}")
    
    def unsubscribe(self, event_type: str, callback: callable):
        """Unsubscribe from an event type"""
        if event_type in self._subscribers:
            if callback in self._subscribers[event_type]:
                self._subscribers[event_type].remove(callback)
                logger.info(f"Unsubscribed {callback.__name__} from {event_type}")
    
    def publish(self, event_type: str, event_data: Dict[str, Any]):
        """Publish an event"""
        event = {
            "type": event_type,
            "data": event_data,
            "timestamp": datetime.now().isoformat(),
            "id": len(self._event_history) + 1
        }
        
        # Add to history
        self._event_history.append(event)
        if len(self._event_history) > self._max_history:
            self._event_history.pop(0)
        
        # Notify subscribers
        if event_type in self._subscribers:
            for callback in self._subscribers[event_type]:
                try:
                    callback(event)
                except Exception as e:
                    logger.error(f"Error in event callback {callback.__name__}: {e}")
        
        logger.debug(f"Published event {event_type}: {event_data}")
    
    def get_event_history(self, event_type: Optional[str] = None) -> List[Dict[str, Any]]:
        """Get event history"""
        if event_type:
            return [event for event in self._event_history if event["type"] == event_type]
        return self._event_history

class ConfigurationManager:
    """
    Central configuration management for all components.
    
    Provides unified configuration loading, validation, and management
    across the Baker Street ecosystem.
    """
    
    def __init__(self, config_path: Optional[Path] = None):
        """Initialize configuration manager"""
        self.config_path = config_path or Path("config")
        self._configs: Dict[str, Dict[str, Any]] = {}
        self._validators: Dict[str, callable] = {}
        
    def load_config(self, component_name: str, config_file: str) -> Dict[str, Any]:
        """Load configuration for a component"""
        config_file_path = self.config_path / config_file
        
        if config_file_path.suffix == ".json":
            with open(config_file_path, 'r') as f:
                config = json.load(f)
        elif config_file_path.suffix in [".yml", ".yaml"]:
            with open(config_file_path, 'r') as f:
                config = yaml.safe_load(f)
        else:
            raise ValueError(f"Unsupported config file format: {config_file_path.suffix}")
        
        # Validate configuration
        if component_name in self._validators:
            config = self._validators[component_name](config)
        
        self._configs[component_name] = config
        logger.info(f"Loaded config for {component_name}: {config_file}")
        return config
    
    def get_config(self, component_name: str) -> Dict[str, Any]:
        """Get configuration for a component"""
        return self._configs.get(component_name, {})
    
    def register_validator(self, component_name: str, validator: callable):
        """Register a configuration validator"""
        self._validators[component_name] = validator
        logger.info(f"Registered validator for {component_name}")
    
    def update_config(self, component_name: str, updates: Dict[str, Any]):
        """Update configuration for a component"""
        if component_name in self._configs:
            self._configs[component_name].update(updates)
            logger.info(f"Updated config for {component_name}")
        else:
            logger.warning(f"No existing config for {component_name}")

class DataManager:
    """
    Central data management for all components.
    
    Provides unified data loading, caching, and management
    across the Baker Street ecosystem.
    """
    
    def __init__(self, data_path: Optional[Path] = None):
        """Initialize data manager"""
        self.data_path = data_path or Path("data")
        self._data_cache: Dict[str, Any] = {}
        self._loaders: Dict[str, callable] = {}
        
    def register_loader(self, data_type: str, loader: callable):
        """Register a data loader"""
        self._loaders[data_type] = loader
        logger.info(f"Registered loader for {data_type}")
    
    def load_data(self, data_type: str, filename: str) -> Any:
        """Load data using registered loader"""
        cache_key = f"{data_type}:{filename}"
        
        if cache_key in self._data_cache:
            return self._data_cache[cache_key]
        
        if data_type not in self._loaders:
            raise ValueError(f"No loader registered for {data_type}")
        
        file_path = self.data_path / filename
        data = self._loaders[data_type](file_path)
        self._data_cache[cache_key] = data
        
        logger.info(f"Loaded {data_type} data: {filename}")
        return data
    
    def get_cached_data(self, data_type: str, filename: str) -> Optional[Any]:
        """Get cached data"""
        cache_key = f"{data_type}:{filename}"
        return self._data_cache.get(cache_key)
    
    def clear_cache(self, data_type: Optional[str] = None):
        """Clear data cache"""
        if data_type:
            keys_to_remove = [k for k in self._data_cache.keys() if k.startswith(f"{data_type}:")]
            for key in keys_to_remove:
                del self._data_cache[key]
            logger.info(f"Cleared cache for {data_type}")
        else:
            self._data_cache.clear()
            logger.info("Cleared all data cache")

# ============================================================================
# Traffic Generation Components
# ============================================================================

@dataclass
class TrafficEvent:
    """Represents a traffic event"""
    timestamp: datetime
    source: str
    event_type: str
    data: Dict[str, Any]
    metadata: Dict[str, Any] = field(default_factory=dict)

class TrafficGenerator(BakerStreetComponent):
    """
    Base class for all traffic generators.
    
    Provides common functionality for generating various types
    of traffic (syslog, web, network, etc.).
    """
    
    def __init__(self, name: str, config: Dict[str, Any] = None):
        """Initialize traffic generator"""
        super().__init__(name, config)
        self.event_bus = None
        self.data_manager = None
        self.time_coordinator = None
        self._generation_count = 0
        self._last_generation = None
    
    def set_dependencies(self, event_bus: EventBus, data_manager: DataManager, 
                        time_coordinator: Any):
        """Set component dependencies"""
        self.event_bus = event_bus
        self.data_manager = data_manager
        self.time_coordinator = time_coordinator
    
    def initialize(self) -> bool:
        """Initialize the traffic generator"""
        try:
            # Load configuration (with fallback)
            try:
                if hasattr(self.data_manager, 'get_config'):
                    config = self.data_manager.get_config(self.name)
                    self.config.update(config)
            except Exception as e:
                logger.warning(f"Could not load config for {self.name}: {e}")
            
            # Initialize specific generator
            self._initialize_generator()
            
            self._initialized = True
            logger.info(f"Initialized {self.name}")
            return True
        except Exception as e:
            logger.error(f"Failed to initialize {self.name}: {e}")
            return False
    
    def start(self) -> bool:
        """Start the traffic generator"""
        if not self._initialized:
            logger.error(f"Cannot start {self.name}: not initialized")
            return False
        
        try:
            self._start_generator()
            logger.info(f"Started {self.name}")
            return True
        except Exception as e:
            logger.error(f"Failed to start {self.name}: {e}")
            return False
    
    def stop(self) -> bool:
        """Stop the traffic generator"""
        try:
            self._stop_generator()
            logger.info(f"Stopped {self.name}")
            return True
        except Exception as e:
            logger.error(f"Failed to stop {self.name}: {e}")
            return False
    
    def generate_event(self, event_type: str, data: Dict[str, Any]) -> TrafficEvent:
        """Generate a traffic event"""
        if self.time_coordinator:
            timestamp = self.time_coordinator.get_coordinated_time(self.name)
        else:
            timestamp = datetime.now()
        
        event = TrafficEvent(
            timestamp=timestamp,
            source=self.name,
            event_type=event_type,
            data=data,
            metadata={
                "generation_count": self._generation_count,
                "component": self.name
            }
        )
        
        self._generation_count += 1
        self._last_generation = timestamp
        
        # Publish event
        if self.event_bus:
            self.event_bus.publish("traffic_event", {
                "source": self.name,
                "event_type": event_type,
                "data": data,
                "timestamp": timestamp.isoformat()
            })
        
        return event
    
    def get_status(self) -> Dict[str, Any]:
        """Get generator status"""
        return {
            "name": self.name,
            "initialized": self._initialized,
            "generation_count": self._generation_count,
            "last_generation": self._last_generation.isoformat() if self._last_generation else None,
            "config": self.config
        }
    
    @abstractmethod
    def _initialize_generator(self):
        """Initialize specific generator implementation"""
        pass
    
    @abstractmethod
    def _start_generator(self):
        """Start specific generator implementation"""
        pass
    
    @abstractmethod
    def _stop_generator(self):
        """Stop specific generator implementation"""
        pass

class SyslogGenerator(TrafficGenerator):
    """Syslog traffic generator"""
    
    def _initialize_generator(self):
        """Initialize syslog generator"""
        # Load vendor configurations (with fallback)
        try:
            self.vendors = self.data_manager.load_data("vendors", "vendor_config.json")
            logger.info(f"Loaded {len(self.vendors)} vendor configurations")
        except Exception as e:
            logger.warning(f"Could not load vendor config: {e}")
            self.vendors = {"fortinet": {}, "cisco": {}, "crowdstrike": {}}
            logger.info("Using default vendor configurations")
    
    def _start_generator(self):
        """Start syslog generation"""
        logger.info("Started syslog generation")
    
    def _stop_generator(self):
        """Stop syslog generation"""
        logger.info("Stopped syslog generation")
    
    def generate_syslog(self, vendor: str, count: int = 1) -> List[TrafficEvent]:
        """Generate syslog events for a vendor"""
        events = []
        for i in range(count):
            event = self.generate_event("syslog", {
                "vendor": vendor,
                "message": f"Test syslog message {i+1}",
                "severity": "info"
            })
            events.append(event)
        return events

class WebTrafficGenerator(TrafficGenerator):
    """Web traffic generator"""
    
    def _initialize_generator(self):
        """Initialize web traffic generator"""
        # Load user patterns and user agents (with fallback)
        try:
            self.user_patterns = self.data_manager.load_data("patterns", "user-patterns.json")
            self.user_agents = self.data_manager.load_data("agents", "user-agents.json")
            logger.info("Loaded web traffic patterns and user agents")
        except Exception as e:
            logger.warning(f"Could not load web traffic data: {e}")
            self.user_patterns = {"business_professional": {}}
            self.user_agents = {"chrome": {"windows": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"}}
            logger.info("Using default web traffic patterns")
    
    def _start_generator(self):
        """Start web traffic generation"""
        logger.info("Started web traffic generation")
    
    def _stop_generator(self):
        """Stop web traffic generation"""
        logger.info("Stopped web traffic generation")
    
    def generate_web_session(self, user_profile: str, session_duration: int = 300) -> List[TrafficEvent]:
        """Generate a web browsing session"""
        events = []
        # Implementation for web session generation
        return events

# ============================================================================
# Orchestration Components
# ============================================================================

class TrafficOrchestrator(BakerStreetComponent):
    """
    Orchestrates multiple traffic generators for coordinated simulation.
    
    Manages the coordination between different traffic generators
    to create realistic, correlated traffic patterns.
    """
    
    def __init__(self, config: Dict[str, Any] = None):
        """Initialize traffic orchestrator"""
        super().__init__("traffic_orchestrator", config)
        self.generators: Dict[str, TrafficGenerator] = {}
        self.event_bus = None
        self.time_coordinator = None
        self._orchestration_running = False
    
    def set_dependencies(self, event_bus: EventBus, time_coordinator: Any, data_manager: DataManager = None):
        """Set orchestrator dependencies"""
        self.event_bus = event_bus
        self.time_coordinator = time_coordinator
        self.data_manager = data_manager
    
    def register_generator(self, generator: TrafficGenerator):
        """Register a traffic generator"""
        self.generators[generator.name] = generator
        generator.set_dependencies(self.event_bus, self.data_manager, self.time_coordinator)
        logger.info(f"Registered generator: {generator.name}")
    
    def initialize(self) -> bool:
        """Initialize the orchestrator"""
        try:
            # Initialize all generators
            for generator in self.generators.values():
                if not generator.initialize():
                    logger.error(f"Failed to initialize generator: {generator.name}")
                    return False
            
            self._initialized = True
            logger.info("Initialized traffic orchestrator")
            return True
        except Exception as e:
            logger.error(f"Failed to initialize orchestrator: {e}")
            return False
    
    def start(self) -> bool:
        """Start the orchestrator"""
        if not self._initialized:
            logger.error("Cannot start orchestrator: not initialized")
            return False
        
        try:
            # Start all generators
            for generator in self.generators.values():
                if not generator.start():
                    logger.error(f"Failed to start generator: {generator.name}")
                    return False
            
            self._orchestration_running = True
            logger.info("Started traffic orchestrator")
            return True
        except Exception as e:
            logger.error(f"Failed to start orchestrator: {e}")
            return False
    
    def stop(self) -> bool:
        """Stop the orchestrator"""
        try:
            # Stop all generators
            for generator in self.generators.values():
                generator.stop()
            
            self._orchestration_running = False
            logger.info("Stopped traffic orchestrator")
            return True
        except Exception as e:
            logger.error(f"Failed to stop orchestrator: {e}")
            return False
    
    def get_status(self) -> Dict[str, Any]:
        """Get orchestrator status"""
        generator_statuses = {}
        for name, generator in self.generators.items():
            generator_statuses[name] = generator.get_status()
        
        return {
            "name": self.name,
            "initialized": self._initialized,
            "running": self._orchestration_running,
            "generators": generator_statuses,
            "generator_count": len(self.generators)
        }

# ============================================================================
# Library Factory
# ============================================================================

class BakerStreetLibrary:
    """
    Main library class that manages all Baker Street components.
    
    Provides a unified interface for creating, configuring, and managing
    all components in the Baker Street ecosystem.
    """
    
    def __init__(self, config_path: Optional[Path] = None, data_path: Optional[Path] = None):
        """Initialize Baker Street library"""
        self.config_manager = ConfigurationManager(config_path)
        self.data_manager = DataManager(data_path)
        self.event_bus = EventBus()
        self.time_coordinator = None
        self.orchestrator = None
        self.components: Dict[str, BakerStreetComponent] = {}
        
        # Register default data loaders
        self._register_default_loaders()
        
        logger.info("Initialized Baker Street Library")
    
    def _register_default_loaders(self):
        """Register default data loaders"""
        def json_loader(file_path: Path) -> Dict[str, Any]:
            with open(file_path, 'r') as f:
                return json.load(f)
        
        def yaml_loader(file_path: Path) -> Dict[str, Any]:
            with open(file_path, 'r') as f:
                return yaml.safe_load(f)
        
        self.data_manager.register_loader("json", json_loader)
        self.data_manager.register_loader("yaml", yaml_loader)
        self.data_manager.register_loader("yml", yaml_loader)
    
    def set_time_coordinator(self, time_coordinator: Any):
        """Set the time coordinator"""
        self.time_coordinator = time_coordinator
        logger.info("Set time coordinator")
    
    def create_syslog_generator(self, name: str, config: Dict[str, Any] = None) -> SyslogGenerator:
        """Create a syslog generator"""
        generator = SyslogGenerator(name, config)
        generator.set_dependencies(self.event_bus, self.data_manager, self.time_coordinator)
        self.components[name] = generator
        return generator
    
    def create_web_traffic_generator(self, name: str, config: Dict[str, Any] = None) -> WebTrafficGenerator:
        """Create a web traffic generator"""
        generator = WebTrafficGenerator(name, config)
        generator.set_dependencies(self.event_bus, self.data_manager, self.time_coordinator)
        self.components[name] = generator
        return generator
    
    def create_orchestrator(self, config: Dict[str, Any] = None) -> TrafficOrchestrator:
        """Create a traffic orchestrator"""
        self.orchestrator = TrafficOrchestrator(config)
        self.orchestrator.set_dependencies(self.event_bus, self.time_coordinator, self.data_manager)
        self.components["orchestrator"] = self.orchestrator
        return self.orchestrator
    
    def initialize_all(self) -> bool:
        """Initialize all components"""
        logger.info("Initializing all components...")
        
        for name, component in self.components.items():
            if not component.initialize():
                logger.error(f"Failed to initialize {name}")
                return False
        
        logger.info("All components initialized successfully")
        return True
    
    def start_all(self) -> bool:
        """Start all components"""
        logger.info("Starting all components...")
        
        for name, component in self.components.items():
            if not component.start():
                logger.error(f"Failed to start {name}")
                return False
        
        logger.info("All components started successfully")
        return True
    
    def stop_all(self) -> bool:
        """Stop all components"""
        logger.info("Stopping all components...")
        
        for name, component in self.components.items():
            if not component.stop():
                logger.error(f"Failed to stop {name}")
                return False
        
        logger.info("All components stopped successfully")
        return True
    
    def get_library_status(self) -> Dict[str, Any]:
        """Get overall library status"""
        component_statuses = {}
        for name, component in self.components.items():
            component_statuses[name] = component.get_status()
        
        return {
            "components": component_statuses,
            "component_count": len(self.components),
            "event_bus": {
                "subscriber_count": len(self.event_bus._subscribers),
                "event_history_count": len(self.event_bus._event_history)
            },
            "time_coordinator": self.time_coordinator.get_coordination_status() if self.time_coordinator else None
        }

# ============================================================================
# Example Usage
# ============================================================================

def create_baker_street_library() -> BakerStreetLibrary:
    """Create and configure a Baker Street library instance"""
    
    # Create library
    library = BakerStreetLibrary()
    
    # Set up time coordination
    from ntp_synchronizer import create_time_coordinator
    time_coordinator = create_time_coordinator()
    library.set_time_coordinator(time_coordinator)
    
    # Create generators
    syslog_gen = library.create_syslog_generator("syslog_generator")
    web_gen = library.create_web_traffic_generator("web_generator")
    
    # Create orchestrator
    orchestrator = library.create_orchestrator()
    orchestrator.register_generator(syslog_gen)
    orchestrator.register_generator(web_gen)
    
    return library

if __name__ == "__main__":
    # Example usage
    library = create_baker_street_library()
    
    if library.initialize_all():
        if library.start_all():
            print("Library started successfully")
            print(f"Status: {library.get_library_status()}")
            
            # Stop after a while
            import time
            time.sleep(5)
            library.stop_all()
        else:
            print("Failed to start library")
    else:
        print("Failed to initialize library") 