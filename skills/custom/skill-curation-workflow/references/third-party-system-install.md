# Third-Party System Install Patterns

Verified installation patterns for community tools that act as system daemons or proxies rather than standard skills.

## SkillClaw (skill evolution daemon)

Install flow on PEP 668 Debian/Proxmox:

```bash
# Clone and install
cd /tmp && git clone --depth 1 https://github.com/AMAP-ML/SkillClaw.git
cd SkillClaw
bash scripts/install_skillclaw.sh  # creates .venv/
source .venv/bin/activate
```

### Configure non-interactively

```bash
skillclaw config claw_type hermes
skillclaw config llm.provider openrouter
skillclaw config llm.model_id deepseek/deepseek-v4-flash
skillclaw config llm.api_key "$API_KEY"
skillclaw config skills.dir /home/liam/.hermes/profiles/<profile>/skills/
skillclaw config skills.enabled true
skillclaw config prm.enabled false
skillclaw config proxy.served_model_name skillclaw-model
skillclaw config proxy.port 30000
```

### Start and verify

```bash
skillclaw start --daemon
skillclaw status                     # should say "running"
curl http://127.0.0.1:30000/healthz  # should return {"ok":true}
skillclaw doctor hermes              # proxy_match should be True
```

### What it does to Hermes

- Rewrites `<profile>/home/.hermes/config.yaml` to point at the local proxy:
  ```yaml
  model:
    provider: custom
    base_url: http://127.0.0.1:30000/v1
    default: skillclaw-model
    api_key: skillclaw
  ```
- Records session artifacts, evolves skills from real usage
- Requires API key: the user must provide their upstream provider API key

### Restore

```bash
skillclaw restore hermes
```

## Agent Reach (internet access capability layer)

Install flow on PEP 668 Debian/Proxmox:

```bash
# Create venv and install
python3 -m venv ~/.agent-reach-venv
source ~/.agent-reach-venv/bin/activate
pip install https://github.com/Panniantong/agent-reach/archive/main.zip
agent-reach install --env=auto
```

### Exa search (mcporter) — npm without sudo

```bash
# Enable npm via corepack + local prefix
export PATH="/usr/share/nodejs/corepack/shims:$PATH"
mkdir -p ~/.npm-global
npm config set prefix ~/.npm-global
npm install -g mcporter
export PATH="$HOME/.npm-global/bin:$PATH"

# Configure Exa MCP
mcporter config add exa https://mcp.exa.ai/mcp

# Copy config to persistent location
cp /tmp/config/mcporter.json ~/.mcporter/mcporter.json
```

### Verify

```bash
agent-reach doctor
# Expected: 7/15 channels active (web, GitHub, YouTube, RSS, V2EX, Exa, Bilibili)
```

## Loopy / Loop Library (repeatable workflow loops)

Simple manual copy from a skills.sh repo:

```bash
git clone --depth 1 https://github.com/Forward-Future/loopy.git /tmp/loopy
cp -r /tmp/loopy/skills/loopy /home/liam/.hermes/profiles/<profile>/skills/loopy/
# Verify: hermes skills list --source local | grep loopy
# No plugin needed — standalone skill
```

The skill lives at `skills/loopy/` with references for run, publish, discover, debrief, and audit. No dependencies, no daemon.

## Super Hermes (prism-based deep code analysis)

Installs 5 skills + 7 standalone prisms to one or more profiles:

```bash
# Skills to install
for skill in prism-scan prism-full prism-3way prism-discover prism-reflect; do
  cp -r /tmp/super-hermes/skills/$skill /home/liam/.hermes/profiles/<profile>/skills/$skill
done

# Standalone prisms (data directory, not skills)
cp -r /tmp/super-hermes/prisms /home/liam/.hermes/profiles/<profile>/prisms

# Verify
hermes --profile <profile> skills list --source local | grep prism
```

Intended profiles: `code-reviewer` (structural code analysis), `debugger` (deep root-cause). The `prisms/` directory (7 .md files: l12, error_resilience, deep_scan, optimize, identity, claim, simulation) lives at the profile root, not inside skills/. Skills reference them by name.

## Oh My Hermes (multi-agent orchestration skills)

### Tap install (may fail to resolve skills)

```bash
hermes skills tap add witt3rd/oh-my-hermes
hermes skills install omh-deep-research --category omh  # One at a time!
# If tap doesn't index: use manual copy below
```

### Manual copy fallback

```bash
git clone --depth 1 https://github.com/witt3rd/oh-my-hermes.git /tmp/oh-my-hermes
mkdir -p <profile>/skills/omh/
cp -r /tmp/oh-my-hermes/plugins/omh/skills/* <profile>/skills/omh/
cp -r /tmp/oh-my-hermes/plugins/omh <profile>/plugins/omh/
hermes plugins enable omh
# Takes effect on next session
```
