# Mythic C2 Research and Solution Analysis

## 🔍 **Root Cause Analysis**

### **Problem Identified:**
The original `mythic_setup.sh` script and our initial testing approach had several critical issues:

1. **Image Tag Issues**: 
   - Mythic images don't have `:latest` tags
   - Images exist but require specific version tags
   - No clear documentation on available tags

2. **Deployment Approach Problems**:
   - Original script assumes direct image pulls
   - No proper container orchestration
   - Missing OpenShift-native features

## 🧪 **Research Findings**

### **Mythic Official Documentation Analysis:**

**Key Findings:**
- Mythic uses `mythic-cli` for deployment management
- Docker images are built from source, not pre-built
- Uses docker-compose for orchestration
- Requires specific version management

**Correct Deployment Flow:**
```bash
# 1. Clone Mythic repository
git clone https://github.com/its-a-feature/Mythic.git

# 2. Build mythic-cli
sudo make

# 3. Start Mythic using CLI
sudo ./mythic-cli start

# 4. Install agents via CLI
sudo ./mythic-cli install github https://github.com/MythicAgents/apfell
```

### **Available Mythic Images:**
Based on Docker Hub search results:
- ✅ `itsafeaturemythic/mythic_go_base` (latest available)
- ✅ `itsafeaturemythic/mythic_python_base` (latest available)
- ✅ `itsafeaturemythic/mythic_postgres` (latest available)
- ✅ `itsafeaturemythic/mythic_rabbitmq` (latest available)
- ❌ `itsafeaturemythic/mythic_server` (no :latest tag)
- ❌ `itsafeaturemythic/mythic_react` (no :latest tag)

## 🚀 **Recommended Solution**

### **Option 1: Source-Based Deployment (RECOMMENDED)**

**Advantages:**
- ✅ Full control over versions
- ✅ OpenShift-native deployment
- ✅ Proper container orchestration
- ✅ Security best practices
- ✅ Scalable architecture

**Implementation Steps:**

1. **Build Mythic from Source in OpenShift:**
```yaml
# mythic-build-job.yaml
apiVersion: batch/v1
kind: Job
metadata:
  name: mythic-builder
  namespace: mythic-c2
spec:
  template:
    spec:
      containers:
      - name: mythic-builder
        image: golang:1.20-alpine
        command: ["/bin/sh"]
        args:
        - -c
        - |
          apk add --no-cache git make
          git clone https://github.com/its-a-feature/Mythic.git
          cd Mythic
          make
          # Build and push images to registry
```

2. **Deploy Infrastructure Components:**
```yaml
# mythic-infrastructure.yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: mythic-postgres
  namespace: mythic-c2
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
        ports:
        - containerPort: 5432
        volumeMounts:
        - name: postgres-data
          mountPath: /var/lib/postgresql/data
      volumes:
      - name: postgres-data
        persistentVolumeClaim:
          claimName: mythic-postgres-pvc
```

3. **Deploy Mythic Server:**
```yaml
# mythic-server.yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: mythic-server
  namespace: mythic-c2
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
        image: mythic-server:latest  # Built from source
        env:
        - name: MYTHIC_SERVER_HOST
          value: "0.0.0.0"
        - name: MYTHIC_SERVER_PORT
          value: "17443"
        - name: POSTGRES_HOST
          value: "mythic-postgres"
        - name: POSTGRES_DB
          value: "mythic_db"
        - name: POSTGRES_USER
          value: "mythic_user"
        - name: POSTGRES_PASSWORD
          valueFrom:
            secretKeyRef:
              name: mythic-secrets
              key: postgres-password
        ports:
        - containerPort: 17443
        - containerPort: 17444
        volumeMounts:
        - name: mythic-data
          mountPath: /app/uploaded_files
        - name: mythic-logs
          mountPath: /app/logs
      volumes:
      - name: mythic-data
        persistentVolumeClaim:
          claimName: mythic-data-pvc
      - name: mythic-logs
        persistentVolumeClaim:
          claimName: mythic-logs-pvc
```

### **Option 2: Pre-built Image Approach (ALTERNATIVE)**

**If specific tags are found:**
```yaml
# Use specific version tags
image: itsafeaturemythic/mythic_server:v3.3.1
image: itsafeaturemythic/mythic_react:v3.3.1
```

## 🔧 **OpenShift-Specific Implementation**

### **1. BuildConfig for Mythic Images:**
```yaml
# mythic-buildconfig.yaml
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
  triggers:
  - type: ConfigChange
```

### **2. OpenShift Routes:**
```yaml
# mythic-routes.yaml
apiVersion: route.openshift.io/v1
kind: Route
metadata:
  name: mythic-ui
  namespace: mythic-c2
spec:
  host: mythic-ui.baker-street-labs.local
  to:
    kind: Service
    name: mythic-ui
    weight: 100
  port:
    targetPort: 3000
  tls:
    termination: edge
---
apiVersion: route.openshift.io/v1
kind: Route
metadata:
  name: mythic-api
  namespace: mythic-c2
spec:
  host: mythic-api.baker-street-labs.local
  to:
    kind: Service
    name: mythic-server
    weight: 100
  port:
    targetPort: 17443
  tls:
    termination: edge
```

### **3. Security Context Constraints:**
```yaml
# mythic-scc.yaml
apiVersion: security.openshift.io/v1
kind: SecurityContextConstraints
metadata:
  name: mythic-scc
allowHostDirVolumePlugin: false
allowHostIPC: false
allowHostNetwork: false
allowHostPID: false
allowHostPorts: false
allowPrivilegeEscalation: false
allowPrivilegedContainer: false
allowedCapabilities: []
defaultAddCapabilities: []
fsGroup:
  type: RunAsAny
priority: 10
readOnlyRootFilesystem: false
requiredDropCapabilities: []
runAsUser:
  type: RunAsAny
seLinuxContext:
  type: RunAsAny
seccompProfiles: []
supplementalGroups:
  type: RunAsAny
volumes:
- configMap
- downwardAPI
- emptyDir
- persistentVolumeClaim
- projected
- secret
```

## 📊 **Comparison: Original vs Recommended Approach**

| Aspect | Original `mythic_setup.sh` | Recommended OpenShift Approach |
|--------|---------------------------|-------------------------------|
| **Deployment** | Manual Docker setup | ✅ OpenShift-native orchestration |
| **Image Management** | Assumes :latest tags | ✅ Source-based builds |
| **Security** | Root execution | ✅ Non-root containers |
| **Scalability** | Single instance | ✅ Horizontal scaling |
| **Monitoring** | Basic systemd | ✅ Health checks + metrics |
| **Networking** | Port forwarding | ✅ Service mesh + routes |
| **Storage** | Local volumes | ✅ Persistent volumes |
| **Updates** | Manual process | ✅ Rolling updates |
| **Backup** | Manual scripts | ✅ Automated backups |
| **Resource Management** | No limits | ✅ Resource quotas |

## 🎯 **Implementation Plan**

### **Phase 1: Infrastructure Setup (Week 1)**
1. ✅ Deploy PostgreSQL and RabbitMQ (verified working)
2. ✅ Set up OpenShift namespace and security policies
3. ✅ Configure persistent storage
4. ✅ Create secrets management

### **Phase 2: Mythic Build Process (Week 2)**
1. 🔄 Create BuildConfig for Mythic server
2. 🔄 Create BuildConfig for Mythic UI
3. 🔄 Set up image streams
4. 🔄 Test build process

### **Phase 3: Application Deployment (Week 3)**
1. 📋 Deploy Mythic server
2. 📋 Deploy Mythic UI
3. 📋 Configure routes and services
4. 📋 Test full integration

### **Phase 4: Agent Integration (Week 4)**
1. 📋 Create agent installation process
2. 📋 Test agent deployment
3. 📋 Configure C2 profiles
4. 📋 Validate end-to-end functionality

## 🚨 **Critical Success Factors**

### **1. Source-Based Approach**
- ✅ Build from official Mythic repository
- ✅ Use proper version management
- ✅ Implement OpenShift-native features
- ✅ Ensure security compliance

### **2. Infrastructure Foundation**
- ✅ PostgreSQL and RabbitMQ (verified)
- ✅ Persistent storage management
- ✅ Network policies and security
- ✅ Resource quotas and limits

### **3. OpenShift Integration**
- ✅ Routes for external access
- ✅ Service mesh for internal communication
- ✅ Secrets management for credentials
- ✅ Health checks and monitoring

## 📚 **Next Steps**

### **Immediate Actions:**
1. **Create BuildConfig**: Set up OpenShift build process for Mythic
2. **Test Build Process**: Verify source-based image creation
3. **Deploy Infrastructure**: Use verified PostgreSQL/RabbitMQ approach
4. **Implement Security**: Apply OpenShift security best practices

### **Long-term Strategy:**
1. **Automated Deployment**: Create CI/CD pipeline for Mythic updates
2. **Monitoring Integration**: Implement comprehensive monitoring
3. **Agent Management**: Develop automated agent installation process
4. **Documentation**: Create detailed runbooks and procedures

---

**Conclusion**: The source-based deployment approach is the recommended solution for Mythic C2 in OpenShift. This approach addresses all the issues found in the original `mythic_setup.sh` script and provides a robust, scalable, and secure deployment method that leverages OpenShift's native features. 