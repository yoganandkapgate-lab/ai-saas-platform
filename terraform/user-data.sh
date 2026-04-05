#!/bin/bash
# EC2 User Data Script - Bot Factory Setup

set -e

# Variables from Terraform
PROJECT_NAME="${project_name}"
DB_HOST="${db_host}"
DB_PASSWORD="${db_password}"
REDIS_HOST="${redis_host}"

# Update system
sudo dnf update -y

# Install Python 3.11 and dependencies
sudo dnf install -y python3.11 python3.11-pip git docker

# Install Docker Compose
sudo curl -L "https://github.com/docker/compose/releases/download/v2.24.0/docker-compose-$(uname -s)-$(uname -m)" -o /usr/local/bin/docker-compose
sudo chmod +x /usr/local/bin/docker-compose
sudo ln -s /usr/local/bin/docker-compose /usr/bin/docker-compose

# Enable and start Docker
sudo systemctl enable docker
sudo systemctl start docker

# Create app directory
sudo mkdir -p /app
cd /app

# Clone repository (replace with your repo)
# sudo git clone https://github.com/your-repo/ai-saas-platform.git /app

# Install Python dependencies from pyproject.toml
cd /app/services/bot-factory
pip3.11 install --upgrade pip
pip3.11 install .

# Copy environment variables
cat > /app/.env << EOF
DATABASE_URL=postgresql://postgres:${db_password}@${db_host}:5432/bot_factory
REDIS_URL=redis://${redis_host}:6379
KAFKA_BROKERS=localhost:9092
JWT_SECRET=${jwt_secret}
CLAUDE_API_KEY=${claude_api_key}
WHATSAPP_TOKEN=your-whatsapp-token
WHATSAPP_PHONE_ID=your-phone-id
SENTRY_DSN=
EOF

# Start services with Docker Compose
cat > /app/docker-compose.prod.yml << 'COMPOSE'
version: '3.8'

services:
  api:
    build: ./services/bot-factory
    ports:
      - "8000:8000"
    environment:
      - DATABASE_URL
      - REDIS_URL
      - KAFKA_BROKERS
    restart: unless-stopped

  celery:
    build: ./services/bot-factory
    command: celery -A app.config.celery_app worker --loglevel=info
    environment:
      - DATABASE_URL
      - REDIS_URL
    restart: unless-stopped

  n8n:
    image: n8nio/n8n
    ports:
      - "5678:5678"
    environment:
      - N8N_BASIC_AUTH_ACTIVE=true
      - N8N_BASIC_AUTH_USER=admin
      - N8N_BASIC_AUTH_PASSWORD=${n8n_admin_pass}
    volumes:
      - n8n_data:/home/node/.n8n
COMPOSE

# Start Docker Compose
cd /app
sudo docker-compose -f docker-compose.prod.yml up -d

# Create systemd service for Docker Compose
cat > /tmp/bot-factory.service << 'SERVICE'
[Unit]
Description=Bot Factory Docker Compose
After=docker.service
Requires=docker.service

[Service]
Type=oneshot
WorkingDirectory=/app
ExecStart=/usr/bin/docker-compose -f docker-compose.prod.yml up -d
ExecStop=/usr/bin/docker-compose -f docker-compose.prod.yml down
RemainAfterExit=yes

[Install]
WantedBy=multi-user.target
SERVICE

sudo mv /tmp/bot-factory.service /etc/systemd/system/
sudo systemctl daemon-reload
sudo systemctl enable bot-factory

# Print info
echo "=========================================="
echo "Bot Factory Setup Complete!"
echo "=========================================="
echo "API: http://$(curl -s ifconfig.me):8000"
echo "n8n: http://$(curl -s ifconfig.me):5678"
echo "=========================================="