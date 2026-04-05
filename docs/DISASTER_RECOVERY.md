# Bot Factory - Disaster Recovery Plan

## Overview
This document outlines the disaster recovery procedures for the Bot Factory platform.

---

## Objectives

| Metric | Target | Description |
|--------|--------|-------------|
| **RTO** | 15 min - 4 hours | Time to restore service |
| **RPO** | 1 hour - 24 hours | Maximum data loss acceptable |

---

## Recovery Priority

| Priority | Component | RTO | RPO |
|----------|-----------|-----|-----|
| Critical | API, Kafka | 15 min | 1 hour |
| High | PostgreSQL, Redis | 1 hour | 1 hour |
| Medium | Workers, Frontend | 4 hours | 24 hours |

---

## Backup Strategy

### PostgreSQL
```yaml
# Daily full backup at 2 AM
# WAL archiving every 5 minutes
# Retain: 30 days on S3

Schedule: 0 2 * * *
S3 Bucket: s3://bot-factory-backups/postgres/
```

### Redis
```yaml
# AOF persistence every 1 second
# RDB snapshot every 5 minutes
# Persistence: appendonly.aof + dump.rdb
```

### Application
```yaml
# ConfigMaps backed up via GitOps
# Secrets in Vault (encrypted)
# Docker images in registry (with retention policy)
```

---

## Failure Scenarios

### 1. API Pod Crash
**Detection:** K8s auto-restarts, HPA scales up if needed

**Manual Steps:**
```bash
# If pods not recovering
kubectl rollout restart deployment/bot-factory-api -n bot-factory

# Check logs
kubectl logs -l app=bot-factory-api -n bot-factory --tail=100
```

**Expected Recovery:** Automatic (K8s handles)

---

### 2. Database Failure
**Detection:** API returns 500 errors, connection timeouts

**Manual Steps:**
```bash
# 1. Stop traffic to API
kubectl scale deployment bot-factory-api --replicas=0 -n bot-factory

# 2. Identify latest backup
aws s3 ls s3://bot-factory-backups/postgres/full/

# 3. Restore (choose one)
# Option A: Full restore
kubectl exec -it postgres-0 -n bot-factory -- \
  sh -c 'pg_restore -U postgres -d ai_saas < /backups/latest.dump'

# Option B: Point-in-time (if WAL enabled)
kubectl exec -it postgres-0 -n bot-factory -- \
  psql -U postgres -c "SELECT pg_restore_point_in_time('2024-01-15 10:00:00')"

# 4. Resume traffic
kubectl scale deployment bot-factory-api --replicas=3 -n bot-factory
```

**Expected Recovery:** 30-60 minutes

---

### 3. Kafka Cluster Failure
**Detection:** Consumer lag increasing, message processing stopped

**Manual Steps:**
```bash
# 1. Check pod status
kubectl get pods -n bot-factory -l app=kafka

# 2. Check topics
kubectl exec -it kafka-0 -n bot-factory -- \
  kafka-topics --list --bootstrap-server localhost:9092

# 3. If pod stuck, force recreate
kubectl delete pod kafka-0 -n bot-factory --force --grace-period=0

# 4. Wait for StatefulSet
kubectl rollout status statefulset/kafka -n bot-factory

# 5. Verify consumer groups
kubectl exec -it kafka-0 -n bot-factory -- \
  kafka-consumer-groups --bootstrap-server localhost:9092 --list
```

**Expected Recovery:** 10-15 minutes

---

### 4. Redis Cache Failure
**Detection:** API slow, high DB load

**Manual Steps:**
```bash
# 1. Check Redis pods
kubectl get pods -n bot-factory -l app=redis

# 2. Restart Redis
kubectl rollout restart deployment redis -n bot-factory

# 3. Verify connectivity
kubectl exec -it redis-0 -n bot-factory -- redis-cli ping
```

**Expected Recovery:** 2-5 minutes

---

### 5. Full Region Outage (Multi-Region Setup)

**Detection:** All pods in region unresponsive

**Manual Steps:**
```bash
# 1. Activate DR region
# Update Kubernetes context
kubectl config use-context dr-cluster

# 2. Scale up API
kubectl scale deployment bot-factory-api --replicas=5 -n bot-factory

# 3. Update DNS (Route53)
aws route53 change-resource-record-sets \
  --hosted-zone-id Z1234567890 \
  --change-batch file://dns-failover.json

# 4. Verify
curl https://api.botfactory.example.com/health
```

**Expected Recovery:** 15-30 minutes

---

## Testing Schedule

| Test | Frequency | Team |
|------|-----------|------|
| Backup restore | Weekly | DevOps |
| Chaos injection | Monthly | Platform |
| Full DR drill | Quarterly | All |

---

## Escalation

```
1. PagerDuty → On-call Engineer
2. Platform Lead (if no response in 15 min)
3. CTO (if no response in 30 min)
```

---

## Runbooks

See related files in `/share/dr-runbooks/`:
- `api-crash.md`
- `database-failure.md`
- `kafka-outage.md`
- `redis-failure.md`
- `full-region-outage.md`