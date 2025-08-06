#!/bin/bash

# Define some variables for clarity
VSCODE_DEB="code_1.85.1-1702462158_amd64.deb"  # Replace with the latest version if needed
XRDP_SCRIPT="xrdp-installer-1.4.4.sh"
CA_NAME="argyle.local"
CA_DIR="/etc/ssl/argyle-ca"
DAYS=3650  # 10 years

# Function to check if a command was successful
check_success() {
    if [ $? -ne 0 ]; then
        echo "Error: Last command failed. Exiting script."
        exit 1
    fi
}

# Update package lists
sudo apt-get update -y
check_success

# Doing a dist-upgrade
sudo apt-get dist-upgrade -y
check_success

# Install necessary packages
echo "Installing necessary packages..."
apt install -y openssl nginx jq
check_success

# Enable and start SSH
echo "Enabling and starting SSH service..."
systemctl enable ssh
check_success
systemctl start ssh
check_success

# Enable and start nginx
echo "Enabling and starting NGINX service..."
systemctl enable nginx
check_success
systemctl start nginx
check_success

# Download VSCode in .deb format
wget -O /tmp/$VSCODE_DEB "https://code.visualstudio.com/sha/download?build=stable&os=linux-deb-x64"
check_success

# Check if VSCode is installed
if command -v code &> /dev/null
then
    echo "Visual Studio Code is already installed."
else
    echo "Visual Studio Code is not installed. Proceeding with installation..."
    # Install VSCode, using yes | dpkg to automatically answer yes to the signing key prompt
    sudo yes | dpkg -i /tmp/$VSCODE_DEB
    check_success
fi

# Download xRDP installer script
wget -O /tmp/$XRDP_SCRIPT "https://gist.githubusercontent.com/PedroRajao/ef661b4608e3b060b4978723cbc71a6a/raw/699341dc752f8dd1d70635fdb2663faec90c5417/xrdp-installer-1.4.4.sh"
check_success

# Comment out exit statements in the xRDP script
sed -i 's/exit/#exit/g' /tmp/$XRDP_SCRIPT
check_success

# Make the xRDP script executable
chmod +x /tmp/$XRDP_SCRIPT
check_success

# Run xRDP installer with sudo
sudo /tmp/$XRDP_SCRIPT
check_success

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
mkdir -p "$CA_DIR/certs"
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

echo "Setup completed for argyle.local CA with NGINX."

systemctl start xrdp
check_success
systemctl enable xrdp
check_success

echo "Setup completed successfully."