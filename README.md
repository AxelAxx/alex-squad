# alex-squad

My agent squads for Claude Code, packaged as a plugin marketplace. Each squad ships as a pack.

![XR Squad starter pack: one card per agent](assets/cards/hero.png)

## Packs

| Pack | Plugin | For | Status |
|---|---|---|---|
| **XR Squad · Unity VR Agents** | `squad-unity-xr` | Unity 6 XR on Quest and PICO | New pack added |

This first pack is for Unity. Packs for Unreal and other stacks are planned.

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

1. **xr-architect** designs and writes an ADR.
2. The main session implements; **xr-interaction** builds interactions.
3. **xr-reviewer** reviews the diff before each commit.
4. **xr-builder** compiles, tests and deploys to the headset.
5. **xr-performance** measures on the headset when something is slow, and before each release.

There is no general programmer agent, on purpose. A subagent starts without your conversation, so feature code is written by the main session, which can load the playbook and the project rules as skills. The agents take the work that is better done apart: deciding, reviewing with fresh eyes, running builds and measuring. `xr-interaction` is the one specialist that writes code. A new agent joins only if it beats the general-purpose agent on a real task, as [docs/TESTING.md](docs/TESTING.md) describes.

### Calling the agents

Claude does not always hand work to an agent on its own. In a first test on a small project, plain requests such as "review my changes" were answered by the main session three times out of three. Two things helped:

- Naming the agent in the request, as in "use the xr-reviewer agent to review my changes". This worked every time.
- Rules in the project's `CLAUDE.md`, like the ones below. The reviewer rule worked; with the interaction rule Claude asked `xr-architect` first, because the project had no interaction stack. The builder and performance rules have not been tried yet.

```
- Before every commit, have the xr-reviewer agent review the changes.
- Before adding a new system or module, ask the xr-architect agent for the design.
- For grab, poke, ray, locomotion or world-space UI work, use the xr-interaction agent.
- To compile, test, build or deploy, use the xr-builder agent.
- When frame rate drops, and before a release, use the xr-performance agent.
```

## Contributing

See [CONTRIBUTING.md](CONTRIBUTING.md). Changes are listed in [CHANGELOG.md](CHANGELOG.md).

## License

[MIT](LICENSE).

## Credits

Mascot sprites generated with [PixelLab](https://pixellab.ai) and finished by hand.

This is an unofficial project. It is not affiliated with Unity Technologies, Meta or Anthropic.
