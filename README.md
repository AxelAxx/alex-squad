# alex-squad

My agent squads for Claude Code, packaged as a plugin marketplace.

![XR Squad starter pack: one card per agent](assets/cards/hero.png)

## squad-unity-xr

Five subagents for Unity 6 XR projects (Quest and PICO), plus a senior Unity XR playbook.

| Agent | Role | Model / effort | Writes code |
|---|---|---|---|
| xr-architect | Module boundaries, DI, platform layer, ADRs | opus / high | No |
| xr-reviewer | Review before every commit | opus / medium | No |
| xr-performance | Frame-time diagnosis on device | opus / high | No |
| xr-interaction | XR interactions and comfort | sonnet / medium | Yes |
| xr-builder | Compile, test, build APK, deploy, logcat | sonnet / low | No (runs commands) |

All five share one mascot: a lilac cube wearing a VR headset. Each agent is told apart by what it wears on its head. Sprites live in `assets/squad/`.

![The squad: work loops on top, sleep loops below](assets/squad/final/preview-escuadra.gif)

### The cards

| | | | | |
|---|---|---|---|---|
| ![xr-architect](assets/cards/card-xr-architect.gif) | ![xr-interaction](assets/cards/card-xr-interaction.gif) | ![xr-reviewer](assets/cards/card-xr-reviewer.gif) | ![xr-builder](assets/cards/card-xr-builder.gif) | ![xr-performance](assets/cards/card-xr-performance.gif) |

The cards are generated from the agent files, this README and the sprite manifest: `python tools/cards/make_cards.py`.

### Install

```
/plugin marketplace add <github-user>/alex-squad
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

## Contributing

See [CONTRIBUTING.md](CONTRIBUTING.md). Changes are listed in [CHANGELOG.md](CHANGELOG.md).

## License

[MIT](LICENSE).

## Credits

Mascot sprites generated with [PixelLab](https://pixellab.ai) and finished by hand.

This is an unofficial project. It is not affiliated with Unity Technologies, Meta or Anthropic.
