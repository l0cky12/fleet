# Gmail draft safety and read-back checklist

Use this checklist for a user-authorized, draft-only reply.

## Before mutation

1. Fetch the target message or thread read-only and verify its account, message
   ID, thread ID, sender, subject, and actual `Message-ID` header.
2. Enumerate existing drafts only to detect collisions. Do not delete or replace
   them unless the user separately authorizes that action.
3. Prepare the exact approved body and recipient. Use the original subject with
   `Re: ` and set `In-Reply-To`/`References` from the actual target message.

## Create

Call only `users.drafts.create` with a MIME-encoded message and the target
`threadId`. Do not call `users.messages.send`, `users.drafts.send`, delete,
modify, label, or archive operations.

## Verify

Read the returned draft with `users.drafts.get(userId="me", id=draft_id,
format="full")`, then verify:

- draft ID and nested message ID;
- target thread ID and `DRAFT` label;
- recipient and subject;
- `In-Reply-To` and `References` headers;
- decoded `text/plain` body, comparing after CRLF-to-LF normalization only.

Report creation and read-back evidence, and explicitly state that no send
operation was performed. Preserve the original message, labels, archive state,
and every pre-existing draft.

## Python client detail

`drafts().get()` does not accept `metadataHeaders`; request `format="full"` and
parse headers from `message.payload.headers`. Recursively walk MIME parts to
extract `text/plain`, using URL-safe base64 decoding.
