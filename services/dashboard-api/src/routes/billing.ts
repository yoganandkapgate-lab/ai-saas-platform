import { Router } from "express";
import Razorpay from "razorpay";
import crypto from "crypto";

const router = Router();

const razorpay = new Razorpay({
  key_id: process.env.RAZORPAY_KEY_ID || "",
  key_secret: process.env.RAZORPAY_KEY_SECRET || "",
});

// One-time setup payment link
router.post("/create-link", async (req, res) => {
  const { bot_id, email, name, amount } = req.body;

  try {
    const total = (amount || 6000) * 100; // paise
    const paymentLink = await (razorpay.paymentLink as any).create({
      amount: total,
      currency: "INR",
      description: "WhatsApp Bot Setup + First Month",
      customer: { email: email || "", name: name || "" },
      notify: { email: !!email },
      callback_url: `${process.env.FRONTEND_URL}/pay/callback?bot_id=${bot_id}`,
      callback_method: "get",
    });

    res.json({ payment_link: paymentLink });
  } catch (error) {
    console.error("Razorpay error:", error);
    res.status(500).json({ error: "Failed to create payment link" });
  }
});

// Create Razorpay subscription plan (run once)
router.post("/create-plan", async (req, res) => {
  try {
    const plan = await (razorpay.plans as any).create({
      period: "monthly",
      interval: 1,
      item: {
        name: "Bot Factory Monthly",
        amount: 100000, // ₹1,000 in paise
        currency: "INR",
        description: "Monthly WhatsApp Bot subscription",
      },
    });
    res.json({ plan });
  } catch (error) {
    console.error("Plan creation error:", error);
    res.status(500).json({ error: "Failed to create plan" });
  }
});

// Create subscription for a customer
router.post("/subscribe", async (req, res) => {
  const { customer_id, email, name, plan_id } = req.body;

  if (!plan_id) {
    res.status(400).json({ error: "plan_id required" });
    return;
  }

  try {
    const subscription = await (razorpay.subscriptions as any).create({
      plan_id,
      total_count: 12, // 12 months
      quantity: 1,
      customer_notify: 1,
      notify_info: { notify_email: email },
      notes: { customer_id, name },
      addons: [
        {
          item: {
            name: "One-time Setup Fee",
            amount: 500000, // ₹5,000
            currency: "INR",
          },
        },
      ],
    });

    // Generate payment link for subscription
    const shortUrl = subscription.short_url;
    res.json({ subscription_id: subscription.id, payment_url: shortUrl });
  } catch (error) {
    console.error("Subscription error:", error);
    res.status(500).json({ error: "Failed to create subscription" });
  }
});

// Get subscription status
router.get("/subscription/:id", async (req, res) => {
  try {
    const sub = await (razorpay.subscriptions as any).fetch(req.params.id);
    res.json({ subscription: sub });
  } catch (error) {
    res.status(500).json({ error: "Failed to fetch subscription" });
  }
});

// Cancel subscription
router.post("/subscription/:id/cancel", async (req, res) => {
  try {
    const result = await (razorpay.subscriptions as any).cancel(req.params.id);
    res.json({ cancelled: true, result });
  } catch (error) {
    res.status(500).json({ error: "Failed to cancel subscription" });
  }
});

// Webhook handler (one-time + subscription events)
router.post("/webhook", async (req, res) => {
  const signature = req.headers["x-razorpay-signature"] as string;
  const secret = process.env.RAZORPAY_KEY_SECRET || "";

  const expected = crypto
    .createHmac("sha256", secret)
    .update(JSON.stringify(req.body))
    .digest("hex");

  if (signature !== expected) {
    res.status(403).json({ error: "Invalid signature" });
    return;
  }

  const { event, payload } = req.body;

  if (event === "payment_link.paid") {
    const paymentId = payload?.payment?.entity?.id;
    const botId = payload?.payment_link?.entity?.callback_url?.split("bot_id=")[1];
    console.log(`One-time payment: ${paymentId} for bot: ${botId}`);
    // TODO: update customer status to 'active' in DB
  }

  if (event === "subscription.charged") {
    const subId = payload?.subscription?.entity?.id;
    const customerId = payload?.subscription?.entity?.notes?.customer_id;
    console.log(`Monthly payment received: sub=${subId} customer=${customerId}`);
    // TODO: update subscription status, reset monthly usage
  }

  if (event === "subscription.cancelled" || event === "subscription.expired") {
    const subId = payload?.subscription?.entity?.id;
    console.log(`Subscription ended: ${subId}`);
    // TODO: deactivate bot
  }

  res.json({ received: true });
});

export default router;
