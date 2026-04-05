# WhatsApp Business API Setup Guide

## Overview
This guide walks through setting up WhatsApp Business API with Meta to enable the bot to send and receive messages.

---

## Step 1: Create Meta Developer Account

1. Go to [developers.facebook.com](https://developers.facebook.com/)
2. Sign in with your Facebook account
3. Click "My Apps" → "Create App"
4. Select "Other" → "Business"
5. App Name: `Bot Factory`
6. Add your email and complete setup

---

## Step 2: Configure WhatsApp Product

1. In your app dashboard, find "WhatsApp" in the left sidebar
2. Click "Set Up"
3. You'll see test phone number and temporary access token

### Get Credentials
```
Phone Number ID: xxxxxxxx  # Found in WhatsApp → API Setup
Business Account ID: xxxxxxxx  # Found in Settings → Business Account
Temporary Access Token: EAAC...  # Shown in setup
```

**Note**: Temporary token expires in 24h. For production, you need a permanent token.

---

## Step 3: Permanent Access Token

### Option A: Business Verification (Recommended)
1. Go to [business.facebook.com](https://business.facebook.com/)
2. Complete Business Verification
3. Get permanent API token

### Option B: Use Test Token (Development Only)
```bash
# Temporary token works for 24h
# Use for development/testing only
```

---

## Step 4: Verify Phone Number

1. Go to WhatsApp → API Setup
2. Note the "Test Phone Number" (+1 555-555-5555)
3. Add up to 5 test recipients (by phone number)
4. Test recipients must add your test number on WhatsApp

---

## Step 5: Configure Webhook

1. In your app, go to "Webhooks"
2. Click "Edit" → "Add callback URL"

```bash
# Your callback URL (via Cloudflare Tunnel)
https://your-tunnel.subdomain.cloudflare.net/webhook

# Verify token (any random string)
VERIFY_TOKEN=my_secret_verify_token_12345
```

3. Subscribe to these fields:
   - `messages` - incoming messages
   - `status` - message status updates

---

## Step 6: Get Production Credentials

For production, request access:

1. **WhatsApp Business API** - Request from Meta
2. **Phone Number** - Buy a business number (~$1/month)
3. **Permanent Token** - From Business Manager

### Request Production Access
```bash
# In Meta Business Manager
Settings → WhatsApp → Request Production Access

# Fill form:
# - Use case: Customer service / Commerce
# - Review URL: Your website
# - Support email: support@yourdomain.com
```

---

## Environment Variables

```env
# WhatsApp Business API
WHATSAPP_TOKEN=EAAC...  # Permanent token
WHATSAPP_PHONE_ID=123456789012345
WHATSAPP_BUSINESS_ACCOUNT_ID=9876543210
WHATSAPP_WEBHOOK_VERIFY_TOKEN=my_secret_verify_token_12345
```

---

## Testing the API

### 1. Send a Test Message
```bash
curl -X POST "https://graph.facebook.com/v18.0/${PHONE_NUMBER_ID}/messages" \
  -H "Authorization: Bearer ${ACCESS_TOKEN}" \
  -H "Content-Type: application/json" \
  -d '{
    "messaging_product": "whatsapp",
    "to": "RECEIVER_PHONE",
    "type": "text",
    "text": {"body": "Hello from Bot Factory!"}
  }'
```

### 2. Verify Webhook
```bash
# Meta will send GET to your webhook
# You need to return the hub.challenge

# Your server should respond:
GET /webhook?hub.mode=subscribe&hub.challenge=CHALLENGE&hub.verify_token=VERIFY_TOKEN
# Return CHALLENGE as response
```

---

## Cost Structure

| Component | Cost |
|-----------|------|
| WhatsApp Business API | Free (some limits) |
| Conversations | $0.005-0.09/conversation |
| Business Phone Number | ~$1/month |
| Template Messages | $0.02-0.14 |

---

## Best Practices

1. **Template Messages Only** - For initiating conversations (customer service, transaction updates)
2. **24-hour Window** - User-initiated conversations allow 24h free-reply window
3. **Opt-in Required** - Always get user consent before messaging
4. **Message Templates** - Pre-approve templates for notifications

---

## Troubleshooting

### Issue: "Phone number not verified"
**Solution**: Complete business verification or use test numbers

### Issue: "Token expired"
**Solution**: Get permanent token from Business Manager

### Issue: "Webhook not receiving events"
**Solution**: 
- Verify URL is publicly accessible (use Cloudflare Tunnel)
- Check verify token matches
- Check callback URL is HTTPS

### Issue: "Message failed"
**Solution**:
- Check phone format (international without +)
- Ensure user has opt-in
- For business-initiated, use pre-approved template

---

## Quick Setup Commands

```bash
# 1. Test sending message
curl -X POST "https://graph.facebook.com/v18.0/${PHONE_ID}/messages" \
  -H "Authorization: Bearer ${TOKEN}" \
  -H "Content-Type: application/json" \
  -d '{
    "messaging_product": "whatsapp",
    "to": "919999999999",
    "type": "text",
    "text": {"body": "Test message!"}
  }'

# 2. Check webhook subscriptions
curl "https://graph.facebook.com/v18.0/${PHONE_ID}/subscribed_apps" \
  -H "Authorization: Bearer ${TOKEN}"

# 3. Get message templates
curl "https://graph.facebook.com/v18.0/${BUSINESS_ID}/message_templates" \
  -H "Authorization: Bearer ${TOKEN}"
```