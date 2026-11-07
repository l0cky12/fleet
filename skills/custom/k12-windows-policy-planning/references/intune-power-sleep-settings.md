# Intune Power & Sleep Settings — Verified Names and CSP Mapping

Verified against MS Learn (Policy CSP – Power, ADMX_Power) and the Intune Settings
Catalog picker. Use these EXACT names when searching "Power" / "Power Management" in
Intune Settings Catalog.

## The "Power" category (Intune Settings Catalog)

Configured via the native **Power** category. The two most commonly needed:

| Setting name (search "Power") | Policy CSP | Notes |
|---|---|---|
| **Unattended Sleep Timeout Plugged In** | `Power/StandbyTimeoutPluggedIn` (ADMX "Specify the system sleep timeout (plugged in)") | seconds; `0` = never sleep |
| **Unattended Sleep Timeout On Battery** | `Power/StandbyTimeoutOnBattery` | seconds; `0` = never sleep |
| **Select Lid Close Action Plugged In** | `Power/SelectLidCloseActionPluggedIn` | see values below |
| **Select Lid Close Action On Battery** | `Power/SelectLidCloseActionOnBattery` | 0=no action, 1=sleep, 2=hibernate, 3=shutdown |
| **Energy Saver Battery Threshold Plugged In / On Battery** | `Power/EnergySaverBatteryThresholdPluggedIn` / `...OnBattery` | percent; auto-enable Energy Saver |

Full Power-category list (13–14 settings): Allow Hibernate, Energy Saver Battery
Threshold (On Battery / Plugged In), Select Lid Close Action (On Battery / Plugged In),
Select Power Button Action (On Battery / Plugged In), Select Sleep Button Action
(On Battery / Plugged In), Turn Off Hybrid Sleep (On Battery / Plugged In),
Unattended Sleep Timeout (On Battery / Plugged In), Allow/Enable Energy Saver.

**Lid close action values:** `0` = Take no action · `1` = Sleep (default) · `2` = Hibernate · `3` = Shut down.

## Settings that are NOT in the Power category

These live under **Administrative Templates** (search "Power Management") and won't show up
in the native Power category — a common gotcha when building a complete power profile:

| Where to find (Administrative Templates) | Setting name | Policy CSP |
|---|---|---|
| System → Power Management → **Video and Display Settings** | Turn off the display (on battery) / (plugged in) | `Power/DisplayOffTimeoutOnBattery` / `...PluggedIn` |
| System → Power Management → **Sleep Settings** | Specify the system hibernate timeout (on battery) / (plugged in) | `Power/HibernateTimeoutOnBattery` / `...PluggedIn` |
| System → Power Management → **Sleep Settings** | Specify the system sleep timeout (on battery) / (plugged in) | `Power/StandbyTimeoutOnBattery` / `...PluggedIn` |

Display-off and hibernate are **ADMX-backed** (Settings Catalog → search "display off" /
"hibernate timeout"), mapped below System > Power Management.

## Seconds quick-reference

| Minutes | Seconds | Hours | Seconds |
|---|---|---|---|
| 15 | 900 | 2 | 7200 |
| 30 | 1800 | 4 | 14400 |
| 45 | 2700 | 8 | 28800 |
| 60 | 3600 | 12 | 43200 |
| 90 | 5400 | Never | 0 |

## Recommended teacher-fleet values (convenience / "long timeout")

- Sleep plugged in `14400` (4h), on battery `5400` (90m)
- Display off ≈ sleep (slightly under, so it never sleeps while screen "off"): AC `14400`, batt `5400`
- Hibernate: AC `43200` (12h), batt `7200` (2h)
- Lid close: AC = Take no action, batt = Sleep (protects a bagged laptop)
- Energy Saver threshold on battery = `20`

## Pitfalls / caveats

- **Lock-screen slideshow blocks sleep.** If users run the lock screen picture slideshow
  (Settings → Personalization → Lock screen → Slideshow), it PREVENTS the sleep transition.
  The "Prevent enabling lock screen slide show" policy (Control Panel → Personalization,
  ADMX) disables it. Only relevant if you later tighten timeouts.
- **Sleep timeout ≠ display timeout.** They are independent. Setting a long sleep but leaving
  the default short screen-off still blanks the screen early — set both to match intent.
- **`UnattendedSleepTimeout` vs `StandbyTimeout`** — the Settings Catalog "Unattended Sleep
  Timeout" maps to the ADMX "Specify the system sleep timeout" (StandbyTimeout). Don't
  confuse it with the policy that also allows disabling when the user IS present.
- **Long timeouts + battery** = more drain + more background processes. If also setting
  `Sleep = 0` (never), set lid-close = Sleep so a machine isn't running all night in a bag.
- **Screen-lock is separate from sleep.** With long sleep, still enforce a lock timeout
  (~15 min, "Interactive logon: Machine inactivity limit", Administrative Templates →
  Windows Components) so an idle awake machine doesn't leave student data visible.
