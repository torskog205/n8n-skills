/**
 * Phase 0 session stub.
 *
 * There is no real auth yet. Every request is treated as the single seeded dev
 * user/org. Phase 1 replaces getSession() with a Supabase-backed implementation
 * and turns on RLS — but the rest of the app only depends on this shape, so the
 * swap stays localized.
 */

export const DEV_ORG_ID = "00000000-0000-0000-0000-000000000001";
export const DEV_USER_ID = "00000000-0000-0000-0000-000000000002";

export interface Session {
  orgId: string;
  userId: string;
  email: string;
}

export function getSession(): Session {
  return {
    orgId: DEV_ORG_ID,
    userId: DEV_USER_ID,
    email: "dev@persona.studio",
  };
}
