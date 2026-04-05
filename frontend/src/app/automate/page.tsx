"use client";

import { useState } from "react";
import { Button } from "@/components/ui/Button";

const API_URL = process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000/api";

const TEMPLATES = [
  {
    id: "lead_capture",
    icon: "📋",
    name: "Lead Capture → Google Sheet",
    description: "Jab bhi WhatsApp pe naya customer aaye, Google Sheet mein save ho.",
    trigger: "WhatsApp Message",
    action: "Google Sheet",
    params: [
      { key: "google_sheet_id", label: "Google Sheet ID", placeholder: "1BxiMVs0XRA5nFMdKvBdBZjgmUUqptlbs74OgVE2upms" },
      { key: "sheet_name", label: "Sheet Name", placeholder: "Leads" },
    ],
  },
  {
    id: "instant_alert",
    icon: "🔔",
    name: "New Lead → Email Alert",
    description: "Naya lead aate hi turant email aaye — koi lead miss na ho.",
    trigger: "New Lead",
    action: "Email",
    params: [
      { key: "alert_email", label: "Alert Email", placeholder: "you@example.com" },
    ],
  },
  {
    id: "daily_broadcast",
    icon: "📢",
    name: "Daily Broadcast Message",
    description: "Roz subah ek WhatsApp message apne customers ko bhejein.",
    trigger: "Daily 9 AM",
    action: "WhatsApp Broadcast",
    params: [
      { key: "broadcast_message", label: "Message", placeholder: "Namaste! Aaj ke offers dekhein..." },
      { key: "broadcast_time", label: "Cron Schedule", placeholder: "0 9 * * *" },
    ],
  },
  {
    id: "form_confirmation",
    icon: "✅",
    name: "Form Submit → WhatsApp Confirm",
    description: "Online form bharne pe customer ko WhatsApp confirmation mile.",
    trigger: "Form Submission",
    action: "WhatsApp Reply",
    params: [
      { key: "whatsapp_template_message", label: "Confirmation Message", placeholder: "Thank you! Hum jald contact karenge." },
    ],
  },
  {
    id: "payment_receipt",
    icon: "💰",
    name: "Payment → WhatsApp Receipt",
    description: "Razorpay payment hone ke baad customer ko WhatsApp receipt mile.",
    trigger: "Razorpay Payment",
    action: "WhatsApp Receipt",
    params: [
      { key: "receipt_message_template", label: "Receipt Message", placeholder: "Payment received! Order confirm ho gaya." },
    ],
  },
  {
    id: "complaint_alert",
    icon: "🚨",
    name: "Complaint → Instant Alert",
    description: "Bot pe complaint detect hone pe aapko turant alert aaye.",
    trigger: "Complaint Detected",
    action: "Email + WhatsApp Alert",
    params: [
      { key: "alert_email", label: "Alert Email", placeholder: "you@example.com" },
      { key: "owner_whatsapp", label: "Your WhatsApp", placeholder: "+91 98765 43210" },
    ],
  },
];

export default function AutomatePage() {
  const [selected, setSelected] = useState<string | null>(null);
  const [botId, setBotId] = useState("");
  const [params, setParams] = useState<Record<string, string>>({});
  const [loading, setLoading] = useState(false);
  const [deployed, setDeployed] = useState<any>(null);
  const [error, setError] = useState("");

  const selectedTemplate = TEMPLATES.find((t) => t.id === selected);

  const handleDeploy = async () => {
    if (!selected || !botId) return;
    setLoading(true);
    setError("");
    try {
      const res = await fetch(`${API_URL}/workflows/deploy`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ bot_id: botId, template_id: selected, params }),
      });
      if (!res.ok) {
        const err = await res.json();
        throw new Error(err.detail || "Deployment failed");
      }
      setDeployed(await res.json());
    } catch (e: any) {
      setError(e.message);
    } finally {
      setLoading(false);
    }
  };

  return (
    <main className="min-h-screen p-8 max-w-4xl mx-auto">
      <h1 className="text-2xl font-bold mb-2">Workflow Automation</h1>
      <p className="text-gray-500 mb-8">
        "Jab X ho, toh Y karo" — pre-built automations apne bot ke saath connect karein.
      </p>

      {deployed ? (
        <div className="p-6 bg-green-50 border border-green-200 rounded-xl text-center">
          <p className="text-3xl mb-3">✅</p>
          <h2 className="text-xl font-semibold text-green-800 mb-2">Automation Live!</h2>
          <p className="text-green-700 mb-1"><strong>{deployed.workflow_name}</strong></p>
          <p className="text-sm text-green-600 mb-4">Webhook: {deployed.webhook_url}</p>
          <Button variant="outline" onClick={() => { setDeployed(null); setSelected(null); setParams({}); setBotId(""); }}>
            Add Another
          </Button>
        </div>
      ) : (
        <>
          {/* Template Grid */}
          <div className="grid grid-cols-1 md:grid-cols-2 gap-4 mb-8">
            {TEMPLATES.map((t) => (
              <button
                key={t.id}
                onClick={() => { setSelected(t.id); setParams({}); setDeployed(null); }}
                className={`text-left p-4 border-2 rounded-xl transition ${
                  selected === t.id ? "border-black bg-gray-50" : "border-gray-200 hover:border-gray-400"
                }`}
              >
                <div className="flex items-start gap-3">
                  <span className="text-2xl">{t.icon}</span>
                  <div>
                    <p className="font-semibold">{t.name}</p>
                    <p className="text-sm text-gray-500 mt-1">{t.description}</p>
                    <div className="flex gap-2 mt-2">
                      <span className="text-xs bg-blue-100 text-blue-700 px-2 py-0.5 rounded">▶ {t.trigger}</span>
                      <span className="text-xs bg-green-100 text-green-700 px-2 py-0.5 rounded">→ {t.action}</span>
                    </div>
                  </div>
                </div>
              </button>
            ))}
          </div>

          {/* Config Panel */}
          {selectedTemplate && (
            <div className="border rounded-xl p-6 bg-white">
              <h2 className="font-semibold text-lg mb-4">
                {selectedTemplate.icon} Configure: {selectedTemplate.name}
              </h2>

              <div className="mb-4">
                <label className="block text-sm font-medium text-gray-700 mb-1">Bot ID</label>
                <input
                  value={botId}
                  onChange={(e) => setBotId(e.target.value)}
                  placeholder="Paste your bot ID here"
                  className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-black"
                />
              </div>

              {selectedTemplate.params.map((p) => (
                <div key={p.key} className="mb-4">
                  <label className="block text-sm font-medium text-gray-700 mb-1">{p.label}</label>
                  <input
                    value={params[p.key] || ""}
                    onChange={(e) => setParams((prev) => ({ ...prev, [p.key]: e.target.value }))}
                    placeholder={p.placeholder}
                    className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-black"
                  />
                </div>
              ))}

              {error && <p className="text-red-500 text-sm mb-4">{error}</p>}

              <Button onClick={handleDeploy} disabled={!botId || loading}>
                {loading ? "Deploying..." : "🚀 Deploy Automation"}
              </Button>
            </div>
          )}
        </>
      )}
    </main>
  );
}
