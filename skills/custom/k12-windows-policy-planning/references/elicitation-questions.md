# Requirements Elicitation Questions — K-12 Windows Policy Planning

Ask every question in this list during Phase 0 before writing a single policy.
"Do not hold back" is the user's explicit preference.

## Device Profile
- Form factor: laptop, desktop, tablet, convertible?
- 1:1 (assigned to one person) or shared/cart-based?
- Take-home or stay in classroom?
- Brand/model (Dell, HP, Lenovo)? Any known driver/firmware quirks?

## User Base
- Teachers only? Students? Both?
- If mixed, do they share devices or have separate ones?
- Grade levels (K-2 vs 3-5 vs 6-8 vs 9-12 have very different needs)?
- Specialty teachers (art, music, PE, SPED) — any unique software/hardware needs?

## Admin Rights
- Local admin or standard user?
- If no local admin: how do teachers install approved software? (Software Center? Intune push? Self-service portal?)
- Any legacy software that requires admin elevation?

## Authentication
- Windows Hello PIN? Fingerprint? Facial recognition?
- SMS 2FA? Authenticator app? Smart cards?
- Username + password for Microsoft services?
- Passwordless, or passwords still in play?
- MFA enforced everywhere, or conditional?

## Software Model
- IT pushes everything via Intune?
- Self-service catalog available (Company Portal)?
- Can teachers request software installs? What's the process?
- Any curriculum software that auto-updates or needs special handling?

## USB / Peripherals
- USB drives allowed? Any restrictions (read-only, certain classes only)?
- External drives (backup drives, optical drives)?
- Smartboards/interactive projectors used?
- Document cameras? Visualizers?
- Audio peripherals (headsets, mics for language labs)?
- Any USB-based license dongles?

## Browser
- Primary browser: Chrome (Google Workspace school) or Edge (M365 school)?
- If both: identical policies on both, or different postures?
- Extensions currently allowed? Any known required ones?
- Any web apps that won't work in locked-down browser mode?
- Incognito/InPrivate — block or allow?

## Existing Security Posture
- CIS Benchmark Level 1 already applied?
- Any custom security baselines?
- Windows Defender/ATP configured?
- BitLocker deployed? Recovery key workflow?
- Windows Update rings configured?
- Any AppLocker or WDAC policies in place?

## Existing Intune Configuration
- Mature tenant with existing profiles, or greenfield?
- Configuration profiles currently deployed?
- Compliance policies in place?
- Can export existing policies? (Point to Export-IntunePolicies.ps1)
- PowerShell available for Graph API export?

## Compliance Frameworks
- CIS benchmarks?
- NIST 800-53 / 800-171?
- MS Security Baselines (out of the box)?
- State-specific education data privacy laws?
- Just "common sense K-12 security" (most common)?

## Printing
- How are printers deployed? (PaperCut, Universal Print, direct IP, print server?)
- Policy needed for printer driver restrictions, or handled separately?
- Follow-me printing or direct to queue?

## Phased Rollout
- Pilot size and duration?
- Pilot group criteria (tech-savvy teachers? random sample? specific grade?)
- Rollback criteria (what would stop the rollout?)
- Communication plan for teachers about what's changing?
- Timing — summer break, winter break, or during school year?
- Any dates that are hard no-go zones (testing weeks, school events)?

## Miscellaneous
- VPN used for off-network access?
- Any virtual desktop / RDS / AVD in use?
- Do teachers use personal devices for work (BYOD)?
- Any shared kiosk or lab machines needing separate policies?
- Remote support tool used (SCCM Remote Tools, Quick Assist, third-party)?
- Any CCTV/surveillance software on teacher machines?
- Phone system integration (softphones, Teams calling)?

## After Gathering Answers

Once answered, organize into the three-pillar structure:
1. Browser policy (Chrome + Edge)
2. User policy
3. Computer policy

Then verify every setting against the Intune Settings Catalog before proposing it.