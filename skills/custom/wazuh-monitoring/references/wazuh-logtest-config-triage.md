# Wazuh logtest configuration triage

## Confirmed diagnostic lessons

- `xmllint --noout /var/ossec/etc/ossec.conf` proves XML well-formedness only. It does not prove that Wazuh accepts every element or that the `<rule_test>` configuration is valid.
- `wazuh-analysisd is running` does not prove `wazuh-logtest` can initialize its test session. When the CLI prints `Type one log per line` and then `error when connecting with wazuh-analysisd`, inspect the current `<rule_test>` block and fresh log entries before touching queue sockets.
- Treat `Invalid wazuh-logtest configuration` as a configuration-path clue, not proof that the live analysis engine is stopped.
- Do not delete queue sockets or remove XML lines based only on old line numbers. First print the enclosing XML block, identify the exact parent element, and compare timestamps so stale pre-restart errors are not mistaken for current failures.
- Keep live-manager health and logtest health as separate gates: verify `wazuh-control status`, then verify the logtest session independently.

## Safe investigation order

1. Capture the exact current `<rule_test>...</rule_test>` block with line numbers.
2. Record `wazuh-logtest` exit output and immediately inspect newly appended manager/logtest messages with timestamps.
3. Inspect relevant Unix sockets, ownership, and process identities read-only.
4. Compare the block against the exact installed Wazuh version's documented/source-supported schema.
5. Change one validated setting only after the evidence identifies it; then rerun the same tight logtest reproduction.

This reference intentionally does not prescribe a fix for the unresolved session-specific failure.