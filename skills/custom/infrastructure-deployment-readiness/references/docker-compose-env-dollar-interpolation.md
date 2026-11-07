# Docker Compose `.env` `$`-interpolation pitfall (PBKDF2/password hashes)

## Symptom

A containerized app boots fine and health checks pass, but **authentication silently fails** —
e.g. web login rejects valid credentials, or a Bearer token check always 401s — *even though the
values look correct in the local `.env` file*.

A classic trigger is a password hash that contains literal `$` characters, such as the PBKDF2
format used by many Python apps:

```
pbkdf2_sha256$200000$bb761187e4eef79cb1a80d7fdf063680$b8a9663b8bc522cdcd8a1d16b1701c0b...
```

## Root cause

`docker compose` performs **variable interpolation on `env_file` values**, just like it does in the
compose YAML. Each `$name` (or `${name}`) sequence is treated as a variable reference. A hash like
the one above contains `$bb7611...` and `$b8a966...`, which Compose resolves as (unset) variables
and replaces with the `$` + an empty string — truncating the value at the *first* `$`.

Concretely, `pbkdf2_sha256$200000$salt$digest` arrives in the container as `pbkdf2_sha256$200000`.

During `docker compose up`, you'll see noisy warnings for every segment:

```
level=warning msg="The \"bb761187...\" variable is not set. Defaulting to a blank string."
```

## Fix

Escape every `$` as `$$` **in the `.env`/`env_file` value** so Compose passes through a literal `$`:

```
# WRONG — truncated:  pbkdf2_sha256$200000  (rest blanked)
ADMIN_PASSWORD_HASH=pbkdf2_sha256$200000$bb76...$b8a9...

# RIGHT — `$$` -> literal `$` in the container
ADMIN_PASSWORD_HASH=pbkdf2_sha256$$200000$$bb76...$$b8a9...
```

Then `docker compose up -d --force-recreate` (env changes alone don't restart the container).

## Always verify the EFFECTIVE env inside the container

Never trust the local `.env` — the compose layer transforms values. After (re)creating the
container, read what the process actually sees. For a hash/token, reveal it inside the container
only (avoid echoing real secrets into logs if this is production):

```bash
docker exec <container> sh -c 'echo "$ADMIN_PASSWORD_HASH"'
docker exec <container> sh -c 'echo "$API_TOKEN"'
```

Compare against the intended value. If the `$$`→`$` conversion happened, the container value will
show single `$` separators and be the full expected string.

## Escape entirely (if you control it)

If the credential format allows, prefer a value with **no `$` at all** (hex tokens, random strings)
so interpolation is a non-issue. The `$$` escaping is required specifically for `$`-containing
values (PBKDF2 hashes are the common case).

## Acceptance hint

This pitfall is why "container runs + health check passes" is insufficient proof of a working
auth-gated app. Always exercise the actual login/authenticated flows end-to-end against the
running container (POST /login with a real session cookie, Bearer-token API call, and a negative
control without credentials).
