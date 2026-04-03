# AI SaaS Platform — Implementation Plan

**Generated:** 2026-04-03
**Source spec:** `.omc/autopilot/spec.md`

---

## Overview

This plan covers Phase 1 (MVP) across 2 weeks. Phase 1 goal: **one paying jewelry-shop client with a working WhatsApp bot, deployed via n8n, accepting payment via Razorpay link.**

---

## Project Structure Created

```
ai-saas-platform/
├── frontend/                  # Next.js 14 (Vercel)
├── services/
│   ├── bot-factory/            # Python FastAPI
│   ├── whatsapp-gateway/       # Node.js Express
│   └── dashboard-api/          # Node.js Express
├── packages/shared/            # Shared types & DB schema
├── infra/
│   ├── docker-compose.yml      # Local dev (Postgres + Redis)
│   └── railway.toml           # Railway deployment
├── n8n/templates/             # n8n workflow templates
├── .env.example
├── package.json                 # Root workspace
└── README.md
```

---

## Files Created

### Root Config
- `package.json` - pnpm workspace + scripts
- `pnpm-workspace.yaml` - workspace config
- `.env.example` - environment template
- `.gitignore`
- `README.md`

### Frontend (Next.js 14)
- `frontend/package.json`
- `frontend/tsconfig.json`
- `frontend/next.config.js`
- `frontend/tailwind.config.ts`
- `frontend/postcss.config.js`
- `frontend/src/app/globals.css`
- `frontend/src/app/layout.tsx`
- `frontend/src/app/page.tsx` - Landing page
- `frontend/src/app/onboard/page.tsx` - Intake wizard
- `frontend/src/app/pay/page.tsx` - Payment page
- `frontend/src/components/ui/Button.tsx`
- `frontend/src/components/ui/Input.tsx`
- `frontend/src/lib/api.ts`

### Services

**Bot Factory (Python FastAPI)**
- `services/bot-factory/pyproject.toml`
- `services/bot-factory/Dockerfile`
- `services/bot-factory/app/main.py`
- `services/bot-factory/app/routers/bots.py`
- `services/bot-factory/app/services/intake.py`
- `services/bot-factory/app/services/customizer.py`
- `services/bot-factory/app/db.py`

**WhatsApp Gateway (Node.js)**
- `services/whatsapp-gateway/package.json`
- `services/whatsapp-gateway/Dockerfile`
- `services/whatsapp-gateway/src/index.ts`
- `services/whatsapp-gateway/src/routes/webhook.ts`

**Dashboard API (Node.js)**
- `services/dashboard-api/package.json`
- `services/dashboard-api/Dockerfile`
- `services/dashboard-api/src/index.ts`
- `services/dashboard-api/src/routes/billing.ts`
- `services/dashboard-api/src/routes/errors.ts`
- `services/dashboard-api/src/services/alerter.ts`

### Shared
- `packages/shared/package.json`
- `packages/shared/src/db/schema.sql`
- `packages/shared/src/db/connection.ts`

### Infrastructure
- `infra/docker-compose.yml` - Postgres + Redis
- `infra/railway.toml` - Railway config

### n8n Templates
- `n8n/templates/jewelry-whatsapp-bot.json`

---

## Next Steps

1. **Install dependencies**: `pnpm install`
2. **Start infrastructure**: `docker compose -f infra/docker-compose.yml up -d`
3. **Run migrations**: `pnpm db:migrate`
4. **Start dev servers**: `pnpm dev`
5. **Apply for APIs**:
   - Meta WhatsApp Business API
   - Claude API key
   - Razorpay account
6. **Deploy to Railway + Vercel**

---

## To Do (Manual)

- [ ] Meta WhatsApp Business API application
- [ ] Claude API key signup
- [ ] Razorpay account setup
- [ ] n8n self-hosted deployment
- [ ] E2E testing with real WhatsApp