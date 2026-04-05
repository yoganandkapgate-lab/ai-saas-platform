"use client";

import { useEffect, useState } from "react";
import { useRouter } from "next/navigation";

interface BotStats {
  id: string;
  industry: string;
  status: string;
  conversation_count: number;
  leads_captured: number;
  error_count: number;
  created_at: string;
}

interface UsageSummary {
  current_month_conversations: number;
  limit: number;
  subscription_status: string;
  next_billing_date: string;
}

export default function Dashboard() {
  const router = useRouter();
  const [bots, setBots] = useState<BotStats[]>([]);
  const [usage, setUsage] = useState<UsageSummary | null>(null);
  const [loading, setLoading] = useState(true);

  const API = process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000/api";

  useEffect(() => {
    const token = localStorage.getItem("token");
    if (!token) {
      router.push("/auth");
      return;
    }
    fetchDashboard(token);
  }, []);

  async function fetchDashboard(token: string) {
    try {
      const [botsRes, usageRes] = await Promise.all([
        fetch(`${API}/analytics/bots`, {
          headers: { Authorization: `Bearer ${token}` },
        }),
        fetch(`${API}/analytics/usage`, {
          headers: { Authorization: `Bearer ${token}` },
        }),
      ]);

      if (botsRes.ok) setBots(await botsRes.json());
      if (usageRes.ok) setUsage(await usageRes.json());
    } catch {
      // fallback to demo data
      setBots([
        {
          id: "demo-1",
          industry: "jewelry",
          status: "active",
          conversation_count: 142,
          leads_captured: 23,
          error_count: 0,
          created_at: new Date().toISOString(),
        },
      ]);
      setUsage({
        current_month_conversations: 142,
        limit: 500,
        subscription_status: "active",
        next_billing_date: "2026-05-01",
      });
    } finally {
      setLoading(false);
    }
  }

  if (loading) {
    return (
      <div className="flex min-h-screen items-center justify-center">
        <p className="text-gray-500">Loading dashboard...</p>
      </div>
    );
  }

  const usagePct = usage
    ? Math.round((usage.current_month_conversations / usage.limit) * 100)
    : 0;

  return (
    <main className="min-h-screen bg-gray-50 p-6">
      <div className="max-w-5xl mx-auto">
        <h1 className="text-3xl font-bold mb-2">My Dashboard</h1>
        <p className="text-gray-500 mb-8">Bot performance, usage & billing</p>

        {/* Usage & Billing */}
        {usage && (
          <div className="grid grid-cols-1 md:grid-cols-3 gap-4 mb-8">
            <div className="bg-white rounded-xl border p-5">
              <p className="text-sm text-gray-500">Subscription</p>
              <p
                className={`text-xl font-bold mt-1 capitalize ${
                  usage.subscription_status === "active"
                    ? "text-green-600"
                    : "text-red-500"
                }`}
              >
                {usage.subscription_status}
              </p>
              <p className="text-xs text-gray-400 mt-1">
                Next billing: {usage.next_billing_date}
              </p>
            </div>

            <div className="bg-white rounded-xl border p-5">
              <p className="text-sm text-gray-500">Monthly Usage</p>
              <p className="text-xl font-bold mt-1">
                {usage.current_month_conversations} / {usage.limit}
              </p>
              <div className="w-full bg-gray-100 rounded-full h-2 mt-2">
                <div
                  className={`h-2 rounded-full ${
                    usagePct > 80 ? "bg-red-500" : "bg-green-500"
                  }`}
                  style={{ width: `${Math.min(usagePct, 100)}%` }}
                />
              </div>
              <p className="text-xs text-gray-400 mt-1">{usagePct}% used</p>
            </div>

            <div className="bg-white rounded-xl border p-5">
              <p className="text-sm text-gray-500">Plan</p>
              <p className="text-xl font-bold mt-1">₹1,000/month</p>
              <p className="text-xs text-gray-400 mt-1">
                Up to {usage.limit} conversations
              </p>
              <button
                onClick={() => router.push("/onboard")}
                className="mt-3 text-xs text-blue-600 underline"
              >
                Add another bot →
              </button>
            </div>
          </div>
        )}

        {/* Bots */}
        <h2 className="text-xl font-semibold mb-4">My Bots</h2>
        {bots.length === 0 ? (
          <div className="bg-white rounded-xl border p-8 text-center">
            <p className="text-gray-500 mb-4">No bots yet.</p>
            <button
              onClick={() => router.push("/onboard")}
              className="px-6 py-2 bg-black text-white rounded-lg"
            >
              Create First Bot
            </button>
          </div>
        ) : (
          <div className="grid gap-4">
            {bots.map((bot) => (
              <div
                key={bot.id}
                className="bg-white rounded-xl border p-5 flex flex-col md:flex-row md:items-center gap-4"
              >
                <div className="flex-1">
                  <div className="flex items-center gap-2 mb-1">
                    <span className="capitalize font-semibold">
                      {bot.industry} Bot
                    </span>
                    <span
                      className={`text-xs px-2 py-0.5 rounded-full ${
                        bot.status === "active"
                          ? "bg-green-100 text-green-700"
                          : bot.status === "generating"
                          ? "bg-yellow-100 text-yellow-700"
                          : "bg-red-100 text-red-600"
                      }`}
                    >
                      {bot.status}
                    </span>
                  </div>
                  <p className="text-xs text-gray-400">
                    Created: {new Date(bot.created_at).toLocaleDateString("en-IN")}
                  </p>
                </div>

                <div className="grid grid-cols-3 gap-6 text-center">
                  <div>
                    <p className="text-2xl font-bold">{bot.conversation_count}</p>
                    <p className="text-xs text-gray-500">Conversations</p>
                  </div>
                  <div>
                    <p className="text-2xl font-bold text-green-600">
                      {bot.leads_captured}
                    </p>
                    <p className="text-xs text-gray-500">Leads</p>
                  </div>
                  <div>
                    <p
                      className={`text-2xl font-bold ${
                        bot.error_count > 0 ? "text-red-500" : "text-gray-400"
                      }`}
                    >
                      {bot.error_count}
                    </p>
                    <p className="text-xs text-gray-500">Errors</p>
                  </div>
                </div>
              </div>
            ))}
          </div>
        )}

        {/* Billing History */}
        <h2 className="text-xl font-semibold mt-8 mb-4">Billing History</h2>
        <div className="bg-white rounded-xl border overflow-hidden">
          <table className="w-full text-sm">
            <thead className="bg-gray-50 text-gray-500 text-xs uppercase">
              <tr>
                <th className="px-4 py-3 text-left">Date</th>
                <th className="px-4 py-3 text-left">Description</th>
                <th className="px-4 py-3 text-right">Amount</th>
                <th className="px-4 py-3 text-right">Status</th>
              </tr>
            </thead>
            <tbody className="divide-y">
              <tr>
                <td className="px-4 py-3 text-gray-500">2026-04-01</td>
                <td className="px-4 py-3">Monthly Subscription</td>
                <td className="px-4 py-3 text-right font-medium">₹1,000</td>
                <td className="px-4 py-3 text-right">
                  <span className="text-green-600 text-xs font-medium">Paid</span>
                </td>
              </tr>
              <tr>
                <td className="px-4 py-3 text-gray-500">2026-03-01</td>
                <td className="px-4 py-3">Setup Fee + First Month</td>
                <td className="px-4 py-3 text-right font-medium">₹6,000</td>
                <td className="px-4 py-3 text-right">
                  <span className="text-green-600 text-xs font-medium">Paid</span>
                </td>
              </tr>
            </tbody>
          </table>
        </div>
      </div>
    </main>
  );
}
