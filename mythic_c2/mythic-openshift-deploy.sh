#!/bin/bash

# Baker Street Labs - Mythic C2 OpenShift Deployment Script
# Addresses all issues from mythic_setup.sh with proper OpenShift-native approach

set -euo pipefail

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Function to log messages with timestamps
log() {
    echo -e "${BLUE}[$(date '+%Y-%m-%d %H:%M:%S')]${NC} $1"
}

log_success() {
    echo -e "${GREEN}[$(date '+%Y-%m-%d %H:%M:%S')] SUCCESS:${NC} $1"
}

log_warning() {
    echo -e "${YELLOW}[$(date '+%Y-%m-%d %H:%M:%S')] WARNING:${NC} $1"
}

log_error() {
    echo -e "${RED}[$(date '+%Y-%m-%d %H:%M:%S')] ERROR:${NC} $1"
}

# Function to check if a command was successful
check_command() {
    if [ $? -eq 0 ]; then
        log_success "$1"
    else
        log_error "$1 failed"
        exit 1
    fi
}

# Function to check if OpenShift CLI is available
check_oc() {
    log "Checking OpenShift CLI availability..."
    if ! command -v oc &> /dev/null; then
        log_error "OpenShift CLI (oc) is not installed or not in PATH"
        log "Please install OpenShift CLI and try again"
        exit 1
    fi
    
    # Check if logged in
    if ! oc whoami &> /dev/null; then
        log_error "Not logged into OpenShift cluster"
        log "Please run 'oc login' and try again"
        exit 1
    fi
    
    log_success "OpenShift CLI is available and logged in"
}

# Function to create namespace
create_namespace() {
    log "Creating mythic-c2 namespace..."
    oc create namespace mythic-c2 --dry-run=client -o yaml | oc apply -f -
    check_command "Namespace creation"
}

# Function to create secrets
create_secrets() {
    log "Creating Mythic C2 secrets..."
    
    # Generate secure passwords
    POSTGRES_PASSWORD=$(openssl rand -base64 32)
    RABBITMQ_PASSWORD=$(openssl rand -base64 32)
    MYTHIC_ADMIN_PASSWORD=$(openssl rand -base64 32)
    JWT_SECRET=$(openssl rand -base64 64)
    
    # Create secret
    cat <<EOF | oc apply -f -
apiVersion: v1
kind: Secret
metadata:
  name: mythic-secrets
  namespace: mythic-c2
type: Opaque
data:
  postgres-password: $(echo -n "$POSTGRES_PASSWORD" | base64)
  rabbitmq-password: $(echo -n "$RABBITMQ_PASSWORD" | base64)
  mythic-admin-password: $(echo -n "$MYTHIC_ADMIN_PASSWORD" | base64)
  jwt-secret: $(echo -n "$JWT_SECRET" | base64)
EOF
    
    check_command "Secrets creation"
    
    # Save passwords to file for reference
    cat > mythic-passwords.txt <<EOF
# Baker Street Labs - Mythic C2 Passwords
# Generated on: $(date)

PostgreSQL Password: $POSTGRES_PASSWORD
RabbitMQ Password: $RABBITMQ_PASSWORD
Mythic Admin Password: $MYTHIC_ADMIN_PASSWORD
JWT Secret: $JWT_SECRET

# Access URLs (after deployment):
# Mythic UI: https://mythic-ui.baker-street-labs.local
# Mythic API: https://mythic-api.baker-street-labs.local
# RabbitMQ Management: http://mythic-rabbitmq:15672
EOF
    
    log_success "Passwords saved to mythic-passwords.txt"
}

# Function to deploy infrastructure components
deploy_infrastructure() {
    log "Deploying infrastructure components..."
    
    # Deploy PostgreSQL
    log "Deploying PostgreSQL..."
    oc apply -f - <<EOF
apiVersion: v1
kind: PersistentVolumeClaim
metadata:
  name: mythic-postgres-pvc
  namespace: mythic-c2
spec:
  accessModes:
    - ReadWriteOnce
  resources:
    requests:
      storage: 10Gi
  storageClassName: gp2
---
apiVersion: apps/v1
kind: Deployment
metadata:
  name: mythic-postgres
  namespace: mythic-c2
  labels:
    app: mythic-postgres
    component: database
spec:
  replicas: 1
  selector:
    matchLabels:
      app: mythic-postgres
  template:
    metadata:
      labels:
        app: mythic-postgres
    spec:
      containers:
      - name: postgres
        image: postgres:15-alpine
        ports:
        - containerPort: 5432
        env:
        - name: POSTGRES_DB
          value: "mythic_db"
        - name: POSTGRES_USER
          value: "mythic_user"
        - name: POSTGRES_PASSWORD
          valueFrom:
            secretKeyRef:
              name: mythic-secrets
              key: postgres-password
        volumeMounts:
        - name: postgres-data
          mountPath: /var/lib/postgresql/data
        resources:
          requests:
            memory: "512Mi"
            cpu: "250m"
          limits:
            memory: "1Gi"
            cpu: "500m"
        livenessProbe:
          exec:
            command:
            - pg_isready
            - -U
            - mythic_user
            - -d
            - mythic_db
          initialDelaySeconds: 30
          periodSeconds: 10
        readinessProbe:
          exec:
            command:
            - pg_isready
            - -U
            - mythic_user
            - -d
            - mythic_db
          initialDelaySeconds: 5
          periodSeconds: 5
      volumes:
      - name: postgres-data
        persistentVolumeClaim:
          claimName: mythic-postgres-pvc
---
apiVersion: v1
kind: Service
metadata:
  name: mythic-postgres
  namespace: mythic-c2
  labels:
    app: mythic-postgres
spec:
  ports:
  - port: 5432
    targetPort: 5432
    protocol: TCP
    name: postgres
  selector:
    app: mythic-postgres
EOF
    
    check_command "PostgreSQL deployment"
    
    # Deploy RabbitMQ
    log "Deploying RabbitMQ..."
    oc apply -f - <<EOF
apiVersion: apps/v1
kind: Deployment
metadata:
  name: mythic-rabbitmq
  namespace: mythic-c2
  labels:
    app: mythic-rabbitmq
    component: message-queue
spec:
  replicas: 1
  selector:
    matchLabels:
      app: mythic-rabbitmq
  template:
    metadata:
      labels:
        app: mythic-rabbitmq
    spec:
      containers:
      - name: rabbitmq
        image: rabbitmq:3.12-management-alpine
        ports:
        - containerPort: 5672
          name: amqp
        - containerPort: 15672
          name: management
        env:
        - name: RABBITMQ_DEFAULT_USER
          value: "mythic_user"
        - name: RABBITMQ_DEFAULT_PASS
          valueFrom:
            secretKeyRef:
              name: mythic-secrets
              key: rabbitmq-password
        - name: RABBITMQ_DEFAULT_VHOST
          value: "mythic_vhost"
        resources:
          requests:
            memory: "256Mi"
            cpu: "250m"
          limits:
            memory: "512Mi"
            cpu: "500m"
        livenessProbe:
          exec:
            command:
            - rabbitmq-diagnostics
            - ping
          initialDelaySeconds: 30
          periodSeconds: 10
        readinessProbe:
          exec:
            command:
            - rabbitmq-diagnostics
            - ping
          initialDelaySeconds: 5
          periodSeconds: 5
---
apiVersion: v1
kind: Service
metadata:
  name: mythic-rabbitmq
  namespace: mythic-c2
  labels:
    app: mythic-rabbitmq
spec:
  ports:
  - port: 5672
    targetPort: 5672
    protocol: TCP
    name: amqp
  - port: 15672
    targetPort: 15672
    protocol: TCP
    name: management
  selector:
    app: mythic-rabbitmq
EOF
    
    check_command "RabbitMQ deployment"
}

# Function to create BuildConfig for Mythic
create_buildconfig() {
    log "Creating BuildConfig for Mythic components..."
    
    # Create ImageStreams
    oc apply -f - <<EOF
apiVersion: image.openshift.io/v1
kind: ImageStream
metadata:
  name: mythic-server
  namespace: mythic-c2
spec:
  lookupPolicy:
    local: true
---
apiVersion: image.openshift.io/v1
kind: ImageStream
metadata:
  name: mythic-ui
  namespace: mythic-c2
spec:
  lookupPolicy:
    local: true
EOF
    
    check_command "ImageStream creation"
    
    # Create BuildConfig for Mythic Server
    log "Creating BuildConfig for Mythic Server..."
    oc apply -f - <<EOF
apiVersion: build.openshift.io/v1
kind: BuildConfig
metadata:
  name: mythic-server-build
  namespace: mythic-c2
spec:
  output:
    to:
      kind: ImageStreamTag
      name: mythic-server:latest
  source:
    git:
      uri: https://github.com/its-a-feature/Mythic.git
      ref: master
  strategy:
    type: Docker
    dockerStrategy:
      dockerfilePath: Dockerfile.server
      env:
      - name: DOCKER_BUILDKIT
        value: "1"
  triggers:
  - type: ConfigChange
  - type: ImageChange
EOF
    
    check_command "Mythic Server BuildConfig creation"
    
    # Create BuildConfig for Mythic UI
    log "Creating BuildConfig for Mythic UI..."
    oc apply -f - <<EOF
apiVersion: build.openshift.io/v1
kind: BuildConfig
metadata:
  name: mythic-ui-build
  namespace: mythic-c2
spec:
  output:
    to:
      kind: ImageStreamTag
      name: mythic-ui:latest
  source:
    git:
      uri: https://github.com/its-a-feature/Mythic.git
      ref: master
  strategy:
    type: Docker
    dockerStrategy:
      dockerfilePath: Dockerfile.ui
      env:
      - name: DOCKER_BUILDKIT
        value: "1"
  triggers:
  - type: ConfigChange
  - type: ImageChange
EOF
    
    check_command "Mythic UI BuildConfig creation"
}

# Function to start builds
start_builds() {
    log "Starting Mythic builds..."
    
    # Start Mythic Server build
    log "Starting Mythic Server build..."
    oc start-build mythic-server-build -n mythic-c2 --follow
    check_command "Mythic Server build"
    
    # Start Mythic UI build
    log "Starting Mythic UI build..."
    oc start-build mythic-ui-build -n mythic-c2 --follow
    check_command "Mythic UI build"
}

# Function to deploy Mythic applications
deploy_mythic() {
    log "Deploying Mythic applications..."
    
    # Create PVCs for Mythic
    oc apply -f - <<EOF
apiVersion: v1
kind: PersistentVolumeClaim
metadata:
  name: mythic-data-pvc
  namespace: mythic-c2
spec:
  accessModes:
    - ReadWriteOnce
  resources:
    requests:
      storage: 20Gi
  storageClassName: gp2
---
apiVersion: v1
kind: PersistentVolumeClaim
metadata:
  name: mythic-logs-pvc
  namespace: mythic-c2
spec:
  accessModes:
    - ReadWriteOnce
  resources:
    requests:
      storage: 10Gi
  storageClassName: gp2
EOF
    
    check_command "Mythic PVC creation"
    
    # Deploy Mythic Server
    log "Deploying Mythic Server..."
    oc apply -f - <<EOF
apiVersion: apps/v1
kind: Deployment
metadata:
  name: mythic-server
  namespace: mythic-c2
  labels:
    app: mythic-server
    component: server
spec:
  replicas: 1
  selector:
    matchLabels:
      app: mythic-server
  template:
    metadata:
      labels:
        app: mythic-server
    spec:
      containers:
      - name: mythic-server
        image: mythic-server:latest
        ports:
        - containerPort: 17443
          name: api
        - containerPort: 17444
          name: grpc
        env:
        - name: MYTHIC_SERVER_HOST
          value: "0.0.0.0"
        - name: MYTHIC_SERVER_PORT
          value: "17443"
        - name: MYTHIC_SERVER_GRPC_PORT
          value: "17444"
        - name: POSTGRES_HOST
          value: "mythic-postgres"
        - name: POSTGRES_PORT
          value: "5432"
        - name: POSTGRES_DB
          value: "mythic_db"
        - name: POSTGRES_USER
          value: "mythic_user"
        - name: POSTGRES_PASSWORD
          valueFrom:
            secretKeyRef:
              name: mythic-secrets
              key: postgres-password
        - name: RABBITMQ_HOST
          value: "mythic-rabbitmq"
        - name: RABBITMQ_PORT
          value: "5672"
        - name: RABBITMQ_USER
          value: "mythic_user"
        - name: RABBITMQ_PASSWORD
          valueFrom:
            secretKeyRef:
              name: mythic-secrets
              key: rabbitmq-password
        - name: RABBITMQ_VHOST
          value: "mythic_vhost"
        - name: MYTHIC_ADMIN_USER
          value: "mythic_admin"
        - name: MYTHIC_ADMIN_PASSWORD
          valueFrom:
            secretKeyRef:
              name: mythic-secrets
              key: mythic-admin-password
        - name: JWT_SECRET
          valueFrom:
            secretKeyRef:
              name: mythic-secrets
              key: jwt-secret
        volumeMounts:
        - name: mythic-data
          mountPath: /app/uploaded_files
        - name: mythic-logs
          mountPath: /app/logs
        resources:
          requests:
            memory: "1Gi"
            cpu: "500m"
          limits:
            memory: "2Gi"
            cpu: "1000m"
        livenessProbe:
          httpGet:
            path: /health
            port: 17443
          initialDelaySeconds: 60
          periodSeconds: 30
        readinessProbe:
          httpGet:
            path: /health
            port: 17443
          initialDelaySeconds: 30
          periodSeconds: 10
      volumes:
      - name: mythic-data
        persistentVolumeClaim:
          claimName: mythic-data-pvc
      - name: mythic-logs
        persistentVolumeClaim:
          claimName: mythic-logs-pvc
---
apiVersion: v1
kind: Service
metadata:
  name: mythic-server
  namespace: mythic-c2
  labels:
    app: mythic-server
spec:
  ports:
  - port: 17443
    targetPort: 17443
    protocol: TCP
    name: api
  - port: 17444
    targetPort: 17444
    protocol: TCP
    name: grpc
  selector:
    app: mythic-server
EOF
    
    check_command "Mythic Server deployment"
    
    # Deploy Mythic UI
    log "Deploying Mythic UI..."
    oc apply -f - <<EOF
apiVersion: apps/v1
kind: Deployment
metadata:
  name: mythic-ui
  namespace: mythic-c2
  labels:
    app: mythic-ui
    component: ui
spec:
  replicas: 1
  selector:
    matchLabels:
      app: mythic-ui
  template:
    metadata:
      labels:
        app: mythic-ui
    spec:
      containers:
      - name: mythic-ui
        image: mythic-ui:latest
        ports:
        - containerPort: 3000
          name: http
        env:
        - name: REACT_APP_MYTHIC_API_HOST
          value: "mythic-server"
        - name: REACT_APP_MYTHIC_API_PORT
          value: "17443"
        - name: REACT_APP_MYTHIC_API_GRPC_HOST
          value: "mythic-server"
        - name: REACT_APP_MYTHIC_API_GRPC_PORT
          value: "17444"
        resources:
          requests:
            memory: "256Mi"
            cpu: "250m"
          limits:
            memory: "512Mi"
            cpu: "500m"
        livenessProbe:
          httpGet:
            path: /
            port: 3000
          initialDelaySeconds: 30
          periodSeconds: 30
        readinessProbe:
          httpGet:
            path: /
            port: 3000
          initialDelaySeconds: 10
          periodSeconds: 10
---
apiVersion: v1
kind: Service
metadata:
  name: mythic-ui
  namespace: mythic-c2
  labels:
    app: mythic-ui
spec:
  ports:
  - port: 3000
    targetPort: 3000
    protocol: TCP
    name: http
  selector:
    app: mythic-ui
EOF
    
    check_command "Mythic UI deployment"
}

# Function to create routes
create_routes() {
    log "Creating OpenShift routes..."
    
    oc apply -f - <<EOF
apiVersion: route.openshift.io/v1
kind: Route
metadata:
  name: mythic-ui
  namespace: mythic-c2
  labels:
    app: mythic-ui
spec:
  host: mythic-ui.baker-street-labs.local
  to:
    kind: Service
    name: mythic-ui
    weight: 100
  port:
    targetPort: http
  tls:
    termination: edge
    insecureEdgeTerminationPolicy: Redirect
---
apiVersion: route.openshift.io/v1
kind: Route
metadata:
  name: mythic-api
  namespace: mythic-c2
  labels:
    app: mythic-server
spec:
  host: mythic-api.baker-street-labs.local
  to:
    kind: Service
    name: mythic-server
    weight: 100
  port:
    targetPort: api
  tls:
    termination: edge
    insecureEdgeTerminationPolicy: Redirect
EOF
    
    check_command "Routes creation"
}

# Function to wait for deployment
wait_for_deployment() {
    log "Waiting for deployments to be ready..."
    
    # Wait for PostgreSQL
    log "Waiting for PostgreSQL..."
    oc wait --for=condition=available --timeout=300s deployment/mythic-postgres -n mythic-c2
    check_command "PostgreSQL readiness"
    
    # Wait for RabbitMQ
    log "Waiting for RabbitMQ..."
    oc wait --for=condition=available --timeout=300s deployment/mythic-rabbitmq -n mythic-c2
    check_command "RabbitMQ readiness"
    
    # Wait for Mythic Server
    log "Waiting for Mythic Server..."
    oc wait --for=condition=available --timeout=600s deployment/mythic-server -n mythic-c2
    check_command "Mythic Server readiness"
    
    # Wait for Mythic UI
    log "Waiting for Mythic UI..."
    oc wait --for=condition=available --timeout=300s deployment/mythic-ui -n mythic-c2
    check_command "Mythic UI readiness"
}

# Function to display status
display_status() {
    log "Mythic C2 deployment completed successfully!"
    log ""
    log "=== Deployment Status ==="
    oc get pods -n mythic-c2
    log ""
    log "=== Services ==="
    oc get services -n mythic-c2
    log ""
    log "=== Routes ==="
    oc get routes -n mythic-c2
    log ""
    log "=== Access Information ==="
    log "Mythic UI: https://mythic-ui.baker-street-labs.local"
    log "Mythic API: https://mythic-api.baker-street-labs.local"
    log "RabbitMQ Management: http://mythic-rabbitmq:15672"
    log ""
    log "Passwords have been saved to: mythic-passwords.txt"
    log ""
    log "=== Next Steps ==="
    log "1. Access Mythic UI to complete initial setup"
    log "2. Install agents using: oc exec -it deployment/mythic-server -n mythic-c2 -- ./mythic-cli install github <agent-url>"
    log "3. Configure C2 profiles as needed"
    log "4. Monitor logs using: oc logs -f deployment/mythic-server -n mythic-c2"
}

# Main execution
main() {
    log "=== Baker Street Labs - Mythic C2 OpenShift Deployment ==="
    log "This script addresses all issues from the original mythic_setup.sh"
    log ""
    
    # Check prerequisites
    check_oc
    
    # Deploy components
    create_namespace
    create_secrets
    deploy_infrastructure
    create_buildconfig
    start_builds
    deploy_mythic
    create_routes
    wait_for_deployment
    display_status
    
    log_success "Mythic C2 deployment completed successfully!"
}

# Run main function
main "$@" 