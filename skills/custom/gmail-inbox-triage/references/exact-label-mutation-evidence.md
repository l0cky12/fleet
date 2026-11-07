# Exact Gmail label mutation evidence

Use this evidence pattern for an approved, label-only batch.

## Preflight

- Select the account explicitly; do not rely on the default account.
- Read `users.getProfile(userId="me")` and record the returned mailbox address.
- Read `users.labels.list(userId="me")` and confirm each supplied label ID/name pair.
- Read every supplied message ID with `format="metadata"` before writing.
- Classify each item as `already labeled`, `eligible`, or `missing/forbidden`.

## Mutation

For each eligible item, call `users.messages.modify` with only `addLabelIds: [target_label_id]`. Preserve all returned existing labels; never include `removeLabelIds`. Do not substitute a different message, broaden a query, mutate a thread, or create labels.

## Read-back

Read every requested ID again individually. Confirm the target label ID is present and report a compact mapping such as:

```text
message_id:Label_8:ok
message_id:Label_33:FAIL
```

Report per-label totals for changed, already labeled, missing/forbidden, and verified. A message ID is account-scoped: verify the selected mailbox before interpreting a 404 as missing. If a preflight item is missing, leave it untouched and report it separately; continue only with independently preflighted items when the user authorized safe partial completion.

## Evidence quality

Include actual API statuses/results, account identity, exact scope/query, and an explicit statement that no forbidden operations were performed. Do not claim completion if any requested item remains unresolved; use a blocked or partial status instead.
