#!/bin/bash

# Function to log messages
log() {
    echo "$(date '+%Y-%m-%d %H:%M:%S') - $1" >> install_jupyter.log
}

# Function to check if a command was successful
check_success() {
    if [ $? -ne 0 ]; then
        log "Error: Last command failed. Exiting script."
        exit 1
    fi
}

log "Starting Jupyter Notebook setup"

# Update system packages
sudo apt-get update
check_success
sudo apt-get upgrade -y
check_success

# Install Python and pip
sudo apt-get install -y python3 python3-pip
check_success

# Create a virtual environment for Jupyter
python3 -m venv notebook_env
check_success
source notebook_env/bin/activate
check_success

# Install Jupyter Notebook in the virtual environment
pip install jupyter
check_success

# Generate Jupyter configuration file
jupyter notebook --generate-config
check_success

# Set up password for Jupyter (optional but recommended)
jupyter notebook password
# Copy the generated password hash from .jupyter/jupyter_notebook_config.json

# Edit Jupyter config file
CONFIG_FILE="$HOME/.jupyter/jupyter_notebook_config.py"
if [ ! -f "$CONFIG_FILE" ]; then
    log "Configuration file not found. Please check the path."
    exit 1
fi

PASSWORD_HASH=$(cat "$HOME/.jupyter/jupyter_notebook_config.json" | grep -o '"password": *"[^"]*"' | sed 's/"password": "\(.*\)"/\1/')
echo "c.NotebookApp.password = '$PASSWORD_HASH'" >> "$CONFIG_FILE"
echo "c.NotebookApp.allow_origin = '*'" >> "$CONFIG_FILE"
echo "c.NotebookApp.base_url = '/notebook/'" >> "$CONFIG_FILE"
echo "c.NotebookApp.allow_remote_access = True" >> "$CONFIG_FILE"
check_success

# Run Jupyter in the background with nohup
nohup jupyter notebook --no-browser --port=8888 > jupyter.log 2>&1 &
check_success

log "Jupyter Notebook installation completed. Check jupyter.log for any issues."