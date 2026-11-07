# SSH Bootstrap for Remote Host Access

When you need to reach a remote host for Docker service work but have no authorized key there yet.

## Pattern

```bash
# On the machine where the agent runs:

# 1. Check if key already exists
ls -la ~/.ssh/id_ed25519*

# 2. Generate if missing
ssh-keygen -t ed25519 -f ~/.ssh/id_ed25519_home -N ""

# 3. Authorize on the remote host
#    (Run from a terminal with password access to the remote host)
ssh-copy-id -i ~/.ssh/id_ed25519_home.pub liam@HOST_IP

# 4. Connect with explicit key path
ssh -i ~/.ssh/id_ed25519_home liam@HOST_IP
```

## When ssh-copy-id can't run

If the remote host only allows key auth, the user must add the public key from a privileged terminal:

```bash
echo "ssh-ed25519 AAAA... your-key-comment" >> ~/.ssh/authorized_keys
chmod 600 ~/.ssh/authorized_keys
```

**The agent must NOT guess or brute-force a password.** Block with a clear reason and ask the user.

## Pitfalls

- On Liam's setup, SSH keys live at `/home/liam/.ssh/` and the special key is `/home/liam/.ssh/id_ed25519_home`. Hermes may remap home directories; use absolute paths.
- `ssh-copy-id` prompts for the remote password — requires a foreground terminal. Background agent sessions cannot answer the prompt.
- After authorizing, test with a noop: `ssh -i ~/.ssh/id_ed25519_home liam@HOST 'echo ok'`
- First connection may hang on host key prompt; use `-o StrictHostKeyChecking=accept-new` for automated sessions.
- The agent running in a Hermes container can't reach `10.x.x.x` IPs unless `ssh-agent` is forwarded or a key file is present. Use `~/.ssh/id_ed25519_home` with `-i` explicitly.