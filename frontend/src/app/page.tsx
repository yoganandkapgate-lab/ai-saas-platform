"use client";

import Link from "next/link";
import { useState, useRef, useEffect } from "react";

interface Message {
  role: "user" | "bot";
  text: string;
}

function DemoChat() {
  const [open, setOpen] = useState(false);
  const [messages, setMessages] = useState<Message[]>([
    { role: "bot", text: "Namaste! Main Mehta Jewellers ka WhatsApp bot hoon 💍 Kya help kar sakta hoon?" },
  ]);
  const [input, setInput] = useState("");
  const [loading, setLoading] = useState(false);
  const [sessionId] = useState(() => Math.random().toString(36).slice(2));
  const bottomRef = useRef<HTMLDivElement>(null);

  const API = process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000/api";

  useEffect(() => {
    bottomRef.current?.scrollIntoView({ behavior: "smooth" });
  }, [messages]);

  async function send() {
    if (!input.trim() || loading) return;
    const userMsg = input.trim();
    setInput("");
    setMessages((m) => [...m, { role: "user", text: userMsg }]);
    setLoading(true);

    try {
      const res = await fetch(`${API}/demo/chat`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ session_id: sessionId, message: userMsg }),
      });
      const data = await res.json();
      setMessages((m) => [...m, { role: "bot", text: data.reply }]);
    } catch {
      setMessages((m) => [
        ...m,
        { role: "bot", text: "Ek second... connection issue aa gaya. Phir try karo!" },
      ]);
    } finally {
      setLoading(false);
    }
  }

  return (
    <>
      {/* Floating button */}
      <button
        onClick={() => setOpen((o) => !o)}
        className="fixed bottom-6 right-6 w-14 h-14 bg-green-500 hover:bg-green-600 text-white rounded-full shadow-lg flex items-center justify-center text-2xl z-50 transition"
        title="Try demo bot"
      >
        {open ? "✕" : "💬"}
      </button>

      {/* Chat window */}
      {open && (
        <div className="fixed bottom-24 right-6 w-80 bg-white rounded-2xl shadow-2xl flex flex-col overflow-hidden z-50 border">
          <div className="bg-green-500 text-white px-4 py-3 flex items-center gap-2">
            <div className="w-8 h-8 bg-white/20 rounded-full flex items-center justify-center text-sm font-bold">M</div>
            <div>
              <p className="font-semibold text-sm">Mehta Jewellers Bot</p>
              <p className="text-xs text-green-100">Live Demo — Try me!</p>
            </div>
          </div>

          <div className="flex-1 overflow-y-auto p-3 space-y-2 max-h-72">
            {messages.map((m, i) => (
              <div key={i} className={`flex ${m.role === "user" ? "justify-end" : "justify-start"}`}>
                <div
                  className={`max-w-[75%] px-3 py-2 rounded-2xl text-sm ${
                    m.role === "user"
                      ? "bg-green-500 text-white rounded-br-sm"
                      : "bg-gray-100 text-gray-800 rounded-bl-sm"
                  }`}
                >
                  {m.text}
                </div>
              </div>
            ))}
            {loading && (
              <div className="flex justify-start">
                <div className="bg-gray-100 px-3 py-2 rounded-2xl rounded-bl-sm text-sm text-gray-500">
                  typing...
                </div>
              </div>
            )}
            <div ref={bottomRef} />
          </div>

          <div className="border-t p-2 flex gap-2">
            <input
              value={input}
              onChange={(e) => setInput(e.target.value)}
              onKeyDown={(e) => e.key === "Enter" && send()}
              placeholder="Type a message..."
              className="flex-1 text-sm border rounded-full px-3 py-1.5 outline-none focus:border-green-400"
            />
            <button
              onClick={send}
              disabled={loading}
              className="w-8 h-8 bg-green-500 hover:bg-green-600 text-white rounded-full flex items-center justify-center disabled:opacity-50"
            >
              ➤
            </button>
          </div>

          <div className="text-center py-2 text-xs text-gray-400">
            <Link href="/onboard" className="text-green-600 underline font-medium">
              Build your own bot →
            </Link>
          </div>
        </div>
      )}
    </>
  );
}

export default function Home() {
  return (
    <main className="flex min-h-screen flex-col items-center justify-center p-8">
      <section className="text-center max-w-2xl">
        <h1 className="text-4xl font-bold mb-4">
          AI-Powered WhatsApp Bots for Your Business
        </h1>
        <p className="text-lg mb-2 text-gray-600">
          Build custom WhatsApp bots with Claude AI. Handle inquiries, capture leads,
          and automate customer support — all powered by AI.
        </p>
        <p className="text-sm text-green-600 font-medium mb-8">
          💬 Try the live demo bot — bottom right corner!
        </p>
        <div className="flex gap-4 justify-center flex-wrap">
          <Link
            href="/onboard"
            className="px-6 py-3 bg-black text-white rounded-lg font-medium hover:bg-gray-800 transition"
          >
            Build WhatsApp Bot
          </Link>
          <Link
            href="/analyze"
            className="px-6 py-3 bg-blue-600 text-white rounded-lg font-medium hover:bg-blue-700 transition"
          >
            Analyze My Data
          </Link>
          <Link
            href="/automate"
            className="px-6 py-3 bg-purple-600 text-white rounded-lg font-medium hover:bg-purple-700 transition"
          >
            Automate Workflows
          </Link>
          <Link
            href="/marketplace"
            className="px-6 py-3 border border-gray-300 rounded-lg font-medium hover:bg-gray-50 transition"
          >
            View Templates
          </Link>
        </div>
      </section>

      <section className="mt-16 text-center max-w-3xl w-full">
        <h2 className="text-2xl font-semibold mb-6">Simple Pricing</h2>
        <div className="flex gap-6 justify-center flex-wrap">
          <div className="p-6 border rounded-xl flex-1 min-w-48">
            <h3 className="font-semibold mb-2">Starter</h3>
            <p className="text-3xl font-bold mb-1">₹5,000</p>
            <p className="text-sm text-gray-500 mb-1">one-time setup</p>
            <p className="text-xl font-semibold">+ ₹1,000<span className="text-sm font-normal text-gray-500">/month</span></p>
            <ul className="text-sm text-gray-600 mt-4 space-y-1 text-left">
              <li>✓ Custom WhatsApp bot</li>
              <li>✓ 500 conversations/month</li>
              <li>✓ 6 AI agents</li>
              <li>✓ Analytics dashboard</li>
            </ul>
            <Link href="/onboard" className="mt-4 block px-4 py-2 bg-black text-white rounded-lg text-sm font-medium hover:bg-gray-800 transition">
              Get Started
            </Link>
          </div>
          <div className="p-6 border-2 border-black rounded-xl flex-1 min-w-48 relative">
            <span className="absolute -top-3 left-1/2 -translate-x-1/2 bg-black text-white text-xs px-3 py-1 rounded-full">Popular</span>
            <h3 className="font-semibold mb-2">Growth</h3>
            <p className="text-3xl font-bold mb-1">₹5,000</p>
            <p className="text-sm text-gray-500 mb-1">one-time setup</p>
            <p className="text-xl font-semibold">+ ₹2,500<span className="text-sm font-normal text-gray-500">/month</span></p>
            <ul className="text-sm text-gray-600 mt-4 space-y-1 text-left">
              <li>✓ Everything in Starter</li>
              <li>✓ 2,000 conversations/month</li>
              <li>✓ Data analysis addon</li>
              <li>✓ Workflow automation</li>
              <li>✓ RAG knowledge base</li>
            </ul>
            <Link href="/onboard" className="mt-4 block px-4 py-2 bg-black text-white rounded-lg text-sm font-medium hover:bg-gray-800 transition">
              Get Started
            </Link>
          </div>
        </div>
        <p className="mt-4 text-sm text-gray-400">
          99.9% uptime SLA •{" "}
          <Link href="/sla" className="underline">View SLA</Link>
        </p>
      </section>

      <DemoChat />
    </main>
  );
}
