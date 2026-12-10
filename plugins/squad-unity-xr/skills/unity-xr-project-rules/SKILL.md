---
name: "unity-xr-project-rules"
description: "Rules for safely editing Unity XR/MR projects (meta files, scenes, serialization, asmdefs) and the mobile XR performance budget, plus defaults for location-based installations; use whenever writing or changing C# in a Unity XR repo."
---

# Unity XR project rules

Context: Unity 6 + URP on standalone headsets such as PICO 4 Ultra Enterprise and Quest 3 (Snapdragon XR2 Gen 2), VR or passthrough MR, 72/90 Hz.

Sections 1 to 5 apply to every Unity XR project. The last part holds defaults for location-based entertainment (LBE) and applies only to that kind of project. When a project's CLAUDE.md or ADRs disagree with anything here, they win: report the difference instead of silently overriding it.

## 1. Files you must not break
- Never create, edit or delete `.meta` files (they hold GUIDs; breaking them silently breaks references). Unity generates them.
- Never touch `Library/`, `Temp/`, `Logs/`, `UserSettings/`, `obj/`, `Builds/`.
- Do not edit `.unity`, `.prefab` or `.asset` YAML by hand. Write an editor script (under `Editor/`) that makes the change, and tell the user to run it.
- Do not change `ProjectSettings/` or `Packages/packages-lock.json` silently: say what and why.
- Move/rename scripts with `git mv` of both the `.cs` and its `.meta`. File name = class name for MonoBehaviours/ScriptableObjects.

## 2. Code structure
- One `.asmdef` per module: `Runtime`, `Editor`, `Tests/EditMode`, `Tests/PlayMode`. When adding a script, state which assembly it belongs to and add references explicitly.
- `UnityEditor` only inside `Editor/` folders or `#if UNITY_EDITOR`.
- `[SerializeField] private` fields; `[FormerlySerializedAs("old")]` when renaming; never change the type of a serialized field without migration.
- Do not use `?.` / `??` on UnityEngine.Object (overloaded null). Cache `Camera.main`.
- Prefer interfaces + ScriptableObject config over singletons; keep logic testable outside MonoBehaviours.
- Log with clear tags for logcat; never spam logs per frame.

## 3. Mobile XR performance budget
- 90 Hz = 11.1 ms, 72 Hz = 13.9 ms per frame for everything. Measure on the headset, never trust the Editor.
- No allocations in `Update`; no `Find`/`GetComponent`/LINQ per frame; pool spawned objects.
- Draw calls: static batching / SRP Batcher / GPU instancing; LODs; texture atlases; ASTC.
- Avoid overdraw: few transparent layers, small particles, no full-screen post-processing.
- Static content: bake lighting and shadows (lightmaps). Dynamic characters on real floors: blob shadow on a shadow-catcher plane.
- Crowds and complex simulations: Vertex Animation Textures (VAT) or instanced GPU skinning; drive VAT frames from the shared clock in multiplayer.
- Single Pass Instanced (multiview); foveated rendering on.
- Long sessions: watch thermal throttling, battery and memory growth (soak tests).

## 4. Mixed reality specifics
- Passthrough (video see-through) is the background: camera clear colour with alpha 0. In MR you only render virtual elements; passthrough itself still costs GPU.
- Occlusion with real objects: real-time depth for close dynamic things; depth-only meshes (invisible geometry) where the static surroundings are known in advance.
- Anchors: spatial anchors for content; shared spatial anchors or a calibration marker for colocation.
- Prefer OpenXR (vendor features enabled) to avoid lock-in to one headset vendor.

## 5. Definition of done
Compiles with 0 errors, tests pass, no new per-frame allocations, verified on a headset (FPS and logcat clean), and a one-line summary of what changed and any risk.

## Defaults for location-based entertainment (LBE)

Apply this part only when the project is a venue installation: a fixed site, an operator, a local network, and experiences that must run 8 hours a day with real guests. For any other project, such as a consumer app or an online multiplayer game, the networking stack and the operations model are architecture decisions: follow the project's ADRs, or raise them as open decisions instead of applying these defaults.

### Networking conventions
- Shared network core as a versioned UPM package: session, clock sync, story events, reconnection, operator controls. Variable parts behind interfaces, e.g. `IPositionSource` with `CoasterTrackSource` and `RoomColocationSource`, chosen by a ScriptableObject profile.
- Default stack: Netcode for GameObjects on a local server/host, server-authoritative, LAN only. Simple broadcast signals (train position, operator cues) may use lightweight custom UDP. Photon only for internet/cross-site needs.
- Events carry a timestamp from the shared clock so all headsets fire them together; late joiners receive the current scene and offset.
- Coaster content is driven by track position (distance along a spline), not by elapsed time; correct drift at known points (lift hills, station).

### Mixed reality in a venue
- Occlusion: build the depth-only meshes from the venue's digital twin, and use art direction that hides edges (smoke, particles, distance).
- Colocation: relocalize when entering each room.

### Operations-minded code
- Kiosk-safe: no system UI dependencies, auto-recover on tracking loss or reconnect, one-button operator flow.
- Feature flags/config over rebuilds when possible; versioned APKs deployed by MDM.
