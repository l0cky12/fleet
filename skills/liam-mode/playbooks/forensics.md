# Forensics from a live process or a captured artifact

The deliverable is a cited diagnosis, not a fix. Hand back to Debug or Performance once the cause is known.

1. Live process: capture the real signal (CPU profile, heap snapshot, trace) on the matching surface. Existing artifact: treat it as fixed data, identify its format and read it without re-running.
2. Make large artifacts queryable (for example load samples or nodes into sqlite) and parse them in a helper or script. Keep only the reduced finding in the main thread.
3. Narrow to the cause: hottest frames and call path, the retainer chain from a leaked object to a root, the thread stuck on-CPU or blocked and its wait reason.
4. Prove the mechanism cheaply before believing it, for example by instrumenting the running process. Do not hotfix live production without authorization.
5. Map the finding to file, symbol and line. A frame with no source mapping is not a diagnosis: resolve symbols or say the artifact lacks them.
6. With a paired before and after capture, diff them. Otherwise label the finding the strongest hypothesis, not a confirmed cause.

Report the signal, reduced finding, proof, source location, artifact paths and confidence.
