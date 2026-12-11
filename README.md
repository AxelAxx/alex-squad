# alex-squad

My agent squads for Claude Code, packaged as a plugin marketplace. Each squad ships as a pack.

![XR Squad starter pack: one card per agent](assets/cards/hero.png)

## Packs

| Pack | Plugin | For | Status |
|---|---|---|---|
| **XR Squad · Unity VR Agents** | `squad-unity-xr` | Unity 6 XR on Quest and PICO | New pack added |
| **Unity Squad** | `squad-unity` | Unity 6 apps and games on mobile and desktop | New: skills only, tested on a small synthetic project |

Both packs are for Unity. Packs for Unreal and other stacks are planned.

### One-minute explainer

https://github.com/user-attachments/assets/c100ce87-35f7-4165-95d7-0c425bdd01b4

The video above is in Spanish. [`video/index.html`](video/index.html) is the interactive version, with music and sound, in Spanish and English: the agents come out of the pack and show what each one decides and delivers while setting up a simple online VR project with shared rooms that runs on several headsets. Open the file in a browser; it has a recording mode for capturing it as a video.

## squad-unity-xr

Five subagents for Unity 6 XR projects (Quest and PICO), plus a senior Unity XR playbook.

| Agent | Role | Model / effort | Writes code |
|---|---|---|---|
| xr-architect | Module boundaries, DI, platform layer, ADRs | fable / high | No |
| xr-reviewer | Review before every commit | opus / medium | No |
| xr-performance | Frame-time diagnosis on device | opus / high | No |
| xr-interaction | XR interactions and comfort | sonnet / medium | Yes |
| xr-builder | Compile, test, build APK, deploy, logcat | sonnet / low | No (runs commands) |

The models are aliases that follow the newest version: today Fable 5.2, Opus 5.5 and Sonnet 5.5. `xr-architect` runs on Fable, so your Claude Code account needs access to that model. If it has none, change `model: fable` to `model: opus` in `plugins/squad-unity-xr/agents/xr-architect.md`.

All five share one mascot: a lilac cube wearing a VR headset. Each agent is told apart by its accessory: a brain, an antenna, a magnifier, a hard hat or a lightning bolt. Sprites live in `assets/squad/`.

![The squad: work loops on top, sleep loops below](assets/squad/final/preview-escuadra.gif)

### The cards

| | | | | |
|---|---|---|---|---|
| ![xr-architect](assets/cards/card-xr-architect.gif) | ![xr-interaction](assets/cards/card-xr-interaction.gif) | ![xr-reviewer](assets/cards/card-xr-reviewer.gif) | ![xr-builder](assets/cards/card-xr-builder.gif) | ![xr-performance](assets/cards/card-xr-performance.gif) |

The cards are generated from the agent files, this README and the sprite manifest: `python tools/cards/make_cards.py`.

### Install

```
/plugin marketplace add AxelAxx/alex-squad
/plugin install squad-unity-xr@alex-squad
```

Enable it only in Unity projects, in the project's `.claude/settings.json`.

### Dependencies

- Official Unity plugin for Claude Code (`unity`)
- Meta VR plugin (`meta-vr`): the reviewer, performance, interaction and builder agents preload some of its skills

### Workflow

A typical order, not a pipeline to run on every change:

1. **xr-architect** designs and writes an ADR.
2. The main session implements; **xr-interaction** builds interactions.
3. **xr-reviewer** reviews the diff before each commit.
4. **xr-builder** compiles, tests and deploys to the headset.
5. **xr-performance** measures on the headset when something is slow, and before each release.

There is no general programmer agent, on purpose. A subagent starts without your conversation, so feature code is written by the main session, which can load the playbook and the project rules as skills. The agents take the work that is better done apart: deciding, reviewing with fresh eyes, running builds and measuring. `xr-interaction` is the one specialist that writes code. A new agent joins only if it beats the general-purpose agent on a real task, as [docs/TESTING.md](docs/TESTING.md) describes.

### Calling the agents

Claude decides when to hand work to an agent, and on a small task it usually does the work itself. In a first test on a small project, plain requests such as "review my changes" were answered by the main session three times out of three. That is expected: Anthropic's [guidance on multi-agent systems](https://claude.com/blog/building-multi-agent-systems-when-and-how-to-use-them) is to start with one agent and add others only for a reason, and a hand-off that is made mandatory adds cost.

Name an agent when you want what it adds: a separate context, a different model or fewer tools. For example, "use the xr-reviewer agent to review my changes". In the same test this worked every time.

If you want one fixed check, keep it to a review of the finished change, in your project's `CLAUDE.md`. It adds a full agent run to every commit:

```
- Before every commit, have the xr-reviewer agent review the changes.
```

## squad-unity

Four skills, and no subagents, for Unity 6 projects that are not XR: apps and games on mobile and desktop.

![Unity Squad skill cards: one card per skill](assets/cards/skills-hero.png)

| Skill | Scope |
|---|---|
| `unity-playbook` | Assembly boundaries, composition root, plain C# behind thin MonoBehaviours, ScriptableObjects, async, hot paths, platform code behind interfaces, testing |
| `unity-project-rules` | Safe editing of meta files, scenes, prefabs and serialized fields; the frame budget; definition of done |
| `unity-mobile` | What Android and iOS share: safe area, pause and focus, frame rate, memory, heat, touch, testing on a device |
| `unity-android` | APK or AAB, IL2CPP and ARM64, signing, Google Play requirements, Gradle and manifest, adb and logcat |

This pack is built the other way round from the XR one: the knowledge is in skills that the main session loads when a task needs them, and there are no agents. A post on the claude.dev blog, [Unhobbling agent harnesses](https://claude.dev/blog/unhobbling-agent-harnesses/), reports that a single agent using skills often did better than a fixed team of specialists. The first test of the XR pack, one run per agent on a small project, pointed the same way: the architect agent met its checklist at about three times the cost of the main session alone, while the reviewer found one more planted defect than the main session did. So the architect became a playbook, and a reviewer agent was kept at first.

The pack's own first test then removed that agent. On a small synthetic mobile project, two runs per case, with the pack against without it:

- A `unity-reviewer` agent and the main session alone both found 10 of 10 planted defects in both runs. The agent cost about 1.8 times more and took twice as long, so it was removed.
- `unity-project-rules` loaded without being named in both runs. With it, neither run edited the prefab by hand while renaming a serialized field; without it, both did. The cost was the same.
- `unity-playbook` loaded without being named in both runs. All four results compiled with the right dependency direction, and there was no clear difference in quality or cost.

The planted defects turned out to be easy to find, so this test cannot tell a better reviewer from an ordinary one. `unity-mobile` and `unity-android` have not been tested, and nothing has been tested on a real project. The method is in [docs/TESTING.md](docs/TESTING.md).

Platforms are not separate squads either. Most of a Unity codebase is the same on every platform; what differs is building, signing, running on a device and store rules, and only that part gets a skill per platform. Android is included. Skills for iOS and for desktop releases (signing, notarization, stores) are not written yet; the two general skills already apply on those platforms.

### How the skills work, in 46 seconds

[`video/skills.html`](video/skills.html) is a short explainer in English, with music and sound: what Claude sees of a skill, how a request makes one load into the same session, and what each of the four teaches. Open the file in a browser; it has a recording mode. The panels in it are illustrative examples, not recorded runs. `tools/video/export_mp4.mjs` renders it to an MP4 (the command is at the top of that file).

### The skill cards

| | | | |
|---|---|---|---|
| ![unity-playbook](assets/cards/skill-unity-playbook.gif) | ![unity-project-rules](assets/cards/skill-unity-project-rules.gif) | ![unity-mobile](assets/cards/skill-unity-mobile.gif) | ![unity-android](assets/cards/skill-unity-android.gif) |

A skill card is a different kind of card from an agent card: cut corners, an emblem instead of the mascot, and when the skill loads instead of which model runs it. The cards are generated from the skill files and `tools/cards/skill_cards.json`: `python tools/cards/make_skill_cards.py`.

### Install

```
/plugin install squad-unity@alex-squad
```

Enable it only in Unity projects. It works next to the official Unity plugin for Claude Code (`unity`) and does not repeat what that plugin covers: UI, purchases, ads, multiplayer, packages and the Unity CLI. In a Unity XR project, enable `squad-unity-xr` instead of this pack, not both, because the XR pack has its own copy of the playbook and the rules.

## Contributing

See [CONTRIBUTING.md](CONTRIBUTING.md). Changes are listed in [CHANGELOG.md](CHANGELOG.md).

## License

[MIT](LICENSE).

## Credits

Mascot sprites generated with [PixelLab](https://pixellab.ai) and finished by hand.

This is an unofficial project. It is not affiliated with Unity Technologies, Meta or Anthropic.
