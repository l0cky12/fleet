# Honcho Host-Key Resolution & "Memory is off" Diagnosis

## The rule

Every honcho.json host block key MUST match the profile's resolved host key, or the
profile gets no host block and no `peerName`, and Honcho memory silently disables
("Honcho memory is off" one-time notice) even when the file parses, `enabled` is
true, and `baseUrl` is right.

Resolver behavior (`<hermes-agent>/plugins/honcho/client.py`, functions `HOST` and
`profile_host_key()`):

| Profile | Resolved host key | honcho.json location |
|---|---|---|
| `default` / `custom` | `hermes` (the HOST constant) | `$HERMES_HOME/honcho.json` (home root) |
| any other `<name>` | `hermes_<name>` | `$HERMES_HOME/profiles/<name>/honcho.json` |

`hermes_default` is a trap: nothing resolves it for the default profile. A root
honcho.json holding only a `hermes_default` block leaves the webui/default session
with no peer.

## Diagnosis path

1. Read the profile's honcho.json — looks fine? Move on. The peer error message
   a future session sees: "the transport supplied no user identity and honcho.json
declares no peerName."
2. Confirm the runtime profile: webui runs the **default** profile, so the key is
   `hermes`.
3. Confirm the resolver from source, do not trust the file: `grep -n '^HOST'` /
   `profile_host_key` in `plugins/honcho/client.py`. It maps
   `default`/`custom` → HOST; anything else → `HOST_<sanitized name>`.

## Fix

Add or copy the host block under the resolved key (keep `hermes_default` if some
other tool wrote it, but it is inert for the default profile). Config is read at
session start — the fix applies to the **next new session**, no gateway restart.

## Why this bites

Profile-named setups document `hermes_<profile>` everywhere and the default
profile is easy to omit or misname; the failure is silent (memory off, no
exception) so it reads as an environment/venv problem. Check the host key before
chasing venv or server issues.
