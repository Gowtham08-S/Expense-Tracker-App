# Configure Google sign-in and private cloud sync

The GitHub Pages app supports Google sign-in through Supabase Auth and saves one tracker record per signed-in user. It does not use SMS or email OTP. Until the setup below is completed, the app remains a browser-only demo; the sign-in button will explain that setup is missing. Authentication and cloud sync are **not live until you complete the provider configuration and verify sign-in**.

## 1. Create a Supabase project

Create a project on the [Supabase dashboard](https://supabase.com/dashboard). In the project's **Connect** or **Project Settings → API** page, copy the Project URL and the browser-safe **publishable key** (older projects may label it `anon`/`public`). Never copy the `service_role` key into this website or any public repository.

Open **SQL Editor**, paste the contents of [`supabase/schema.sql`](supabase/schema.sql), and run it. The table uses a single JSON record per Supabase Auth user. Row-level security (RLS) only lets a signed-in user read or change the row whose `user_id` equals their own Auth user ID.

## 2. Create Google OAuth credentials

In [Google Cloud Console](https://console.cloud.google.com/auth/clients/create), create an OAuth Client ID of type **Web application**. Add this as an **Authorized JavaScript origin**:

```text
https://gowtham08-s.github.io
```

For local testing, you may also add the exact local origin and port where you serve the project, such as `http://localhost:8765` (and/or `http://127.0.0.1:8765`). Do not include a path in an origin.

In **Authorized redirect URIs**, add the callback URL displayed by your Supabase project's **Authentication → Sign In / Providers → Google** page. It will look like:

```text
https://YOUR-PROJECT-REF.supabase.co/auth/v1/callback
```

Copy the Google OAuth **Client ID and Client Secret** into the Supabase Google provider settings and enable the provider. Keep the Client Secret in Supabase only. Do not place it in `supabase-config.js`, HTML, JavaScript, or GitHub.

If Google presents an OAuth consent-screen warning, configure the app's consent screen and add your Google account as a test user while the consent screen is in Testing mode. Public use may require completing Google's verification requirements.

## 3. Allow the app's redirect URL in Supabase

In Supabase **Authentication → URL Configuration**:

- Set **Site URL** to `https://gowtham08-s.github.io/Expense-Tracker-App/`.
- Add this exact URL to the **Redirect URLs** allowlist: `https://gowtham08-s.github.io/Expense-Tracker-App/`.
- For local testing only, add the matching local page URL, such as `http://localhost:8765/` and/or `http://127.0.0.1:8765/`.

The app returns to the page that initiated Google sign-in, so each local URL used must be allowed. Remove local redirect entries when no longer needed.

## 4. Add the browser-safe project settings

Edit `supabase-config.js` and set the Project URL and publishable (or legacy anon/public) key:

```js
window.EXPENSE_TRACKER_SUPABASE = {
  url: 'https://YOUR-PROJECT-REF.supabase.co',
  publishableKey: 'sb_publishable_...'
};
```

This configuration is downloaded by every browser visitor. The publishable/anon key is designed for public clients; **RLS is the security boundary**. Never use a service-role key or Google client secret here. Commit the public settings with the app after reviewing that no private secrets are present.

## 5. Verify before treating it as live

1. Open the deployed website and choose **Sign in with Google**. Complete Google consent and confirm you return to the Expense Tracker as your account.
2. Confirm the page says **Cloud sync enabled** and shows your signed-in email.
3. Add a small test expense, wait a moment, reload the page, and verify it remains. Sign out and verify the browser demo returns; signing in again should restore the account's cloud data.
4. Sign in as a different Google user (or use a private browser profile) and verify that account starts with an empty tracker and cannot see the first user's record.
5. In Supabase Table Editor, confirm only the signed-in account's row is present and that the table has RLS enabled.

A new account deliberately starts clean. Existing sample/demo data and any unsigned browser data are **not automatically copied** into the cloud account. This avoids silently mixing demo entries with personal records and keeps users' accounts separate. The original browser-only data remains in that browser's local storage.

## Free-tier and availability notes

Supabase's free plan has usage limits and may pause inactive projects after a period without activity; free hosting is not an uptime guarantee. GitHub Pages is suitable for this non-commercial project/demo, but GitHub's Pages terms restrict using the service as free hosting for an online business, commercial SaaS, or primarily commercial transactions. Review the current terms before turning the tracker into a commercial service.

## Official references

- [Supabase Google sign-in guide](https://supabase.com/docs/guides/auth/social-login/auth-google)
- [Supabase redirect URL configuration](https://supabase.com/docs/guides/auth/redirect-urls)
- [Supabase row-level security](https://supabase.com/docs/guides/database/postgres/row-level-security)
- [Supabase pricing and free-tier limits](https://supabase.com/pricing)
- [GitHub Pages usage limits and restrictions](https://docs.github.com/en/pages/getting-started-with-github-pages/github-pages-limits)


## Current setup checkpoint

- Supabase project URL: `https://sonnzmraorrxdwebemxn.supabase.co`.
- The `public.expense_tracker_accounts` table exists and is currently empty, as expected for a new tracker account.
- RLS is enabled. The table has one `ALL` policy for the `authenticated` role, named **Users can access only their own tracker data**. Its `USING` and `WITH CHECK` clauses both compare `auth.uid()` with `user_id`, so reads and writes are limited to the signed-in owner's row.
- Google OAuth, Supabase redirect settings, and the browser-safe publishable key are still pending. Do not treat sign-in or cloud sync as live until the end-to-end test below succeeds.


### Billing clarification

Supabase currently lists the Free plan at $0/month and includes social OAuth providers with up to 50,000 monthly active users. For this project, Google is only being used as the sign-in provider through Supabase; do not activate paid Google Cloud products such as Identity Platform, Cloud Run, or paid APIs. If Google Cloud displays a billing-account or payment prompt while creating the OAuth client, stop there and share the exact prompt or a screenshot before proceeding. See [Supabase pricing](https://supabase.com/pricing) and [Google's OAuth 2.0 overview](https://developers.google.com/identity/protocols/oauth2).
