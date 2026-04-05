# Load Testing Configuration

## Overview
This guide covers load testing the Bot Factory platform to measure performance and identify bottlenecks.

---

## Tools Used

| Tool | Purpose | Cost |
|------|---------|------|
| **k6** | Load testing | Free (open source) |
| **Locust** | Python-based | Free |
| **Vegeta** | Go-based | Free |
| **Artillery** | Node.js | Free |

We'll use **k6** as it's the most popular and easy to use.

---

## Test Scenarios

### 1. Health Check Test
```javascript
// tests/health.js
import http from 'k6/http';
import { check, sleep } from 'k6';

export const options = {
  stages: [
    { duration: '30s', target: 10 },   // Ramp up
    { duration: '1m', target: 10 },    // Steady
    { duration: '30s', target: 50 },   // Spike
    { duration: '30s', target: 0 },    // Ramp down
  ],
  thresholds: {
    http_req_duration: ['p(95)<500'],  // 95% under 500ms
    http_req_failed: ['rate<0.01'],   // Error rate < 1%
  },
};

export default function () {
  const res = http.get('http://localhost:8000/health');
  check(res, {
    'status is 200': (r) => r.status === 200,
    'response time < 200ms': (r) => r.timings.duration < 200,
  });
  sleep(1);
}
```

### 2. WhatsApp Webhook Test
```javascript
// tests/webhook.js
import http from 'k6/http';
import { check, sleep } from 'k6';
import { Counter, Rate } from 'k6/metrics';

const messageCounter = new Counter('messages_sent');
const errorRate = new Rate('errors');

export const options = {
  stages: [
    { duration: '1m', target: 5 },
    { duration: '2m', target: 20 },
    { duration: '1m', target: 0 },
  ],
  thresholds: {
    http_req_duration: ['p(95)<1000'],
    http_req_failed: ['rate<0.05'],
  },
};

export default function () {
  const payload = JSON.stringify({
    entry: [{
      changes: [{
        value: {
          messages: [{
            from: '919999999999',
            id: `msg_${__ITER}`,
            text: { body: 'Hello bot!' },
            type: 'text',
          }],
        },
      }],
    }],
  });

  const params = {
    headers: {
      'Content-Type': 'application/json',
    },
  };

  const res = http.post(
    'http://localhost:8000/webhook',
    payload,
    params
  );

  messageCounter.add(1);
  errorRate.add(res.status !== 200 ? 1 : 0);

  check(res, {
    'webhook responds': (r) => r.status === 200,
    'response time < 1s': (r) => r.timings.duration < 1000,
  });
  
  sleep(0.5);
}
```

### 3. AI Chat Test (with LLM)
```javascript
// tests/chat.js
import http from 'k6/http';
import { check, sleep } from 'k6';

export const options = {
  stages: [
    { duration: '30s', target: 3 },
    { duration: '1m', target: 10 },
    { duration: '30s', target: 0 },
  ],
  thresholds: {
    http_req_duration: ['p(95)<5000'],  // Allow 5s for AI
    http_req_failed: ['rate<0.1'],
  },
};

export default function () {
  const payload = JSON.stringify({
    phone_number: '919999999999',
    message: 'What is the price of your diamond ring?',
    phone_number_id: '123456789',
  });

  const res = http.post(
    'http://localhost:8000/api/bots/respond',
    payload,
    {
      headers: { 'Content-Type': 'application/json' },
    }
  );

  check(res, {
    'chat responds': (r) => r.status === 200,
    'has reply': (r) => r.json('reply') !== undefined,
  });
  
  sleep(2);
}
```

### 4. Data Analysis Test
```javascript
// tests/analysis.js
import http from 'k6/http';
import { check } from 'k6';

export const options = {
  stages: [
    { duration: '10s', target: 2 },
    { duration: '30s', target: 5 },
    { duration: '10s', target: 0 },
  ],
  thresholds: {
    http_req_duration: ['p(95)<30000'],  # 30s for file analysis
  },
};

export default function () {
  // Note: k6 doesn't support file uploads in basic mode
  # Use multipart form data or skip this test
  
  const res = http.get('http://localhost:8000/api/analyze/upload');
  
  check(res, {
    'analyze endpoint responds': (r) => r.status in [200, 400],
  });
}
```

---

## Running Tests

### Install k6
```bash
# macOS
brew install k6

# Linux
sudo gpg -k
sudo apt-key adv --keyserver keyserver.ubuntu.com --recv-keys C5AD17C747E3415A4542C6F2A7B3F07F90F82CF35
sudo apt-get update && sudo apt-get install k6
```

### Run Tests
```bash
# Health check
k6 run tests/health.js

# Webhook with 20 users
k6 run --vus 20 --duration 2m tests/webhook.js

# Chat with LLM
k6 run --vus 10 --duration 2m tests/chat.js

# Generate HTML report
k6 run --vus 20 --duration 1m --out html=results.html tests/webhook.js
```

### Run via Docker
```bash
docker run -v $(pwd)/tests:/tests -it grafana/k6 run /tests/webhook.js
```

---

## Expected Results

### Target Metrics

| Metric | Target | Excellent |
|--------|--------|-----------|
| Health Check | < 100ms | < 50ms |
| Webhook Response | < 500ms | < 200ms |
| Chat Response (Claude) | < 3s | < 2s |
| Chat Response (Llama) | < 5s | < 3s |
| Error Rate | < 1% | < 0.1% |
| Concurrent Users | 50+ | 100+ |

### Bottlenecks to Check

1. **API Response Time**
   - Database queries
   - AI inference (Claude vs Llama)
   - JSON serialization

2. **Database**
   - Connection pool size
   - Query optimization
   - Index usage

3. **Redis**
   - Cache hit rate
   - Memory usage

4. **Kafka**
   - Consumer lag
   - Partition balance

---

## CI/CD Integration

```yaml
# .github/workflows/load-test.yml
name: Load Test

on:
  push:
    branches: [main]
  schedule:
    - cron: '0 3 * * *'  # Daily at 3 AM

jobs:
  load-test:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      
      - name: Run k6 test
        uses: grafana/k6-action@v0.2.0
        with:
          filename: tests/webhook.js
         vus: 20
          duration: 2m
          
      - name: Upload results
        uses: actions/upload-artifact@v4
        with:
          name: k6-results
          path: results.html
```

---

## Cost: FREE (k6 is open source)