---
name: unity-android
description: Build, sign, install and debug a Unity app or game on Android - APK or AAB, IL2CPP and ARM64, Gradle templates and the manifest, permissions, the keystore, Google Play requirements, adb and logcat. Use when building for Android, preparing a Google Play release or reading logs from an Android device.
---

# Unity on Android: build, sign, run, release

This skill covers what is specific to Android. What Android shares with iOS (safe area, lifecycle, memory, heat) is in `unity-mobile`. For the build and test commands themselves, use the Unity CLI (`unity build`, `unity test`) and the official Unity plugin's `unity-cli` skill when they are installed; this skill says what to build and what to check, not every flag.

Check the project's Unity version before relying on a number here: the facts below were read in the Unity 6.0 documentation, listed at the end, and store rules change every year.

## 1. Read the project first
`ProjectSettings/ProjectVersion.txt` (Editor version), the Android Player settings (scripting backend, target architectures, minimum and target API level, application entry point), the Build Profiles, and whether custom Gradle templates exist under `Assets/Plugins/Android/`.

## 2. What to build
| Purpose | Output | Notes |
|---|---|---|
| Testing on a device | APK, development build | Installs with adb. Debug signing is enough. |
| Google Play | AAB (Android App Bundle) | Enable "Build App Bundle (Google Play)" in the Android build profile. Release build, signed with the upload key. |

- Google Play requires 64-bit. In Unity, ARM64 can only be selected with the IL2CPP scripting backend, so a Play release is IL2CPP with ARM64.
- Size limits on Google Play: an APK under 100 MB; for an AAB, the base module under 200 MB. Larger content goes into asset packs (Play Asset Delivery). Check the size before uploading.
- With Auto Graphics API on, Unity tries Vulkan and falls back to OpenGL ES 3.x.
- A development build is for testing only. Uploading one to a store, or handing one to players, is the user's decision and usually a mistake.

With the Unity CLI, an Android build needs a Build Profile (`unity build --profile <name> --output <path>`, Unity 6 or later) or the project's own build method (`--target Android --execute-method <Class.Method>`); `--android-export-type apk|aab` chooses the output. `unity build --list-profiles` shows the profiles the project has. If the project has neither a profile nor a build method, say so instead of adding one unasked. Judge the result from the CLI's exit code and result document, or from the build log when using the Editor in batch mode directly.

## 3. Signing
- Unity signs with a debug key by default. A build signed that way cannot be published.
- A release needs the project's keystore and key alias. Unity does not store the passwords, and neither should the repository: do not write a keystore, a password or a base64 copy of either into a file, a commit or a command you echo. Ask the user to supply them, or to run the signed build themselves.
- In CI, when the keystore is passed with `--android-keystore-base64`, the Unity CLI reads the passwords from `UNITY_ANDROID_KEYSTORE_PASSWORD` and `UNITY_ANDROID_KEY_ALIAS_PASSWORD`. That keeps them out of the command you type and out of CI logs; the CLI still passes them to the Editor process as arguments, so they are visible in the process list of the build machine.
- Losing the keystore, or leaking it, cannot be undone from the project. Treat every operation on it as the user's.

## 4. API levels and Google Play rules
- Google Play raises the required target API level every year, and new Android versions need a recent enough Unity patch release (for example, API 36 needs Unity 6000.0.46f1 or later, and 16 KB page-size support needs 6000.0.38f1 or later). Before a release, read the live requirement at https://developer.android.com/google/play/requirements/target-sdk and compare it with the project's target API level and Editor version. Report a mismatch instead of raising the level silently: it can change runtime behaviour.
- Unity 6.0 supports Android 6.0 (API 23) as the minimum.

## 5. Gradle, manifest and permissions
- Unity generates a Gradle project on every build. Edits to the generated project are lost; change it through Gradle templates (enabled one by one in Player Settings, Publishing Settings) or through an `IPostGenerateGradleAndroidProject` callback in an Editor assembly.
- The final manifest is merged by Gradle from Unity's library and launcher manifests and from every plug-in's manifest. When a permission or activity appears that nobody added, look at the plug-ins.
- Unity adds some permissions on its own from the APIs the code uses (network, camera, microphone). Review the merged manifest before a store release.
- A dangerous permission must be declared in the manifest and then requested at runtime with `UnityEngine.Android.Permission.RequestUserPermission`, which returns at once and reports through callbacks (granted, denied, denied and do not ask again). Ask at the moment the feature is used and handle the refusal.
- The application entry point is Activity or GameActivity. Plug-ins and custom Java or Kotlin code depend on it, so it is a project decision: do not switch it as a side effect of another change.

## 6. Run on a device
Unity does not support Android emulators; use a real device with USB debugging on.

```bash
adb devices -l
adb -s $SERIAL install -r Builds/app.apk
adb -s $SERIAL shell am force-stop $PKG
adb -s $SERIAL shell monkey -p $PKG -c android.intent.category.LAUNCHER 1   # launch without knowing the activity
```

Ask before uninstalling an app or clearing its data: that deletes the player's saved state on that device.

## 7. Logs and crashes
```bash
adb logcat -c
adb logcat -v time Unity:V AndroidRuntime:E CRASH:V DEBUG:V '*:S'
adb logcat --pid=$(adb shell pidof -s $PKG)
```
Logcat is long. Read it filtered, and report only the exceptions and the first error of each kind, with the lines just before them. A native crash shows as a `DEBUG` or `CRASH` block with a backtrace; symbols from the same build are needed to read it.

For frame time on the device, make a development build with Autoconnect Profiler and connect the Unity Profiler.

## 8. Report back
What was built (output type, path and size), how it was signed, the device it ran on, and the first error of each kind from the logs. Say which checks were not done, such as the Play requirements or a run on a low-end device.

## Sources
- Build process, APK and AAB: https://docs.unity.com/en-us/engine/6000.0/manual/platform-specific/android/building-and-delivering/build-process
- Google Play delivery and size limits: https://docs.unity.com/en-us/engine/6000.0/manual/platform-specific/android/building-and-delivering/distribution/google-play
- Player settings (backend, architectures, graphics APIs): https://docs.unity.com/en-us/engine/6000.0/manual/platform-specific/android/getting-started/class-player-settings
- Requirements and compatibility: https://docs.unity.com/en-us/engine/6000.0/manual/platform-specific/android/introducing/requirements-and-compatibility
- Gradle templates: https://docs.unity.com/en-us/engine/6000.0/manual/platform-specific/android/building-and-delivering/gradle-templates
- Manifest: https://docs.unity.com/en-us/engine/6000.0/manual/platform-specific/android/introducing/manifest
- Application entry point: https://docs.unity.com/en-us/engine/6000.0/manual/platform-specific/android/developing/application-entries/set
- Runtime permissions: https://docs.unity.com/en-us/engine/6000.0/script-reference/unityengine/android/permission/requestuserpermission
- Debugging on a device: https://docs.unity.com/en-us/engine/6000.0/manual/platform-specific/android/developing/testing-and-debugging/debugging-on-an-android-device
- Google Play target API level: https://developer.android.com/google/play/requirements/target-sdk
