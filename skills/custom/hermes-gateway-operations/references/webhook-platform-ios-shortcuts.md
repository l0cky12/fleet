# iOS Shortcuts → Hermes webhook

Recipe for "Siri → Shortcut → webhook POST → agent run" (verified with Conduit call use-case, applies to any toolset).

## Server side (one-time, per route)

1. Enable the `webhook` platform in gateway config and add a route:
   `hermes webhook add <name> --profile <profile>` — the bound profile decides which plugin toolsets the run gets and which profile home it reads.
2. Grant the plugin toolset to webhook sessions in that profile's config key `known_plugin_toolsets.webhook` (e.g. `["conduit"]`).
3. Restart the gateway; verify `hermes webhook list` shows the route and profile.
4. Auth for Shortcuts: `X-Gitlab-Token` header, plain compare against the configured secret — no HMAC, works from Shortcuts' Get Contents of URL.

## Shortcut construction (on the iPhone)

1. New Shortcut.
2. **URL action** first, containing the exact webhook URL from `hermes webhook list` (glued together for iOS 18-style shortcuts, or raw URL in classic ones — do NOT paste rich text).
3. **Get Contents of URL** action:
   - Method: POST
   - URL: the URL action's magic variable
   - Headers: add `X-Gitlab-Token` with the webhook secret
   - Request body: whatever the route's prompt expects (JSON/plain)
4. Optionally wrap in a Personal Automation (time/location/event triggers only — there is NO "when I say" trigger in Shortcuts).

## Failure reading

- `202 {"status": "accepted"}` = webhook received, agent run spawned — success at transport layer; check `agent.log` for what the run did.
- Shortcut error "couldn't convert from rich text to URL" → URL entered as rich text; re-enter plain, or feed from a URL action.
- `Connection refused` on `hermes webhook test` right after restart → server still booting; retry after ~10s.
- Agent run says "No tool named X exists" → availability gating, NOT a webhook failure: platform toolset grant (`known_plugin_toolsets.webhook`) and/or plugin `check_fn` state (see hermes-plugin-operations: Profile state isolation).
- Plugin loaded and toolset granted, but the tool's OWN availability check still fails (e.g. Conduit's `conduit_call_user` reports unavailable) → the plugin's state files must exist in the **bound profile's home**, not just the default home. Conduit needs `conduit-push.json` (relay credential/pairing), `conduit-calls.json` (permission store), and its sqlite files; if the route binds a profile served by another gateway, symlink `~/.hermes/conduit-*.json` and `~/.hermes/conduit-*.sqlite3*` into `<profile-home>/` and restart — the plugin resolves profile-home, never the default home, so native-only-default files make the availability check fail silently.
- **Verify a call request by reading the outcome ledger, not logs:** delivery is silent on success, but `conduit-calls.json` (in whichever home the turn wrote) records `history` timestamps and `outcomes` entries. `outcome: missed` means the call WAS placed and the phone received it but it rang out, was silenced by Do Not Disturb, or hit an offline phone — NOT a server failure. Then debug phone-side: Conduit notification permission in iOS Settings, the Conduit app's Calls-from-Hermes toggle, Focus/DND state. Conduit calls are VoIP and never appear in the native Phone app's missed-call list, so the user seeing "no missed calls" there proves nothing.
