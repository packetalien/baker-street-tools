#!/bin/bash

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

# install mythic function
install_mythic() {
    # Update package lists
    log "Updating package lists..."
    apt update -y
    check_success

    # Install prerequisites
    log "Installing prerequisites..."
    apt install -y python3 python3-pip python3-venv git nginx redis-server
    check_success

    # Create directory for Mythic
    log "Creating directory for Mythic..."
    mkdir -p /opt/mythic
    cd /opt/mythic || { log "Failed to change to Mythic directory"; exit 1; }
    check_success

    # Clone Mythic repository
    log "Cloning Mythic repository..."
    git clone --depth=1 https://github.com/its-a-feature/Mythic.git
    cd Mythic || { log "Failed to enter Mythic directory"; exit 1; }
    check_success

    # Function to verify and correct file issues
    verify_and_correct_files() {
        local files=(
            "Mythic_CLI/postgres-docker/postgres.conf"
            "Mythic_CLI/rabbitmq-docker/rabbitmq.conf"
            "Mythic_CLI/rabbitmq-docker/generate_config.sh"
        )

        for file in "${files[@]}"; do
            local source_path="/opt/mythic/Mythic/${file#Mythic_CLI/}"
            local target_path="/opt/mythic/Mythic/$file"

            if [ -d "$target_path" ]; then
                log "Removing directory: $target_path"
                rm -rf "$target_path"
            fi

            if [ ! -f "$target_path" ]; then
                log "Copying file: $source_path to $target_path"
                mkdir -p "$(dirname "$target_path")"
                cp "$source_path" "$target_path"
            fi
        done

        # Check and copy docker-compose.yaml
        local docker_compose_target="/opt/mythic/Mythic/docker-compose.yml"
        local docker_compose_source="/opt/mythic/Mythic/Mythic_CLI/docker-compose.yml"
        
        if [ ! -f "$docker_compose_target" ] || [ ! -s "$docker_compose_target" ]; then
            log "Copying docker-compose.yaml to Mythic_CLI"
            cp "$docker_compose_source" "$docker_compose_target"
        fi
    }

    # Call the verification function after cloning the repo
    log "Verifying and correcting file structure..."
    verify_and_correct_files
    check_success

    # Install Docker if needed
    install_docker

    # Install Docker Compose plugin for Mythic
    log "Ensuring docker-compose-plugin is installed..."
    apt-get install -y docker-compose-plugin
    check_success

    # Check if mythic-cli exists before using it
    if ! [ -x "$(command -v mythic-cli)" ]; then
        log "mythic-cli not found. Attempting to build it..."
        cd /opt/mythic/Mythic/Mythic_CLI || { log "Failed to enter Mythic_CLI directory"; exit 1; }
        sudo make
        sudo ln -s /opt/mythic/Mythic/Mythic_CLI/mythic-cli /usr/local/bin/mythic-cli
        cd - || { log "Failed to return to previous directory"; exit 1; }
        check_success
    fi

    # Start Mythic
    log "Starting Mythic..."
    sudo mythic-cli start

    # Install Mythic as a service (for persistent running)
    log "Installing Mythic as a systemd service..."
    cat << EOF > /etc/systemd/system/mythic.service
[Unit]
Description=Mythic C2 Server
After=network.target

[Service]
Type=simple
User=root
WorkingDirectory=/opt/mythic/Mythic
ExecStart=/opt/mythic/Mythic/Mythic_CLI/mythic-cli start
Restart=always

[Install]
WantedBy=multi-user.target
EOF

    systemctl daemon-reload
    systemctl enable mythic.service
    systemctl start mythic.service
    check_success

    # Install all Mythic Agents from MythicAgents GitHub organization
    log "Installing all Mythic Agents..."
    cd /opt/mythic/Mythic/Mythic_CLI || { log "Failed to enter Mythic directory"; exit 1; }
    for agent in $(curl -s "https://api.github.com/orgs/MythicAgents/repos" | jq -r '.[].name | select(. != ".github")'); do
        log "Installing agent: $agent"
        sudo ./mythic-cli install github "https://github.com/MythicAgents/$agent"
        check_success
    done

    # Install all Mythic Profiles from Mythic C2 Profiles GitHub organization
    log "Installing all Mythic C2 Profiles..."
    cd /opt/mythic/Mythic/Mythic_CLI || { log "Failed to enter Mythic directory"; exit 1; }
    for c2profile in $(curl -s "https://api.github.com/orgs/MythicAgents/repos" | jq -r '.[].name | select(. != ".github")'); do
        log "Installing agent: $c2profile"
        sudo ./mythic-cli install github "https://github.com/MythicAgents/$c2profile"
        check_success
    done

    log "Mythic installation and agents setup completed. Check logs at /var/log/mythic.log for any issues."
    log "Remember to configure Mythic for your specific setup."
    log "Use 'systemctl status mythic' to check the service status."
}

# Main execution
install_mythic