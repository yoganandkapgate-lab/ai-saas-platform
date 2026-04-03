import express from "express";
import cors from "cors";
import helmet from "helmet";
import dotenv from "dotenv";

dotenv.config();

import webhookRouter from "./routes/webhook.js";

const app = express();
const PORT = process.env.PORT || 4001;

app.use(helmet());
app.use(cors());
app.use(express.json());

app.get("/health", (req, res) => {
  res.json({ status: "healthy", service: "whatsapp-gateway" });
});

app.use("/webhook", webhookRouter);

app.listen(PORT, () => {
  console.log(`WhatsApp Gateway running on port ${PORT}`);
});

export default app;