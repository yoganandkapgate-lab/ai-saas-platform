"use client";

import { useState, useRef } from "react";
import { Button } from "@/components/ui/Button";

const API_URL = process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000/api";

interface AnalysisResult {
  filename: string;
  rows: number;
  columns: number;
  summary: string;
  insights: string[];
  recommendations: string[];
  chart_suggestions: { type: string; x: string; y: string; title: string }[];
  answer: string;
}

export default function AnalyzePage() {
  const [file, setFile] = useState<File | null>(null);
  const [question, setQuestion] = useState("");
  const [loading, setLoading] = useState(false);
  const [result, setResult] = useState<AnalysisResult | null>(null);
  const [error, setError] = useState("");
  const inputRef = useRef<HTMLInputElement>(null);

  const handleFileChange = (e: React.ChangeEvent<HTMLInputElement>) => {
    const f = e.target.files?.[0];
    if (f) { setFile(f); setResult(null); setError(""); }
  };

  const handleAnalyze = async () => {
    if (!file) return;
    setLoading(true);
    setError("");
    setResult(null);

    const formData = new FormData();
    formData.append("file", file);
    formData.append("question", question);

    try {
      const res = await fetch(`${API_URL}/analyze/upload`, {
        method: "POST",
        body: formData,
      });
      if (!res.ok) {
        const err = await res.json();
        throw new Error(err.detail || "Analysis failed");
      }
      setResult(await res.json());
    } catch (e: any) {
      setError(e.message || "Something went wrong. Please try again.");
    } finally {
      setLoading(false);
    }
  };

  return (
    <main className="min-h-screen p-8 max-w-3xl mx-auto">
      <h1 className="text-2xl font-bold mb-2">Data Analysis</h1>
      <p className="text-gray-500 mb-8">
        Upload your CSV or Excel file — AI will analyze it and give you insights.
      </p>

      {/* Upload Card */}
      <div className="border-2 border-dashed border-gray-300 rounded-xl p-8 text-center mb-6 hover:border-black transition cursor-pointer"
        onClick={() => inputRef.current?.click()}>
        <input ref={inputRef} type="file" accept=".csv,.xlsx,.xls"
          className="hidden" onChange={handleFileChange} />
        {file ? (
          <div>
            <p className="font-medium text-lg">{file.name}</p>
            <p className="text-sm text-gray-500">{(file.size / 1024).toFixed(1)} KB</p>
          </div>
        ) : (
          <div>
            <p className="text-4xl mb-2">📊</p>
            <p className="font-medium">Click to upload CSV or Excel file</p>
            <p className="text-sm text-gray-400 mt-1">Max 10MB</p>
          </div>
        )}
      </div>

      {/* Optional Question */}
      <div className="mb-6">
        <label className="block text-sm font-medium text-gray-700 mb-1">
          Specific question? (optional)
        </label>
        <input
          type="text"
          value={question}
          onChange={(e) => setQuestion(e.target.value)}
          placeholder='e.g. "Konsa product sabse zyada bika?" or "Monthly trend kya hai?"'
          className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-black"
        />
      </div>

      <Button onClick={handleAnalyze} disabled={!file || loading} size="lg">
        {loading ? "Analyzing..." : "Analyze Data"}
      </Button>

      {loading && (
        <div className="mt-8 text-center">
          <div className="w-8 h-8 border-4 border-black border-t-transparent rounded-full animate-spin mx-auto mb-3" />
          <p className="text-gray-500">Claude AI is analyzing your data...</p>
        </div>
      )}

      {error && (
        <div className="mt-6 p-4 bg-red-50 border border-red-200 rounded-lg text-red-700">
          {error}
        </div>
      )}

      {/* Results */}
      {result && (
        <div className="mt-8 space-y-6">
          {/* Header */}
          <div className="p-4 bg-gray-50 rounded-lg">
            <p className="text-sm text-gray-500">{result.filename} • {result.rows.toLocaleString()} rows • {result.columns} columns</p>
            <p className="mt-2 text-gray-800">{result.summary}</p>
          </div>

          {/* Direct Answer */}
          {result.answer && (
            <div className="p-4 bg-blue-50 border border-blue-200 rounded-lg">
              <h3 className="font-semibold text-blue-800 mb-1">Your Question Answered</h3>
              <p className="text-blue-700">{result.answer}</p>
            </div>
          )}

          {/* Insights */}
          <div>
            <h2 className="text-lg font-semibold mb-3">Key Insights</h2>
            <ul className="space-y-2">
              {result.insights.map((insight, i) => (
                <li key={i} className="flex gap-3 p-3 bg-white border rounded-lg">
                  <span className="text-green-500 font-bold">✓</span>
                  <span>{insight}</span>
                </li>
              ))}
            </ul>
          </div>

          {/* Recommendations */}
          <div>
            <h2 className="text-lg font-semibold mb-3">Recommendations</h2>
            <ul className="space-y-2">
              {result.recommendations.map((rec, i) => (
                <li key={i} className="flex gap-3 p-3 bg-yellow-50 border border-yellow-200 rounded-lg">
                  <span className="font-bold text-yellow-600">{i + 1}.</span>
                  <span>{rec}</span>
                </li>
              ))}
            </ul>
          </div>

          {/* Chart Suggestions */}
          {result.chart_suggestions?.length > 0 && (
            <div>
              <h2 className="text-lg font-semibold mb-3">Suggested Charts</h2>
              <div className="flex gap-3 flex-wrap">
                {result.chart_suggestions.map((chart, i) => (
                  <div key={i} className="p-3 border rounded-lg text-sm">
                    <span className="font-medium">{chart.title}</span>
                    <span className="text-gray-400 ml-2">({chart.type} chart)</span>
                  </div>
                ))}
              </div>
            </div>
          )}

          <Button variant="outline" onClick={() => { setFile(null); setResult(null); setQuestion(""); }}>
            Analyze Another File
          </Button>
        </div>
      )}
    </main>
  );
}
