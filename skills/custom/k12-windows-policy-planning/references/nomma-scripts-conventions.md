# NOMMA-SCRIPTS Repo Conventions

Repo: https://github.com/l0cky12/NOMMA-SCRIPTS

## Folder Structure

| Script type | Location |
|---|---|
| Ansible playbooks | `ansible/<task-name>/` |
| Bash scripts | `bash/<purpose-folder>/` |
| PowerShell scripts | `powershell/<purpose-folder>/` |

Examples:
- Intune exporter → `powershell/Microsoft-Intune/Export-IntunePolicies.ps1`
- Issuing CA setup → `ansible/issuing-ca/`
- AutoPilot CSV → `bash/autopilot/combine-autopilot-csv.sh`
- AD server scripts → `powershell/Windows-AD-Server/`

Choose the folder name based on **what the script/tool is for**, not the tool name itself. A PowerShell script that manages Windows AD goes under `powershell/Windows-AD-Server/`, not `powershell/ad-scripts/`.

## Git Workflow

**Push directly to `main`** — no feature branches, no PRs. This is a personal utility scripts repo, not a collaborative project.

```bash
git add -A
git commit -m "type: short description"
git push origin HEAD:main
```

Commit types: `feat`, `fix`, `refactor`, `docs`, `chore`

## Verification Rule

Before pushing, verify the script actually works:
- For PowerShell scripts: check for syntax errors, verify the commands produce real output
- For Bash scripts: test that they run without errors
- For Ansible playbooks: check syntax with `ansible-playbook --syntax-check`

If the user reports an error after pushing, fix it, verify again, then push the fix directly to main.