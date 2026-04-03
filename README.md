# AI SaaS Platform

WhatsApp Bot SaaS Platform with Claude AI customization.

## Quick Start

```bash
# Copy environment variables
cp .env.example .env

# Install dependencies (requires pnpm)
pnpm install

# Start local infrastructure
docker compose -f infra/docker-compose.yml up -d

# Start development servers
pnpm dev

# Or start individual services:
pnpm dev:frontend    # Next.js on localhost:3000
pnpm dev:gateway    # WhatsApp Gateway on localhost:4001
pnpm dev:dashboard  # Dashboard API on localhost:4002
cd services/bot-factory && uvicorn app.main:app --reload  # Bot Factory on localhost:8000
```

## Project Structure

```
├── frontend/              # Next.js 14 (Vercel)
├── services/
│   ├── bot-factory/       # Python FastAPI
│   ├── whatsapp-gateway/ # Node.js Express
│   └── dashboard-api/    # Node.js Express
├── packages/shared/      # Shared types & DB schema
├── infra/                 # Docker configs
└── n8n/templates/        # n8n workflow templates
```

## Environment Variables

Copy `.env.example` to `.env` and fill in your values:

- `DATABASE_URL` - PostgreSQL connection
- `CLAUDE_API_KEY` - Anthropic API key
- `META_WHATSAPP_TOKEN` - Meta WhatsApp API token
- `N8N_API_KEY` - n8n API key
- `RAZORPAY_KEY_ID/SECRET` - Razorpay credentials
- `SMTP_*` - Email for alerts

## Deployment

- **Frontend**: Vercel (connect GitHub repo)
- **Services**: Railway (use railway.toml)
- **Database**: Railway PostgreSQL + Redis
- **n8n**: Self-hosted on Railway

## MVP Features

- Jewelry WhatsApp bot template
- Multi-step intake form (English/Hindi)
- Claude AI customization
- Razorpay payment link
- Basic error alerting