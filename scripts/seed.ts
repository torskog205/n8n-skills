import "./_env";
import { readFile } from "node:fs/promises";
import { Client } from "pg";

/** Re-run just the dev org/user seed (idempotent). */
async function main() {
  const connectionString = process.env.DATABASE_URL;
  if (!connectionString) throw new Error("DATABASE_URL is not set");

  const client = new Client({ connectionString });
  await client.connect();
  try {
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
