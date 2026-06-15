-- ============================================================================
-- Phase 0 seed — one stubbed dev organization + one dev user.
-- Idempotent: safe to run repeatedly. The fixed UUIDs match lib/session.ts.
-- ============================================================================

insert into organizations (id, name, plan)
values ('00000000-0000-0000-0000-000000000001', 'Dev Studio', 'pro')
on conflict (id) do nothing;

insert into users (id, org_id, email, role)
values (
  '00000000-0000-0000-0000-000000000002',
  '00000000-0000-0000-0000-000000000001',
  'dev@persona.studio',
  'owner'
)
on conflict (id) do nothing;
