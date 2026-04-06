#!/bin/bash
# Run this ONCE to create a permanent named Cloudflare Tunnel.
# After this, your webhook URL never changes — even after laptop restarts.
#
# Prerequisites:
#   winget install cloudflare.cloudflared   (run in PowerShell as admin)
#
# Usage:
#   bash setup-tunnel.sh

set -e

TUNNEL_NAME="bot-factory"
CONFIG_DIR=".cloudflared"

echo "=== Cloudflare Named Tunnel Setup ==="
echo ""

# Step 1: Login (opens browser once)
echo "[1/4] Logging into Cloudflare..."
cloudflared tunnel login

# Step 2: Create named tunnel
echo "[2/4] Creating tunnel: $TUNNEL_NAME"
cloudflared tunnel create "$TUNNEL_NAME"

# Step 3: Get tunnel UUID
TUNNEL_UUID=$(cloudflared tunnel list --output json 2>/dev/null \
  | python3 -c "import sys,json; tunnels=json.load(sys.stdin); \
    print(next(t['id'] for t in tunnels if t['name']=='$TUNNEL_NAME'))" \
  2>/dev/null)

if [ -z "$TUNNEL_UUID" ]; then
  echo ""
  echo "Could not auto-detect tunnel UUID."
  echo "Run: cloudflared tunnel list"
  echo "Copy the ID next to '$TUNNEL_NAME' and paste it here:"
  read -r TUNNEL_UUID
fi

echo "[3/4] Tunnel UUID: $TUNNEL_UUID"

# Step 4: Write config.yml
mkdir -p "$CONFIG_DIR"
cat > "$CONFIG_DIR/config.yml" <<EOF
tunnel: $TUNNEL_UUID
credentials-file: /etc/cloudflared/$TUNNEL_UUID.json

ingress:
  - hostname: ""       # No custom domain needed — use UUID URL
    service: http://backend:8000
  - service: http_status:404
EOF

# Copy credentials file into .cloudflared/
CRED_SRC="$HOME/.cloudflared/$TUNNEL_UUID.json"
if [ -f "$CRED_SRC" ]; then
  cp "$CRED_SRC" "$CONFIG_DIR/$TUNNEL_UUID.json"
  echo "[4/4] Credentials copied to $CONFIG_DIR/"
else
  echo "[4/4] Manually copy ~/.cloudflared/$TUNNEL_UUID.json to $CONFIG_DIR/"
fi

echo ""
echo "=== Setup Complete ==="
echo ""
echo "Your permanent webhook URL:"
echo "  https://$TUNNEL_UUID.cfargotunnel.com"
echo ""
echo "Set this in Meta WhatsApp Business API:"
echo "  Webhook URL:    https://$TUNNEL_UUID.cfargotunnel.com/webhook"
echo "  Verify Token:   (your WEBHOOK_VERIFY_TOKEN from .env)"
echo ""
echo "Now launch the stack:"
echo "  docker-compose -f docker-compose.10x.yml --env-file .env up -d"
