# AI SaaS Platform - Hybrid Cloud Architecture
## Bot Factory with AWS Credits + Local GPU

---

## Overview

This architecture uses **AWS free tier + $200 credits** for managed services, and **local HP Victus** for GPU-based Llama 3 fallback. Frontend deployed on **Netlify** (free), CI/CD with **GitHub Actions**, and webhook exposed via **Cloudflare Tunnel**.

### Monthly Cost: **~$15.50** (covered by credits for ~12 months)

---

## Architecture Diagram

```
┌─────────────────────────────────────────────────────────────────────────────────────────┐
│                                       USER (WhatsApp)                                     │
└────────────────────────────────────┬────────────────────────────────────────────────────┘
                                     │
                                     ▼
┌─────────────────────────────────────────────────────────────────────────────────────────┐
│                              CLOUDFLARE TUNNEL                                          │
│                         (Exposes EC2 to Internet)                                       │
│                    webhook.botfactory.me → EC2:8000                                   │
└────────────────────────────────────┬────────────────────────────────────────────────────┘
                                     │
                                     ▼
┌─────────────────────────────────────────────────────────────────────────────────────────┐
│                                     AWS (Managed Services)                              │
│                                                                                          │
│  ┌─────────────────────────────────────────────────────────────────────────────────┐   │
│  │  EC2 t4g.small ($15/mo) - FastAPI, Celery, n8n                                 │   │
│  │  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐                           │   │
│  │  │ FastAPI API  │  │ Celery Worker │  │    n8n       │                           │   │
│  │  │  :8000       │  │  (async)      │  │  (workflow) │                           │   │
│  │  └──────────────┘  └──────────────┘  └──────────────┘                           │   │
│  └─────────────────────────────────────────────────────────────────────────────────┘   │
│                        │                              │                                 │
│         ┌────────────┴─────────────┐     ┌────────────┴─────────────┐                   │
│         ▼                          ▼     ▼                          ▼                   │
│  ┌──────────────┐          ┌──────────────┐          ┌──────────────┐                 │
│  │ RDS PostgreSQL│          │ElastiCache   │          │     S3      │                 │
│  │ + pgvector   │          │   Redis      │          │  (backups)  │                 │
│  │ (Free Tier) │          │(Free Tier)   │          │  (~$0.50)   │                 │
│  └──────────────┘          └──────────────┘          └──────────────┘                 │
└────────────────────────────────────┬────────────────────────────────────────────────────┘
                                     │
                    ┌─────────────────┴─────────────────┐
                    │                                │
                    ▼                                ▼
         ┌──────────────────┐            ┌──────────────────┐
         │   NETLIFY        │            │   LOCAL (HP VICTUS)│
         │   (Frontend)     │            │                    │
         │   (Free)        │            │  ┌──────────────┐  │
         └──────────────────┘            │  │   Ollama     │  │
                                        │  │ Llama 3 8B   │  │
                                        │  │   (GPU)      │  │
                                        │  └──────────────┘  │
                                        │         │           │
                                        │         ▼           │
                                        │  ┌──────────────┐   │
                                        │  │  Tailscale   │   │
                                        │  │   VPN        │   │
                                        │  └──────────────┘   │
                                        └─────────────────────┘
                                                     │
                                                     ▼
                                        ┌─────────────────────────┐
                                        │  LLM Router (Fallback)   │
                                        │  Claude → Local Llama    │
                                        │  via Tailscale network  │
                                        └─────────────────────────┘
```

---

## AWS Components

### 1. RDS PostgreSQL (Free Tier)
- **Instance**: `db.t4g.micro`
- **Storage**: 20GB (gp3)
- **Features**: 
  - pgvector extension for RAG
  - Automated backups (7 days)
  - CloudWatch logs
- **Cost**: $0 (Free tier)

### 2. ElastiCache Redis (Free Tier)
- **Node**: `cache.t4g.micro`
- **Engine**: Redis 7.0
- **Features**:
  - Session cache
  - Rate limiting
  - Celery broker
- **Cost**: $0 (Free tier)

### 3. EC2 t4g.small ($15/month)
- **OS**: Amazon Linux 2023 (ARM64)
- **Services**:
  - FastAPI application
  - Celery worker
  - n8n (optional)
- **Storage**: 30GB gp3
- **Cost**: $15/month (from credits)

### 4. S3 Storage (~$0.50/month)
- **Purpose**: Database backups, static assets
- **Features**:
  - Versioning enabled
  - Server-side encryption
  - Lifecycle policies
- **Cost**: ~$0.50/month

---

## Local Setup (HP Victus)

### Requirements
- **GPU**: NVIDIA (8GB+ VRAM)
- **OS**: Ubuntu 22.04 or Windows with WSL2
- **RAM**: 16GB+
- **Storage**: 50GB SSD

### Setup Commands
```bash
# 1. Install Ollama
curl -fsSL https://ollama.com/install.sh | sh

# 2. Pull Llama 3 8B
ollama pull llama3:8b

# 3. Run Ollama service
ollama serve

# 4. Verify
curl http://localhost:11434/api/tags

# 5. Install Tailscale for secure access
curl -fsSL https://tailscale.com/install.sh | sh

# 6. Connect to Tailscale (get auth key from tailscale.com)
tailscale up --accept-routes

# 7. Get local IP
hostname -I
# Use this IP in LLM_ROUTER config
```

---

## Deployment Architecture

### Data Flow
```
WhatsApp Message
       │
       ▼
Cloudflare Tunnel (webhook)
       │
       ▼
EC2: FastAPI (:8000)
       │
       ├──▶ Kafka (local or MSK)
       │
       ▼
Celery Worker (async)
       │
       ▼
LLM Router
       │
       ├─▶ Claude API (primary, 2s timeout)
       │
       └─▶ Local Llama 3 (fallback via Tailscale)
       │
       ▼
WhatsApp Business API
       │
       ▼
Customer Response
```

### Network Architecture
```
┌─────────────────────────────────────────────────────────────────┐
│                        TAILSCALE VPN                            │
│                                                                 │
│   EC2 (AWS)                     HP Victus (Local)              │
│   ┌─────────┐                   ┌─────────┐                   │
│   │ API     │ ◀───────────────▶ │ Ollama  │                   │
│   │         │   10.0.x.x        │ :11434  │                   │
│   └─────────┘   (private VPN)    └─────────┘                   │
│                                                                 │
└─────────────────────────────────────────────────────────────────┘
```

---

## Environment Configuration

### AWS EC2 (.env)
```env
# Database (RDS)
DATABASE_URL=postgresql://postgres:password@postgres.xxxx.ap-south-1.rds.amazonaws.com:5432/bot_factory

# Redis (ElastiCache)
REDIS_URL=redis://redis.xxxx.cache.amazonaws.com:6379

# Kafka (local on EC2 or MSK)
KAFKA_BROKERS=localhost:9092

# JWT
JWT_SECRET=super-secret-change-in-production

# Claude (Primary AI)
CLAUDE_API_KEY=sk-ant-...
CLAUDE_MODEL=claude-sonnet-4-20250514

# Local Llama (Fallback via Tailscale)
LOCAL_LLM_ENDPOINT=http://100.x.x.x:11434/api/generate
LLM_TIMEOUT_MS=2000

# WhatsApp
WHATSAPP_TOKEN=...
WHATSAPP_PHONE_ID=...

# Monitoring
SENTRY_DSN=...

# Tailscale
TAILSCALE_IP=100.x.x.x
```

---

## Free Services Integration

| Service | Purpose | Cost |
|---------|---------|------|
| **Netlify** | Frontend hosting (Next.js) | $0 |
| **GitHub Actions** | CI/CD pipeline | $0 |
| **Datadog** | APM + Monitoring (1 year pro) | $0 |
| **Sentry** | Error tracking | $0 |
| **Cloudflare** | DNS + Tunnel + CDN | $0 |
| **Namecheap** | .me domain | ~$10/year |

---

## Complete Cost Breakdown

| Service | Monthly Cost | Source |
|---------|-------------|--------|
| AWS RDS t4g.micro | $0 | Free tier |
| AWS ElastiCache t4g.micro | $0 | Free tier |
| AWS EC2 t4g.small | $15.00 | Credits |
| AWS S3 (10GB) | $0.50 | Credits |
| Netlify | $0 | Free |
| GitHub Actions | $0 | Free |
| Datadog Pro | $0 | 1-year free |
| Sentry | $0 | Free |
| Cloudflare | $0 | Free |
| **Total** | **~$15.50** | Credits |

---

## Kubernetes vs EC2 Comparison

For this hybrid architecture, we use **EC2 with Docker Compose** instead of full Kubernetes because:

| Factor | Kubernetes | EC2 + Docker |
|--------|-----------|--------------|
| Cost (managed K8s) | $50-100/mo | $15/mo |
| Complexity | High | Low |
| Auto-scaling | Built-in | Manual |
| Free tier | Not available | Yes (t4g.small) |
| Management overhead | High | Low |

**Decision**: EC2 with Docker Compose is more cost-effective for this use case.

---

## Project Structure

```
ai-saas-platform/
├── frontend/                    # Next.js 14
│   ├── src/app/
│   │   ├── page.tsx           # Landing
│   │   ├── onboard/           # Bot creation
│   │   ├── bots/              # Dashboard
│   │   ├── analyze/           # Data analysis
│   │   ├── automate/          # Workflows
│   │   ├── knowledge/         # RAG upload
│   │   ├── analytics/        # Stats
│   │   ├── marketplace/       # Templates
│   │   └── auth/             # Login
│   └── netlify.toml          # Netlify config
│
├── services/bot-factory/       # FastAPI
│   ├── app/
│   │   ├── main.py
│   │   ├── config.py
│   │   ├── routers/
│   │   ├── services/
│   │   │   ├── kafka_client.py
│   │   │   ├── llm_router.py    # Claude → Llama fallback
│   │   │   └── ...
│   │   └── tasks.py
│   ├── Dockerfile
│   └── requirements.txt
│
├── terraform/                  # AWS Infrastructure
│   ├── main.tf
│   ├── user-data.sh
│   └── variables.tf
│
├── k8s/                       # Optional K8s manifests
│   └── ...
│
├── docker-compose.prod.yml    # EC2 deployment
├── docker-compose.yml          # Local dev
│
└── ARCHITECTURE.md            # This file
```

---

## Deployment Steps

### 1. Launch AWS Resources (Terraform)
```bash
cd terraform
terraform init
terraform plan -var-file=prod.tfvars
terraform apply -var-file=prod.tfvars
```

### 2. Deploy Frontend (Netlify)
```bash
# Connect GitHub repo to Netlify
# Or use CLI
netlify deploy --prod --dir=frontend/build

# Set environment variable
NEXT_PUBLIC_API_URL=https://api.botfactory.me
```

### 3. Setup Local Llama (HP Victus)
```bash
# Install Ollama
curl -fsSL https://ollama.com/install.sh | sh

# Pull model
ollama pull llama3:8b

# Start service
ollama serve &

# Install Tailscale
curl -fsSL https://tailscale.com/install.sh | sh
tailscale up --accept-routes

# Get Tailscale IP
tailscale ip -4
```

### 4. Configure Cloudflare Tunnel
```bash
# Install cloudflared
brew install cloudflared  # Mac
# or
wget https://github.com/cloudflare/cloudflared/releases/latest/download/cloudflared-linux-amd64

# Create tunnel
cloudflared tunnel create bot-factory

# Route traffic
cloudflared tunnel route ip add 0.0.0.0/0 bot-factory

# Run tunnel
cloudflared tunnel run --url http://localhost:8000 bot-factory
```

### 5. Set WhatsApp Webhook
```
# In Meta Developer Console:
URL: https://webhook.botfactory.me/webhook
Verify Token: your-webhook-verify-token
```

---

## Health Check Commands

```bash
# EC2 API
curl http://ec2-x-x-x-x.compute.amazonaws.com:8000/health

# Local Llama
curl http://localhost:11434/api/tags

# RDS
psql -h postgres.xxxx.rds.amazonaws.com -U postgres -d bot_factory

# Redis
redis-cli -h redis.xxxx.cache.amazonaws.com ping
```

---

## Backup Strategy

### Daily Backups (S3)
```bash
# PostgreSQL backup
pg_dump -h $DB_HOST -U postgres -Fc bot_factory | \
  aws s3 cp - s3://bot-factory-backups/full/backup-$(date +%Y%m%d).dump

# Restore command
pg_restore -h $DB_HOST -U postgres -d bot_factory s3://bucket/backup.dump
```

### Retention
- Daily backups: 7 days (S3)
- Weekly: 4 weeks
- Monthly: 12 months

---

## Monitoring Stack

| Component | Purpose | Cost |
|-----------|---------|------|
| **Datadog** | APM, metrics, traces | $0 (1 year pro) |
| **Sentry** | Error tracking | $0 |
| **CloudWatch** | AWS logs | Free tier |
| **Grafana** | Custom dashboards | Free |

---

## God-Level Features (Preserved)

All previous features remain intact:

| Feature | Implementation |
|---------|---------------|
| **Kafka** | Local on EC2 (no MSK cost) |
| **LLM Routing** | Claude → Local Llama via Tailscale |
| **Self-Healing** | Sentry webhook → GitHub PR (AUTO_MERGE=false) |
| **Rate Limiting** | slowapi + Redis (ElastiCache) |
| **Network Security** | Security Groups on AWS |
| **Secrets** | SSM Parameter Store |
| **Canary Deploy** | GitHub Actions (manual approval) |
| **Backup** | S3 + pg_dump |

---

## Summary

This hybrid architecture provides:
- **Zero cost** for frontend (Netlify)
- **Minimal cost** for backend ($15 EC2 from credits)
- **Full AI capabilities** with local Llama fallback
- **Enterprise reliability** with RDS + ElastiCache
- **100% Uptime** via LLM routing
- **Zero dropped messages** via local Kafka

Estimated **12+ months** of operation on $200 credits.

---

## Documentation Files

| File | Description |
|------|-------------|
| `docs/WHATSAPP_SETUP.md` | WhatsApp Business API setup guide |
| `docs/SSL_CLOUDFLARE.md` | SSL/TLS with Cloudflare tunnel |
| `docs/LOAD_TESTING.md` | Load testing with k6 |
| `docs/CENTRALIZED_LOGGING.md` | Datadog/Loki logging setup |
| `docs/DISASTER_RECOVERY.md` | DR plan with RTO/RPO |