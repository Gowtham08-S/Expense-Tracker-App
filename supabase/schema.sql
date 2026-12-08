-- Expense Tracker: one private JSON record per authenticated user.
-- Run in the Supabase SQL Editor. Re-running is safe for this table and policy.

create table if not exists public.expense_tracker_accounts (
  user_id uuid primary key references auth.users (id) on delete cascade,
  data jsonb not null check (jsonb_typeof(data) = 'object'),
  updated_at timestamptz not null default now()
);

alter table public.expense_tracker_accounts enable row level security;

revoke all on table public.expense_tracker_accounts from anon;
grant select, insert, update, delete on public.expense_tracker_accounts to authenticated;

drop policy if exists "Users can access only their own tracker data" on public.expense_tracker_accounts;
create policy "Users can access only their own tracker data"
  on public.expense_tracker_accounts
  for all
  to authenticated
  using ((select auth.uid()) = user_id)
  with check ((select auth.uid()) = user_id);
