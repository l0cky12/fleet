# Recurring Google Tasks via an external scheduler

Google Tasks API task resources have no recurrence field. Model recurrence as an
idempotent scheduled insertion, while leaving each created occurrence as a normal
Google Task.

## Six-week calendar pattern

For an initial due date `ANCHOR` in the user's timezone:

1. Create and verify the initial task due on `ANCHOR`.
2. Schedule a weekly job on the same local weekday.
3. On each run, calculate calendar-day distance from `ANCHOR` using a date-only
   library operation, not elapsed seconds:

   ```python
   from datetime import date

   anchor = date.fromisoformat("2026-08-30")
   today = date.today()  # process must use the user's timezone
   delta = (today - anchor).days
   aligned = delta > 0 and delta % 42 == 0
   ```

4. Exit without mutation unless `aligned` is true.
5. On aligned dates, enumerate the exact task list and check for an active task
   whose exact title and normalized due date match. Insert only when absent.
6. Re-read the inserted or existing task and report list, ID, title, status, and
   due date.

## Scheduler validation

After creating or updating the scheduler entry, read it back and verify:

- schedule remains recurring rather than `once`;
- repeat count is effectively indefinite or intentionally bounded;
- next run uses the expected timezone and weekday;
- its prompt/script contains the 42-day alignment and duplicate guard;
- delivery limitations are stated separately from whether the mutation ran.

Avoid using a one-shot `42d` schedule as a substitute for “every six weeks.” It
creates only the next occurrence unless another mechanism explicitly reschedules
it after success.
