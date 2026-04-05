export default function SLA() {
  return (
    <main className="min-h-screen bg-white p-8">
      <div className="max-w-3xl mx-auto">
        <h1 className="text-3xl font-bold mb-2">Service Level Agreement</h1>
        <p className="text-gray-500 mb-8">Effective: April 2026</p>

        <section className="mb-8">
          <h2 className="text-xl font-semibold mb-3">Uptime Guarantee</h2>
          <div className="bg-green-50 border border-green-200 rounded-xl p-5">
            <p className="text-4xl font-bold text-green-600 mb-1">99.9%</p>
            <p className="text-gray-600">Monthly uptime guarantee for all bot services</p>
            <p className="text-sm text-gray-400 mt-2">= max 43 minutes downtime per month</p>
          </div>
        </section>

        <section className="mb-8">
          <h2 className="text-xl font-semibold mb-3">Response Times</h2>
          <div className="border rounded-xl overflow-hidden">
            <table className="w-full text-sm">
              <thead className="bg-gray-50 text-gray-500 text-xs uppercase">
                <tr>
                  <th className="px-4 py-3 text-left">Issue Type</th>
                  <th className="px-4 py-3 text-left">First Response</th>
                  <th className="px-4 py-3 text-left">Resolution Target</th>
                </tr>
              </thead>
              <tbody className="divide-y">
                <tr>
                  <td className="px-4 py-3 font-medium text-red-600">Critical (bot down)</td>
                  <td className="px-4 py-3">1 hour</td>
                  <td className="px-4 py-3">4 hours</td>
                </tr>
                <tr>
                  <td className="px-4 py-3 font-medium text-orange-600">High (wrong replies)</td>
                  <td className="px-4 py-3">4 hours</td>
                  <td className="px-4 py-3">24 hours</td>
                </tr>
                <tr>
                  <td className="px-4 py-3 font-medium text-yellow-600">Medium (analytics)</td>
                  <td className="px-4 py-3">24 hours</td>
                  <td className="px-4 py-3">72 hours</td>
                </tr>
                <tr>
                  <td className="px-4 py-3 font-medium text-gray-600">Low (feature request)</td>
                  <td className="px-4 py-3">48 hours</td>
                  <td className="px-4 py-3">Next release</td>
                </tr>
              </tbody>
            </table>
          </div>
        </section>

        <section className="mb-8">
          <h2 className="text-xl font-semibold mb-3">Bot Response Time</h2>
          <div className="grid grid-cols-2 gap-4">
            <div className="border rounded-xl p-4 text-center">
              <p className="text-3xl font-bold text-blue-600">&lt; 2s</p>
              <p className="text-sm text-gray-500 mt-1">Claude AI (primary)</p>
            </div>
            <div className="border rounded-xl p-4 text-center">
              <p className="text-3xl font-bold text-purple-600">&lt; 5s</p>
              <p className="text-sm text-gray-500 mt-1">Llama fallback (local GPU)</p>
            </div>
          </div>
        </section>

        <section className="mb-8">
          <h2 className="text-xl font-semibold mb-3">Compensation</h2>
          <div className="border rounded-xl overflow-hidden">
            <table className="w-full text-sm">
              <thead className="bg-gray-50 text-gray-500 text-xs uppercase">
                <tr>
                  <th className="px-4 py-3 text-left">Uptime Achieved</th>
                  <th className="px-4 py-3 text-left">Service Credit</th>
                </tr>
              </thead>
              <tbody className="divide-y">
                <tr>
                  <td className="px-4 py-3">99.9% – 99.5%</td>
                  <td className="px-4 py-3">5% of monthly fee</td>
                </tr>
                <tr>
                  <td className="px-4 py-3">99.5% – 99.0%</td>
                  <td className="px-4 py-3">10% of monthly fee</td>
                </tr>
                <tr>
                  <td className="px-4 py-3">Below 99.0%</td>
                  <td className="px-4 py-3">25% of monthly fee</td>
                </tr>
              </tbody>
            </table>
          </div>
        </section>

        <section className="mb-8">
          <h2 className="text-xl font-semibold mb-3">Support Channels</h2>
          <ul className="space-y-2 text-gray-600">
            <li>📧 Email: support@botfactory.in (24/7)</li>
            <li>💬 WhatsApp: +91-XXXXXXXXXX (9 AM – 9 PM IST)</li>
            <li>🐛 Bug Reports: GitHub Issues</li>
          </ul>
        </section>

        <section>
          <h2 className="text-xl font-semibold mb-3">Exclusions</h2>
          <ul className="text-sm text-gray-500 space-y-1 list-disc list-inside">
            <li>Meta/WhatsApp API outages (outside our control)</li>
            <li>Anthropic Claude API outages (fallback to local Llama applies)</li>
            <li>Planned maintenance (announced 48 hours in advance)</li>
            <li>Force majeure events</li>
          </ul>
        </section>
      </div>
    </main>
  );
}
