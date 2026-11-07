# Multi-Profile Gateway Ownership and Agent Cron Runs

## Trigger

Use when an agent-based cron execution is marked `unknown` because its owner process died before a durable terminal state, especially on a host with both default and profile-specific Hermes gateways.

## Confirmed diagnosis pattern

1. Read the execution ledger and scheduler error log. Treat `unknown` as an abandoned ownership record, not as proof that the job prompt, model, or external integration failed.
2. Inspect user-service units and live processes. Compare the gateway invocation and `HERMES_HOME`/profile for each unit.
3. A default gateway and a profile-specific gateway can collide. Typical evidence: `Another gateway instance is already running`, repeated restart warnings, and a scheduler reclaiming an owner process.

## Safe remediation

- Before changing service state, record each candidate unit's enabled/active state and verify which profile should own the affected cron job.
- With explicit user approval, stop and disable only the confirmed duplicate service; preserve the intended profile-specific gateway.
- Verify the retained gateway is enabled/active and `hermes --profile <profile> cron status` shows a current ticker heartbeat.
- Rollback pattern: `systemctl --user enable --now <duplicate-unit>`; warn that this restores the prior conflict unless the topology has changed.

## Retry rule

Never automatically retry an `unknown` job. Agent jobs may have partially performed external effects. Obtain fresh approval for one controlled retry, then require all of:

- a terminal ledger state of `completed` or `failed`, never `unknown`;
- a new cron output log;
- healthy retained gateway/ticker evidence;
- explicit reporting of any integration limitations in the job output.

## Scope

This pattern addresses scheduler ownership only. OAuth expiry, delivery acknowledgements, and unavailable specialists are independent integration issues.