const API_URL = process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000/api";

export interface IntakeFormData {
  business_name: string;
  industry: string;
  whatsapp_number: string;
  email: string;
  description: string;
  products: { name: string; price: string }[];
  tone: string;
}

export interface BotStatus {
  bot_id: string;
  status: string;
  progress: string;
}

export async function submitIntake(data: IntakeFormData): Promise<{ bot_id: string }> {
  const res = await fetch(`${API_URL}/bots/intake`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(data),
  });
  if (!res.ok) throw new Error("Failed to submit intake");
  return res.json();
}

export async function getBotStatus(botId: string): Promise<BotStatus> {
  const res = await fetch(`${API_URL}/bots/${botId}/status`);
  if (!res.ok) throw new Error("Failed to get status");
  return res.json();
}