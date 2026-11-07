# Vultr account — 2FA recovery when codes are lost

Researched 2026-08 from Vultr's official docs. Verified current (articles dated 15 Apr 2026).

## KEY: docs domain
Vultr's official help center is **`docs.vultr.com`** — NOT `help.vultr.com` (that hostname does NOT resolve) and NOT `support.vultr.com` (also does not resolve). If a task hands you `help.vultr.com` or `my.vultr.com/support`, correct the source before fetching.

## Access/fetch notes
- `www.vultr.com` marketing/support pages (`/support/`, `/company/contact/`) are **Cloudflare-challenged** for curl — you get a "Just a moment..." shell, no content.
- `docs.vultr.com` pages fetch cleanly with a normal UA. Use DuckDuckGo HTML search (`https://html.duckduckgo.com/html/?q=...`) to discover exact doc URLs, then curl them directly.
- Extract body with stdlib HTML parsing: strip `<script>/<style>`, insert newlines at block tags, unescape, drop nav (body ends at the "Over 80,000,000 Cloud Servers Launched" footer).

## Official 2FA recovery process (evidence)
1. **With a saved emergency backup code (self-service):** log in using a backup code (one-time bypass of the 2FA prompt), then remove 2FA: Account → Authentication (under General) → Manage Two Factor Authentication → delete icon + confirm. Re-enable afterward.
2. **Without backup codes:** self-service impossible — support contact is mandatory. Docs: "be prepared to verify your identity, as account recovery involves security checks." The exact verification (ID/document, payment checks) is NOT publicly documented.
3. **Support contact when locked out** (official, from "Account Login Support"):
   - Contact-page form: `https://www.vultr.com/company/contact/` — include error messages + the account's registered email.
   - Email `support@vultr.com` **from the registered account email**. Unregistered emails may be refused or require extra verification.

## Official doc URLs
- 2FA Account Recovery (lose access): `https://docs.vultr.com/support/platform/authentication/how-can-i-access-my-vultr-account-if-i-lose-access-to-my-two-factor-authentication-2fa-code-generator`
- Support when locked out: `https://docs.vultr.com/support/platform/authentication/how-can-i-get-support-if-im-unable-to-log-into-my-vultr-account`
- Delete 2FA: `https://docs.vultr.com/platform/general/authentication/two-factor-authentication/delete-two-factor-authentication`
- Add emergency backup codes: `https://docs.vultr.com/platform/general/authentication/two-factor-authentication/add-two-factor-emergency-backup-codes`
- Main 2FA / FAQ: `https://docs.vultr.com/platform/general/authentication/two-factor-authentication` (and `/../faq`)
