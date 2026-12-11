---
name: unity-project-rules
description: Rules for safely editing a Unity project (meta files, scenes and prefabs, serialized fields, assembly definitions, project settings), the frame budget and a definition of done. Use whenever writing, moving or changing C# or assets in a Unity repo, on any platform.
---

# Unity project rules

These rules apply to every Unity project, whatever it targets. When a project's CLAUDE.md or ADRs disagree with anything here, they win: report the difference instead of silently overriding it.

Find out what the project is before changing it: the Editor version in `ProjectSettings/ProjectVersion.txt`, the packages in `Packages/manifest.json`, the render pipeline, the target platforms and the existing `*.asmdef` files.

## 1. Files you must not break
- Never create, edit or delete `.meta` files by hand. They hold the GUIDs that scenes and prefabs use to find assets; a changed GUID silently breaks every reference to that asset. Unity generates them.
- Leave `Library/`, `Temp/`, `Logs/`, `UserSettings/`, `obj/` and build output folders alone: Unity owns them and regenerates them.
- Do not edit `.unity`, `.prefab` or `.asset` YAML by hand. Write an editor script (under `Editor/`) that makes the change, and tell the user which menu item to run.
- Do not change `ProjectSettings/` or `Packages/packages-lock.json` silently: say what changes and why.
- Move or rename a script with `git mv` of both the `.cs` and its `.meta`. For MonoBehaviours and ScriptableObjects the file name is the class name.

## 2. Code structure
- One `.asmdef` per module: `Runtime`, `Editor`, `Tests/EditMode`, `Tests/PlayMode`. When adding a script, state which assembly it belongs to and add references explicitly.
- `UnityEditor` only inside `Editor/` folders or `#if UNITY_EDITOR`; anything else breaks the player build.
- `[SerializeField] private` fields. Renaming one needs `[FormerlySerializedAs("old")]`, or every scene and prefab loses its value. Changing the type of a serialized field needs a migration.
- Do not use `?.` or `??` on a `UnityEngine.Object`: Unity overloads `==` for destroyed objects and those operators skip the overload.
- Cache `Camera.main` and component lookups instead of calling them every frame.
- Prefer interfaces and ScriptableObject configuration over singletons, and keep logic testable outside MonoBehaviours (see `unity-playbook`).

## 3. Frame budget
- The budget is 1000 ms divided by the target frame rate, for everything in the frame: 33.3 ms at 30 fps, 16.7 ms at 60 fps, 8.3 ms at 120 fps. Ask for the target frame rate and the lowest device the project supports if the project does not state them.
- Measure in a development build on the target device. The Editor adds its own overhead and runs on different hardware, so its numbers are not evidence.
- No managed allocations in `Update`, `LateUpdate` or `FixedUpdate` in steady state; no `Find`, `GetComponent` or LINQ per frame; pool objects that are spawned repeatedly.
- Fewer draw calls before cheaper draw calls: SRP Batcher, static batching, GPU instancing, atlases, LODs.
- Watch memory as well as time: a texture or audio import setting can cost more than any script.

## 4. Definition of done
The project compiles with 0 errors, the relevant tests pass, the change adds no per-frame allocations, it was checked on the target platform when it touches rendering, input, lifecycle or performance, and the summary says in one line what changed and any risk left.
