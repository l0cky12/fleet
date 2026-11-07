# Kali ISO build initiated from an Arch host

## Supported build chain

- Kali’s official custom-ISO guidance uses `kali-live` plus Debian `live-build` for Live ISOs, and `kali-installer` plus `simple-cdd`/`debian-cd` for Installer ISOs.
- Kali says building inside Kali is preferred and documents support for other Debian-based environments. An Arch host should therefore orchestrate a pinned Debian/Kali container or dedicated VM, rather than run the Debian build tooling natively.
- `archiso`/`mkarchiso` builds Arch Linux ISO profiles. It is not a supported method for remastering Kali ISO images.

## Unattended, auditable procedure

1. Select Live (`kali-live`) or Installer (`kali-installer`) based on the intended artifact.
2. Run the documented build wrapper non-interactively in a dedicated Debian/Kali container or VM.
3. Pin the container image by immutable digest and the Kali build-scripts repository by commit SHA.
4. Version-control only non-secret build configuration: overlays, hooks, package lists, and build scripts.
5. Emit a manifest containing source revisions, container digest, repository configuration, UTC time, build command, and ISO SHA-256.
6. Boot-test the artifact in an isolated VM before use.

## Reproducibility limitation

A scripted build with pinned source configuration is reproducible as a procedure, but is not necessarily bit-for-bit reproducible. Kali Rolling repositories, base images, package metadata, and timestamps can change the output. Claim byte-identical output only after immutably pinning all build inputs and successfully comparing checksums from independent repeat builds.

## Sources

- Kali: https://www.kali.org/docs/development/live-build-a-custom-kali-iso/
- Kali: https://www.kali.org/docs/development/generate-updated-kali-iso/
- ArchWiki: https://wiki.archlinux.org/title/Archiso
