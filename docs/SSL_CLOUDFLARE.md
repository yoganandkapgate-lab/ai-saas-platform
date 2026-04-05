# SSL/TLS with Cloudflare

## Overview
This guide covers setting up free SSL/TLS using Cloudflare, including the tunnel for exposing your local/EC2 API to the internet.

---

## Step 1: Add Domain to Cloudflare

1. Sign up at [cloudflare.com](https://cloudflare.com)
2. Add your domain (e.g., `botfactory.me`)
3. Update nameservers at your domain registrar

### Free Plan Limits
- Bandwidth: Unlimited
- Requests: Unlimited
- DDoS protection: Yes
- SSL: Free
- Argo: $5/10GB (optional)

---

## Step 2: Enable Free SSL

1. Go to **SSL/TLS** → **Overview**
2. Select **Full** (or Flexible for testing)

```
SSL Mode:
- Off: No SSL
- Flexible: HTTPS for users, HTTP to origin
- Full: HTTPS end-to-end (recommended)
- Strict: HSTS + verified origin
```

3. Enable **Always Use HTTPS**
4. Enable **Automatic HTTPS Rewrites**

---

## Step 3: Cloudflare Tunnel (for local/ EC2)

### Install cloudflared
```bash
# macOS
brew install cloudflared

# Linux
curl -sL https://github.com/cloudflare/cloudflared/releases/latest/download/cloudflared-linux-amd64 \
  -o /usr/local/bin/cloudflared
chmod +x /usr/local/bin/cloudflared

# Windows
# Download from https://github.com/cloudflare/cloudflared/releases
```

### Create Tunnel
```bash
# Login to Cloudflare
cloudflared tunnel login

# Create tunnel
cloudflared tunnel create bot-factory-api

# Note the tunnel ID (UUID)
TUNNEL_ID=xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx
```

### Route Traffic
```bash
# Point your subdomain to the tunnel
cloudflared tunnel route dns bot-factory-api api.botfactory.me

# Or route by IP (for local dev)
cloudflared tunnel route ip add 0.0.0.0/0 bot-factory-api
```

### Run Tunnel
```bash
# Option 1: Connect to local server
cloudflared tunnel run --url http://localhost:8000 bot-factory-api

# Option 2: Connect to EC2
cloudflared tunnel run --url http://ec2-ip:8000 bot-factory-api
```

### Configure for Production
```yaml
# ~/.cloudflared/config.yml
tunnel: bot-factory-api
credentials-file: ~/.cloudflared/credentials.json

ingress:
  # WhatsApp webhook
  - hostname: api.botfactory.me
    service: http://localhost:8000

  # n8n
  - hostname: n8n.botfactory.me
    service: http://localhost:5678

  # Catch-all
  - service: http_status:404
```

### Run as Service
```bash
# Linux systemd
sudo cp ~/.cloudflared/config.yml /etc/cloudflared/config.yml

sudo tee /etc/systemd/system/cloudflared.service << 'EOF'
[Unit]
Description=Cloudflare Tunnel
After=network.target

[Service]
Type=simple
ExecStart=/usr/local/bin/cloudflared tunnel --config /etc/cloudflared/config.yml run
Restart=always
RestartSec=10

[Install]
WantedBy=multi-user.target
EOF

sudo systemctl enable cloudflared
sudo systemctl start cloudflared
```

---

## Step 4: Domain Configuration

### DNS Records
```
Type    Name                Value                           Proxy
─────────────────────────────────────────────────────────────────
A       api                 bot-factory-api.tunnel.cloudflared  Proxied
CNAME   n8n                 bot-factory-api.tunnel.cloudflared  Proxied
CNAME   webhooks            bot-factory-api.tunnel.cloudflared  Proxied
TXT     @                  v=spf1 include:_spf.cloudflare.com ~all
TXT     _dmarc             v=DMARC1; p=quarantine; rua=mailto:dmarc@botfactory.me
```

---

## Step 5: Verify SSL

```bash
# Check SSL certificate
curl -vI https://api.botfactory.me/health

# Check SSL details
curl -s https://api.botfactory.me 2>&1 | grep -i "ssl\|tls\|certificate"

# Test with ssllabs
# Visit: https://www.ssllabs.com/ssltest/analyze.html?d=api.botfactory.me
```

---

## Complete .env Configuration

```env
# Domain
DOMAIN=botfactory.me
API_URL=https://api.botfactory.me
FRONTEND_URL=https://botfactory.me

# Cloudflare Tunnel (for webhook)
CLOUDFLARE_TUNNEL=true

# WhatsApp Webhook URL (via Cloudflare)
WHATSAPP_WEBHOOK_URL=https://api.botfactory.me/webhook
```

---

## Troubleshooting SSL

### Issue: ERR_CERT_COMMON_NAME_INVALID
**Solution**: Ensure hostname matches certificate

### Issue: SSL_ERROR_NO_CYPHER_OVERLAP
**Solution**: Cloudflare → SSL/TLS → Set to "Full"

### Issue: Too many redirects
**Solution**: Cloudflare → SSL/TLS → Disable "Automatic HTTPS Rewrites"

---

## Cost: FREE