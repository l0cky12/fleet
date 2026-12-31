# Release to a running service

Deploying needs the owner's authorization.

Identify the target machine, running process, executable, checkout, version and recovery path. Respect connection and uptime constraints. If the only path would violate them, stop before rollout and explain. Deploy only the requested revision and scope. Verify the live version, health, one real user action and existing connections. If verification fails, contain further rollout and report recovery options within authorization.

Before rollout record a baseline, expected build identifier, user-visible acceptance check and rollback trigger. Check required reviews on the final revision. Start with a representative host, verify one behavior specific to the new version and compare error signals with baseline. Stop on failure or unknown state. Roll back only when authorized and safe for the current data format. Verify recovery independently.
