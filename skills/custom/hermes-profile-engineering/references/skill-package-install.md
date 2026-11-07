# Installing a `.skill` package from a desktop attachment

Verified pattern (2026-08-29, `soul-md-writer.skill` -> forge + orchestrator).

## The situation

Users can attach a `.skill` file in the Hermes desktop app. It is delivered as a
binary attachment on disk (e.g. `~/.hermes/profiles/orchestrator/attachments/<name>.skill`)
and is a **plain zip archive** containing the skill directory:

```
soul-md-writer/SKILL.md
soul-md-writer/references/*.md
```

## Workflow

1. **Identify before extracting** — `file <path>.skill` should report `Zip archive data`.
   If it is not a zip, inspect with `head -c 400` before assuming.
2. **List contents** — `unzip -l <path>.skill` to confirm it contains a
   `<skill-name>/SKILL.md` root and see the references it bundles.
3. **Extract to /tmp** — `cd /tmp && unzip -q <path>.skill`. Read the first ~30 lines of
   the SKILL.md to confirm it matches what the user thinks it is (name, purpose,
   non-negotiables).
4. **Determine target profile(s).** The user may say "for the right profile" (the profile
   whose domain it is — e.g. profile-builder agents for a SOUL.md-writer skill) AND
   "for yourself" (the active profile). Both installs may be wanted; do both when asked.
   Cross-profile writes into another profile's `skills/` from the orchestrator session
   worked via plain `cp -r` in this installation (no cross_profile guard fired for
   terminal-based copies).
5. **Install** — `cp -r /tmp/<skill-name> <profile-home>/skills/<skill-name>/`. Create the
   `skills/` dir implicitly via cp.
6. **Verify** — `ls` the installed SKILL.md and `references/` on each target. Note that
   skills load at session start: the target profile picks it up next launch, not mid-session.

## Pitfalls

- Do NOT try `hermes skill ...` — there is no such subcommand (the skill CLI is
  `hermes skills ...`). For a manually-supplied package, `cp -r` is the reliable route.
- Some profiles carry a `.no-bundled-skills` marker; that opts them out of *bundled
  seeding on update* only — manual `cp -r` installs still work.
- Profile homes for `ls` globbing: `~/.hermes/profiles/<name>/` is an absolute real path,
  but nested-cwd sessions may resolve `~` oddly; use the absolute
  `/home/<user>/.hermes/profiles/...` form.
- After install, do not edit the package's SKILL.md unless the user asks; it is
  upstream-authored content.
