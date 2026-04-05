"use client";

import { useState, useEffect } from "react";
import Link from "next/link";

const API_URL = process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000/api";

interface Template {
  id: string;
  name: string;
  industry: string;
  description: string;
  icon: string;
  features: string[];
}

export default function MarketplacePage() {
  const [templates, setTemplates] = useState<Template[]>([]);
  const [selectedIndustry, setSelectedIndustry] = useState<string>("");

  useEffect(() => {
    fetch(`${API_URL}/marketplace/templates`)
      .then((res) => res.json())
      .then((data) => setTemplates(data.templates || []))
      .catch(console.error);
  }, []);

  const industries = [...new Set(templates.map((t) => t.industry))];

  const filteredTemplates = selectedIndustry
    ? templates.filter((t) => t.industry === selectedIndustry)
    : templates;

  return (
    <div className="min-h-screen bg-gray-50 p-8">
      <div className="max-w-6xl mx-auto">
        <h1 className="text-3xl font-bold mb-2">Bot Marketplace</h1>
        <p className="text-gray-600 mb-8">
          Choose a pre-built bot template for your industry
        </p>

        <div className="flex gap-2 mb-8 flex-wrap">
          <button
            onClick={() => setSelectedIndustry("")}
            className={`px-4 py-2 rounded-lg transition ${
              selectedIndustry === ""
                ? "bg-black text-white"
                : "bg-white border hover:bg-gray-50"
            }`}
          >
            All
          </button>
          {industries.map((ind) => (
            <button
              key={ind}
              onClick={() => setSelectedIndustry(ind)}
              className={`px-4 py-2 rounded-lg capitalize transition ${
                selectedIndustry === ind
                  ? "bg-black text-white"
                  : "bg-white border hover:bg-gray-50"
              }`}
            >
              {ind.replace("_", " ")}
            </button>
          ))}
        </div>

        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
          {filteredTemplates.map((template) => (
            <div
              key={template.id}
              className="bg-white rounded-xl p-6 shadow-sm hover:shadow-md transition"
            >
              <div className="text-4xl mb-4">{template.icon}</div>
              <h3 className="text-xl font-semibold mb-2">{template.name}</h3>
              <p className="text-gray-600 mb-4">{template.description}</p>
              <div className="flex flex-wrap gap-2 mb-4">
                {template.features.map((feature, i) => (
                  <span
                    key={i}
                    className="text-xs bg-blue-50 text-blue-700 px-2 py-1 rounded"
                  >
                    {feature}
                  </span>
                ))}
              </div>
              <Link
                href={`/onboard?template=${template.id}`}
                className="block text-center py-2 bg-black text-white rounded-lg hover:bg-gray-800 transition"
              >
                Use Template
              </Link>
            </div>
          ))}
        </div>
      </div>
    </div>
  );
}