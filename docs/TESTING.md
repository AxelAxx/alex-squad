# How we test the squad

Each agent must beat the built-in general-purpose agent on the same task, or it gets fixed or removed.

## Tasks (on a real Unity XR project)

1. **xr-architect**: move an existing feature into its own assembly with dependency injection. Does every step of the plan compile?
2. **xr-interaction**: add a panel with poke buttons and a grabbable object. Does it meet the comfort numbers?
3. **xr-reviewer**: review that diff. Does it find the real problems without inventing others?
4. **xr-builder**: compile, run tests and deploy to the Quest. Is the report clear?
5. **xr-performance**: capture a session and find the main bottleneck.

## Scoring

Run each task twice: once with the squad agent, once with the general-purpose agent and the same prompt. Score each answer 1 to 5 on:

- Understands the real problem
- Options or findings are concrete to this project
- Correct and safe for Unity (meta files, serialization, frame budget)
- Clear output that can be acted on
- No invented facts

Also record tokens and time. Tune one prompt change at a time.
