"use client";

import { useState, useEffect } from "react";
import { useRouter } from "next/navigation";
import { Button } from "@/components/ui/Button";
import { Input, Textarea } from "@/components/ui/Input";
import { submitIntake, getBotStatus, type IntakeFormData } from "@/lib/api";

const PROGRESS_LABELS: Record<string, string> = {
  analyzing: "Analyzing your business...",
  generating: "Customizing with Claude AI...",
  ready: "Bot is ready!",
  error: "Something went wrong. Please contact support.",
};

function StatusPoller({ botId }: { botId: string }) {
  const router = useRouter();
  const [status, setStatus] = useState("generating");
  const [progress, setProgress] = useState("analyzing");

  useEffect(() => {
    if (!botId) return;
    const interval = setInterval(async () => {
      try {
        const data = await getBotStatus(botId);
        setStatus(data.status);
        setProgress(data.progress || data.status);
        if (data.status === "ready") {
          clearInterval(interval);
          setTimeout(() => router.push(`/pay?bot_id=${botId}`), 1500);
        }
        if (data.status === "error") clearInterval(interval);
      } catch {}
    }, 3000);
    return () => clearInterval(interval);
  }, [botId, router]);

  return (
    <div className="text-center">
      <h2 className="text-xl font-semibold mb-4">
        {status === "ready" ? "Bot Ready!" : "Creating Your Bot..."}
      </h2>
      <div className="flex justify-center mb-4">
        {status !== "ready" && status !== "error" && (
          <div className="w-8 h-8 border-4 border-black border-t-transparent rounded-full animate-spin" />
        )}
      </div>
      <p className="text-gray-600 mb-2">
        {PROGRESS_LABELS[progress] || PROGRESS_LABELS[status] || "Processing..."}
      </p>
      {status === "ready" && (
        <p className="text-sm text-green-600">Redirecting to payment...</p>
      )}
      <p className="text-xs text-gray-400 mt-4">Bot ID: {botId}</p>
    </div>
  );
}

const industries = [
  { value: "jewelry", label: "Jewelry Shop" },
  { value: "restaurant", label: "Restaurant / Dhaba / Cafe" },
  { value: "clinic", label: "Clinic / Hospital / Doctor" },
  { value: "real_estate", label: "Real Estate / Property" },
  { value: "salon", label: "Salon / Spa / Beauty Parlour" },
  { value: "coaching", label: "Coaching / Education / Tuition" },
  { value: "retail", label: "Retail Shop / General Store" },
  { value: "hotel", label: "Hotel / Guest House / Resort" },
  { value: "ecommerce", label: "E-commerce / Online Store" },
  { value: "other", label: "Other Business" },
];

const tones = [
  { value: "formal", labelEN: "Formal", labelHI: " औपचारिक" },
  { value: "friendly", labelEN: "Friendly", labelHI: " मित्रवत" },
  { value: "hinglish", labelEN: "Hinglish", labelHI: " हिंग्लिश" },
];

const labels = {
  business_name: { en: "Business Name", hi: "व्यापार का नाम" },
  industry: { en: "Industry", hi: "उद्योग" },
  whatsapp_number: { en: "WhatsApp Number", hi: "WhatsApp नंबर" },
  email: { en: "Email", hi: "ईमेल" },
  description: { en: "Describe your business", hi: "अपने व्यापार का वर्णन करें" },
  products: { en: "Products/Services", hi: "उत्पाद/सेवाएं" },
  tone: { en: "Tone", hi: "स्वर" },
  next: { en: "Next", hi: "आगे" },
  back: { en: "Back", hi: "पीछे" },
  submit: { en: "Submit", hi: "जमा करें" },
};

export default function OnboardPage() {
  const router = useRouter();
  const [step, setStep] = useState(1);
  const [formData, setFormData] = useState<IntakeFormData>({
    business_name: "",
    industry: "jewelry",
    whatsapp_number: "",
    email: "",
    description: "",
    products: [{ name: "", price: "" }],
    tone: "friendly",
  });
  const [loading, setLoading] = useState(false);
  const [botId, setBotId] = useState("");

  const updateField = (field: keyof IntakeFormData, value: string) => {
    setFormData((prev) => ({ ...prev, [field]: value }));
  };

  const addProduct = () => {
    setFormData((prev) => ({
      ...prev,
      products: [...prev.products, { name: "", price: "" }],
    }));
  };

  const updateProduct = (index: number, field: "name" | "price", value: string) => {
    setFormData((prev) => ({
      ...prev,
      products: prev.products.map((p, i) =>
        i === index ? { ...p, [field]: value } : p
      ),
    }));
  };

  const handleSubmit = async () => {
    setLoading(true);
    try {
      const result = await submitIntake(formData);
      setBotId(result.bot_id);
      setStep(5);
    } catch (e) {
      console.error(e);
    } finally {
      setLoading(false);
    }
  };

  return (
    <main className="min-h-screen p-8">
      <div className="max-w-xl mx-auto">
        <h1 className="text-2xl font-bold mb-6">Build Your WhatsApp Bot</h1>

        {/* Progress */}
        <div className="flex gap-2 mb-8">
          {[1, 2, 3, 4, 5].map((s) => (
            <div
              key={s}
              className={`h-2 flex-1 rounded ${
                s <= step ? "bg-black" : "bg-gray-200"
              }`}
            />
          ))}
        </div>

        {/* Step 1: Basic Info */}
        {step === 1 && (
          <div className="space-y-4">
            <Input
              label={labels.business_name.en}
              value={formData.business_name}
              onChange={(e) => updateField("business_name", e.target.value)}
              placeholder="Your jewelry business name"
            />
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-1">
                {labels.industry.en}
              </label>
              <select
                value={formData.industry}
                onChange={(e) => updateField("industry", e.target.value)}
                className="w-full px-3 py-2 border border-gray-300 rounded-lg"
              >
                {industries.map((ind) => (
                  <option key={ind.value} value={ind.value}>
                    {ind.label}
                  </option>
                ))}
              </select>
            </div>
            <Input
              label={labels.whatsapp_number.en}
              value={formData.whatsapp_number}
              onChange={(e) => updateField("whatsapp_number", e.target.value)}
              placeholder="+91 98765 43210"
            />
            <Input
              label={labels.email.en}
              type="email"
              value={formData.email}
              onChange={(e) => updateField("email", e.target.value)}
              placeholder="you@example.com"
            />
            <Button onClick={() => setStep(2)}>{labels.next.en}</Button>
          </div>
        )}

        {/* Step 2: Description */}
        {step === 2 && (
          <div className="space-y-4">
            <Textarea
              label={labels.description.en}
              value={formData.description}
              onChange={(e) => updateField("description", e.target.value)}
              placeholder="Describe what your business does..."
              rows={4}
              maxLength={500}
            />
            <div className="flex gap-4">
              <Button variant="outline" onClick={() => setStep(1)}>
                {labels.back.en}
              </Button>
              <Button onClick={() => setStep(3)}>{labels.next.en}</Button>
            </div>
          </div>
        )}

        {/* Step 3: Products */}
        {step === 3 && (
          <div className="space-y-4">
            <h2 className="font-medium">{labels.products.en}</h2>
            {formData.products.map((product, i) => (
              <div key={i} className="flex gap-2">
                <Input
                  placeholder="Product name"
                  value={product.name}
                  onChange={(e) => updateProduct(i, "name", e.target.value)}
                />
                <Input
                  placeholder="Price"
                  value={product.price}
                  onChange={(e) => updateProduct(i, "price", e.target.value)}
                />
              </div>
            ))}
            <Button variant="secondary" onClick={addProduct}>
              + Add Product
            </Button>
            <div className="flex gap-4">
              <Button variant="outline" onClick={() => setStep(2)}>
                {labels.back.en}
              </Button>
              <Button onClick={() => setStep(4)}>{labels.next.en}</Button>
            </div>
          </div>
        )}

        {/* Step 4: Tone */}
        {step === 4 && (
          <div className="space-y-4">
            <h2 className="font-medium">{labels.tone.en}</h2>
            <div className="space-y-2">
              {tones.map((t) => (
                <label key={t.value} className="flex items-center gap-2">
                  <input
                    type="radio"
                    name="tone"
                    value={t.value}
                    checked={formData.tone === t.value}
                    onChange={(e) => updateField("tone", e.target.value)}
                  />
                  <span>
                    {t.labelEN} ({t.labelHI})
                  </span>
                </label>
              ))}
            </div>
            <div className="flex gap-4">
              <Button variant="outline" onClick={() => setStep(3)}>
                {labels.back.en}
              </Button>
              <Button onClick={handleSubmit} disabled={loading}>
                {loading ? "Submitting..." : labels.submit.en}
              </Button>
            </div>
          </div>
        )}

        {/* Step 5: Status */}
        {step === 5 && (
          <StatusPoller botId={botId} />
        )}
      </div>
    </main>
  );
}