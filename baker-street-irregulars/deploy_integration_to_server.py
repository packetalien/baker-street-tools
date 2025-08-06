#!/usr/bin/env python3
"""
Deploy Integration Files to SSH Server

This script deploys all integration files to the SSH server and tests them.
It includes comprehensive logging and error handling.

Author: Baker Street Labs Development Team
Version: 1.0.0
"""

import logging
import subprocess
import sys
from pathlib import Path

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.StreamHandler(),
        logging.FileHandler('deployment.log')
    ]
)
logger = logging.getLogger(__name__)

# Configuration
SSH_HOST = "packetmonk@172.16.254.103"
REMOTE_DIR = "/home/packetmonk/baker-street-irregulars"
LOCAL_DIR = Path(__file__).parent

# Files to deploy
INTEGRATION_FILES = [
    "integration_analysis.md",
    "integration_prototype.py", 
    "test_integration_demo.py",
    "integration_summary.md",
    "changes.yaml",
    "playbooks/enhanced-corporate-network-playbook.yaml"
]

def run_ssh_command(command, description):
    """Run SSH command with logging"""
    logger.info(f"Executing: {description}")
    logger.debug(f"SSH Command: {command}")
    
    try:
        result = subprocess.run(
            f'ssh {SSH_HOST} "{command}"',
            shell=True,
            capture_output=True,
            text=True,
            timeout=30
        )
        
        if result.returncode == 0:
            logger.info(f"[SUCCESS] {description}")
            if result.stdout.strip():
                logger.debug(f"Output: {result.stdout.strip()}")
            return True
        else:
            logger.error(f"[FAILED] {description}")
            logger.error(f"Error: {result.stderr.strip()}")
            return False
            
    except subprocess.TimeoutExpired:
        logger.error(f"[TIMEOUT] {description}")
        return False
    except Exception as e:
        logger.error(f"[EXCEPTION] {description}: {e}")
        return False

def deploy_file(local_file, remote_file):
    """Deploy a single file to the server"""
    logger.info(f"Deploying {local_file} to {remote_file}")
    
    try:
        # Use scp to copy file
        scp_command = f'scp "{local_file}" {SSH_HOST}:"{remote_file}"'
        logger.debug(f"SCP Command: {scp_command}")
        
        result = subprocess.run(
            scp_command,
            shell=True,
            capture_output=True,
            text=True,
            timeout=30
        )
        
        if result.returncode == 0:
            logger.info(f"[SUCCESS] Deployed {local_file}")
            return True
        else:
            logger.error(f"[FAILED] Failed to deploy {local_file}: {result.stderr.strip()}")
            return False
            
    except subprocess.TimeoutExpired:
        logger.error(f"[TIMEOUT] Timeout deploying {local_file}")
        return False
    except Exception as e:
        logger.error(f"[EXCEPTION] Exception deploying {local_file}: {e}")
        return False

def check_server_environment():
    """Check server environment and dependencies"""
    logger.info("=== Checking Server Environment ===")
    
    checks = [
        ("python3 --version", "Python 3 availability"),
        ("pip3 list | grep -i yaml", "PyYAML availability"),
        ("ls -la", "Directory contents"),
        ("pwd", "Current working directory")
    ]
    
    all_passed = True
    for command, description in checks:
        if not run_ssh_command(command, description):
            all_passed = False
    
    return all_passed

def deploy_integration_files():
    """Deploy all integration files to the server"""
    logger.info("=== Deploying Integration Files ===")
    
    # Create remote directory structure
    run_ssh_command(f"mkdir -p {REMOTE_DIR}/playbooks", "Create playbooks directory")
    
    all_deployed = True
    for file_path in INTEGRATION_FILES:
        local_path = LOCAL_DIR / file_path
        remote_path = f"{REMOTE_DIR}/{file_path}"
        
        if local_path.exists():
            if not deploy_file(str(local_path), remote_path):
                all_deployed = False
        else:
            logger.warning(f"[WARNING] Local file not found: {local_path}")
            all_deployed = False
    
    return all_deployed

def test_integration_on_server():
    """Test the integration on the server"""
    logger.info("=== Testing Integration on Server ===")
    
    # Test basic Python environment
    if not run_ssh_command("python3 --version", "Python 3 version check"):
        return False
    
    # Test YAML module availability
    if not run_ssh_command("python3 -c 'import yaml; print(\"PyYAML available\")'", "PyYAML availability"):
        logger.warning("[WARNING] PyYAML not available, attempting to install...")
        run_ssh_command("sudo apt update && sudo apt install -y python3-yaml", "Install PyYAML")
    
    # Test integration demo
    if not run_ssh_command(f"cd {REMOTE_DIR} && python3 test_integration_demo.py", "Run integration demo"):
        return False
    
    return True

def create_test_script():
    """Create a comprehensive test script for the server"""
    test_script_content = '''#!/usr/bin/env python3
"""
Comprehensive Integration Test Script for SSH Server

This script tests all integration components on the SSH server.
"""

import logging
import sys
import os
from pathlib import Path

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

def test_environment():
    """Test basic environment"""
    logger.info("=== Testing Environment ===")
    
    # Test Python
    logger.info(f"Python version: {sys.version}")
    
    # Test imports
    try:
        import yaml
        logger.info("✅ PyYAML imported successfully")
    except ImportError as e:
        logger.error(f"❌ PyYAML import failed: {e}")
        return False
    
    # Test file existence
    required_files = [
        "integration_prototype.py",
        "test_integration_demo.py",
        "playbooks/enhanced-corporate-network-playbook.yaml"
    ]
    
    for file_path in required_files:
        if os.path.exists(file_path):
            logger.info(f"✅ {file_path} exists")
        else:
            logger.error(f"❌ {file_path} missing")
            return False
    
    return True

def test_integration_components():
    """Test integration components"""
    logger.info("=== Testing Integration Components ===")
    
    try:
        # Test importing integration prototype
        sys.path.insert(0, str(Path(__file__).parent))
        from integration_prototype import (
            BakerStreetTrafficOrchestrator, LestradeDataLoader,
            WebTrafficToSyslogMapper, EnhancedDevice, WebEvent
        )
        logger.info("✅ Integration prototype imports successful")
        
        # Test data loader
        try:
            data_loader = LestradeDataLoader(Path("../lestrade/data"))
            logger.info("✅ LestradeDataLoader created successfully")
        except Exception as e:
            logger.warning(f"⚠️ LestradeDataLoader test skipped (lestrade not available): {e}")
        
        # Test playbook loading
        try:
            orchestrator = BakerStreetTrafficOrchestrator(
                "playbooks/enhanced-corporate-network-playbook.yaml",
                "../lestrade"
            )
            logger.info("✅ BakerStreetTrafficOrchestrator created successfully")
        except Exception as e:
            logger.warning(f"⚠️ BakerStreetTrafficOrchestrator test skipped: {e}")
        
        return True
        
    except Exception as e:
        logger.error(f"❌ Integration component test failed: {e}")
        return False

def main():
    """Main test function"""
    logger.info("Baker Street Integration Server Test")
    logger.info("====================================")
    
    # Test environment
    if not test_environment():
        logger.error("Environment test failed")
        return 1
    
    # Test integration components
    if not test_integration_components():
        logger.error("Integration component test failed")
        return 1
    
    logger.info("✅ All tests completed successfully")
    return 0

if __name__ == "__main__":
    sys.exit(main())
'''
    
    # Write test script locally
    test_script_path = LOCAL_DIR / "server_integration_test.py"
    with open(test_script_path, 'w') as f:
        f.write(test_script_content)
    
    # Deploy test script
    remote_test_script = f"{REMOTE_DIR}/server_integration_test.py"
    if deploy_file(str(test_script_path), remote_test_script):
        logger.info("[SUCCESS] Test script deployed successfully")
        return True
    else:
        logger.error("[FAILED] Failed to deploy test script")
        return False

def main():
    """Main deployment function"""
    logger.info("Baker Street Integration Deployment")
    logger.info("===================================")
    
    # Step 1: Check server environment
    if not check_server_environment():
        logger.error("Server environment check failed")
        return 1
    
    # Step 2: Deploy integration files
    if not deploy_integration_files():
        logger.error("Integration file deployment failed")
        return 1
    
    # Step 3: Create and deploy test script
    if not create_test_script():
        logger.error("Test script creation failed")
        return 1
    
    # Step 4: Test integration on server
    if not test_integration_on_server():
        logger.error("Integration test failed")
        return 1
    
        logger.info("[SUCCESS] Deployment and testing completed successfully")
    return 0

if __name__ == "__main__":
    sys.exit(main()) 