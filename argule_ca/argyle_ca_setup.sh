#!/bin/bash

# Ensure script runs with root privileges
if [ "$(id -u)" -ne 0 ]; then
   echo "This script must be run as root" 
   exit 1
fi

# Define variables
CA_NAME="argyle.local"
CA_DIR="/etc/ssl/argyle-ca"
DAYS=3650  # 10 years

# Install necessary packages
echo "Updating package lists and installing necessary packages..."
apt update -y
apt install -y openssl nginx

# Create CA directory
echo "Creating CA directory structure..."
mkdir -p "$CA_DIR"
cd "$CA_DIR" || exit

# Create CA private key
echo "Generating CA private key..."
openssl genrsa -out ca.key 4096

# Create CA certificate
echo "Generating CA certificate..."
openssl req -x509 -new -nodes -key ca.key -sha256 -days "$DAYS" -out ca.crt -subj "/C=US/ST=State/L=Locality/O=Organization/CN=$CA_NAME"

# Create a configuration file for the CA
echo "Setting up CA configuration file..."
cat << EOF > ca.cnf
[req]
default_bits = 4096
prompt = no
default_md = sha256
distinguished_name = dn

[dn]
C=US
ST=State
L=Locality
O=Organization
CN=$CA_NAME

[v3_ca]
subjectKeyIdentifier = hash
authorityKeyIdentifier = keyid:always,issuer
basicConstraints = critical, CA:true
keyUsage = critical, digitalSignature, cRLSign, keyCertSign

[v3_req]
subjectKeyIdentifier = hash
authorityKeyIdentifier = keyid,issuer
basicConstraints = CA:FALSE
keyUsage = digitalSignature, keyEncipherment
extendedKeyUsage = serverAuth
subjectAltName = @alt_names

[alt_names]
DNS.1 = professor.argyle.local
DNS.2 = www.argyle.local
EOF

# Function to generate server certificate
generate_server_cert() {
    local server_name=$1
    echo "Generating certificate for $server_name..."
    openssl genrsa -out "$server_name.key" 2048
    openssl req -new -key "$server_name.key" -out "$server_name.csr" -config ca.cnf
    openssl x509 -req -in "$server_name.csr" -CA ca.crt -CAkey ca.key -CAcreateserial -out "$server_name.crt" -days "$DAYS" -extensions v3_req -extfile ca.cnf
    mv "$server_name.csr" "$CA_DIR/certs"
    mv "$server_name.key" "$CA_DIR/certs"
    mv "$server_name.crt" "$CA_DIR/certs"
}

# Generate certificates for server(s)
generate_server_cert "professor.argyle.local"
generate_server_cert "www.argyle.local"

# Make sure only root can read the private keys
chmod 600 "$CA_DIR/ca.key"
chmod 600 "$CA_DIR/certs"/*.key

# Install CA certificate into the system's certificate store
echo "Installing CA certificate into system store..."
cp "$CA_DIR/ca.crt" /usr/local/share/ca-certificates/
update-ca-certificates

# Copy webserver keys to NGINX config directory
echo "Copying webserver keys to NGINX config directory..."
mkdir -p /etc/nginx/ssl
cp "$CA_DIR/certs/professor.argyle.local.crt" /etc/nginx/ssl/
cp "$CA_DIR/certs/professor.argyle.local.key" /etc/nginx/ssl/

# Configure NGINX to use the new certificates
echo "Updating NGINX configuration..."
cat << EOF > /etc/nginx/sites-available/default
server {
    listen 443 ssl;
    server_name professor.argyle.local www.argyle.local;

    ssl_certificate /etc/nginx/ssl/professor.argyle.local.crt;
    ssl_certificate_key /etc/nginx/ssl/professor.argyle.local.key;

    location / {
        root /var/www/html;
        index index.html index.htm;
    }
}
EOF

# Enable the new site configuration
ln -sf /etc/nginx/sites-available/default /etc/nginx/sites-enabled/

# Test NGINX configuration
nginx -t

# If the test passed, reload NGINX
if [ $? -eq 0 ]; then
    systemctl reload nginx
else
    echo "NGINX configuration test failed. Please check /etc/nginx/sites-available/default"
    exit 1
fi

# Update Mythic setup (assuming Mythic is already installed)
echo "Updating Mythic configuration..."
MYTHIC_CONFIG="/opt/mythic/Mythic/config.json"
if [ -f "$MYTHIC_CONFIG" ]; then
    # Here, we're assuming Mythic uses a JSON config for SSL settings
    sed -i 's|"ssl_cert_file": ".*"|"ssl_cert_file": "/etc/nginx/ssl/professor.argyle.local.crt"|' "$MYTHIC_CONFIG"
    sed -i 's|"ssl_key_file": ".*"|"ssl_key_file": "/etc/nginx/ssl/professor.argyle.local.key"|' "$MYTHIC_CONFIG"
    
    # Restart Mythic if it's running as a service
    if systemctl is-active --quiet mythic; then
        systemctl restart mythic
    else
        echo "Mythic service is not running or not installed as a service. Manual restart might be needed."
    fi
else
    echo "Mythic configuration file not found at $MYTHIC_CONFIG. Please update Mythic config manually."
fi

echo "Setup completed for argyle.local CA with NGINX and Mythic."