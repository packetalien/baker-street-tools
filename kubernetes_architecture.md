# Baker Street Cyber Range - Kubernetes Architecture

## Overview
This document outlines the proposed Kubernetes architecture for the Baker Street cyber range, transitioning from individual Docker containers to a managed Kubernetes cluster.

## Cluster Architecture

### Infrastructure
- **Control Plane**: 1 node (master)
- **Worker Nodes**: 2-3 nodes
- **Storage**: Local storage with PersistentVolumes
- **Network**: Calico CNI for pod networking
- **Ingress**: NGINX Ingress Controller

## Namespace Strategy

### argyle.local Namespace
**Purpose**: Moriarty's network - fake services for academic research

**Services:**
- `argyle-detective-agency` (Web Application)
- `argyle-ca` (Certificate Authority)
- `argyle-mail` (Email System)
- `argyle-db` (Database)

### bakerstreet.local Namespace
**Purpose**: Sherlock's network - legitimate security tools

**Services:**
- `bakerstreet-detectives` (Web Application)
- `bakerstreet-ca` (Certificate Authority)
- `bakerstreet-mail` (Email System)
- `openvas` (Vulnerability Scanner)
- `nmap-web` (Network Scanner)
- `ollama` (AI Services)
- `open-webui` (AI Interface)
- `prometheus` (Monitoring)
- `grafana` (Dashboards)

### monitoring Namespace
**Purpose**: Centralized monitoring and logging

**Services:**
- `elasticsearch` (Log Aggregation)
- `kibana` (Log Visualization)
- `logstash` (Log Processing)
- `elasticsearch-metrics` (Metrics Storage)

## Service Architecture

### Ingress Configuration
```yaml
# argyle.local ingress
apiVersion: networking.k8s.io/v1
kind: Ingress
metadata:
  name: argyle-ingress
  namespace: argyle
  annotations:
    nginx.ingress.kubernetes.io/ssl-redirect: "true"
    cert-manager.io/cluster-issuer: "argyle-ca"
spec:
  tls:
  - hosts:
    - argyle.local
    secretName: argyle-tls
  rules:
  - host: argyle.local
    http:
      paths:
      - path: /
        pathType: Prefix
        backend:
          service:
            name: argyle-detective-agency
            port:
              number: 80
```

### Certificate Management
- **cert-manager** for automatic SSL certificate generation
- **ClusterIssuer** resources for each domain
- **Let's Encrypt** integration for production certificates

### Storage Strategy
```yaml
# PersistentVolume for Elasticsearch
apiVersion: v1
kind: PersistentVolume
metadata:
  name: elasticsearch-pv
spec:
  capacity:
    storage: 10Gi
  accessModes:
    - ReadWriteOnce
  hostPath:
    path: /data/elasticsearch
```

## Deployment Strategy

### Phase 1: Foundation (Week 1)
1. **Install MicroK8s**
   ```bash
   sudo snap install microk8s --classic
   sudo usermod -a -G microk8s $USER
   sudo chown -f -R $USER ~/.kube
   ```

2. **Enable Essential Add-ons**
   ```bash
   microk8s enable dns ingress storage
   microk8s enable cert-manager
   ```

3. **Deploy Monitoring Stack**
   - Elasticsearch (3 replicas)
   - Kibana
   - Prometheus + Grafana

### Phase 2: Domain Services (Week 2)
1. **Deploy Certificate Authorities**
   - argyle-ca
   - bakerstreet-ca

2. **Deploy Email Systems**
   - Postfix + Dovecot
   - Roundcube webmail

### Phase 3: Applications (Week 3)
1. **Deploy Web Applications**
   - Argyle Detective Agency
   - Baker Street Detectives

2. **Deploy Security Tools**
   - OpenVAS
   - Nmap web interface

### Phase 4: AI Services (Week 4)
1. **Deploy AI Stack**
   - Ollama
   - Open WebUI

## Resource Requirements

### Minimum Cluster Specs
- **Control Plane**: 2 CPU, 4GB RAM, 20GB Storage
- **Worker Nodes**: 4 CPU, 8GB RAM, 50GB Storage each
- **Total**: 14 CPU, 28GB RAM, 170GB Storage

### Resource Limits
```yaml
resources:
  requests:
    memory: "256Mi"
    cpu: "250m"
  limits:
    memory: "512Mi"
    cpu: "500m"
```

## Migration Plan

### Current State → Kubernetes
1. **Backup Current Data**
   - Elasticsearch indices
   - Application data
   - SSL certificates

2. **Create Kubernetes Manifests**
   - Convert Docker Compose to K8s resources
   - Update environment variables
   - Configure persistent storage

3. **Gradual Migration**
   - Deploy monitoring first
   - Migrate one service at a time
   - Validate functionality

4. **DNS Configuration**
   - Update DNS records
   - Configure ingress controllers
   - Test SSL certificates

## Benefits of This Approach

### Operational Benefits
- **Centralized Management**: Single point of control
- **Scalability**: Easy horizontal scaling
- **Reliability**: Built-in health checks and auto-restart
- **Security**: RBAC, network policies, secrets management

### Development Benefits
- **Consistent Environment**: Same config across dev/staging/prod
- **Easy Rollbacks**: Version-controlled deployments
- **Resource Efficiency**: Better resource utilization
- **Service Mesh Ready**: Future Istio integration

### Monitoring Benefits
- **Built-in Metrics**: Kubernetes metrics API
- **Log Aggregation**: Centralized logging
- **Health Monitoring**: Liveness and readiness probes
- **Alerting**: Prometheus + AlertManager

## Next Steps

1. **Evaluate Current Server Resources**
   - Check if current server can handle K8s
   - Plan for additional resources if needed

2. **Create Migration Scripts**
   - Backup scripts
   - K8s manifest generation
   - DNS update scripts

3. **Test Environment Setup**
   - Deploy K8s on test server
   - Validate all services work
   - Performance testing

4. **Production Migration**
   - Schedule maintenance window
   - Execute migration plan
   - Post-migration validation

## Risk Mitigation

### High Availability
- **Multiple Worker Nodes**: Prevent single point of failure
- **Persistent Storage**: Data survives pod restarts
- **Health Checks**: Automatic service recovery

### Backup Strategy
- **ETCD Backups**: Cluster state backup
- **PersistentVolume Backups**: Application data backup
- **Configuration Backups**: K8s manifests backup

### Rollback Plan
- **Previous Versions**: Keep old Docker setup ready
- **DNS Rollback**: Quick DNS record changes
- **Data Migration**: Reverse migration scripts

## Conclusion

Given the current complexity and future growth plans, Kubernetes provides:
- **Better Resource Management**
- **Easier Service Discovery**
- **Built-in Monitoring**
- **Future-Proof Architecture**

The migration effort is justified by the operational benefits and scalability requirements of the Baker Street cyber range. 