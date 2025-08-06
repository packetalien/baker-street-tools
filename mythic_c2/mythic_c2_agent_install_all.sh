#!/bin/bash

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

# Function to install Mythic Agents and C2 Profiles
install_mythic_components() {
    # Ensure we're in the correct directory
    cd /opt/mythic/Mythic/Mythic_CLI || { log "Failed to enter Mythic_CLI directory"; exit 1; }

    # Install all Mythic Agents from MythicAgents GitHub organization
    log "Installing all Mythic Agents..."
    for agent in $(curl -s "https://api.github.com/orgs/MythicAgents/repos" | jq -r '.[].name | select(. != ".github")'); do
        log "Installing agent: $agent"
        sudo ./mythic-cli install github "https://github.com/MythicAgents/$agent"
        check_success
    done

    # Install all Mythic C2 Profiles from MythicAgents GitHub organization
    log "Installing all Mythic C2 Profiles..."
    for c2profile in $(curl -s "https://api.github.com/orgs/MythicAgents/repos" | jq -r '.[].name | select(. != ".github")'); do
        log "Installing C2 Profile: $c2profile"
        sudo ./mythic-cli install github "https://github.com/MythicAgents/$c2profile"
        check_success
    done
}

# Main execution
install_mythic_components