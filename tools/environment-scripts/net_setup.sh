#!/bin/bash

# Log file
LOG_FILE="/var/log/network_setup.log"

# Function to log and echo
log_and_echo() {
    echo "$1"
    echo "$(date '+%Y-%m-%d %H:%M:%S') - $1" >> "$LOG_FILE"
}

# Function to check if IP is static or DHCP
check_ip_type() {
    local interface=$(ip route | grep default | awk '{print $5}' | head -n 1)
    local config=$(grep -A 3 "iface $interface inet" /etc/network/interfaces | grep -c "static")
    
    if [ "$config" -gt 0 ]; then
        echo "static"
    else
        echo "dhcp"
    fi
}

# Function to update /etc/hosts
update_hosts() {
    local primary_ip="${network_prefix}.42"
    local hosts_file="/etc/hosts"
    
    # Backup hosts file before making changes
    sudo cp "$hosts_file" "${hosts_file}.backup"
    log_and_echo "Backup of hosts file created at ${hosts_file}.backup"

    # Update hosts file
    echo -e "${primary_ip}\tprofessor.argyle.local www.argyle.local" | sudo tee -a "$hosts_file"
    echo -e "80.66.75.51\tdl.steampowered.ru" | sudo tee -a "$hosts_file"
    echo -e "121.43.50.68\tdl.steampowered.ru" | sudo tee -a "$hosts_file"
    echo -e "78.16.206.86\tdl.steampowered.ru" | sudo tee -a "$hosts_file"

    log_and_echo "Updated /etc/hosts with new entries."
}

# Main script
log_and_echo "Starting network setup configuration..."

ip_type=$(check_ip_type)
log_and_echo "Network configuration type: $ip_type"

if [ "$ip_type" = "static" ]; then
    # Static IP Configuration
    current_ip=$(ip -o -4 addr show | awk '$2 == "inet" && $3 != "127.0.0.1/8" {print $4; exit}')
    network_prefix=$(echo $current_ip | cut -d'.' -f1-3)
    log_and_echo "Current static IP: $current_ip"
    log_and_echo "Network prefix: $network_prefix"

    # Add additional static IPs
    for i in 42 43 44; do
        new_ip="${network_prefix}.${i}/24"
        log_and_echo "Adding static IP: $new_ip"
        echo -e "\nauto ${interface}:$(($i-42))\niface ${interface}:$(($i-42)) inet static\n    address $new_ip" | sudo tee -a /etc/network/interfaces
    done

    # Add sub-interfaces for specific IPs
    subnets=("80.66.75.51/24" "121.43.50.68/24" "78.16.206.86/24")
    for i in "${!subnets[@]}"; do
        log_and_echo "Adding sub-interface for ${subnets[$i]}"
        echo -e "\nauto ${interface}:$(($i+3))\niface ${interface}:$(($i+3)) inet static\n    address ${subnets[$i]}" | sudo tee -a /etc/network/interfaces
    done

else
    # DHCP Configuration
    interface=$(ip route | grep default | awk '{print $5}' | head -n 1)
    current_ip=$(ip -o -4 addr show | awk '$2 == "inet" && $3 != "127.0.0.1/8" {print $4; exit}')
    network_prefix=$(echo $current_ip | cut -d'.' -f1-3)
    gateway=$(ip route | grep default | awk '{print $3}')

    log_and_echo "Current DHCP IP: $current_ip"
    log_and_echo "Switching to static configuration..."

    # Convert to static with last octet as 42, 43, 44
    for i in 42 43 44; do
        new_ip="${network_prefix}.${i}/24"
        if [ $i -eq 42 ]; then
            log_and_echo "Setting primary static IP: $new_ip"
            echo "    address $new_ip" | sudo tee -a /etc/network/interfaces
            echo "    gateway $gateway" | sudo tee -a /etc/network/interfaces
        else
            log_and_echo "Adding static IP: $new_ip"
            echo -e "\nauto ${interface}:$(($i-42))\niface ${interface}:$(($i-42)) inet static\n    address $new_ip" | sudo tee -a /etc/network/interfaces
        fi
    done

    # Add additional subnets
    subnets=("80.66.75.51/24" "121.43.50.68/24" "78.16.206.86/24")
    for i in "${!subnets[@]}"; do
        log_and_echo "Adding sub-interface for ${subnets[$i]}"
        echo -e "\nauto ${interface}:$(($i+3))\niface ${interface}:$(($i+3)) inet static\n    address ${subnets[$i]}" | sudo tee -a /etc/network/interfaces
    done

    # Change primary interface to static in configuration file
    sudo sed -i "/iface $interface inet dhcp/a\
    iface $interface inet static" /etc/network/interfaces
fi

# Update /etc/hosts
update_hosts

# Apply network changes
log_and_echo "Applying network changes..."
sudo ifdown -a && sudo ifup -a

# Verify new configuration
log_and_echo "Verifying new network configuration:"
ip addr show $interface
for i in 0 1 2 3 4 5; do
    ip addr show ${interface}:$i
done

log_and_echo "Network setup completed. Check $LOG_FILE for detailed log."