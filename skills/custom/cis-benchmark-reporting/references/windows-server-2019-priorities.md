# Windows Server 2019 CIS Priorities (as of 2026-10 scan)

Theme → CIS section maps used to build a director roadmap from a Win2019 scan export.

## Phase 1 — this week (actively exploited / highest risk)
- Print Spooler / PrintNightmare: CIS 5.1 (DC only), 5.2 (MS only), 18.7.1 (Allow Print Spooler to accept client connections), 18.7.2–18.7.11 (RPC/redirection/PnP hardening). **Standing #1.**
- SMBv1: 18.4.3 (SMB v1 client driver → Disable), 18.4.4 (SMB v1 server → Disabled).
- Account lockout: 1.2.1 duration ≥15 min, 1.2.2 threshold ≤5 but not 0, 1.2.4 reset ≥15 min.
- Password policy: 1.1.4 minimum length ≥14, 1.1.2/1.1.3 age bounds.
- Cached logons: 2.3.7.6 (≤4).

## Phase 2 — next 30 days (network protocol hardening)
- LDAP: 2.3.5.3 channel binding Always, 2.3.5.4 LDAP server signing Require, 2.3.11.8 client signing ≥ Negotiate (DC checks may fail on member servers too — 2.3.11.8 applies everywhere).
- SMB signing: 2.3.8.1 client always, 2.3.9.2 server always, 2.3.9.3 server if client agrees.
- NTLM: 2.3.11.7 LAN Manager auth level = 5 (Refuse LM & NTLM), 2.3.11.9/2.3.11.10 NTLMv2 + 128-bit session security.
- Kerberos: 2.3.11.4 encryption types (RC4 removal optional).
- Firewall: all of section 9 (Domain/Private/Public profiles — state On, inbound Block, notifications No, logging paths/16,384 KB/Yes/Yes).
- WinRM: 18.10.89.x (Basic auth off, unencrypted off, RunAs storage off), 18.10.90.1 remote shell off.
- Spooler non-DC remote-connection kill (18.7.1) if not done in P1.

## Phase 3 — next 60 days (visibility & admin control)
- Audit: section 17 subcategories — 17.2.1/17.2.3/17.2.4/17.2.6, 17.3.1/17.3.2, 17.4.1/17.4.2 (DC), 17.5.x logon/logoff, 17.6.x file share/removable storage, 17.7.x policy change, 17.8.1 sensitive privilege use, 17.9.x system. Prioritize process creation 17.3.2 + command line 18.9.3.1 (forensics).
- LAPS: 18.3.1–18.3.6 (missing LAPS = local admin same password everywhere; member servers only).
- UAC: 2.3.17.1–2.3.17.8 (EnableLUA, FilterAdministratorToken, prompts).
- MS Security Guide 18.4.x: SEHOP, NetBT NodeType P-node, WDigest off, source-routing/IP/ICMP hardening, KeepAliveTime.
- RDP: 18.10.57.3.x (NLA, SSL layer, encryption level, session time limits, drive/COM/LPT/PnP redirection off, password saving off).
- Device Guard/VBS: 18.9.5.x (requires UEFI/secure boot — flag if servers are legacy BIOS).

## Phase 4 — backlog (telemetry/privacy/misc)
- Data collection 18.10.15.x, cloud content 18.10.12.x, OneDrive 18.10.51.1, advertising ID 18.9.48.1, CEIP/WER 18.9.20.1.x, Defender MAPS 18.10.43.5.x, Event log sizes 18.10.26.x, Windows Update 18.10.93.x, printer 18.7.x remainder, plus anything not matched above.

## Priority reasoning for the top items
- **Spooler**: CVE-2021-34527-class remote RCE as SYSTEM; both DC and MS variants present in the 2026-10 scan; “Allow client connections” failed = remote surface fully open. PaperCut caveat: leave spooler running on the print server, disable client connections (18.7.1) and apply the other 18.7.x mitigations there.
- **SMBv1**: ~30-year-old protocol, worm-friendly (WannaCry class); 18.4.4 is the server-side kill.
- **Lockout/password**: default lockout policy is the base brute-force defense; threshold 0 (disabled) means no brute-force mitigation. Password min length 14 is the single highest-leverage password control on Server 2019 (GUI allows up to 20).
- Apply Password/Audit/Lockout policy via Default Domain Policy GPO for domain-wide effect; other settings via targeted GPOs per scope.

## Scan credits
- The 2026-10 Win2019 scan: 347 checks, 89 passed, 258 failed (25.6%). Theme splits seen: SMB/network+remote 67, telemetry 48, malware/updates/misc 47, audit 32, firewall 24, credential/UAC 19, spooler 15, LAPS 6.
