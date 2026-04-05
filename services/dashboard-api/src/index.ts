import express from "express";
import cors from "cors";
import helmet from "helmet";
import dotenv from "dotenv";

dotenv.config();

import billingRouter from "./routes/billing.js";
import errorsRouter from "./routes/errors.js";

const app = express();
const PORT = process.env.PORT || 4002;

app.use(helmet());
app.use(cors());
app.use(express.json());

app.get("/health", (req, res) => {
  res.json({ status: "healthy", service: "dashboard-api" });
});

app.get("/api/analytics", (req, res) => {
  res.json({
    total_conversations: 0,
    leads_captured: 0,
    avg_rating: 0,
    errors: 0,
  });
});

app.use("/api/billing", billingRouter);
app.use("/api/errors", errorsRouter);

app.listen(PORT, () => {
  console.log(`Dashboard API running on port ${PORT}`);
});

export default app;