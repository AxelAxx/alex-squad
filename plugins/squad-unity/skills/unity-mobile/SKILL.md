---
name: unity-mobile
description: What Unity apps and games on Android and iOS have in common - safe area and cutouts, touch input, pause and focus lifecycle, frame rate, memory warnings, thermal throttling, texture compression and testing on a device. Use when writing or reviewing code or settings for a Unity project that targets phones or tablets.
---

# Unity on phones and tablets

This skill covers what Android and iOS share. Building, signing and store rules differ by platform and live in their own skills (`unity-android`). Architecture and file safety are in `unity-playbook` and `unity-project-rules`. For UI frameworks, in-app purchases, ads, notifications and localization, use the official Unity plugin's skills when it is installed.

Check the project's Unity version before relying on a detail here. The API behaviour below was read in the Unity 6.0 documentation, listed at the end; the advice built on it (when to save, what to test) is practice, not a quotation.

## 1. Screen: safe area and cutouts
- `Screen.safeArea` is a `Rect` in pixels, with its origin at the bottom left, that excludes notches and rounded corners. `Screen.cutouts` lists the areas that display nothing.
- Fit the interactive UI to the safe area; let backgrounds fill the whole screen.
- UI Toolkit measures from the top left, so flip the Y axis when converting the rectangle.
- The safe area changes with orientation and on foldables. Apply it again when the resolution or orientation changes, not once at start-up.

## 2. Lifecycle: pause and focus
- `OnApplicationPause(true)` arrives when the app goes to the background; `OnApplicationFocus(false)` when it loses focus without pausing.
- On Android, opening the on-screen keyboard sends `OnApplicationFocus(false)`. Do not pause the game or mute audio on focus loss alone.
- Save on pause. This is practice, not a rule from the Unity pages listed below: a phone's operating system can end a backgrounded app without telling it, so do not count on `OnApplicationQuit` running.
- On resume, expect that time has passed: refresh timers, network sessions and anything that depends on the clock.

## 3. Frame rate and battery
- When `Application.targetFrameRate` is left at its default of -1 and `QualitySettings.vSyncCount` is 0, Android and iOS render at 30 fps. Set the target frame rate on purpose at start-up, and lower it on screens that do not need it, such as menus.
- The frame budget follows from that choice (`unity-project-rules`, section 3).

## 4. Memory
- Phones end apps that use too much memory, without an exception to catch. Subscribe to `Application.lowMemory` (raised on Android and iOS while the app is in the foreground) and release caches there.
- Texture and audio import settings decide most of the memory. Check them before optimizing code.
- ASTC is the recommended texture format on both platforms. On Android it needs a GPU with OpenGL ES 3.1 or Vulkan; ETC2 is the fallback.

## 5. Heat
- A phone that heats up lowers its CPU and GPU speed, so a scene that holds its frame rate for one minute can miss it after ten. Test long sessions.
- The Adaptive Performance package reports the thermal state and whether the bottleneck is the CPU, the GPU or the target frame rate, and can scale LOD, resolution and frame rate. It works through device providers, so check which providers the project's package version has for its target devices before designing around it.

## 6. Touch input
- Use the input stack the project already has. With the Input System package, `Touchscreen.current` is the raw device and the `EnhancedTouch` API is the higher-level one; it does nothing until `EnhancedTouchSupport.Enable()` is called.
- Size touch targets for a finger and keep them out of the screen edges that the operating system uses for its own gestures.

## 7. Testing
- The Device Simulator (in the Editor) shows the screen shape, the safe area and rotation, with single-finger touch. It does not simulate performance, rendering limits, native plug-ins or platform defines such as `UNITY_IOS`.
- For performance, make a development build with Autoconnect Profiler and profile on the device. Pick the lowest device the project supports, not the newest one.
- Say which of the two you used when you report a result.

## Sources
- Safe area and cutouts: https://docs.unity.com/en-us/engine/6000.0/script-reference/unityengine/screen/safearea
- Pause and focus: https://docs.unity.com/en-us/engine/6000.0/script-reference/unityengine/monobehaviour/onapplicationfocus
- Target frame rate: https://docs.unity.com/en-us/engine/6000.0/script-reference/unityengine/application/targetframerate
- Low memory: https://docs.unity.com/en-us/engine/6000.0/script-reference/unityengine/application/lowmemory
- Texture formats by platform: https://docs.unity.com/en-us/engine/6000.0/manual/materials-and-shaders/textures/textures-getting-started/texture-compression-formats/texture-choose-format-by-platform
- Adaptive Performance: https://docs.unity3d.com/Packages/com.unity.adaptiveperformance@5.1/manual/user-guide.html
- Touch: https://docs.unity3d.com/Packages/com.unity.inputsystem@1.14/manual/Touch.html
- Device Simulator: https://docs.unity.com/en-us/engine/6000.0/manual/platform-specific/cross-platform-features/device-simulator/introduction
- Profiling on a device: https://docs.unity.com/en-us/engine/6000.0/manual/analysis/profiler/profiling-applications/profiling-target-device
