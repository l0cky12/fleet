# Prototype a decision

The prototype is a throwaway instrument for one decision. Speed over polish: no production framework, tests or abstractions. Rigor goes into picking the right design cheaply.

1. Name the decision (layout, interaction, behavior, timing, approach). No decision means no prototype; use Build.
2. If the design space is open, gather prior art and let the owner pick directions before building.
3. Build in an isolated scratch directory. Visual: lightest stack that renders it. Behavioral: the smallest script that exercises the question.
4. Put alternatives behind one switcher, each labeled. Propose a variant the owner did not ask for.
5. Observe on the matching surface: screenshot and drive each visual variant, log timing or output for a behavioral one.
6. Recommend one. Hand the chosen direction to Build. Say plainly the prototype is throwaway and give its path.
