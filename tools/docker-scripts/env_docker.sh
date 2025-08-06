!/bin/bash

# Ensure the script is run with root privileges
if [ "$(id -u)" -ne 0 ]; then
   echo "This script must be run as root" 
   exit 1
fi

# Function to log messages
log() {
    echo "[$(date '+%Y-%m-%d %H:%M:%S')] $1"
}

# Function to check if a command was successful
check_success() {
    if [ $? -ne 0 ]; then
        log "Error: Last command failed. Exiting script."
        exit 1
    fi
}

# Function to update docker.list with a static Debian version (Bullseye, Debian 11)
update_docker_list() {
    local debian_version="bullseye"
    local docker_list="/etc/apt/sources.list.d/docker.list"

    log "Updating docker.list for static Debian version: $debian_version"

    # Ensure the file exists, if not, create it
    if [ ! -f "$docker_list" ]; then
        log "Creating new docker.list file"
        sudo touch "$docker_list"
    else
        # Backup the old docker.list
        sudo cp "$docker_list" "${docker_list}.bak"
        log "Backed up existing docker.list to ${docker_list}.bak"
    fi

    # Remove any existing entries for Docker, then add the new one
    sudo sed -i '/^deb.*download\.docker\.com/d' "$docker_list"
    echo \
      "deb [arch=$(dpkg --print-architecture) signed-by=/etc/apt/keyrings/docker.gpg] https://download.docker.com/linux/debian \
      $debian_version stable" | sudo tee -a "$docker_list" > /dev/null

    # Ensure the file permissions are correct
    sudo chmod 644 "$docker_list"

    log "docker.list updated successfully with static Debian version."
}

# Function to install Docker if not already installed
install_docker() {
    if ! command -v docker &> /dev/null; then
        log "Docker is not installed. Installing Docker..."
        apt update
        check_success
        apt install -y apt-transport-https ca-certificates curl gnupg
        check_success
        sudo mkdir -p /etc/apt/keyrings
        curl -fsSL https://download.docker.com/linux/debian/gpg | sudo gpg --dearmor -o /etc/apt/keyrings/docker.gpg

        # Update docker.list before proceeding with installation
        update_docker_list

        apt update
        check_success
        apt-get install -y --no-install-recommends docker-ce docker-ce-cli containerd.io docker-compose-plugin
        check_success
        log "Docker installation completed."
    else
        log "Docker is already installed."
    fi
}

# Main execution
install_docker