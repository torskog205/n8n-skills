import "./_env";
import { readFile } from "node:fs/promises";
import { Client } from "pg";

/**
 * Create the schema and seed the dev org/user. Idempotent (CREATE IF NOT EXISTS
 * + ON CONFLICT DO NOTHING), so it is safe to run repeatedly.
 *
 * Pass --reset to DROP all tables first. This is DESTRUCTIVE and is never run
 * automatically — only when you explicitly ask for it.
 */
const RESET = process.argv.includes("--reset");

const DROP = `
drop table if exists usage_counters cascade;
drop table if exists generation_jobs cascade;
drop table if exists connected_accounts cascade;
drop table if exists content_items cascade;
drop table if exists brand_profiles cascade;
drop table if exists users cascade;
drop table if exists organizations cascade;
`;

async function main() {
  const connectionString = process.env.DATABASE_URL;
  if (!connectionString) throw new Error("DATABASE_URL is not set");

  const client = new Client({ connectionString });
  await client.connect();

  try {
    if (RESET) {
      console.log("⚠️  --reset: dropping all tables…");
      await client.query(DROP);
    }

    const schema = await readFile("schema.sql", "utf-8");
    await client.query(schema);
    console.log("✓ schema applied");

    const seed = await readFile("seed.sql", "utf-8");
    await client.query(seed);
    console.log("✓ dev org + user seeded");
  } finally {
    await client.end();
  }
}

main().catch((err) => {
  console.error(err);
  process.exit(1);
});
