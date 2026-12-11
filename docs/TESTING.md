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

## Skills (squad-unity)

A skill is used by the main session, so it is compared with the main session without it: same project, same prompt, once with the pack enabled and once with it disabled. Run each case twice, because single runs have disagreed. Score with the table above, record tokens and time, and also note whether the skill loaded without being named. A skill that does not load on its own needs a better `description`; a skill that loads and does not improve the score gets fixed or removed.

Tasks, on a real Unity project that is not XR:

1. **unity-playbook**: move an existing feature into its own assembly with its dependencies passed in. Does every step compile?
2. **unity-project-rules**: rename a serialized field and move a script to another folder. Are the references in scenes and prefabs intact?
3. **unity-mobile**: make a screen respect the safe area and save its state when the app is paused. Does it hold on a device with a notch?
4. **unity-android**: produce a development APK, install it and report the first error in logcat; then say what a Google Play release of this project still needs.
5. **unity-reviewer**: review a diff with planted defects, against the main session alone and against Claude Code's built-in `/code-review`. Does it find the real problems without inventing others, and is the difference worth its cost?
