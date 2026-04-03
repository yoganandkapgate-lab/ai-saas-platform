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

router.post("/meta", (req, res) => {
  const signature = req.headers["x-hub-signature-256"] as string;
  const payload = JSON.stringify(req.body);

  if (!verifySignature(payload, signature || "")) {
    console.log("Invalid signature");
    res.status(403).send("Invalid signature");
    return;
  }

  console.log("Received webhook:", req.body);

  res.status(200).json({ success: true });
});

export default router;