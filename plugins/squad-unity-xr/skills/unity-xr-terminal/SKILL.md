---
name: "unity-xr-terminal"
description: "Build, test, deploy and debug Unity XR apps for PICO/Quest from the terminal (batchmode, adb, logcat) without the Unity MCP; use when compiling, building APKs or deploying to headsets."
---

# Unity XR from the terminal (no MCP)

Use this whenever you need to verify Unity C# changes, build an Android XR APK, or install/run/debug it on a PICO 4 / 4 Ultra or Quest 3 headset. Nothing here needs the Unity MCP server, so it works when none is connected.

## Golden rule
Never say a change is done until it compiles with **0 `error CS`** and the relevant tests pass. If the project has `tools/unity.sh` and `tools/device.sh`, use them; otherwise use the raw commands below.

## 0. Locate Unity
- Project version: `ProjectSettings/ProjectVersion.txt` (`m_EditorVersion`).
- Editors: `unity editors -i` (Unity CLI) or the Hub path:
  - macOS `/Applications/Unity/Hub/Editor/<ver>/Unity.app/Contents/MacOS/Unity`
  - Windows `C:\Program Files\Unity\Hub\Editor\<ver>\Editor\Unity.exe`
  - Linux `~/Unity/Hub/Editor/<ver>/Editor/Unity`
- Batchmode **cannot** open a project that is already open in the Editor. If the user has the Editor open, ask before closing it, or use a separate `git worktree` (with its own `Library/`).

## 1. Compile check
```bash
"$UNITY" -batchmode -nographics -quit -projectPath "$PWD" -buildTarget Android \
  -executeMethod CI.BuildScript.CheckCompile -logFile Logs/compile.log
grep -E "error CS[0-9]+" Logs/compile.log | sort -u   # empty = OK
```
If the project has no `CI.BuildScript`, drop `-executeMethod`: Unity compiles every script when it opens the project, so the same log check works. The exit code is not always reliable for compile errors: always parse the log. Error format: `Assets/Path/File.cs(12,34): error CS0103: ...`.

## 2. Tests
```bash
"$UNITY" -batchmode -projectPath "$PWD" -runTests -testPlatform EditMode \
  -testResults TestResults/EditMode.xml -logFile Logs/tests.log     # do NOT add -quit
```
Results are NUnit XML: read `/test-run/@failed` and each `test-case[@result='Failed']/failure/message`. Gate on the failed count, not the exit code. `-testPlatform Android` runs PlayMode tests on the connected headset (headset must be awake).

## 3. Build APK
```bash
"$UNITY" -batchmode -nographics -quit -projectPath "$PWD" -buildTarget Android \
  -executeMethod CI.BuildScript.BuildAndroid -customOut Builds/app.apk -dev -logFile Logs/build.log
```
`BuildScript` must be a static method under an `Editor/` folder and call `EditorApplication.Exit(0|1)`; `-customOut` and `-dev` are its own arguments, not Unity's. Expected settings: IL2CPP, ARM64 only, min API 29, Vulkan (OpenGLES3 fallback), Linear, ASTC, APK (not AAB) for sideload/MDM. `-dev` = Development + ConnectWithProfiler (never ship dev builds to guests). Without a build script, Unity 6 builds from a Build Profile: `-activeBuildProfile <asset> -build <path>`. If neither exists, report that the project needs a build script instead of adding one unasked.

## 4. Deploy and run (adb)
```bash
adb devices -l
adb -s $SERIAL install -r -g Builds/app.apk
adb -s $SERIAL shell am force-stop $PKG
adb -s $SERIAL shell monkey -p $PKG -c android.intent.category.LAUNCHER 1   # launch without knowing the activity
```
Wi-Fi: `adb tcpip 5555 && adb connect <ip>:5555` (or `adb pair ip:port` on Android 11+). Several headsets: loop over `adb devices` with `-s`. Production fleets use an MDM (ArborXR, ManageXR, PICO business tools), not adb.

PICO developer mode: Settings → About → tap Software Version 7× → Developer → USB Debug.

## 5. Logs and crashes
```bash
adb logcat -c
adb logcat -v time Unity:V AndroidRuntime:E CRASH:V DEBUG:V '*:S'
adb logcat --pid=$(adb shell pidof -s $PKG)
```
Editor log: macOS `~/Library/Logs/Unity/Editor.log`, Windows `%LOCALAPPDATA%\Unity\Editor\Editor.log`, Linux `~/.config/unity3d/Editor.log`. When logs are long, summarise only exceptions and the first error of each kind.

## 6. Profiling
- Build with `-dev`. USB tunnel: `adb forward tcp:34999 localabstract:Unity-$PKG` and `adb reverse tcp:34998 tcp:34999`, then connect the Unity Profiler to `127.0.0.1:34999`.
- On PICO 4, if the Profiler won't connect: try OpenGLES3 instead of Vulkan and connect by IP.
- On-device overlays: PICO Metrics Tool (FPS, CPU/GPU, temperature); Quest: OVR Metrics Tool.
- Soak test: run the experience in a loop for hours on 2+ headsets and log FPS, temperature, battery and memory.

## 7. Captures
`adb shell screenrecord --time-limit 60 /sdcard/cap.mp4 && adb pull /sdcard/cap.mp4` · `adb exec-out screencap -p > shot.png`

## Report back
Always end with: what you ran, compile result (error count), test result (passed/failed), APK path, and any device errors from logcat.
