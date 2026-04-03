import Link from "next/link";

export default function Home() {
  return (
    <main className="flex min-h-screen flex-col items-center justify-center p-8">
      <section className="text-center max-w-2xl">
        <h1 className="text-4xl font-bold mb-4">
          AI-Powered WhatsApp Bots for Your Business
        </h1>
        <p className="text-lg mb-8 text-gray-600">
          Build custom WhatsApp bots with Claude AI. Handle inquiries, capture leads,
          and automate customer support — all powered by AI.
        </p>
        <div className="flex gap-4 justify-center">
          <Link
            href="/onboard"
            className="px-6 py-3 bg-black text-white rounded-lg font-medium hover:bg-gray-800 transition"
          >
            Build Your Bot
          </Link>
          <Link
            href="/marketplace"
            className="px-6 py-3 border border-gray-300 rounded-lg font-medium hover:bg-gray-50 transition"
          >
            View Templates
          </Link>
        </div>
      </section>

      <section className="mt-16 text-center">
        <h2 className="text-2xl font-semibold mb-4">Simple Pricing</h2>
        <div className="flex gap-8">
          <div className="p-6 border rounded-lg">
            <h3 className="font-semibold mb-2">Tier 1</h3>
            <p className="text-3xl font-bold mb-2">₹5,000</p>
            <p className="text-sm text-gray-600">One-time setup + ₹1,000/month</p>
          </div>
        </div>
      </section>
    </main>
  );
}