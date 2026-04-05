"use client";

import { useState, useEffect } from "react";
import { Button } from "@/components/ui/Button";

const API_URL = process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000/api";

interface BotStats {
  bot_id: string;
  business_name: string;
  total_messages: number;
  incoming_messages: number;
  outgoing_messages: number;
  recent_messages: Array<{
    direction: string;
    content: string;
    intent: string;
    created_at: string;
  }>;
  intent_distribution: Array<{
    intent: string;
    count: number;
  }>;
}

export default function AnalyticsPage() {
  const [bots, setBots] = useState<Array<{ id: string; business_name: string }>>([]);
  const [selectedBot, setSelectedBot] = useState<string>("");
  const [stats, setStats] = useState<BotStats | null>(null);
  const [loading, setLoading] = useState(false);

  useEffect(() => {
    fetch(`${API_URL}/bots`)
      .then((res) => res.json())
      .then((data) => setBots(Array.isArray(data) ? data : data.bots || []))
      .catch(console.error);
  }, []);

  const fetchStats = async () => {
    if (!selectedBot) return;
    setLoading(true);
    try {
      const res = await fetch(`${API_URL}/analytics/${selectedBot}/stats`);
      if (res.ok) {
        const data = await res.json();
        setStats(data);
      }
    } catch (err) {
      console.error("Failed to fetch stats", err);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="min-h-screen bg-gray-50 p-8">
      <div className="max-w-4xl mx-auto">
        <h1 className="text-3xl font-bold mb-2">Analytics Dashboard</h1>
        <p className="text-gray-600 mb-8">View your bot's conversation stats and performance</p>

        <div className="bg-white rounded-lg p-6 shadow-sm mb-6">
          <div className="flex gap-4 items-center">
            <select
              value={selectedBot}
              onChange={(e) => setSelectedBot(e.target.value)}
              className="border rounded-lg px-4 py-2 flex-1"
            >
              <option value="">Select a bot</option>
              {bots.map((bot) => (
                <option key={bot.id} value={bot.id}>
                  {bot.business_name}
                </option>
              ))}
            </select>
            <Button onClick={fetchStats} disabled={!selectedBot || loading}>
              {loading ? "Loading..." : "Get Stats"}
            </Button>
          </div>
        </div>

        {stats && (
          <>
            <div className="grid grid-cols-3 gap-4 mb-6">
              <div className="bg-white rounded-lg p-6 shadow-sm">
                <p className="text-gray-500 text-sm">Total Messages</p>
                <p className="text-3xl font-bold">{stats.total_messages}</p>
              </div>
              <div className="bg-white rounded-lg p-6 shadow-sm">
                <p className="text-gray-500 text-sm">Incoming</p>
                <p className="text-3xl font-bold text-blue-600">{stats.incoming_messages}</p>
              </div>
              <div className="bg-white rounded-lg p-6 shadow-sm">
                <p className="text-gray-500 text-sm">Outgoing</p>
                <p className="text-3xl font-bold text-green-600">{stats.outgoing_messages}</p>
              </div>
            </div>

            <div className="bg-white rounded-lg p-6 shadow-sm mb-6">
              <h2 className="text-lg font-semibold mb-4">Intent Distribution</h2>
              {stats.intent_distribution.length === 0 ? (
                <p className="text-gray-500">No intent data yet</p>
              ) : (
                <div className="space-y-2">
                  {stats.intent_distribution.map((item) => (
                    <div key={item.intent} className="flex items-center gap-4">
                      <span className="w-24 font-medium">{item.intent}</span>
                      <div className="flex-1 bg-gray-200 rounded-full h-4">
                        <div
                          className="bg-blue-600 h-4 rounded-full"
                          style={{
                            width: `${(item.count / stats.total_messages) * 100}%`,
                          }}
                        />
                      </div>
                      <span className="text-gray-600">{item.count}</span>
                    </div>
                  ))}
                </div>
              )}
            </div>

            <div className="bg-white rounded-lg p-6 shadow-sm">
              <h2 className="text-lg font-semibold mb-4">Recent Conversations</h2>
              {stats.recent_messages.length === 0 ? (
                <p className="text-gray-500">No messages yet</p>
              ) : (
                <div className="space-y-3">
                  {stats.recent_messages.map((msg, i) => (
                    <div key={i} className="border-b pb-3">
                      <div className="flex justify-between text-sm">
                        <span
                          className={`font-medium ${
                            msg.direction === "incoming" ? "text-blue-600" : "text-green-600"
                          }`}
                        >
                          {msg.direction === "incoming" ? "← Customer" : "→ Bot"}
                        </span>
                        <span className="text-gray-500">
                          {new Date(msg.created_at).toLocaleString()}
                        </span>
                      </div>
                      <p className="mt-1">{msg.content}</p>
                      {msg.intent && (
                        <span className="text-xs bg-gray-100 px-2 py-1 rounded mt-2 inline-block">
                          {msg.intent}
                        </span>
                      )}
                    </div>
                  ))}
                </div>
              )}
            </div>
          </>
        )}
      </div>
    </div>
  );
}