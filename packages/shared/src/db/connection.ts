import pg from "pg";

const { Pool } = pg;

const DATABASE_URL = process.env.DATABASE_URL || "postgresql://postgres:postgres@localhost:5432/ai_saas";

const pool = new Pool({
  connectionString: DATABASE_URL,
});

export async function runMigrations() {
  const client = await pool.connect();
  try {
    console.log("Running migrations...");
    await client.query(`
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

      CREATE INDEX IF NOT EXISTS idx_bots_customer_id ON bots(customer_id);
      CREATE INDEX IF NOT EXISTS idx_bots_status ON bots(status);
      CREATE INDEX IF NOT EXISTS idx_conversations_bot_id ON conversations(bot_id);
      CREATE INDEX IF NOT EXISTS idx_bot_errors_bot_id_status ON bot_errors(bot_id, status);
      CREATE INDEX IF NOT EXISTS idx_bot_knowledge_bot_id ON bot_knowledge(bot_id);
    `);
    console.log("Migrations complete");
  } finally {
    client.release();
  }
}

export async function seedTemplates() {
  const client = await pool.connect();
  try {
    console.log("Seeding templates...");
    await client.query(
      `INSERT INTO templates (name, industry, description, default_greeting, default_faqs)
       VALUES ($1, $2, $3, $4, $5)
       ON CONFLICT DO NOTHING`,
      [
        "Jewelry WhatsApp Bot",
        "jewelry",
        "WhatsApp bot for jewelry shops - handles price inquiries, product catalog, orders",
        "Namaste! Welcome to {business_name}. How can I help you today?",
        '[{"q": "What is your price for gold?", "a": "Our gold prices vary by karat. Please visit our store or call us for latest rates."}, {"q": "Do you have diamond jewelry?", "a": "Yes! We have a wide collection of diamond rings, necklaces, and earrings."}]'
      ]
    );
    console.log("Templates seeded");
  } finally {
    client.release();
  }
}

export default pool;