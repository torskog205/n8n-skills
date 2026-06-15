/** Load env for standalone scripts (Next.js loads .env.local on its own). */
import { config } from "dotenv";

config({ path: ".env" });
config({ path: ".env.local", override: false });
