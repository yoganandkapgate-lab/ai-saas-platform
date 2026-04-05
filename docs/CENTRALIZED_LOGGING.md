# Centralized Logging

## Overview
This guide covers setting up centralized logging using Datadog (1-year pro free) and Loki (open source alternative).

---

## Option 1: Datadog (Recommended - 1 Year Free)

### Setup

1. Sign up at [datadog.com](https://datadog.com)
2. Get API Key from Settings → API Keys
3. Install agent on EC2

```bash
# Install Datadog Agent
DD_API_KEY=your_api_key_here bash -c "$(curl -sL https://s3.amazonaws.com/dd-agent/scripts/install_script_agent7.sh)"

# Verify
sudo systemctl status datadog-agent
```

### Configuration

```yaml
# /etc/datadog-agent/datadog.yaml
api_key: your_api_key_here
site: datadoghq.com

# Enable integrations
enabled_integrations:
  - name: system
  - name: postgresql
  - name: redis
  - name: http_check

# Custom logs
logs:
  - type: file
    path: /app/logs/*.log
    service: bot-factory
    source: python

  - type: file
    path: /var/log/celery/*.log
    service: celery
    source: celery
```

### Python Logging Integration

```python
# app/logging.py
import logging
import json
from datetime import datetime

class DatadogHandler(logging.Handler):
    """Send logs to Datadog"""
    
    def __init__(self, api_key):
        super().__init__()
        self.api_key = api_key
        self.url = "https://http-intake.logs.datadoghq.com/api/v1/logs"
    
    def emit(self, record):
        log_entry = {
            "timestamp": datetime.utcnow().isoformat(),
            "message": self.format(record),
            "level": record.levelname,
            "service": "bot-factory",
            "source": "python",
            "logger_name": record.name,
        }
        
        # Also add extra fields
        if hasattr(record, 'bot_id'):
            log_entry['bot_id'] = record.bot_id
        if hasattr(record, 'user_id'):
            log_entry['user_id'] = record.user_id
            
        # Send to Datadog (async in production)
        try:
            import httpx
            httpx.post(self.url, json=[log_entry], headers={
                'DD-API-KEY': self.api_key,
                'Content-Type': 'application/json'
            }, timeout=2.0)
        except:
            pass

# Setup logger
import logging
logging.basicConfig(level=logging.INFO)
handler = DatadogHandler(os.getenv('DATADOG_API_KEY'))
logging.getLogger().addHandler(handler)
```

### Datadog Dashboard

```json
// Dashboard JSON - Import in Datadog
{
  "title": "Bot Factory - Logs & Metrics",
  "widgets": [
    {
      "type": "timeseries",
      "title": "Error Rate",
      "requests": [
        {
          "q": "sum:bot-factory.errors.total / sum:bot-factory.requests.total * 100"
        }
      ]
    },
    {
      "type": "log_stream",
      "title": "Recent Errors",
      "columns": ["timestamp", "message", "service"],
      "request": {
        "query": "service:bot-factory level:error"
      }
    }
  ]
}
```

---

## Option 2: Loki (Open Source)

### Setup with Docker

```yaml
# docker-compose.yml
services:
  loki:
    image: grafana/loki:2.9
    ports:
      - "3100:3100"
    volumes:
      - ./loki/config.yml:/etc/loki/config.yml
    command: -config.file=/etc/loki/config.yml

  promtail:
    image: grafana/promtail:2.9
    volumes:
      - ./loki/promtail.yml:/etc/promtail/config.yml
      - /var/log:/var/log
    command: -config.file=/etc/promtail/config.yml
```

### Loki Config
```yaml
# loki/config.yml
auth_enabled: false

server:
  http_listen_port: 3100

common:
  path_prefix: /loki
  storage:
    filesystem:
      chunks_directory: /loki/chunks
      rules_directory: /loki/rules
  replication_factor: 1
  ring:
    instance_addr: 127.0.0.1
    kvstore:
      store: inmemory

limits_config:
  reject_old_samples: true
  reject_old_samples_max_age: 168h

schema_config:
  configs:
    - from: 2023-01-01
      store: boltdb
      object_store: filesystem
      schema: v11
      index:
        prefix: index_
        period: 24h
```

### Promtail Config
```yaml
# loki/promtail.yml
server:
  http_listen_port: 9080
  grpc_listen_port: 9081

clients:
  - url: http://loki:3100/loki/api/v1/push

scrape_configs:
  - job_name: bot-factory
    static_configs:
      - targets:
          - localhost
        labels:
          job: bot-factory
          service: api
    file_sd_configs:
      - files:
          - /var/log/bot-factory/*.log
```

### Python Logging to Loki

```python
# app/logging.py
import logging
import json

class LokiHandler(logging.Handler):
    def emit(self, record):
        log_data = {
            "streams": [{
                "stream": {
                    "job": "bot-factory",
                    "service": "api",
                    "level": record.levelname
                },
                "values": [[
                    int(record.created * 1e9),
                    self.format(record)
                ]]
            }]
        }
        # Send to Loki via HTTP
        import httpx
        try:
            httpx.post(
                "http://localhost:3100/loki/api/v1/push",
                json=log_data,
                timeout=1.0
            )
        except:
            pass
```

---

## Quick Comparison

| Feature | Datadog | Loki |
|---------|---------|------|
| **Cost** | $0 (1 year pro) | Free |
| **Setup** | Easy (agent) | Medium (self-host) |
| **Search** | Excellent | Good |
| **Alerts** | Built-in | Custom |
| **Retention** | 15 days (free) | Configurable |
| **Metrics** | Included | Need Prometheus |

---

## Recommended Setup

For Bot Factory with free Datadog:

```env
# .env
DATADOG_ENABLED=true
DATADOG_API_KEY=your_key_here
DATADOG_SITE=datadoghq.com
```

```python
# app/config.py
import os

LOGGING = {
    'version': 1,
    'disable_existing_loggers': False,
    'formatters': {
        'json': {
            'format': '{"timestamp": "%(asctime)s", "level": "%(levelname)s", "message": "%(message)s"}'
        }
    },
    'handlers': {
        'datadog': {
            'class': 'app.logging.DatadogHandler',
            'level': 'INFO',
            'formatter': 'json'
        },
        'console': {
            'class': 'logging.StreamHandler',
            'formatter': 'json'
        }
    },
    'root': {
        'level': 'INFO',
        'handlers': ['console', 'datadog']
    }
}
```

---

## Log Levels

| Level | Usage |
|-------|-------|
| **DEBUG** | Detailed debug info (dev only) |
| **INFO** | Normal operations |
| **WARNING** | Potential issues |
| **ERROR** | Actual errors (alert on this) |
| **CRITICAL** | System down |

---

## Structured Logging

Always include context in logs:

```python
logger.info("User message processed", extra={
    "bot_id": bot_id,
    "user_phone": phone,
    "intent": intent,
    "latency_ms": latency,
    "provider": provider  # claude or llama
})

logger.error("LLM request failed", extra={
    "bot_id": bot_id,
    "error": str(e),
    "provider": "claude",
    "retry_count": retry_count
})
```

---

## Cost: $0 (Datadog 1-year pro) | Free (Loki)