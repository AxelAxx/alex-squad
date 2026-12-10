# squad-unity-xr

A Claude Code plugin with five subagents for Unity 6 XR projects on standalone headsets (Meta Quest and PICO), plus three skills they share: a senior Unity XR playbook, safe-editing rules for Unity XR projects, and terminal recipes for building, testing and deploying.

| Agent | Role | Writes code |
|---|---|---|
| xr-architect | Module boundaries, dependency injection, XR platform layer, ADRs | No |
| xr-reviewer | Reviews the diff before every commit | No |
| xr-performance | Diagnoses frame time on the headset | No |
| xr-interaction | Builds XR interactions and checks comfort | Yes |
| xr-builder | Compiles, runs tests, builds the APK, deploys, reads logcat | No (runs commands) |

## Install

```
/plugin marketplace add <github-user>/alex-squad
/plugin install squad-unity-xr@alex-squad
```

Enable it only in Unity projects. Some agents preload skills from the Meta VR plugin (`meta-vr`), so install that plugin too.

See the [repository README](../../README.md) for the workflow and the [testing method](../../docs/TESTING.md).

## License

MIT. See [LICENSE](../../LICENSE).
