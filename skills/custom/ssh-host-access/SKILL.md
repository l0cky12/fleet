---
name: ssh-host-access
description: "Use when SSHing to a remote host. Probe, keys, handoff."
version: 1.0.0
author: Hermes Agent
license: MIT
metadata:
  hermes:
    tags: [ssh, remote-access, connectivity, sysadmin, probing]
---

# SSH Host Access

## When to use

Any task that starts with "ssh into <host>", "connect to <ip>", or needs a remote shell you do not yet have. The shape is always: probe read-only → identify → enumerate your keys → attempt auth → hand off the credential gap, never guess forever.

## Procedure

1. **Verify reachability AND identify the box read-only, before any auth attempt:**
   ```
   ssh-keyscan -T 5 <host> 2>&1 | head -5
   ```
   The banner line names the OS + SSH server (`SSH-2.0-OpenSSH_10.0p2 Debian-7+deb13u4`); the key lines show which algorithms the host offers. This is the fastest read-only reachability + fingerprint check — it also works when real auth would fail, and it never prompts.

2. **Accept the host key explicitly before connecting** — "Host key verification failed" is the first-contact gate, not an error:
   ```
   ssh-keyscan -T 5 <host> >> ~/.ssh/known_hosts
   ```
   or use `-o StrictHostKeyChecking=accept-new` on the first real connect. Appending to `~/.ssh/known_hosts` may trip a dotfile-write approval gate ("Dotfile overwrite detected") — that is expected; it is the correct action.

3. **Enumerate local keys and config aliases BEFORE guessing which key to try:**
   ```
   ls ~/.ssh/; cat ~/.ssh/config
   ```
   The `Host *` identity lines name the keys in play; distinct networks often carry distinct keys (home vs work). Check both `id_ed25519_*` and `id_rsa_*` variants, and note per-host aliases.

4. **Try plausible users × keys with BatchMode so failures fail fast instead of hanging on a password prompt:**
   ```
   ssh -i ~/.ssh/<key> -o BatchMode=yes -o ConnectTimeout=5 <user>@<host> 'hostname; id'
   ```
   Try `root` AND the common unprivileged user. `Permission denied (publickey,password)` for every pair = a credential gap (no local key is authorized), not a connectivity problem — the host is fine.

5. **When all key pairs fail, report password-only and give the user exactly two concrete options:**
   - they provide the password for a one-time interactive login (then install your public key for future runs), or
   - they paste your public key into the target's `~/.ssh/authorized_keys` themselves.
   Do not keep trying more keys, users, or re-scanning. The blocker is theirs to resolve.

## Pitfalls

- **Never run interactive ssh without BatchMode in automation** — it hangs on the password prompt until timeout. Probe with `-o BatchMode=yes -o ConnectTimeout=5` first; go interactive only when the user has supplied the password.
- **Check for `sshpass`/`expect` before promising an automated password login** — without either, the first login needs the user's hand. Say so up front instead of stalling.
- **Secrets:** never echo or store the password. After the one-time login, install your own public key and forget the password.
- **Host key identity is ground truth for what the box is** — trust the keyscan banner for OS/version, not the user's guess about the subnet.
- **Terminal quirk on this host:** if every terminal command fails with `cd: /workspace: No such file or directory` (exit 126), pass an explicit `workdir` (e.g. `/tmp`) — see `system-diagnostics` §"Terminal session workdir pitfall".

## Proxmox multi-hop: SSH → pct exec

In a Proxmox homelab, services run inside LXC containers accessed through the PVE host. Instead of SSHing into each CT separately, tunnel through the hypervisor:

```bash
# List CTs on the PVE host
ssh -i KEY -o BatchMode=yes root@PVE_HOST 'pct list'

# Run a single command inside a specific CT (one SSH call, no separate login)
ssh -i KEY -o BatchMode=yes root@PVE_HOST 'pct exec CT_ID -- sh -c "COMMAND"'

# Multi-hop example: read container env inside CT via hypervisor
ssh -i KEY -o BatchMode=yes root@PVE_HOST 'pct exec CT_ID -- sh -c "docker inspect CONTAINER --format \"{{json .Config.Env}}\""'
```

Pitfalls:
- The `--` separator is required — `pct exec` treats everything before it as pct flags, everything after as the command to run inside the CT. Missing `--` silently parses your command as a pct flag and fails with a parse error.
- The inner command runs under the CT's root shell via `sh -c` — nested quoting must survive BOTH SSH escaping and the CT's shell parsing. Rule of thumb: single-quote the outer SSH command, double-quote inside; escape any remaining inner double-quotes for SSH.
- `pct enter CT_ID` is interactive-only — never use it in automation. Always `pct exec CT_ID -- sh -c "cmd"`.
- Verify the CT is running first: `pct status CT_ID`. Exec into a stopped CT fails silently.

## Related

- `hermes-orchestrator-dispatch` §4 "SSH identity file accessibility preflight" — inside this Hermes install, the terminal's `~` may differ from where the SSH client looks (`/home/hermeswebui/.ssh/`); confirm the key is where ssh reads it before dispatching SSH-dependent work.
