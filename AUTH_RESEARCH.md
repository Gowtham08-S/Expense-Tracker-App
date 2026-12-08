# Free hosting and Google sign-in research (checked 2026-12-08)

- GitHub Pages official usage/limits: https://docs.github.com/en/pages/getting-started-with-github-pages/github-pages-limits
  - 1 GB published site soft limit; 100 GB/month soft bandwidth; 10 builds/hour soft limit. GitHub states Pages is not intended/allowed as free hosting to run an online business or website primarily facilitating commercial transactions or commercial SaaS. Project/demo is okay; if turned into financial SaaS, review hosting terms.
- Supabase pricing: https://supabase.com/pricing
  - Free plan is $0, 2 active projects, 50,000 monthly active users, 500 MB DB, 5 GB egress, 1 GB file storage; free projects pause after one week of inactivity. Free plan includes social OAuth. No guarantee of perpetual availability.
  - Supabase browser client must use only a publishable/anon key, never service_role; use RLS per signed-in user.
- Supabase row-level security: https://supabase.com/docs/guides/database/postgres/row-level-security
  - RLS should be enabled for exposed tables; policies can bind `user_id` to `auth.uid()` for user isolation.
- Google sign-in: Supabase Auth general docs https://supabase.com/docs/guides/auth/social-login/auth-google
  - Requires Google OAuth client configuration and setting Supabase's Google provider; OAuth callback URL configured in Google Cloud and redirect/site URL configured in Supabase. (This URL surfaced from canonical docs knowledge; re-open if precise integration details needed.)
- Supabase email OTP: https://supabase.com/docs/guides/auth/auth-email-passwordless
  - OTP can be configured; default SMTP is restricted to pre-authorized project team addresses and currently 2 emails/hour; production needs custom SMTP.
- Supabase phone OTP: https://supabase.com/docs/guides/auth/phone-login
  - Requires external SMS provider; phone MFA is separate second factor.
- Supabase phone MFA: https://supabase.com/docs/guides/auth/auth-mfa/phone
- Supabase phone MFA pricing: https://supabase.com/pricing
  - Phone MFA listed at $75/month for first project on paid plan; SMS delivery costs can be additional. User chose Google sign-in instead, no SMS.
- Resend pricing: https://resend.com/pricing
  - $0 free transactional tier currently lists 3,000 emails/mo, up to 100/day; quota/provider policies may change. SMTP is included.
- Resend SMTP setup: https://resend.com/docs/send-with-smtp
  - Requires API key and verified sending domain; SMTP host `smtp.resend.com`.

Recommended user-selected path: GitHub Pages static site + Supabase Free + Google OAuth, no SMS. Hosted source remains static and uses public Supabase publishable key with RLS. To finish activation, user-owned Supabase project, Google OAuth credentials, provider configuration and app-side URL/key are required. Never commit any service-role key or OAuth client secret.
