#!/usr/bin/env node
/**
 * Database migration script
 * Runs schema.sql against the configured PostgreSQL database
 */

const { Pool } = require("pg");
const fs = require("fs");
const path = require("path");

require("dotenv").config({ path: path.resolve(__dirname, "../../../../.env") });

const DATABASE_URL =
  process.env.DATABASE_URL ||
  "postgresql://postgres:postgres@localhost:5432/ai_saas";

const pool = new Pool({ connectionString: DATABASE_URL });

async function migrate() {
  console.log("Connecting to:", DATABASE_URL.replace(/:\/\/.*@/, "://***@"));

  const client = await pool.connect();
  try {
    // Read schema from connection.ts embedded SQL OR schema.sql
    const schemaPath = path.join(__dirname, "schema.sql");
    let sql;

    if (fs.existsSync(schemaPath)) {
      sql = fs.readFileSync(schemaPath, "utf8");
      console.log("Using schema.sql...");
    } else {
      // Inline fallback schema
      sql = getInlineSchema();
      console.log("Using inline schema...");
    }

    await client.query(sql);
    console.log("✅ Migrations complete!");

    // Seed templates
    await seedTemplates(client);
    console.log("✅ Templates seeded!");
  } catch (err) {
    console.error("❌ Migration failed:", err.message);
    process.exit(1);
  } finally {
    client.release();
    await pool.end();
  }
}

async function seedTemplates(client) {
  const templates = [
    {
      name: "Jewelry WhatsApp Bot",
      industry: "jewelry",
      description: "WhatsApp bot for jewelry shops",
      greeting: "Namaste! Welcome to {business_name}. How can I help you today? 💍",
      faqs: JSON.stringify([
        { q: "What is your price for gold?", a: "Our gold prices vary by karat. Please call us for latest rates." },
        { q: "Do you have diamond jewelry?", a: "Yes! We have a wide collection of diamond rings, necklaces, and earrings." },
      ]),
    },
    {
      name: "Restaurant WhatsApp Bot",
      industry: "restaurant",
      description: "WhatsApp bot for restaurants",
      greeting: "Namaste! Welcome to {business_name}. Would you like to see our menu or book a table? 🍽️",
      faqs: JSON.stringify([
        { q: "What are your timings?", a: "We are open 11 AM to 11 PM, all days." },
        { q: "Do you take home delivery?", a: "Yes! We deliver within 5km radius." },
      ]),
    },
    {
      name: "Clinic WhatsApp Bot",
      industry: "clinic",
      description: "WhatsApp bot for clinics and hospitals",
      greeting: "Namaste! Welcome to {business_name}. How can we help you today? 🏥",
      faqs: JSON.stringify([
        { q: "How do I book an appointment?", a: "Reply with your preferred date and time, and we will confirm." },
        { q: "What are your consultation fees?", a: "Please contact us for current fee details." },
      ]),
    },
  ];

  for (const t of templates) {
    await client.query(
      `INSERT INTO templates (name, industry, description, default_greeting, default_faqs)
       VALUES ($1, $2, $3, $4, $5)
       ON CONFLICT DO NOTHING`,
      [t.name, t.industry, t.description, t.greeting, t.faqs]
    );
  }
}

function getInlineSchema() {
  return `
    CREATE TABLE IF NOT EXISTS customers (
      id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
      business_name VARCHAR(255) NOT NULL,
      whatsapp_number VARCHAR(20) NOT NULL,
      email VARCHAR(255) NOT NULL,
      status VARCHAR(50) DEFAULT 'pending',
      razorpay_payment_id VARCHAR(100),
      created_at TIMESTAMP DEFAULT NOW(),
      updated_at TIMESTAMP DEFAULT NOW()
    );

    CREATE TABLE IF NOT EXISTS bots (
      id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
      customer_id UUID REFERENCES customers(id) ON DELETE CASCADE,
      industry VARCHAR(50) NOT NULL,
      description TEXT,
      products JSONB DEFAULT '[]',
      tone VARCHAR(20) DEFAULT 'friendly',
      greeting_message TEXT,
      faqs JSONB DEFAULT '[]',
      fallback_message TEXT,
      status VARCHAR(50) DEFAULT 'generating',
      n8n_workflow_id VARCHAR(100),
      whatsapp_number VARCHAR(20),
      error_count INT DEFAULT 0,
      parameters JSONB DEFAULT '{}',
      created_at TIMESTAMP DEFAULT NOW(),
      updated_at TIMESTAMP DEFAULT NOW()
    );

    CREATE TABLE IF NOT EXISTS conversations (
      id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
      bot_id UUID REFERENCES bots(id) ON DELETE CASCADE,
      phone_number VARCHAR(20) NOT NULL,
      messages JSONB DEFAULT '[]',
      outcome VARCHAR(50),
      rating INT,
      created_at TIMESTAMP DEFAULT NOW(),
      updated_at TIMESTAMP DEFAULT NOW()
    );

    CREATE TABLE IF NOT EXISTS analytics_daily (
      id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
      bot_id UUID REFERENCES bots(id) ON DELETE CASCADE,
      date DATE NOT NULL,
      conversation_count INT DEFAULT 0,
      leads_captured INT DEFAULT 0,
      avg_rating DECIMAL(3,2),
      error_count INT DEFAULT 0,
      created_at TIMESTAMP DEFAULT NOW(),
      UNIQUE(bot_id, date)
    );

    CREATE TABLE IF NOT EXISTS bot_errors (
      id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
      bot_id UUID REFERENCES bots(id) ON DELETE CASCADE,
      error_type VARCHAR(50) NOT NULL,
      error_message TEXT,
      status VARCHAR(20) DEFAULT 'open',
      resolved_at TIMESTAMP,
      created_at TIMESTAMP DEFAULT NOW()
    );

    CREATE TABLE IF NOT EXISTS usage_tracking (
      id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
      customer_id UUID REFERENCES customers(id) ON DELETE CASCADE,
      month DATE NOT NULL,
      conversation_count INT DEFAULT 0,
      created_at TIMESTAMP DEFAULT NOW(),
      UNIQUE(customer_id, month)
    );

    CREATE TABLE IF NOT EXISTS templates (
      id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
      name VARCHAR(100) NOT NULL,
      industry VARCHAR(50) NOT NULL,
      description TEXT,
      default_greeting TEXT,
      default_faqs JSONB DEFAULT '[]',
      n8n_workflow_template JSONB,
      created_at TIMESTAMP DEFAULT NOW()
    );

    CREATE TABLE IF NOT EXISTS bot_knowledge (
      id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
      bot_id UUID REFERENCES bots(id) ON DELETE CASCADE,
      source_file VARCHAR(255) NOT NULL,
      chunk_index INT NOT NULL,
      chunk_text TEXT NOT NULL,
      created_at TIMESTAMP DEFAULT NOW()
    );

    CREATE TABLE IF NOT EXISTS users (
      id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
      email VARCHAR(255) UNIQUE NOT NULL,
      password_hash VARCHAR(255) NOT NULL,
      name VARCHAR(255),
      role VARCHAR(50) DEFAULT 'customer',
      created_at TIMESTAMP DEFAULT NOW(),
      updated_at TIMESTAMP DEFAULT NOW()
    );

    CREATE INDEX IF NOT EXISTS idx_bots_customer_id ON bots(customer_id);
    CREATE INDEX IF NOT EXISTS idx_bots_status ON bots(status);
    CREATE INDEX IF NOT EXISTS idx_conversations_bot_id ON conversations(bot_id);
    CREATE INDEX IF NOT EXISTS idx_bot_errors_bot_id_status ON bot_errors(bot_id, status);
    CREATE INDEX IF NOT EXISTS idx_bot_knowledge_bot_id ON bot_knowledge(bot_id);
    CREATE INDEX IF NOT EXISTS idx_users_email ON users(email);
  `;
}

migrate();
