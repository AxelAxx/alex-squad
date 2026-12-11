# squad-unity

A Claude Code plugin for general Unity 6 development (apps and games that are not XR), on mobile and desktop. It is built from skills that the main session loads when a task needs them, plus one subagent.

| Skill | Scope |
|---|---|
| `unity-playbook` | Assembly boundaries, composition root, plain C# behind thin MonoBehaviours, ScriptableObjects, async, hot paths, platform code behind interfaces, testing, ADR template |
| `unity-project-rules` | Safe editing of meta files, scenes, prefabs and serialized fields; the frame budget; definition of done |
| `unity-mobile` | What Android and iOS share: safe area, pause and focus, frame rate, memory, heat, touch, testing on a device |
| `unity-android` | APK or AAB, IL2CPP and ARM64, signing, Google Play requirements, Gradle and manifest, adb and logcat |

| Agent | Role | Model / effort | Writes code |
|---|---|---|---|
| unity-reviewer | One review of a finished change, before it is committed | opus / medium | No |

There is no architect, builder or performance agent. The main session designs, builds and measures with the skills above; a separate agent is added only when a test shows it beats the main session alone. Platform knowledge is split only where the platforms really differ: building, signing, running and store rules. Skills for iOS and for desktop releases are not included yet.

## Install

```
/plugin marketplace add AxelAxx/alex-squad
/plugin install squad-unity@alex-squad
```

Enable it only in Unity projects. It works next to the official Unity plugin for Claude Code (`unity`), which covers UI, purchases, ads, multiplayer, packages and the Unity CLI; this pack does not repeat those.

In a Unity XR project, enable `squad-unity-xr` instead of this pack, not both: the XR pack has its own copy of the playbook and the rules, and two copies would compete.

See the [repository README](../../README.md) and the [testing method](../../docs/TESTING.md).

## License

MIT. See [LICENSE](../../LICENSE).
