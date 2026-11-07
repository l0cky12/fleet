# Google Workspace Admin Allowlisting for OAuth Apps

When authorizing a Google OAuth app with a **Google Workspace (work/school) account**, the
org's admin controls may block it with:

> Access blocked: Your institution's admin needs to review [app name]

The user sees this on the consent screen — the app never gets to the permissions page.

## If the user is the Workspace admin (self-service)

**Step 1:** Go to [admin.google.com](https://admin.google.com) and sign in as the admin.

**Step 2:** Navigate to **Security** → **Access and data control** → **API controls**.

**Step 3:** Under **App access control**, click **Manage Google Workspace Client Access**.

**Step 4:** Click **Add client** and paste the **OAuth client ID** from the app's
`client_secret.json` or the Google Cloud Console.

The client ID looks like:
```
48244190451-2i5dlfm3n2upepd4vg6kgf7sgkl8d40j.apps.googleusercontent.com
```

**Step 5:** Select the **OAuth scopes** the app needs. These must match the scopes
requested during the OAuth flow. For the google-workspace skill with full access,
this typically includes:
- `https://www.googleapis.com/auth/gmail.readonly`
- `https://www.googleapis.com/auth/gmail.send`
- `https://www.googleapis.com/auth/gmail.modify`
- `https://www.googleapis.com/auth/calendar`
- `https://www.googleapis.com/auth/drive`
- `https://www.googleapis.com/auth/contacts.readonly`
- `https://www.googleapis.com/auth/spreadsheets`
- `https://www.googleapis.com/auth/documents`
- `https://www.googleapis.com/auth/tasks`

**Step 6:** Click **Authorize**.

**Step 7:** Return to the Hermes OAuth flow and retry the auth URL step —
it should now work.

## If the user is NOT the admin

They need to contact their Google Workspace admin and ask them to follow Steps 1-6.
Alternatively, if the OAuth app is still in "Testing" mode in Google Cloud Console,
the admin can add the user's email as a **test user** instead:
1. Go to the [Google Cloud Console OAuth consent screen](https://console.cloud.google.com/auth/audience)
2. Under **Test users**, click **Add Users**
3. Add the user's Workspace email address

## If the user IS the admin but sees this for their own account

Google Workspace admins sometimes block their OWN accounts from using unverified
apps as a security default. The allowlist process above (Step 1-6) resolves this.
No additional steps needed — once you add the client ID, your own account is unblocked.

## Verification

After allowlisting, re-run the auth flow:

```bash
$SETUP --account work --auth-url
```

Send the URL to the user. They sign in with their work account — the consent
screen should now proceed past the blocked page. Complete the exchange as normal.