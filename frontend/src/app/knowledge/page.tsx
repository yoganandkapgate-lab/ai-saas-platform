"use client";

import { useState } from "react";
import { Button } from "@/components/ui/Button";

const API_URL = process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000/api";

interface KnowledgeSource {
  id: string;
  source_file: string;
  created_at: string;
  chunks: number;
}

export default function KnowledgeBasePage() {
  const [file, setFile] = useState<File | null>(null);
  const [loading, setLoading] = useState(false);
  const [message, setMessage] = useState("");
  const [sources, setSources] = useState<KnowledgeSource[]>([]);

  const fetchSources = async () => {
    try {
      const res = await fetch(`${API_URL}/kb/sources`);
      if (res.ok) {
        const data = await res.json();
        setSources(data);
      }
    } catch (err) {
      console.error("Failed to fetch sources", err);
    }
  };

  const handleUpload = async () => {
    if (!file) return;
    setLoading(true);
    setMessage("");

    try {
      const formData = new FormData();
      formData.append("file", file);

      const res = await fetch(`${API_URL}/kb/upload`, {
        method: "POST",
        body: formData,
      });

      if (res.ok) {
        const data = await res.json();
        setMessage(`Uploaded ${file.name}: ${data.chunks} chunks stored`);
        setFile(null);
        fetchSources();
      } else {
        setMessage("Upload failed");
      }
    } catch (err) {
      setMessage("Error uploading file");
    } finally {
      setLoading(false);
    }
  };

  const handleDelete = async (id: string) => {
    try {
      const res = await fetch(`${API_URL}/kb/sources/${id}`, {
        method: "DELETE",
      });
      if (res.ok) {
        fetchSources();
      }
    } catch (err) {
      console.error("Failed to delete", err);
    }
  };

  return (
    <div className="min-h-screen bg-gray-50 p-8">
      <div className="max-w-3xl mx-auto">
        <h1 className="text-3xl font-bold mb-2">Knowledge Base</h1>
        <p className="text-gray-600 mb-8">
          Upload documents (PDF, Excel, TXT) for your bot to answer from
        </p>

        <div className="bg-white rounded-lg p-6 shadow-sm mb-6">
          <h2 className="text-lg font-semibold mb-4">Upload Document</h2>
          <div className="flex gap-4 items-center">
            <input
              type="file"
              accept=".pdf,.xlsx,.xls,.csv,.txt"
              onChange={(e) => setFile(e.target.files?.[0] || null)}
              className="border rounded-lg px-4 py-2"
            />
            <Button onClick={handleUpload} disabled={!file || loading}>
              {loading ? "Uploading..." : "Upload"}
            </Button>
          </div>
          {message && (
            <p className={`mt-4 ${message.includes("failed") ? "text-red-600" : "text-green-600"}`}>
              {message}
            </p>
          )}
        </div>

        <div className="bg-white rounded-lg p-6 shadow-sm">
          <h2 className="text-lg font-semibold mb-4">Uploaded Sources</h2>
          {sources.length === 0 ? (
            <p className="text-gray-500">No documents uploaded yet</p>
          ) : (
            <div className="space-y-3">
              {sources.map((source) => (
                <div key={source.id} className="flex justify-between items-center border-b pb-3">
                  <div>
                    <p className="font-medium">{source.source_file}</p>
                    <p className="text-sm text-gray-500">
                      {new Date(source.created_at).toLocaleDateString()} • {source.chunks} chunks
                    </p>
                  </div>
                  <button
                    onClick={() => handleDelete(source.id)}
                    className="text-red-600 hover:text-red-800 text-sm"
                  >
                    Delete
                  </button>
                </div>
              ))}
            </div>
          )}
        </div>
      </div>
    </div>
  );
}