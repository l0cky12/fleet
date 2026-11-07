# Networked Single-User Bootstrap and Validation

Use for a locally hosted UI/API whose upstream first run creates a documented default account, where deployment is explicitly authorized and a user-level systemd service is required.

## Safe ordering

1. Verify source revision and a clean worktree before installation.
2. Build or copy production artifacts **without starting the server**. Do not use a convenience installer that immediately spawns detached listeners.
3. Create an owner-only credential directory and generate the replacement secret without printing it. Example permissions: directory `0700`, password file `0600`.
4. Initialize the app database through an upstream-supported seed/bootstrap path, then replace the bootstrap password through the app's model/API/database mechanism while no listener exists. Verify the replacement against the stored hash locally.
5. Write a dedicated `systemd --user` service. Provide only non-secret configuration in `Environment=` or an owner-only environment file: absolute app binary path, state-home path, UI/API ports, single-user flag, strict CORS flag, and the sole allowed UI origin.
6. `daemon-reload`, `enable`, and `start` the service. Confirm linger if it must stay alive after logout or a user-manager restart.
7. In a separate command after startup, validate status, health, authentication, CORS, listeners, and an unrelated protected service. Then restart the unit and repeat at least UI and authenticated-login checks.

## Evidence without secret disclosure

Keep outputs to these assertions only:

- unit is `active` and `enabled`;
- UI returns an HTTP success response;
- an authenticated endpoint returns `401` without a bearer token;
- documented default credentials return `401` after rotation;
- new credential login returns `200` (discard response body so tokens are not logged);
- allowed origin has `Access-Control-Allow-Origin`; untrusted origin does not;
- UI/API listeners use the expected unprivileged process owner;
- the unrelated service retains its original listener/HTTP response.

For a login assertion, generate request JSON from the protected local secret file and pipe it to the HTTP client. Discard the response body and report only the status code. Do not pass the secret as a literal command-line argument, and never print returned JWTs.

## Credential retrieval and recovery

Report the exact local, owner-only path and permission mode, not the password. Recovery instructions should tell the owner to read the secret directly from the target host. Service recovery should use `systemctl --user status`, `restart`, and scoped `journalctl --user -u <unit>`.

## Direct-LAN exception

A direct-LAN authorization does not establish firewall containment. Retain the known risk in the completion report: network-wide binds, no TLS, and no verified upstream firewall must be stated plainly. Do not add WAN exposure, public DNS, port forwards, or an auth/CORS bypass.
