# Open-source integration/sync adapter source research

When an open-source application's official docs give conceptual overview and setup
but not the exact field mappings, push behavior, or adapter-specific behavior the
user needs — the authoritative source is the application's GitHub repository.

This is for *first-party* adapters (code shipped with the project, not third-party
plugins). You can read them directly on `raw.githubusercontent.com`.

## When to use

- Official docs describe *what* an adapter does but not *which fields* it pulls/pushes.
- The docs say "10 custom fields available" without naming them.
- The user asks about edge behavior (group scoping, push targets, null handling).
- The user's question is about specific source→destination field mappings.
- You need to confirm whether push-back is supported at all and what it writes.

## What to look for (key source file patterns)

| Pattern | What it reveals |
|---|---|
| `normalize(array $device)` (or similar) | Exact vendor→app field mapping: which vendor fields become which app fields, what gets dropped, what becomes hostname/serial/MAC/assigned user |
| `extraFields(): array` | **Mappable custom fields** that appear in the admin's Field Mapping tab — the exact list of vendor-specific extras |
| `settingsSchema(): array` | Configuration fields the admin fills in (credentials, URLs, toggles) |
| `push(Asset $asset, ...)` | Whether push-back exists, what it writes, dry-run support, error handling |
| `buildOutgoingPayload()` / `pushSourceTargetForField()` | Snipe-IT field → vendor field write mapping |
| `supportsGroupScoping(): bool` | Whether devices can be auto-sorted into companies/OUs |
| `fetchGroups()` | How group memberships are discovered from the vendor API |
| `canPush(): bool` | Whether push is always available or gated |
| `notesFieldTarget()` | Where composed notes go on the vendor side |
| Class docblock / `docsUrl()` | Vendor API endpoint, auth model, known caveats |

## Extraction workflow

1. **Official docs first** — `web_extract` the official documentation page for
   conceptual understanding and setup requirements.

2. **Find the source path** — typically `app/SyncAdapters/<Vendor>Adapter.php`
   or `app/SyncAdapters/<Vendor>/<Vendor>Adapter.php`. The official docs page
   URL path (e.g. `/sync-adapters#intune`) or the adapter's `typeSlug()` method
   often reveals the file name.

3. **Fetch the raw source** — construct the `raw.githubusercontent.com` URL
   for the project's default branch or release tag:
   ```bash
   curl -sL --max-time 30 "https://raw.githubusercontent.com/owner/repo/v8.8.0/app/SyncAdapters/IntuneAdapter.php"
   ```
   Use `v`-prefixed tags matching the release version when the user has a
   specific version. Fall back to the default branch (`main`/`master`) otherwise.

4. **Fetch the base class** — many shared settings (user-assignment strategy,
   check-in-on-empty-user, suppress-notifications) live in the parent class
   (`SyncAdapter.php` or `PushableAdapter.php`), not the concrete adapter:
   ```bash
   curl -sL "https://raw.githubusercontent.com/owner/repo/v8.8.0/app/SyncAdapters/SyncAdapter.php"
   ```
   Grep for `userAssignmentStrategy`, `checkinOnEmptyUser`, `suppressNotifications`.

5. **Combine both sources** into the answer — the doc page for setup/requirements,
   the source code for exact field maps and behavior.

## Pitfalls

- **Do not assume the `main` branch matches the user's installed version.**
  Features like sync adapters only exist in specific releases (e.g. v8.8.0+).
  Match the fetch URL to the user's version when known.
- **The official docs may describe features that haven't shipped yet** or are
  behind a feature flag. The source code on the release tag is the ground truth.
- **The `normalize()` method documents what the adapter *receives* from the
  vendor, not what the admin *maps* in the Field Mapping tab.** The two can
  differ: some fields are always pulled into standard columns (serial, model);
  others appear in `extraFields()` for optional mapping.
- **Push behavior changes with scopes.** The adapter may advertise `canPush()`
  but fail at runtime if the vendor credential lacks write scopes. The source
  may note the required scope in a comment near `canPush()` or `buildClient()`.
- **Group scoping is not guaranteed even when `supportsGroupScoping()` returns
  true.** Some adapters implement `fetchGroups()` but the user must explicitly
  select a group mapping and run a sync for devices to be assigned.
- **The base class (`SyncAdapter.php`) only needs the single file fetch — it is
  typically self-contained and does not pull in other source files.** Concrete
  adapters that extend it are also single-file and fully readable.
- **Version tagging varies by project.** Some use `v8.8.0`, others `8.8.0` or
  `release-8.8.0`. Check the repo's tags if the first guess 404s:
  `git ls-remote --tags https://github.com/owner/repo | grep 8.8`

## Applies beyond Snipe-IT

Snipe-IT (grokability/snipe-it) is the reference example, but this same pattern
works for any open-source application that ships first-party integration adapters
in a known source directory — GLPI, Zammad, OTRS, iTop, LibreNMS, etc. The
pattern is: (1) find the adapter file in the repository, (2) fetch it from raw
GitHub, (3) read `normalize()`/`extraFields()` for pull mapping,
`push()`/`buildOutgoingPayload()` for push behavior.
