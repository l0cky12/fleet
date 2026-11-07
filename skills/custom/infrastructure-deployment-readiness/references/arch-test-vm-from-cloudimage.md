# Arch Linux Test VM from Cloud Image on Proxmox

Build an Arch Linux test VM on the user's PVE host from the official cloud image, then bootstrap the full package set and dotfiles.

## When to Use This

- User asks for a test VM ("Arch testing box", "dotfiles test VM", "throwaway Arch runner")
- Deploying the `packages.txt` manifest + dotfiles to a new Arch machine

## Phase 0: Preflight — Storage Topology

Do NOT default to `local-lvm` for the VM disk. This PVE host's thin pool is nearly exhausted (~16 GiB free). The `Truenas` cifs share holds the Truenas VM disk but may be offline (mount inactive, NAS pingable but uncertified). **Check both before deciding:**

```bash
# Pool pressure
pvs; lvs
# Cifs mount status
mount | grep Truenas || systemctl status mnt-pve-Truenas.mount 2>/dev/null
# Dir storage free
df -h /mnt/pve/backup 2>/dev/null || df -h /var/lib/vz
```

| Condition | Choose Storage |
|-----------|---------------|
| Truenas cifs online + >=120G free | `Truenas` (content: images, vztmpl) |
| Thin pool <20G free + Truenas offline | **`backup` dir storage** or `local` — check `df -h` |
| Thin pool >=100G free | `local-lvm` (fastest) |

Specify the chosen storage in the delegation contract — a subagent defaults to `local-lvm` without being told.

## Phase 1: VM Creation

### 1A. Download and verify Arch cloud image

```bash
# Find the latest image URL
curl -sL https://geo.mirror.archlinux.org/images/latest/ | grep -o '[^"]*qcow' | head -1
# e.g. Arch-Linux-x86_64-cloudimg-20261001.604814.qcow2
echo "Downloading..."
curl -sLO "https://geo.mirror.archlinux.org/images/latest/Arch-Linux-x86_64-cloudimg-20261001.604814.qcow2"
echo "Verifying sha256..."
curl -sL https://archlinux.org/download/ | grep -A1 'Arch-Linux-x86_64-cloudimg-20261001.604814.qcow2' | grep sha256 | cut -d'>' -f2 | cut -d'<' -f1 > /tmp/img.sha256
echo "No match? Manually compare:"
sha256sum Arch-Linux-x86_64-cloudimg-20261001.604814.qcow2
```

Use the version-agnostic URL first; if it redirects, follow the redirect to get the full name. The checksum page at archlinux.org/download/ lists the SHA256 alongside the filename.

### 1B. Create the VM

```bash
NEXTID=$(pvesh get /cluster/nextid)
qm create $NEXTID --name arch-dotfiles-test --ostype l26 \
  --cores 8 --memory 16384 --balloon 0 \
  --net0 virtio,bridge=vmbr0 --scsihw virtio-scsi-single --agent=1
qm importdisk $NEXTID Arch-Linux-x86_64-cloudimg-*.qcow2 <STORAGE>
# Find the imported disk name
IMPORTED=$(qm config $NEXTID | grep 'unused0' | awk '{print $2}')
qm set $NEXTID --scsi0 $IMPORTED,discard=on,ssd=1,iothread=1
qm disk resize $NEXTID scsi0 100G
qm set $NEXTID --ide2 <STORAGE>:cloudinit \
  --boot order=scsi0 --serial0 socket --vga serial0
qm set $NEXTID --ciuser liam --cipassword password \
  --sshkeys /root/keys.pub
```

**SSH keys file** — copy both ed25519_home and rsa_work pubkeys onto the PVE host, one per line:
```bash
echo 'ssh-ed25519 AAA...' > /root/keys.pub
echo 'ssh-rsa AAA...' >> /root/keys.pub
```

### 1C. Start and get IP

```bash
qm start $NEXTID
# Wait ~30s for cloud-init to finish
sleep 45
# Try guest agent first:
qm guest cmd $NEXTID network-get-interfaces 2>/dev/null || {
  # Fallback: check PVE DHCP leases
  cat /var/lib/misc/dnsmasq*.leases 2>/dev/null | grep "192.168"
  # Or ping-sweep the 192.168.1.0/24 range for a new host
}
```

**Known topology:** vmbr0 on this PVE host is on **192.168.1.0/24** (management LAN), NOT 10.2.1.x (homelab workload LAN). The VM will DHCP to 192.168.1.x. Update any contract or dependency that assumes 10.2.1.x.

## Phase 2: OS Bootstrap

### 2A. Split packages.txt → repo + AUR

The user's current system manifest (`packages.txt`) has ~1400 lines. Open it and classify each package:

- Check `pacman -Si <pkg> >/dev/null 2>&1` (exists in repos)
- Remaining = AUR candidates (check `yay -Si <pkg>` after yay is built)
- Some packages have both repo and AUR variants of the same name
- Export into two files: `repo.txt` and `aur.txt`

```bash
# On the VM:
cd /home/liam
# Classify each
for pkg in $(cat packages.txt); do
  if pacman -Si "$pkg" &>/dev/null; then
    echo "$pkg" >> repo.txt
  else
    echo "$pkg" >> aur.txt
  fi
done
```

### 2B. Install repo packages

```bash
# Full upgrade first
sudo pacman -Syu --noconfirm
# Bulk install repo packages
sudo pacman -S --needed --noconfirm $(cat /home/liam/repo.txt)
```

This installs ~1100 MiB on disk. Expect EXIT=0 at the end.

### 2C. Build yay + install AUR packages

AUR builds require passwordless sudo for the build user. Create a temporary drop-in:

```bash
echo 'liam ALL=(ALL) NOPASSWD: ALL' | sudo tee /etc/sudoers.d/00-nopasswd-temp
```

```bash
git clone https://aur.archlinux.org/yay.git /tmp/yay-build
cd /tmp/yay-build
makepkg -si --noconfirm --needed
yay -S --needed --noconfirm --aur $(cat /home/liam/aur.txt)
```

Expected AUR build order: yay-debug, then lightweight AUR packages first, then larger ones (brave-bin, onlyoffice-bin, packettracer, spotify). The total AUR batch takes 30-60 minutes including compiles.

**Known failures to expect:**
- `packettracer` — often broken checksums/URLs
- `spotify` — may have stale download URL
- `brave-bin` — large download, may timeout; retry once
- These are non-blocking. Collect the failed list and report; do not abort the build.

**After AUR finishes** (wait for `EXIT1=N` in `aur.log`), remove the temporary sudoers drop-in:

```bash
sudo rm /etc/sudoers.d/00-nopasswd-temp
sudo -k   # clear cached credentials
```

Then verify `sudo` prompts for a password again:
```bash
echo "password" | sudo -S true && echo "PW-SUDO OK"
```

### 2D. Verify package coverage

```bash
# Count installed vs manifest
echo "Total installed: $(pacman -Q | wc -l)"
echo "Missing repo pkgs: $(comm -23 <(sort repo.txt) <(pacman -Qq | sort) | wc -l)"
echo "Missing AUR pkgs: $(comm -23 <(sort aur.txt) <(pacman -Qq | sort) | wc -l)"
comm -23 <(sort aur.txt) <(pacman -Qq | sort)   # actual missing AUR names
```

## Phase 3: Dotfiles Bootstrap

### 3A. Clone the fork

```bash
git clone https://github.com/l0cky12/dotfiles.git /home/liam/Area/dotfiles
# Or, for a bare-metal/VM setup where ~/Area doesn't exist:
mkdir -p /home/liam/Area
git clone --branch main https://github.com/l0cky12/dotfiles.git /home/liam/Area/dotfiles
```

**Fork vs upstream:** The fork (`l0cky12/dotfiles`) may be ahead of or behind upstream (`fhlkfds/dotfiles`). The VM gets the fork's main branch. The local hermes checkout at `/home/liam/Area/dotfiles` may have uncommitted changes — do NOT assume the fork HEAD matches the local checkout. Clone fresh.

### 3B. Stow all packages

```bash
cd /home/liam/Area/dotfiles
stow -D */    # un-stow any auto-stowed artifacts first
stow */       # re-stow all top-level packages
```

Check for conflicts: `stow -n */` first, then the real run.

### 3C. Bootstrap theme

The theme system generates files that are gitignored and do not exist after a fresh clone. Run the theme CLI once:

```bash
cd /home/liam/Area/dotfiles && theme set catppuccin
# Verify
theme current    # should print the theme name, not an error
```

The default slug is `catppuccin` (not `catppuccin-mocha`). The `theme list` command prints 18 available themes.

### 3D. Enable essential services

```bash
sudo systemctl enable --now NetworkManager
sudo systemctl enable --now systemd-timesyncd
sudo systemctl enable --now sshd
```

## Phase 4: Verification (required gates)

| Gate | Command | Pass Criteria |
|------|---------|---------------|
| SSH key auth | `ssh -i id_ed25519_home liam@<IP> hostname` | "arch-dotfiles-test" or similar, no password prompt |
| SSH password auth | `ssh -o PubkeyAuthentication=no liam@<IP> 'id'` with password | Returns `uid=1000(liam)` |
| Sudo with password | `echo 'password' | sudo -S true` | Exit 0, no error |
| Package count | `pacman -Q | wc -l` | ~1420 (1406 repo + yay + AUR ones) |
| Stow status | `cd ~/Area/dotfiles && stow -n */` | No conflict output |
| Theme | `cd ~/Area/dotfiles && theme current` | Prints theme name |
| Reboot survival | `sudo qm reset 116` → `qm guest cmd 116 ping` → `ssh` | Reaches SSH again, cloud-init not re-run |

## Phase 5: Cleanup

- Remove temp files: `/home/liam/install.log`, `repo.txt`, `aur.txt`, `packages.txt`, `aur.log`, `aur-fail1.log`, `/tmp/yay-build`
- (Optional) delete the downloaded qcow2 from the PVE host (sits in the storage's `images/` dir)
- (Optional) preserve the VM for future dotfiles testing sessions

## Storage-Selection Protocol for This PVE Host

When building a VM on the PVE node at 192.168.1.123:

1. **Check thin pool** — `lvs pve/data` — note the Data% vs Free. If Free < 20G, do NOT create a 100G thin volume there.
2. **Check Truenas CIFS** — ``mount | grep Truenas || systemctl is-active mnt-pve-Truenas.mount 2>/dev/null`` — the mount may be inactive (NAS pingable but no `/etc/fstab` auto-mount). If inactive, treat as unavailable.
3. **Fallback to `backup`** — `df -h /mnt/pve/backup` shows ~5.5T free on `/dev/sdc1`. This dir storage supports `images` content type and is the safe default for test VMs when the thin pool is tight.
4. **Always name the storage in the contract** — a subagent defaults to `local-lvm`. State it explicitly: `--scsi0 backup:116/vm-116-disk-0.raw`.

## Dotfiles Deployment to Non-VM Targets

Phases 2–4 (package install + dotfiles) are transferable to any fresh Arch installation — bare metal, headless server, LXC container. The key differences for non-PVE targets:

- Storage decision doesn't apply (it's whatever the host has)
- No `qm` commands needed; SSH into the target directly
- Network config: bare metal may need DHCP vs static vs NetworkManager vs systemd-networkd — check user's dotfiles for the expected networking setup (`NetworkManager` is the standard here)
- VM ram/hostname configuration doesn't apply

## Pitfalls

- **Thin pool false economy:** `pvs` may show 16G free on a pool that `df` shows 60% full on root. Always check `pvs` + `lvs` before sizing the VM disk. Thin provisioning allocates on write — a `100G` disk created on a pool with 16G free will start OK but fail during package install when writes exceed pool capacity. This can corrupt not just the new VM but also other VMs sharing the pool.
- **NOPASSWD + makepkg:** `makepkg -si` needs passwordless sudo for non-root build users. The temp drop-in must be removed after the AUR batch to restore password-required sudo. If the build process is killed before cleanup, the VM has passwordless sudo permanently — verify this is gone in the report.
- **packages.txt is the user's LIVE system manifest, not a clean spec.** Some entries may be elided (empty lines, comments, or packages named differently in repos). Handle blanks in `for pkg in $(cat packages.txt)` (shell word-splits on whitespace).
- **The `--needed` flag stops duplicates but not version conflicts.** If packages.txt specifies an older package version, `pacman -S` with `--needed` skips it (already newer version installed). This is correct behavior — don't treat as a failure.
- **yay diversion path:** Arch installs yay at `~/.local/bin/yay` or `~/.cargo/bin/yay`? Actually `makepkg -si` puts it in `/usr/bin/yay` (system-wide). Confirm with `which yay`.
- **vmbr0 subnet:** This PVE host's vmbr0 is on **192.168.1.0/24**, not 10.2.1.0/24. Any playbook/contract that assumes 10.2.1.x for new VMs is wrong for this bridge. The 10.2.1.x range is a different bridge or LXC network; VMs on vmbr0 get 192.168.1.x via DHCP.
- **Arch cloud image default user:** The image creates a `root` user. Cloud-init `ciuser` creates the named user; the root user still exists (no password). Disable root SSH in `/etc/ssh/sshd_config` if running a security-sensitive VM (not needed for a LAN test box).
- **AUR huge builds timeout easily:** `onlyoffice-bin`, `brave-bin`, `spotify` have large downloads and long compiles. Set generous timeouts (120s+ per download). The background nohup pattern used in this session (ssh → nohup → disown) survives the SSH session ending but NOT the parent process termination — use `qm guest exec` via the guest agent for truly detached commandst easily:** `onlyoffice-bin`, `brave-bin`, `spotify` have large downloads and long compiles. Set generous timeouts (120s+ per download). The background nohup pattern used in this session (ssh → nohup → disown) survives the SSH session ending but NOT the parent process termination — use `qm guest exec` via the guest agent for truly detached commands.\n```\n