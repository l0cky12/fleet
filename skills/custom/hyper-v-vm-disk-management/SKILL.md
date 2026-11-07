---
name: hyper-v-vm-disk-management
description: "Hyper-V VM disk: host/guest resize, GParted, replica traps."
version: 1.0.0
author: Hermes
license: MIT
metadata:
  hermes:
    tags: [hyper-v, vm, disk, resize, gparted]
    related_skills: [windows-performance-diagnostics, infrastructure-deployment-readiness]
category: devops
---

# Hyper-V VM Disk Management

Diagnose and fix disk space on a Hyper-V Linux VM — or grow the underlying VHDX and filesystem when the host still has room. Covers: determining whether the problem is host-side or guest-only; handling Hyper-V Replica paths; guest-only growpart; full partition reshuffle via GParted Live.

## When to Use

- A Hyper-V Linux VM reports disk full via monitoring or manual `df`
- You need to expand a partition that has no adjacent free space (non-LVM)
- Resize-VHD failed with "might truncate user data" (0xC03A0025)
- Unsure whether the fix is on the host (VHDX growth) or in the guest (growpart)
- VM disk path contains "Hyper-V Replica" — route to the primary host first

## Phase 0: Diagnose — is the fix in the guest or the host?

**Do not reach for Resize-VHD first.** The VHDX may already be larger than the guest is using.

Run both in parallel:

```bash
df -h /var /home /
```

```powershell
Get-VHD -Path "<.vhdx>" | Select Path, Size, FileSize
```

**Key comparison:** `Size` is the VHDX virtual maximum (what the guest can potentially use). `FileSize` is how much it actually consumes on the Hyper-V datastore. If `Size` is already ≥ what you need, you only need growpart/resize2fs inside the guest — **no VHDX resize needed**.

## Phase 1: Hyper-V replica path pitfall

```powershell
Get-VM <VMName> | Get-VMHardDiskDrive
```

If the returned path contains **`Hyper-V Replica\Virtual hard disks`** or the file ends in `.avhdx`, this VM is a **replica** copy. Run diagnostics on the **primary** Hyper-V host, not this one. Replica differencing disks cannot be resized independently.

## Phase 2: Resize the VHDX (host-side, only when Size is too small)

```powershell
Resize-VHD -Path "<.vhdx>" -SizeBytes 60GB
```

**If you get error 0xC03A0025** ("might truncate user data"): the disk is already larger than `-SizeBytes`. Run `Get-VHD` and check `Size` first — you probably don't need Resize-VHD at all.

Resize-VHD **refuses to shrink**. A refusal is not a permission issue — it means the existing Size is already ≥ your target. Expand only.

## Phase 3: Guest-side filesystem grow (non-LVM, single partition)

After you confirm the VHDX is big enough but the partition doesn't use it:

```bash
lsblk
sudo apt install -y cloud-guest-utils
sudo growpart /dev/sda <N>    # N from lsblk
sudo resize2fs /dev/sda<N>
df -h
```

**LVM alternative:** `sudo pvresize /dev/sda<N>` then `sudo lvextend -r -l +100%FREE /dev/mapper/<vg>-<lv>`.

## Phase 4: Full partition reshuffle (non-LVM, surrounded by other partitions)

When the partition you need to grow (`/var`, `/home`, `/`) is **not** the last partition and has no adjacent free space, use **GParted Live ISO** to shrink, shift, and grow in one offline session.

### GParted on Hyper-V Gen2 prerequisites

- Download GParted Live ISO from https://gparted.org/livecd.php
- **Secure Boot OFF** (VM → Settings → Security → uncheck)
- Attach ISO as DVD drive
- Boot the VM to the ISO

**Boot warning:** "Failed to disable /sys/devices/system/cpu/cpu1" during early boot is **benign** — the live system will still work. Wait 60s. If it truly hangs, reset and choose **"GParted Live (Safe graphics)"** at the boot menu.

### Partition shift arithmetic

For non-LVM with sequential partitions (e.g., EFI → / → /var → swap → /tmp → /home), each GiB that the target partition grows requires partition(s) after it to shift right by that amount. Home must shrink by (target_var_growth + shift_slack).

**Example:** /var grows from 4.3G to 50G (+46G), /home shrinks from 103G to 50G (-53G), leaving 7.3G unallocated buffer between var and swap.

### GParted operations (queue these, then Apply once):

| Step | What | Setting |
|------|------|---------|
| 1 | Right-click sda4 swap → **Swapoff** | — |
| 2 | sda6 home → Resize/Move | Free space **preceding**: `54613MiB` (~53.3GiB) |
| 3 | sda5 tmp → Resize/Move | Free space **preceding**: `47104MiB` (46GiB) |
| 4 | sda4 swap → Resize/Move | Free space **preceding**: `47104MiB` |
| 5 | sda3 var → Resize/Move | Free space **following**: `47104MiB` |

Click **Apply** (one operation, not five separate ones). GParted aligns to MiB boundaries automatically — small drift from the exact above values is normal.

### After reboot

```bash
df -h /var /home
swapon --show
```

GParted moves preserve filesystem UUIDs, so `/etc/fstab` needs no changes. If GParted was forced to recreate swap (rare), update fstab with the new UUID from `blkid`.

### Growing into unallocated space later (online)

The unallocated gap between var and swap can be consumed by var without any partition moves:

```bash
sudo fdisk /dev/sda   # delete sda3, recreate with larger end sector (same start), write
sudo resize2fs /dev/sda3   # online, no unmount needed
```

## Phase 5: Replication resync after VHDX growth

After resizing the primary VM's VHDX, Hyper-V Replication logs a size mismatch on the replica. Fix:
1. Disable replication on the primary for that VM
2. Re-enable replication (reuse existing replica VM if offered)
3. Let it resync

**Never resize a replica VHDX directly.** The replica host shows "might truncate user data" because it's the replica's copy, not because of an actual size issue.

## Pitfalls

- **Don't Resize-VHD on a replica disk.** Paths containing `Hyper-V Replica\` or files ending in `.avhdx` are replica differencing disks. Run `Get-VMHardDiskDrive` to confirm the path before resizing.
- **Resize-VHD error 0xC03A0025 means you're shrinking, not a permission error.** Always check `Get-VHD | Select Size` before running Resize-VHD. If Size > target, you need guest-only growpart, not a host resize.
- **GParted "Failed to disable cpu1" is not a hang.** Wait 60s. If a true hang, choose "Safe graphics" at the boot menu.
- **Secure Boot prevents GParted boot on Gen2.** Must be temporarily disabled in VM → Settings → Security.
- **Hyper-V Replication does NOT auto-resize replica disk after primary growth.** Expect a replication error and plan for disable/re-enable replication to resync.
