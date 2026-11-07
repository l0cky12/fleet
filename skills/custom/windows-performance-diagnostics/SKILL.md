---
name: windows-performance-diagnostics
description: "Diagnose Windows endpoint freezing, slowness, and crashes using built-in tools (Reliability Monitor, PerfMon Data Collector Sets, WPR/WPA). Covers persistent post-reboot logging and freeze pattern recognition."
version: 1.0.0
author: Hermes
license: MIT
platforms: [linux, macos, windows]
metadata:
  hermes:
    tags: [windows, performance, diagnostics, freezing, perfmon, reliability, wpr, wpa]
    related_skills: [zabbix-monitoring]
triggers:
  - "Windows laptop[ is| keeps] freezing"
  - "Why is [computer name] running slow"
  - "Monitor Windows performance over time"
  - "Windows freeze diagnostic"
  - "Track windows performance after reboot"
  - "Windows [slow|freezing|crashing] [diagnostic|investigate|log]"
  - "How to find what is causing windows to [freeze|crash|slow down]"
---

# Windows Performance Diagnostics

Diagnose why a Windows endpoint is freezing, slowing down, or crashing — using only built-in tools. No third-party software needed.

## Quick Triage

Start here every time — this is the fastest path to the culprit.

### 1. Reliability Monitor (best first step)

```cmd
perfmon /rel
```

A timeline view of every system crash, app hang, warning, and critical event. If the freeze is caused by a driver crash, app hang, or failed update, it appears here with an event log link.

**What to look for:**
- Red X = system crash/BSOD
- Yellow warning = app hang or non-fatal failure
- Blue "i" = informational

Click any entry to see the problem details and check for a pattern (same time every day? same app?).

### 2. Event Viewer (drill-down)

```cmd
eventvwr.msc
```

Check these logs for errors around the freeze timestamps:

| Log | Path | What to look for |
|-----|------|-----------------|
| System | Windows Logs → System | Disk errors (`disk`, `ntfs`), service timeouts (`Service Control Manager`), hardware failures |
| Application | Windows Logs → Application | App crashes (`Application Error`, `.NET Runtime`) |
| Hardware Events | Applications and Services Logs → Microsoft → Windows → Kernel-Power | Unexpected shutdowns, power state transitions |

### 3. Task Manager (live check)

```cmd
taskmgr
```

Sort by CPU, Memory, Disk, and Network and look for a process pinning at 100% on any resource during the freeze. Common culprits:
- `MsMpEng.exe` (Windows Defender scanning)
- `TiWorker.exe` (Windows Update installing)
- `svchost.exe` (mystery — check which service via Details tab)
- `OneDrive.exe` (syncing large files)
- Antivirus real-time scan

## Counter-Based Monitoring (Data Collector Set)

For freezes that happen intermittently or only after hours of uptime, log performance counters over time.

### Recommended counter set for freeze diagnosis

| Category | Counter | What it tells you |
|----------|---------|-------------------|
| **Disk** | `PhysicalDisk\Avg. Disk Queue Length` | Queue > 2 per spindle = disk saturation |
| **Disk** | `LogicalDisk\Disk Transfers/sec` | Sustained near device limit = bottleneck |
| **Disk** | `LogicalDisk\% Idle Time` | Below 10% during freeze = disk is the problem |
| **Memory** | `Memory\Available MBytes` | Dropping to near 0 = memory pressure / swap thrashing |
| **Memory** | `Memory\Pages/sec` | Sustained high = excessive paging |
| **Processor** | `Processor\% Processor Time` | Sustained 100% = CPU-bound |
| **System** | `System\Processor Queue Length` | > 2 per core for extended periods = CPU bottleneck |

### Create a Data Collector Set (GUI)

1. `perfmon` → **Data Collector Sets** → **User Defined** → right-click → **New** → **Data Collector Set**
2. Name: `Freeze Diagnostics` → Create manually (Advanced)
3. Add performance counters (pick from the table above, or add all)
4. Sample interval: **5 seconds** (short enough to catch spikes, long enough to avoid gigabytes of data)
5. Save location: `C:\PerfLogs\FreezeDiagnostics\`
6. In properties → **Scheduler** tab → **Add** → set **On system startup**
7. Leave **Run as** as `SYSTEM`

The set now starts collecting on every boot and logs to CSV. Open the CSV in Excel to graph the freeze periods.

### Create via PowerShell (one-liner)

A complete script that creates a boot-starting DCS with freeze-relevant counters:

```powershell
$collection = New-Object -COM Pla.DataCollectorSet
$collection.DisplayName = "Freeze Diagnostics"
$collection.Duration = 0
$collection.SubdirectoryFormat = 1
$collection.SubdirectoryFormatPattern = "yyyy-MM-dd"

$counter = $collection.DataCollectors.CreateDataCollector(0)
$counter.Name = "Performance Counters"
$counter.FileName = "perflog"
$counter.FileNameFormat = 1
$counter.FileNameFormatPattern = "yyyy-MM-dd_HH-mm-ss"
$counter.SampleInterval = 5
$counter.DataSourceName = @(
    "\Processor(*)\% Processor Time"
    "\Memory\Available MBytes"
    "\PhysicalDisk(*)\Avg. Disk Queue Length"
    "\LogicalDisk(*)\Disk Transfers/sec"
    "\Memory\Pages/sec"
    "\System\Processor Queue Length"
    "\LogicalDisk(*)\% Idle Time"
)

$collection.DataCollectors.Add($counter)

$schedule = $collection.Schedules.CreateSchedule()
$schedule.Days = 127
$schedule.StartDate = "2026-01-01"
$schedule.StartTime = "00:00:00"
$collection.Schedules.Add($schedule)

$collection.Commit("Freeze Diagnostics", $null, 3)
$collection.Start($false)
```

Output goes to `C:\PerfLogs\FreezeDiagnostics\YYYY-MM-DD\perflog_*.csv` — one per boot session.

### Stopping and cleanup

```powershell
$collection = New-Object -COM Pla.DataCollectorSet
$collection.Query("Freeze Diagnostics", $null)
$collection.Stop($false)
$collection.Delete($true)
```

## Deep Dive — Windows Performance Toolkit

For the hardest freezes (reproducible and unexplained):

```cmd
# Start tracing
wpr start cpu -start diskio -start file

# Reproduce the freeze, then stop
wpr stop C:\trace.etl
```

Open the `.etl` file in **Windows Performance Analyzer** (`wpa.exe` from the Windows Assessment and Deployment Kit). The graph shows a flame-chart timeline of exactly which thread was running, on which CPU, doing what I/O — right at the moment of the freeze.

**Use WPA when:**
- Reliability Monitor shows no events
- PerfMon counters are flatlining
- The freeze is reproducible on demand
- You suspect a driver, interrupt storm, or hardware issue

## Freeze Pattern Recognition

| Symptom | Likely cause | Counter to watch |
|---------|-------------|-----------------|
| Mouse moves, nothing clicks for 5-30s | **100% disk saturation** | `Avg. Disk Queue Length` > 2 |
| Everything locks, then resumes normally | **Memory pressure / swap** | `Available MBytes` near 0, `Pages/sec` high |
| Brief 1-3s freezes every few minutes | **Background task** (`TiWorker`, Defender, OneDrive) | Check Task Manager during freeze |
| Hard lock — no mouse, NumLock unresponsive | **Driver crash / hardware** | Check Event Viewer → System for WHEA errors |
| BSOD with unexpected restart | **Driver or hardware failure** | Check `%SystemRoot%\Minidump\` + [BlueScreenView](https://www.nirsoft.net/utils/blue_screen_view.html) |
| Freezes only on battery | **Power throttling** | Check power plan → Processor Power Management settings |
| Freezes only with a specific app open | **App-specific leak** | Check `\Process(app)\Handle Count` and `\Process(app)\Private Bytes` |

## Zabbix Alternative

Since you already run Zabbix at NOMMA, installing Zabbix Agent 2 on the problematic laptop is the simplest long-term solution for CPU, memory, and disk trending:

| Advantage | Detail |
|-----------|--------|
| Service-persistent | Runs as a Windows service, survives reboots automatically |
| Historical data | Zabbix server stores perf data with rolling retention — no CSVs to manage |
| Trigger alerts | Set thresholds (disk queue > 2, memory < 500MB) and get alerted |
| Freeze detection | If the agent stops reporting → alert fired |

**What tracks CPU automatically:** Attach the **`Windows by Zabbix agent`** template to the host. It collects these items:

| Item key | What it tracks |
|----------|----------------|
| `system.cpu.util` | Overall CPU load % |
| `system.cpu.util[,user]` | User time % |
| `system.cpu.util[,system]` | System time % |
| `system.cpu.util[,iowait]` | I/O wait % (key for freeze diagnosis) |
| `system.cpu.num` | Number of logical CPUs |

**To view:** Monitoring → Hosts → click **Graphs** → **CPU utilization** → scroll back through the timeline to see what happened before each freeze.

Use the `zabbix-monitoring` skill's `references/windows-agent-psk.md` for the install procedure.

## Bluetooth Adapter Failure Triage

When Event Viewer shows repeated `BTHUSB` Event IDs 3 (adapter command timeout) and 7 (hardware/vendor error), treat the issue first as an adapter, USB transport, firmware, or driver-path failure—not as proof that `bthserv` was stopped. Event ID 18 (link-key storage warning) is usually informational. Require correlation before attributing `Kernel-PnP` Event 219 / `WUDFRd` failures to Bluetooth, because the listed device may be HID, audio, USB, or PCI hardware.

Use a read-only-first sequence: identify the Bluetooth device and signed driver with `Get-PnpDevice -Class Bluetooth` and `Win32_PnPSignedDriver`; map WUDFRd device IDs; inspect the adapter parent and `bthserv` state; then isolate docks, hubs, ports, and sleep/resume. Use the exact OEM laptop package for BIOS/chipset/USB/Bluetooth drivers. Do not delete arbitrary Driver Store packages or uninstall unrelated audio/HID devices. Any adapter reinstall or power-management change must be narrowly scoped to the confirmed device and performed only after recording discovery output.

For the consolidated commands, event interpretation, and remediation gates from the Bluetooth investigation, see `references/bluetooth-adapter-failure-triage.md`.

## Intel AX211 Wi-Fi+BT Radio Disconnects (Code 10)

When both Wi-Fi and Bluetooth drop together on an Intel AX211/CNVio2 machine and a radio toggle restores each temporarily, diagnose as a module-level failure: capture the BT radio's `DEVPKEY_Device_ProblemCode`/`ProblemStatus` (Code 10 + NTSTATUS 0xC000009E STATUS_DEVICE_POWER_FAILURE is Intel's documented case) and read the WLAN 8003 disconnect reason text ("disconnected by the driver" = driver-initiated). Fix ladder: cold reboot -> matched Intel Wi-Fi+BT driver pair in one window (backup with pnputil /export-driver first) -> OEM BIOS -> device rescan; the Device Manager "allow computer to turn off" checkbox is a non-factor (Unsupported, suspend/hibernate-only per Intel). For the full ladder, verified driver-pairing facts, the read-only Action1 diagnostic script pattern, and PS 5.1 pitfalls, see `references/intel-ax211-wifi-bt-code10-remediation.md`.

## Pitfalls

- **DCS does not log when the VM is stopped** — Data Collector Sets only run when Windows is running. They won't catch crashes that happen during boot or power state transitions.
- **PerfMon CSV can grow fast** — 5-second sampling of 4 counters generates ~1MB per hour. For a multi-day collection, expect 20-50MB. Set a reasonable duration or monitor disk usage.
- **PerfMon counters are 0-based** — The first sample in a counter log is always 0. Skip it when graphing.
- **WPR requires admin + ADK** — The `wpr` command needs Administrator. The WPA analysis tool requires installing the Windows ADK. It is not preinstalled on standard Windows desktops.
- **Reliability Monitor only keeps a rolling history** — Entries older than 1-2 years are purged automatically. For historical crash analysis beyond that, check Event Viewer or minidump files.
- **Antivirus can interfere** — Real-time AV scanning can cause brief freezes that look like a system problem. Temporarily disable AV during testing to rule it out.
- **DCS stops recording after a reboot if not configured as a service** — The key setting is the **Scheduler tab → On system startup**. If you skip this, logging stops after reboot.