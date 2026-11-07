# Node.js env validation crash (ZodError)

When a Dockerized Node.js/Next.js app exits at startup with `ZodError` (`errorClass:"ZodError"` in logs), the Zod env schema is rejecting a value.

## The diagnostic path

1. **Check the correct container**. In a split app+worker compose stack, the worker may crash independently while the app passes its healthcheck. Always read both logs:

   ```
   docker compose logs app --tail 10    # may show healthy
   docker compose logs worker --tail 10  # "ZodError" `worker stopped unexpectedly`
   ```

2. **Find the schema**. Dockerized Next.js/Prisma apps typically define their env schema in:
   - `src/lib/env.ts` or `src/env.ts`
   - `schema.prisma` (for DATABASE_URL only)
   
   Read the schema file — Zod version usually uses `z.object({...}).superRefine(...)`.

3. **Check `superRefine`**. The `.object()` validations (min length, regex, URL protocol) are obvious — the crashes come from the `.superRefine()` block, which adds **cross-field rules** not visible in the env template:

   - `APP_URL` must use HTTPS when `NODE_ENV=production`
   - `SPOTIFY_REDIRECT_URI` origin must match `APP_URL` origin
   - `SESSION_SECRET` must differ from `TOKEN_ENCRYPTION_KEY`
   - Previous key/version must be set together
   - Placeholder-check regex (`change_|your_spotify|example\\.com|base64_`) catches unchanged template values

4. **Verify against `.env`**. Compare each field the schema rejects against the actual `.env` value. The schema's `refine` function lists the failing field in its `path`.

## Common causes for self-hosted Next.js deploys

| Symptom | Likely cause |
|---------|-------------|
| `APP_URL` must use HTTPS | NODE_ENV=production + LAN HTTP URL. Fix: reverse proxy-terminated HTTPS |
| `database hostname must be postgres` | EXTERNAL_DATABASE=false (default) + DATABASE_URL points to non-`postgres` hostname |
| placeholder value not allowed | Template string like `change_this` or `your_spotify_id` left in `.env` |
| must encode exactly 32 bytes | Base64 key (TOKEN_ENCRYPTION_KEY / SESSION_SECRET) decodes to wrong length |

## The "app is healthy but worker crashes" trap

`docker ps` showing `healthy` is the app container's user-facing HTTP health endpoint. The worker runs an independent process — it validates its *own* env on boot and can exit without affecting the app's health status. Always check `docker compose logs worker` (or the bg worker service) separately.

## References

- Zod docs: `.superRefine()` adds custom validation that runs after all field-level checks pass
- The app's `src/lib/env.ts` is the one source of truth — the env template in `.env.example` may not document every `superRefine` rule