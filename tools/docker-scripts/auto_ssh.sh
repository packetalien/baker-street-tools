#!/bin/bash

# Load the environment variables
source /home/sroot/user

# Function to calculate TOPO_PORT
calculate_topo_port() {
  # Define the desired port range
  local min_port=20000
  local max_port=45535
  local port_range=$((max_port - min_port + 1))

  # Use a multiplicative hash to reduce collisions
  # Knuth's multiplicative method with a prime number
  TOPO_PORT=$(( ((TOPO * 2654435761) % 4294967296) % port_range + min_port ))
}

# Calculate initial TOPO_PORT
calculate_topo_port

# Function to run autossh with error handling
run_autossh() {
  local retry_count=0
  local max_retries=1

  while [ $retry_count -lt $max_retries ]; do
    echo "Attempting to connect using TOPO_PORT: $TOPO_PORT"

    /usr/bin/autossh -- -4Nngi /home/sroot/.ssh/id_rsa \
      -R ${TOPO_PORT}:localhost:22 \
      -o 'StrictHostKeyChecking=no' \
      -o 'UserKnownHostsFile=/dev/null' \
      -o 'PasswordAuthentication=no' \
      -o 'PubkeyAuthentication=yes' \
      -o 'ServerAliveInterval=10' \
      -o 'ServerAliveCountMax=3' \
      -o 'BatchMode=yes' \
      -o 'ExitOnForwardFailure=yes' \
      ubuntu@auto-config.panw.app

    # Check if autossh command succeeded
    if [ $? -eq 0 ]; then
      echo "autossh connected successfully."
      break
    else
      echo "autossh command failed, attempting recovery..."
      retry_count=$((retry_count + 1))
    fi
  done

  if [ $retry_count -eq $max_retries ]; then
    echo "Failed to connect after $max_retries attempts."
    exit 1
  fi
}

# Run autossh command with error handling
run_autossh

# Calculate initial TOPO_PORT
calculate_topo_port

# Run autossh command with error handling
run_autossh
