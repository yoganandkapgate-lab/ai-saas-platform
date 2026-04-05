# Kubernetes - Production Resilience & Disaster Recovery

## 1. Canary Deployments (Argo Rollouts)
```yaml
# k8s/13-canary.yaml
apiVersion: argoproj.io/v1alpha1
kind: Rollout
metadata:
  name: bot-factory-api
  namespace: bot-factory
spec:
  replicas: 10
  strategy:
    canary:
      maxSurge: "25%"
      maxUnavailable: 0
      canaryMetadata:
        labels:
          version: canary
      stableMetadata:
        labels:
          version: stable
      trafficRouting:
        nginx:
          stableIngress: bot-factory-ingress
          additionalIngressAnnotations:
            canary-by-header: X-Canary
      steps:
      - setWeight: 10
      - pause: {duration: 5m}
        analysis:
          templates:
            - templateName: success-rate
          args:
            - name: service-name
              value: bot-factory-api-canary
      - setWeight: 30
      - pause: {duration: 5m}
      - setWeight: 50
      - pause: {duration: 5m}
      - setWeight: 100
  selector:
    matchLabels:
      app: bot-factory-api
  template:
    metadata:
      labels:
        app: bot-factory-api
    spec:
      containers:
      - name: api
        image: bot-factory:v0.2.0
        ports:
        - containerPort: 8000
---
apiVersion: argoproj.io/v1alpha1
kind: AnalysisTemplate
metadata:
  name: success-rate
  namespace: bot-factory
spec:
  args:
  - name: service-name
  metrics:
  - name: success-rate
    interval: 1m
    successCondition: result[0] >= 0.99
    failureLimit: 3
    provider:
      prometheus:
        address: http://prometheus:9090
        query: |
          sum(rate(http_requests_total{service="{{args.service-name}}",status=~"2.."}[5m])) 
          / 
          sum(rate(http_requests_total{service="{{args.service-name}}"}[5m]))
  - name: latency
    interval: 1m
    successCondition: result[0] <= 200
    failureLimit: 3
    provider:
      prometheus:
        address: http://prometheus:9090
        query: |
          histogram_quantile(0.95, 
            sum(rate(http_request_duration_seconds_bucket{service="{{args.service-name}}"}[5m])) by (le)
          )
```

## 2. Chaos Engineering (LitmusChaos)
```yaml
# k8s/14-chaos.yaml
apiVersion: litmuschaos.io/v1alpha1
kind: ChaosEngine
metadata:
  name: kafka-failover-chaos
  namespace: bot-factory
spec:
  appinfo:
    appns: bot-factory
    applabel: app=kafka
  chaosServiceAccount: litmus-admin
  experiments:
  - name: kafka-chaos
    spec:
      components:
        env:
        - name: KAFKA_REPLICATION_FACTOR
          value: "1"
        - name: TOTAL_CHAOS_DURATION
          value: "30"
        - name: CHAOS_INTERVAL
          value: "10"
---
apiVersion: litmuschaos.io/v1alpha1
kind: ChaosEngine
metadata:
  name: pod-kill-chaos
  namespace: bot-factory
spec:
  appinfo:
    appns: bot-factory
    applabel: app=bot-factory-api
  chaosServiceAccount: litmus-admin
  experiments:
  - name: pod-delete
    spec:
      components:
        env:
        - name: TOTAL_CHAOS_DURATION
          value: "30"
        - name: CHAOS_INTERVAL
          value: "10"
        - name: FORCE
          value: "false"
---
# LitmusChaos RBAC
apiVersion: v1
kind: ServiceAccount
metadata:
  name: litmus-admin
  namespace: bot-factory
---
apiVersion: rbac.authorization.k8s.io/v1
kind: Role
metadata:
  name: litmus-admin
  namespace: bot-factory
rules:
- apiGroups: ["*"]
  resources: ["*"]
  verbs: ["*"]
---
apiVersion: rbac.authorization.k8s.io/v1
kind: RoleBinding
metadata:
  name: litmus-admin
  namespace: bot-factory
subjects:
- kind: ServiceAccount
  name: litmus-admin
roleRef:
  kind: Role
  name: litmus-admin
  apiGroup: rbac.authorization.k8s.io
```

## 3. Backup & Restore (pg_dump + WAL to S3)
```yaml
# k8s/15-backup.yaml
apiVersion: v1
kind: ConfigMap
metadata:
  name: backup-scripts
  namespace: bot-factory
data:
  backup.sh: |
    #!/bin/bash
    set -e
    
    DATE=$(date +%Y%m%d_%H%M%S)
    S3_BUCKET="s3://bot-factory-backups"
    
    # Full pg_dump
    pg_dump -U postgres -Fc ai_saas > /backups/full_backup_${DATE}.dump
    
    # Upload to S3
    aws s3 cp /backups/full_backup_${DATE}.dump ${S3_BUCKET}/full/
    
    # Cleanup old local backups (keep 7 days)
    find /backups -type f -mtime +7 -delete
    
    echo "Backup completed: ${DATE}"
    
  restore.sh: |
    #!/bin/bash
    set -e
    
    BACKUP_FILE=$1
    S3_BUCKET="s3://bot-factory-backups"
    
    # Download from S3
    aws s3 cp ${S3_BUCKET}/full/${BACKUP_FILE} /backups/
    
    # Restore
    pg_restore -U postgres -d ai_saas -c /backups/${BACKUP_FILE}
    
    echo "Restore completed: ${BACKUP_FILE}"
---
apiVersion: batch/v1
kind: CronJob
metadata:
  name: postgres-backup
  namespace: bot-factory
spec:
  schedule: "0 2 * * *"  # Daily at 2 AM
  successfulJobsHistoryLimit: 3
  failedJobsHistoryLimit: 3
  jobTemplate:
    spec:
      template:
        spec:
          serviceAccountName: backup-sa
          containers:
          - name: backup
            image: postgres:16-alpine
            env:
            - name: PGPASSWORD
              valueFrom:
                secretKeyRef:
                  name: bot-factory-secrets
                  key: postgres-password
            command: ["/bin/sh", "/scripts/backup.sh"]
            volumeMounts:
            - name: scripts
              mountPath: /scripts
            - name: backup-storage
              mountPath: /backups
          volumes:
          - name: scripts
            configMap:
              name: backup-scripts
              defaultMode: 0755
          - name: backup-storage
            emptyDir: {}
          restartPolicy: OnFailure
---
apiVersion: v1
kind: ServiceAccount
metadata:
  name: backup-sa
  namespace: bot-factory
---
apiVersion: rbac.authorization.k8s.io/v1
kind: Role
metadata:
  name: backup-role
  namespace: bot-factory
rules:
- apiGroups: [""]
  resources: ["pods"]
  verbs: ["get", "list"]
---
apiVersion: rbac.authorization.k8s.io/v1
kind: RoleBinding
metadata:
  name: backup-rolebinding
  namespace: bot-factory
subjects:
- kind: ServiceAccount
  name: backup-sa
roleRef:
  kind: Role
  name: backup-role
  apiGroup: rbac.authorization.k8s.io
```

## 4. PodDisruptionBudget (Min replicas during node drain)
```yaml
# k8s/16-pdb.yaml
apiVersion: policy/v1
kind: PodDisruptionBudget
metadata:
  name: api-pdb
  namespace: bot-factory
spec:
  minAvailable: 2
  selector:
    matchLabels:
      app: bot-factory-api
---
apiVersion: policy/v1
kind: PodDisruptionBudget
metadata:
  name: celery-pdb
  namespace: bot-factory
spec:
  minAvailable: 1
  selector:
    matchLabels:
      app: celery-worker
---
apiVersion: policy/v1
kind: PodDisruptionBudget
metadata:
  name: kafka-pdb
  namespace: bot-factory
spec:
  minAvailable: 0  # Kafka can have 0 during rolling update
  maxUnavailable: 1
  selector:
    app: kafka
```

## 5. Fine-tuned Readiness/Liveness Probes
```yaml
# k8s/17-probes.yaml (Updated API deployment)
apiVersion: apps/v1
kind: Deployment
metadata:
  name: bot-factory-api
  namespace: bot-factory
spec:
  replicas: 3
  selector:
    matchLabels:
      app: bot-factory-api
  template:
    metadata:
      labels:
        app: bot-factory-api
    spec:
      containers:
      - name: api
        image: bot-factory:v0.2.0
        ports:
        - containerPort: 8000
        # Fine-tuned probes
        livenessProbe:
          httpGet:
            path: /health
            port: 8000
          initialDelaySeconds: 30
          periodSeconds: 10
          failureThreshold: 3  # 30s before restart
          successThreshold: 1
          timeoutSeconds: 5
        readinessProbe:
          httpGet:
            path: /health
            port: 8000
          initialDelaySeconds: 5
          periodSeconds: 5
          failureThreshold: 2  # 10s before not receiving traffic
          successThreshold: 1
          timeoutSeconds: 3
        startupProbe:
          httpGet:
            path: /health
            port: 8000
          failureThreshold: 30  # 30 * 10s = 5 min max startup
          periodSeconds: 10
          successThreshold: 1
          timeoutSeconds: 3
        resources:
          requests:
            memory: "256Mi"
            cpu: "250m"
          limits:
            memory: "512Mi"
            cpu: "500m"
---
# Celery worker with probe
apiVersion: apps/v1
kind: Deployment
metadata:
  name: celery-worker
  namespace: bot-factory
spec:
  replicas: 2
  selector:
    matchLabels:
      app: celery-worker
  template:
    metadata:
      labels:
        app: celery-worker
    spec:
      containers:
      - name: worker
        image: bot-factory:latest
        command: ["celery", "-A", "app.config.celery_app", "worker", "--loglevel=info"]
        # Worker doesn't need HTTP probes, use exec check
        livenessProbe:
          exec:
            command:
            - sh
            - -c
            - celery -A app.config.celery_app inspect ping || exit 1
          initialDelaySeconds: 60
          periodSeconds: 30
          failureThreshold: 3
          timeoutSeconds: 10
        readinessProbe:
          exec:
            command:
            - sh
            - -c
            - celery -A app.config.celery_app inspect active || exit 1
          initialDelaySeconds: 30
          periodSeconds: 15
          failureThreshold: 2
          timeoutSeconds: 10
```

## 6. Disaster Recovery Plan
```yaml
# k8s/18-disaster-recovery.md (Documentation)
# NOTE: This is a markdown document, not a Kubernetes manifest

# ============================================================
# DISASTER RECOVERY PLAN - Bot Factory Platform
# ============================================================

## RTO (Recovery Time Objective)
- Critical: 15 minutes (API, Kafka)
- High: 1 hour (PostgreSQL, Redis)
- Medium: 4 hours (Workers, Frontend)

## RPO (Recovery Point Objective)
- PostgreSQL: 1 hour (WAL archiving)
- Redis: 5 minutes (AOF persistence)
- S3 Backups: 24 hours (daily backups)

## Recovery Procedures

### 1. API Pod Crash
```bash
# Auto-handled by K8s
# If > 3 pods down, PagerDuty alerts
kubectl rollout restart deployment/bot-factory-api -n bot-factory
```

### 2. Database Failure
```bash
# Stop traffic
kubectl scale deployment bot-factory-api --replicas=0 -n bot-factory

# Restore from latest backup
kubectl exec -it postgres-0 -n bot-factory -- bash
pg_restore -d ai_saas /backups/latest.dump

# Resume traffic
kubectl scale deployment bot-factory-api --replicas=3 -n bot-factory
```

### 3. Kafka Cluster Failure
```bash
# Check pod status
kubectl get pods -n bot-factory -l app=kafka

# If pod stuck, force delete
kubectl delete pod kafka-0 -n bot-factory --force --grace-period=0

# Wait for StatefulSet to recreate
kubectl rollout status statefulset/kafka -n bot-factory
```

### 4. Multi-Region Failover (Advanced)
```
Region A (Primary)          Region B (Standby)
├── API (3 replicas)       ├── API (0 replicas, scaled up on failover)
├── Kafka                  ├── Kafka (replica)
├── PostgreSQL (primary)   └── PostgreSQL (replica)

# DNS failover via Route53
# Change weighted routing on failure
```

### 5. Full Region Outage
```bash
# Scale up standby region
kubectl scale deployment bot-factory-api --replicas=5 -n bot-factory

# Update DNS to point to Region B
# Update CDN to point to Region B frontend

# Estimated time: 15-30 minutes
```

## Testing Schedule
- Monthly: Full DR drill (documented)
- Weekly: Backup restore test
- Daily: Chaos experiments (non-production)

## Contact Escalation
1. On-call Engineer (PagerDuty)
2. Platform Lead
3. CTO

## Runbooks Location
/share/dr-runbooks/
├── api-crash.md
├── database-failure.md
├── kafka-outage.md
└── full-region-outage.md
```

## 7. Updated API with all features
```yaml
# k8s/01-api-deployment.yaml (Complete version)
apiVersion: apps/v1
kind: Deployment
metadata:
  name: bot-factory-api
  namespace: bot-factory
  labels:
    app: bot-factory-api
    version: v0.2.0
spec:
  replicas: 3
  revisionHistoryLimit: 5  # Keep 5 previous versions for rollback
  selector:
    matchLabels:
      app: bot-factory-api
  strategy:
    type: RollingUpdate
    rollingUpdate:
      maxSurge: 25%
      maxUnavailable: 0
  template:
    metadata:
      labels:
        app: bot-factory-api
        version: v0.2.0
    spec:
      affinity:
        podAntiAffinity:
          preferredDuringSchedulingIgnoredDuringExecution:
          - weight: 100
            podAffinityTerm:
              labelSelector:
                matchExpressions:
                - key: app
                  operator: In
                  values:
                  - bot-factory-api
              topologyKey: topology.kubernetes.io/zone
      containers:
      - name: api
        image: bot-factory:v0.2.0
        ports:
        - containerPort: 8000
          name: http
        env:
        - name: POD_NAME
          valueFrom:
            fieldRef:
              fieldPath: metadata.name
        - name: POD_NAMESPACE
          valueFrom:
            fieldRef:
              fieldPath: metadata.namespace
        livenessProbe:
          httpGet:
            path: /health
            port: 8000
          initialDelaySeconds: 30
          periodSeconds: 10
          failureThreshold: 3
          timeoutSeconds: 5
        readinessProbe:
          httpGet:
            path: /health
            port: 8000
          initialDelaySeconds: 5
          periodSeconds: 5
          failureThreshold: 2
          timeoutSeconds: 3
        startupProbe:
          httpGet:
            path: /health
            port: 8000
          failureThreshold: 30
          periodSeconds: 10
          timeoutSeconds: 3
        resources:
          requests:
            memory: "256Mi"
            cpu: "250m"
          limits:
            memory: "512Mi"
            cpu: "500m"
        envFrom:
        - secretRef:
            name: bot-factory-secrets
      topologySpreadConstraints:
      - maxSkew: 1
        topologyKey: topology.kubernetes.io/zone
        whenUnsatisfiable: DoNotSchedule
        labelSelector:
          matchLabels:
            app: bot-factory-api
```

---

## Summary of New Features

| Feature | File | Purpose |
|---------|------|---------|
| Canary Deployments | `13-canary.yaml` | 10% traffic rollout, automated analysis |
| Chaos Testing | `14-chaos.yaml` | LitmusChaos for Kafka/pod failures |
| Backup & Restore | `15-backup.yaml` | Daily pg_dump to S3 via CronJob |
| PodDisruptionBudget | `16-pdb.yaml` | Min replicas during disruptions |
| Fine-tuned Probes | `17-probes.yaml` | Startup + Liveness + Readiness |
| Disaster Recovery | `18-disaster-recovery.md` | RTO/RPO, runbooks, escalation |
| Enhanced API Deploy | `01-api-deployment.yaml` | Anti-affinity, topology spread, revision history |