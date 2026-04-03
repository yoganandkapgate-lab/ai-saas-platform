"use client";

import { useState } from "react";
import { Button } from "@/components/ui/Button";

const SETUP_FEE = 5000;
const MONTHLY_FEE = 1000;

export default function PayPage() {
  const [loading, setLoading] = useState(false);

  const handlePay = async () => {
    setLoading(true);
    alert("This would open Razorpay payment link");
    setLoading(false);
  };

  return (
    <main className="min-h-screen flex items-center justify-center p-8">
      <div className="max-w-md text-center">
        <h1 className="text-2xl font-bold mb-4">Complete Payment</h1>
        
        <div className="border rounded-lg p-6 mb-6">
          <h2 className="text-lg font-semibold mb-4">WhatsApp Bot Package</h2>
          <div className="space-y-2 mb-4">
            <div className="flex justify-between">
              <span>One-time Setup</span>
              <span>₹{SETUP_FEE.toLocaleString()}</span>
            </div>
            <div className="flex justify-between">
              <span>Monthly (First Month)</span>
              <span>₹{MONTHLY_FEE.toLocaleString()}</span>
            </div>
            <hr className="my-2" />
            <div className="flex justify-between font-bold">
              <span>Total</span>
              <span>₹{(SETUP_FEE + MONTHLY_FEE).toLocaleString()}</span>
            </div>
          </div>
          <p className="text-xs text-gray-500 mb-4">
            * Plus applicable GST
          </p>
        </div>

        <Button onClick={handlePay} disabled={loading} size="lg">
          {loading ? "Processing..." : "Pay Now"}
        </Button>

        <p className="mt-4 text-sm text-gray-500">
          Secured by Razorpay
        </p>
      </div>
    </main>
  );
}