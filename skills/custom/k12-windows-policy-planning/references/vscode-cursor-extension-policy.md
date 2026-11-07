# VS Code & Cursor Extension Management via Entra ID

How extension allow/block policies work when users sign into VS Code or Cursor with a **work/school Microsoft account** linked to an Entra ID tenant.

## How the Blocking Works

The policy chain:

1. User signs into VS Code/Cursor with their work Microsoft account (e.g. `user@nomma.net`)
2. VS Code syncs organizational settings from the Entra ID tenant
3. If the tenant has an extension allowlist policy, VS Code reads it and **disables any extension not on the list**
4. Error shown: *"Extension is not approved for your organization"*

**Critical distinction — account-level vs device-level:**

- The policy is enforced **account-side** through the Microsoft account sign-in, NOT via Intune/MDM enrollment
- Even if the PC is **not enrolled in Intune**, signing in with a work account is enough for the policy to apply
- The policy lives in `HKLM\SOFTWARE\Policies\Microsoft\VSCode\AllowedExtensions` (a JSON string) — written by Group Policy or Intune when the device IS managed, but the **block itself** happens when the account syncs and VS Code finds the key
- If the PC has no group policy or Intune pushing that key, check your Entra ID tenant's **Microsoft 365 Apps admin center** or a **conditional access policy** that may be injecting the setting

## Extension ID Format

| Source | ID Format | Example |
|--------|-----------|---------|
| VS Code Marketplace | `publisher.extension-name` | `ms-python.python` |
| Claude Desktop MCP | `ant.dir.gh.*` | `ant.dir.gh.anthropic.pdf-server-mcp` |
| Local / sideloaded | Folder name in `%USERPROFILE%\.vscode\extensions\` | Varies |

Non-marketplace extensions (like MCP server extensions from Anthropic/Claude) use non-standard IDs that:

- May not appear in the VS Code Extensions view
- Must be allowlisted by their exact ID string
- Can be found by looking at `%USERPROFILE%\.vscode\extensions\` for the installed folder names

## Fix Approaches

### Quick Fix — Sign Out

For a single machine, fastest path:

- **VS Code**: Bottom-left gear → Accounts → click work account → Sign Out
- **Cursor**: Profile pic bottom-left → Sign Out of Microsoft Account
- **Reload Window** (Ctrl+Shift+P → "Reload Window")

Caveat: loses Entra-integrated features (Azure resources, dev tunnels, etc.). Fine for local-only tools like MCP servers.

### Intune Settings Catalog (enrolled devices only)

For PCs that ARE enrolled in Intune:

1. `https://intune.microsoft.com` → Devices → Configuration profiles → Create
2. Platform: **Windows 10 and later** → Profile type: **Settings Catalog**
3. Search: **Visual Studio Code** → **Extension Management**
4. Enable:
   - **Extension Management** → Enabled
   - **Extension Allow List** → add the extension ID(s)
5. Assign to device group → Save

Writes to `HKLM\SOFTWARE\Policies\Microsoft\VSCode\AllowedExtensions` on enrolled devices.

### Proactive Remediation (Intune, all managed devices)

For enrolled devices where Settings Catalog isn't available or you need custom logic:

**Detection script** — check if key exists with correct allowed list:
```powershell
$allowedExtensionsPath = "HKLM:\SOFTWARE\Policies\Microsoft\VSCode"
$key = Get-ItemProperty -Path $allowedExtensionsPath -Name "AllowedExtensions" -ErrorAction SilentlyContinue
if ($key.AllowedExtensions -match "ant.dir.gh.anthropic.pdf-server-mcp") {
    Write-Output "Compliant"
    exit 0
} else {
    Write-Output "Non-compliant: extension not in allowlist"
    exit 1
}
```

**Remediation script** — add the extension to the allowlist:
```powershell
$allowedExtensionsValue = '{
    "ant.dir.gh.anthropic.pdf-server-mcp": true
}'  # NOTE: there MUST be a space before :true or policy is silently ignored

$path = "HKLM:\SOFTWARE\Policies\Microsoft\VSCode"
if (-not (Test-Path $path)) {
    New-Item -Path $path -Force
}
New-ItemProperty -Path $path -Name "AllowedExtensions" -Value $allowedExtensionsValue -PropertyType String -Force
```

To allow ALL extensions (disables the blocklist entirely):
```powershell
$allowedExtensionsValue = '{
    "*": true
}'
```

### Local Registry (unmanaged PC, admin rights needed)

For a single unmanaged PC:

```powershell
# Run as Administrator
$path = "HKLM:\SOFTWARE\Policies\Microsoft\VSCode"
if (-not (Test-Path $path)) {
    New-Item -Path $path -Force
}
$value = '{
    "ant.dir.gh.anthropic.pdf-server-mcp": true
}'
New-ItemProperty -Path $path -Name "AllowedExtensions" -Value $value -PropertyType String -Force
```

Restart VS Code/Cursor after applying.

## Verification

To check if the policy is applied on a Windows machine:

```powershell
Get-ItemProperty -Path "HKLM:\SOFTWARE\Policies\Microsoft\VSCode" -Name "AllowedExtensions" -ErrorAction SilentlyContinue
```

If the key exists, VS Code enforces the allowlist. If absent, the policy comes from account-level sync only.

## When to Use Each Approach

| Scenario | Best Approach |
|---------|---------------|
| One PC, not Intune-enrolled, need it working NOW | Sign out of work account (fastest) |
| One PC, not Intune-enrolled, need work account signed in | Local registry fix |
| Intune-enrolled PCs, org-wide fix | Settings Catalog policy |
| Intune-enrolled PCs needing custom allowlist logic | Proactive Remediation |