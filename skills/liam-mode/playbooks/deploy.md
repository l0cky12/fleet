# Release to a running service

Identify the target machine, running process, executable, checkout, version and recovery path. Respect connection and uptime constraints. If the only path would violate them, stop before rollout and explain. Deploy only the requested revision and scope. Verify the live version, health, one real user action and existing connections. If verification fails, contain further rollout and report recovery options within authorization.
