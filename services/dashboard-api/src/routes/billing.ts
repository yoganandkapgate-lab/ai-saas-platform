import { Router } from "express";

const router = Router();

const RAZORPAY_KEY_ID = process.env.RAZORPAY_KEY_ID || "";
const RAZORPAY_KEY_SECRET = process.env.RAZORPAY_KEY_SECRET || "";

router.post("/create-link", async (req, res) => {
  const { customer_id, email, amount, name } = req.body;

  try {
    const paymentLink = {
      id: `pln_${Date.now()}`,
      amount,
      currency: "INR",
      description: "WhatsApp Bot Setup + Monthly Fee",
      customer: { email, name },
      callback_url: `${process.env.FRONTEND_URL}/pay/callback?customer_id=${customer_id}`,
    };

    res.json({ payment_link: paymentLink });
  } catch (error) {
    res.status(500).json({ error: "Failed to create payment link" });
  }
});

router.post("/webhook", async (req, res) => {
  const { event, payload } = req.body;

  if (event === "payment.captured") {
    const paymentId = payload.payment.entity.id;
    console.log("Payment captured:", paymentId);
  }

  res.json({ received: true });
});

export default router;