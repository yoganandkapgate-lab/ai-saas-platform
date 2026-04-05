"""
Workflow Builder — pre-built automation templates + n8n API integration.

6 Templates:
  1. lead_capture       — WhatsApp message → Google Sheet
  2. instant_alert      — New lead → Email notification
  3. daily_broadcast    — Schedule → WhatsApp message
  4. form_confirmation  — Form submission → WhatsApp reply
  5. payment_receipt    — Payment captured → WhatsApp receipt
  6. complaint_alert    — Complaint keywords → Email alert
"""

import os
import json
import httpx
from typing import Optional

N8N_BASE_URL = os.getenv("N8N_BASE_URL", "http://localhost:5678")
N8N_API_KEY = os.getenv("N8N_API_KEY", "")

WORKFLOW_TEMPLATES = {
    "lead_capture": {
        "id": "lead_capture",
        "name": "Lead Capture → Google Sheet",
        "description": "Jab bhi WhatsApp pe koi naya customer message kare, uska naam aur number Google Sheet mein save ho.",
        "icon": "📋",
        "trigger": "WhatsApp Message",
        "action": "Save to Google Sheet",
        "use_cases": ["Jewelry", "Real Estate", "Coaching", "Any business"],
        "params": ["google_sheet_id", "sheet_name"],
    },
    "instant_alert": {
        "id": "instant_alert",
        "name": "New Lead → Email Alert",
        "description": "Naya lead aate hi aapko turant email aaye — koi lead miss na ho.",
        "icon": "🔔",
        "trigger": "New Lead Captured",
        "action": "Send Email",
        "use_cases": ["Real Estate", "Coaching", "High-value products"],
        "params": ["alert_email"],
    },
    "daily_broadcast": {
        "id": "daily_broadcast",
        "name": "Daily Broadcast Message",
        "description": "Roz subah ek scheduled WhatsApp message apne customers ko bhejein — offers, reminders, updates.",
        "icon": "📢",
        "trigger": "Daily Schedule (9 AM)",
        "action": "Send WhatsApp Broadcast",
        "use_cases": ["Restaurant", "Salon", "Retail", "Coaching"],
        "params": ["broadcast_message", "broadcast_time"],
    },
    "form_confirmation": {
        "id": "form_confirmation",
        "name": "Form Submission → WhatsApp Confirmation",
        "description": "Jab koi online form bhare (Google Form / Typeform), use WhatsApp pe confirmation mile.",
        "icon": "✅",
        "trigger": "Form Submission",
        "action": "Send WhatsApp Confirmation",
        "use_cases": ["Clinic", "Coaching", "Events"],
        "params": ["whatsapp_template_message"],
    },
    "payment_receipt": {
        "id": "payment_receipt",
        "name": "Payment → WhatsApp Receipt",
        "description": "Razorpay payment hone ke turant baad customer ko WhatsApp pe receipt mile.",
        "icon": "💰",
        "trigger": "Razorpay Payment",
        "action": "Send WhatsApp Receipt",
        "use_cases": ["All paid services", "E-commerce"],
        "params": ["receipt_message_template"],
    },
    "complaint_alert": {
        "id": "complaint_alert",
        "name": "Complaint → Instant Alert",
        "description": "Jab bot ko koi complaint mile, aapko turant WhatsApp/Email alert aaye.",
        "icon": "🚨",
        "trigger": "Complaint Keyword Detected",
        "action": "Alert Owner (Email + WhatsApp)",
        "use_cases": ["All businesses with support bot"],
        "params": ["alert_email", "owner_whatsapp"],
    },
}


def _build_n8n_workflow(template_id: str, bot: dict, params: dict) -> dict:
    """Build n8n workflow JSON for a given template."""
    template = WORKFLOW_TEMPLATES.get(template_id)
    if not template:
        raise ValueError(f"Unknown template: {template_id}")

    business_name = bot.get("business_name", "Business")
    workflow_name = f"{business_name} — {template['name']}"

    # Base workflow structure
    base = {
        "name": workflow_name,
        "active": False,
        "nodes": [],
        "connections": {},
        "settings": {"executionOrder": "v1"},
        "tags": [{"name": template_id}, {"name": bot.get("industry", "general")}],
    }

    if template_id == "lead_capture":
        base["nodes"] = [
            _webhook_node("WhatsApp Lead", "/lead-capture"),
            _sheet_node("Save Lead", params.get("google_sheet_id", ""), params.get("sheet_name", "Leads")),
        ]
        base["connections"] = {"WhatsApp Lead": {"main": [[{"node": "Save Lead", "type": "main", "index": 0}]]}}

    elif template_id == "instant_alert":
        base["nodes"] = [
            _webhook_node("New Lead", "/new-lead"),
            _email_node("Email Alert", params.get("alert_email", ""), f"New lead for {business_name}!", "A new lead just came in via WhatsApp bot."),
        ]
        base["connections"] = {"New Lead": {"main": [[{"node": "Email Alert", "type": "main", "index": 0}]]}}

    elif template_id == "daily_broadcast":
        msg = params.get("broadcast_message", f"Namaste! {business_name} se aaj ke updates dekhein.")
        base["nodes"] = [
            _schedule_node("Daily 9AM", params.get("broadcast_time", "0 9 * * *")),
            _whatsapp_node("Send Broadcast", bot.get("whatsapp_number", ""), msg),
        ]
        base["connections"] = {"Daily 9AM": {"main": [[{"node": "Send Broadcast", "type": "main", "index": 0}]]}}

    elif template_id == "form_confirmation":
        msg = params.get("whatsapp_template_message", f"Thank you! {business_name} ne aapki entry receive kar li hai.")
        base["nodes"] = [
            _webhook_node("Form Submit", "/form-submit"),
            _whatsapp_node("Send Confirmation", "={{$json.phone}}", msg),
        ]
        base["connections"] = {"Form Submit": {"main": [[{"node": "Send Confirmation", "type": "main", "index": 0}]]}}

    elif template_id == "payment_receipt":
        msg = params.get("receipt_message_template", f"Payment received! {business_name} mein aapka swagat hai.")
        base["nodes"] = [
            _webhook_node("Razorpay Webhook", "/payment"),
            _whatsapp_node("Receipt", "={{$json.contact}}", msg),
        ]
        base["connections"] = {"Razorpay Webhook": {"main": [[{"node": "Receipt", "type": "main", "index": 0}]]}}

    elif template_id == "complaint_alert":
        base["nodes"] = [
            _webhook_node("Complaint Detected", "/complaint"),
            _email_node(
                "Alert Owner",
                params.get("alert_email", ""),
                f"⚠️ Complaint - {business_name}",
                "A customer complaint was detected. Please respond immediately.",
            ),
        ]
        base["connections"] = {"Complaint Detected": {"main": [[{"node": "Alert Owner", "type": "main", "index": 0}]]}}

    return base


# --- Node Builders ---

def _webhook_node(name: str, path: str) -> dict:
    return {
        "name": name, "type": "n8n-nodes-base.webhook", "typeVersion": 2,
        "position": [250, 300],
        "parameters": {"httpMethod": "POST", "path": path.lstrip("/"), "responseMode": "onReceived"},
    }

def _sheet_node(name: str, sheet_id: str, sheet_name: str) -> dict:
    return {
        "name": name, "type": "n8n-nodes-base.googleSheets", "typeVersion": 4,
        "position": [500, 300],
        "parameters": {
            "operation": "append", "documentId": sheet_id, "sheetName": sheet_name,
            "columns": {"mappingMode": "autoMapInputData"},
        },
    }

def _email_node(name: str, to: str, subject: str, body: str) -> dict:
    return {
        "name": name, "type": "n8n-nodes-base.emailSend", "typeVersion": 2,
        "position": [500, 300],
        "parameters": {"toEmail": to, "subject": subject, "text": body},
    }

def _whatsapp_node(name: str, to: str, message: str) -> dict:
    return {
        "name": name, "type": "n8n-nodes-base.httpRequest", "typeVersion": 4,
        "position": [500, 300],
        "parameters": {
            "method": "POST",
            "url": f"https://graph.facebook.com/v21.0/{os.getenv('META_PHONE_NUMBER_ID', 'PHONE_ID')}/messages",
            "authentication": "genericCredentialType",
            "sendBody": True,
            "bodyParameters": {"parameters": [
                {"name": "messaging_product", "value": "whatsapp"},
                {"name": "to", "value": to},
                {"name": "type", "value": "text"},
                {"name": "text", "value": json.dumps({"body": message})},
            ]},
        },
    }

def _schedule_node(name: str, cron: str) -> dict:
    return {
        "name": name, "type": "n8n-nodes-base.scheduleTrigger", "typeVersion": 1,
        "position": [250, 300],
        "parameters": {"rule": {"interval": [{"field": "cronExpression", "expression": cron}]}},
    }


# --- n8n API ---

async def deploy_workflow(template_id: str, bot: dict, params: dict) -> dict:
    """Deploy a workflow to n8n via API. Returns workflow id + webhook url."""
    workflow_json = _build_n8n_workflow(template_id, bot, params)

    headers = {"X-N8N-API-KEY": N8N_API_KEY, "Content-Type": "application/json"}

    async with httpx.AsyncClient(timeout=30) as client:
        # Create workflow
        resp = await client.post(f"{N8N_BASE_URL}/api/v1/workflows", json=workflow_json, headers=headers)
        if resp.status_code not in (200, 201):
            raise RuntimeError(f"n8n create failed: {resp.text}")
        created = resp.json()
        workflow_id = created["id"]

        # Activate it
        await client.patch(
            f"{N8N_BASE_URL}/api/v1/workflows/{workflow_id}/activate",
            headers=headers,
        )

    webhook_path = workflow_json["nodes"][0].get("parameters", {}).get("path", "")
    return {
        "workflow_id": workflow_id,
        "workflow_name": workflow_json["name"],
        "webhook_url": f"{N8N_BASE_URL}/webhook/{webhook_path}",
        "status": "active",
    }


def get_all_templates() -> list:
    return list(WORKFLOW_TEMPLATES.values())
