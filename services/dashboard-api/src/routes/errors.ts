import { Router } from "express";

const router = Router();

const errors: Map<string, any[]> = new Map();

router.get("/:bot_id", (req, res) => {
  const { bot_id } = req.params;
  const botErrors = errors.get(bot_id) || [];
  res.json(botErrors);
});

router.post("/:id/fix", (req, res) => {
  const { id } = req.params;
  res.json({ success: true, message: "Error marked as resolved" });
});

export default router;