import { Router } from "express";
import crypto from "crypto";

const router = Router();

const META_VERIFY_TOKEN = process.env.META_VERIFY_TOKEN || "verify_token";
const META_APP_SECRET = process.env.META_APP_SECRET || "";

function verifySignature(payload: string, signature: string): boolean {
  if (!META_APP_SECRET) return true;
  const expected = crypto
    .createHmac("sha256", META_APP_SECRET)
    .update(payload)
    .digest("hex");
  return signature === `sha256=${expected}`;
}

router.get("/meta", (req, res) => {
  const mode = req.query["hub.mode"];
  const token = req.query["hub.verify_token"];
  const challenge = req.query["hub.challenge"];

  if (mode === "subscribe" && token === META_VERIFY_TOKEN) {
    console.log("Webhook verified");
    res.status(200).send(challenge);
  } else {
    res.status(403).send("Forbidden");
  }
});

router.post("/meta", async (req, res) => {
  const signature = req.headers["x-hub-signature-256"] as string;
  const payload = JSON.stringify(req.body);

  if (!verifySignature(payload, signature || "")) {
    res.status(403).send("Invalid signature");
    return;
  }

  // Acknowledge immediately — Meta requires 200 within 20s
  res.status(200).json({ success: true });

  try {
    const entry = req.body?.entry?.[0];
    const value = entry?.changes?.[0]?.value;
    const message = value?.messages?.[0];

    if (!message || message.type !== "text") return;

    const from: string = message.from;
    const text: string = message.text?.body;
    const phoneNumberId: string = value?.metadata?.phone_number_id;

    if (!text || !phoneNumberId) return;

    // Get AI reply from bot-factory
    const botFactoryUrl = process.env.BOT_FACTORY_URL || "http://localhost:8000";
    const factoryRes = await fetch(`${botFactoryUrl}/api/bots/respond`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ phone_number: from, message: text, phone_number_id: phoneNumberId }),
    });

    if (!factoryRes.ok) return;
    const { reply } = await factoryRes.json() as { reply: string };

    // Send reply via Meta Graph API
    await fetch(`https://graph.facebook.com/v21.0/${phoneNumberId}/messages`, {
      method: "POST",
      headers: {
        Authorization: `Bearer ${process.env.META_WHATSAPP_TOKEN}`,
        "Content-Type": "application/json",
      },
      body: JSON.stringify({
        messaging_product: "whatsapp",
        to: from,
        type: "text",
        text: { body: reply },
      }),
    });
  } catch (err) {
    console.error("Error processing WhatsApp message:", err);
  }
});

export default router;