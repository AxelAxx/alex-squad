---
name: unity-senior-playbook
description: Senior Unity XR architecture playbook - module boundaries with assembly definitions, composition root and dependency injection, plain C# logic behind thin MonoBehaviours, ScriptableObject config and event channels, async with cancellation, hot-path rules, XR platform layer choice and testing. Use when designing, implementing or reviewing Unity XR code.
---

# Unity XR senior playbook

This playbook describes how a senior Unity XR codebase is structured. It complements `unity-xr-project-rules` (file safety, frame budget, mixed reality rules and defaults for location-based installations); read both. When this playbook and a project's CLAUDE.md disagree, the project's CLAUDE.md wins: report the difference instead of silently overriding it.

## 1. Module boundaries with assembly definitions

Assembly definitions are boundaries that the compiler enforces. Their main value is that a module cannot reach into code it does not reference, which keeps the architecture honest. Faster compile times are a side effect.

Layout per feature module:

```text
Assets/_Project/
  Core/                         plain C#, no UnityEngine where practical
    Acme.Core.Runtime.asmdef
  Features/
    Interaction/
      Runtime/                  Acme.Interaction.Runtime.asmdef
      Editor/                   Acme.Interaction.Editor.asmdef      (Editor platform only)
      Tests/EditMode/           Acme.Interaction.Tests.EditMode.asmdef
      Tests/PlayMode/           Acme.Interaction.Tests.PlayMode.asmdef
  App/                          composition root, scenes, bootstrap
    Acme.App.Runtime.asmdef
```

Rules:
- Dependencies point one way: `App -> Features -> Core`. A feature never references `App`, and `Core` references no feature.
- Features talk to each other through interfaces declared in `Core` or through event channels, not by referencing each other's assemblies. If two features need each other directly, the boundary is in the wrong place.
- Set `autoReferenced` to false on feature assemblies so nothing depends on them by accident.
- Use `noEngineReferences: true` on `Core` when its logic needs no UnityEngine types. That guarantees it runs in fast EditMode tests.
- Size the modularity to the project. A prototype needs `Core`, one `Runtime` and one test assembly. A long-lived product gets one assembly per feature. Dozens of tiny assemblies for a small project is over-engineering; say which case the project is.

Runtime asmdef example:

```json
{
  "name": "Acme.Interaction.Runtime",
  "rootNamespace": "Acme.Interaction",
  "references": ["Acme.Core.Runtime", "VContainer"],
  "autoReferenced": false,
  "noEngineReferences": false
}
```

EditMode test asmdef example:

```json
{
  "name": "Acme.Interaction.Tests.EditMode",
  "references": ["Acme.Interaction.Runtime", "Acme.Core.Runtime", "UnityEngine.TestRunner", "UnityEditor.TestRunner"],
  "includePlatforms": ["Editor"],
  "overrideReferences": true,
  "precompiledReferences": ["nunit.framework.dll"],
  "defineConstraints": ["UNITY_INCLUDE_TESTS"],
  "autoReferenced": false
}
```

## 2. Composition root and dependency injection

Every dependency is created and wired in one place, the composition root, never discovered at runtime with `FindObjectOfType`, singletons or service locators.

- New projects: VContainer or Reflex. Zenject and Extenject have had no main release in years; keep them only in projects that already use them.
- A small project can use a hand-written composition root (one bootstrap MonoBehaviour that builds the object graph). Choose a container only when the graph or the number of scenes justifies it.
- Plain C# classes receive dependencies through their constructor. MonoBehaviours cannot, so they receive them through an `[Inject]` method or are registered as components.
- One project-wide scope for services that live for the whole session, and one scope per scene for scene services.

VContainer example:

```csharp
using UnityEngine;
using VContainer;
using VContainer.Unity;

public sealed class GameLifetimeScope : LifetimeScope
{
    [SerializeField] private InteractionConfig _interactionConfig;

    protected override void Configure(IContainerBuilder builder)
    {
        builder.RegisterInstance(_interactionConfig);
        builder.Register<IScoreService, ScoreService>(Lifetime.Singleton);
        builder.RegisterComponentInHierarchy<ScoreView>();
        builder.RegisterEntryPoint<GameFlow>();
    }
}

// Entry points replace Update-driven god objects: VContainer calls Start and Tick.
public sealed class GameFlow : IStartable, ITickable
{
    private readonly IScoreService _score;

    public GameFlow(IScoreService score) => _score = score;

    public void Start() => _score.Reset();

    public void Tick() { }
}
```

## 3. Plain C# core, thin MonoBehaviours

Game rules live in plain C# classes that do not know about scenes or frames. MonoBehaviours are adapters: they read input, forward it to the model, and render the model's state. This is the Humble Object pattern, and it is what makes most logic testable in EditMode.

```csharp
using System;

public sealed class Health
{
    public event Action<int> Changed;

    public int Max { get; }
    public int Current { get; private set; }

    public Health(int max)
    {
        if (max <= 0) throw new ArgumentOutOfRangeException(nameof(max));
        Max = max;
        Current = max;
    }

    public void Damage(int amount)
    {
        if (amount < 0) throw new ArgumentOutOfRangeException(nameof(amount));
        Current = Math.Max(0, Current - amount);
        Changed?.Invoke(Current);
    }
}
```

```csharp
using UnityEngine;
using VContainer;

public sealed class HealthView : MonoBehaviour
{
    [SerializeField] private Renderer _bar;
    private Health _health;

    [Inject]
    public void Construct(Health health)
    {
        _health = health;
        _health.Changed += OnChanged;
    }

    private void OnDestroy()
    {
        if (_health != null) _health.Changed -= OnChanged;
    }

    private void OnChanged(int current) =>
        _bar.transform.localScale = new Vector3((float)current / _health.Max, 1f, 1f);
}
```

## 4. ScriptableObjects

Use ScriptableObjects for three things:
- **Configuration**: tuning values and profiles (interaction distances, comfort settings, platform profiles) that designers edit without code changes.
- **Static data**: definitions such as item types or story beats.
- **Event channels**: decoupled messages between systems that should not reference each other.

```csharp
using System;
using UnityEngine;

[CreateAssetMenu(menuName = "Events/Void Event Channel")]
public sealed class VoidEventChannel : ScriptableObject
{
    private event Action Raised;

    public void Raise() => Raised?.Invoke();
    public void Subscribe(Action listener) => Raised += listener;
    public void Unsubscribe(Action listener) => Raised -= listener;
}
```

Pitfalls:
- Runtime state written into a ScriptableObject persists between Play sessions in the Editor and behaves differently in builds. Keep runtime state in plain C# objects, or reset it explicitly.
- Every subscriber must unsubscribe in `OnDisable` or `OnDestroy`.
- Event channels hide the call graph. Use them across module boundaries, not inside one module where a direct call is clearer.

## 5. Async with cancellation

- Small, local async flows: `Awaitable` (Unity 6). Application-wide async infrastructure, fine control of PlayerLoop timing or leak tracking: UniTask. Do not mix both styles inside one module.
- Every async operation receives a `CancellationToken`. MonoBehaviours pass `destroyCancellationToken`.
- An `Awaitable` is pooled by Unity: await it exactly once.
- `async void` only for Unity event handlers, always wrapped in try/catch so exceptions are not lost.
- Coroutines are acceptable in existing code; new code prefers `Awaitable`.

```csharp
using System;
using System.Threading;
using UnityEngine;

public sealed class TeleportFader : MonoBehaviour
{
    [SerializeField] private CanvasGroup _group;

    public async Awaitable FadeAsync(float target, float seconds, CancellationToken ct)
    {
        float start = _group.alpha;
        for (float t = 0f; t < seconds; t += Time.deltaTime)
        {
            _group.alpha = Mathf.Lerp(start, target, t / seconds);
            await Awaitable.NextFrameAsync(ct);
        }
        _group.alpha = target;
    }

    public async void OnTeleportRequested()
    {
        try
        {
            await FadeAsync(1f, 0.15f, destroyCancellationToken);
        }
        catch (OperationCanceledException)
        {
            // Expected when the object is destroyed mid-fade.
        }
        catch (Exception e)
        {
            Debug.LogException(e, this);
        }
    }
}
```

## 6. Hot paths (Update, LateUpdate, FixedUpdate)

- Zero managed allocations per frame in steady state: no LINQ, string concatenation, closures, boxing or `new` collections.
- No `Find`, `FindObjectOfType`, `GetComponent` or `Camera.main` per frame: cache references at construction time.
- Pool everything that is spawned repeatedly with `UnityEngine.Pool.ObjectPool<T>`.
- Prefer one manager ticking many plain objects over many MonoBehaviours with their own `Update`.
- Budgets come from `unity-xr-project-rules`: 13.9 ms at 72 Hz, 11.1 ms at 90 Hz, measured on the headset.

```csharp
using UnityEngine;
using UnityEngine.Pool;

public sealed class ProjectileSpawner : MonoBehaviour
{
    [SerializeField] private Projectile _prefab;
    private ObjectPool<Projectile> _pool;

    private void Awake()
    {
        _pool = new ObjectPool<Projectile>(
            createFunc: () => Instantiate(_prefab),
            actionOnGet: p => p.gameObject.SetActive(true),
            actionOnRelease: p => p.gameObject.SetActive(false),
            actionOnDestroy: p => Destroy(p.gameObject),
            collectionCheck: false,
            defaultCapacity: 32,
            maxSize: 128);
    }

    public Projectile Spawn() => _pool.Get();
    public void Despawn(Projectile p) => _pool.Release(p);
}
```

## 7. XR platform layer

Decide this explicitly per project and record it in an ADR. The Oculus XR plug-in is deprecated; OpenXR is the base.

| Situation | Choice |
|---|---|
| Quest only, wants every Meta feature | OpenXR + Unity OpenXR: Meta, Meta XR Core SDK, Interaction SDK with the OVR backend (set up with Quick Actions) |
| Quest and PICO, or other OpenXR headsets | OpenXR, Interaction SDK Essentials with Unity XR Hands, or XR Interaction Toolkit |
| Mixed reality for location-based entertainment | OpenXR with vendor features enabled behind interfaces, plus the LBE defaults in `unity-xr-project-rules` |

Hide vendor-specific APIs behind interfaces in `Core` (for example `IHandTracking`, `IPassthrough`), implemented in a platform assembly, so a second headset is a new implementation and not a rewrite.

## 8. Testing

- EditMode: all plain C# logic. Fast, run on every change.
- PlayMode: only behaviour that depends on the PlayerLoop, scene loading or component lifecycle.
- On device: frame time, thermal behaviour and input. The Editor is not evidence for device performance.
- Test names state the behaviour: `Damage_NeverGoesBelowZero`.
- A bug fix comes with the test that reproduces the bug.

```csharp
using NUnit.Framework;

public sealed class HealthTests
{
    [Test]
    public void Damage_NeverGoesBelowZero()
    {
        var health = new Health(max: 10);
        health.Damage(15);
        Assert.AreEqual(0, health.Current);
    }
}
```

## 9. Errors and logging

- Fail fast on programmer errors: validate arguments and serialized references at construction (`OnValidate` in the Editor, exceptions or `Debug.Assert` at runtime).
- Never swallow exceptions silently. Catch only what you can handle, log the rest with context (`Debug.LogException(e, this)`).
- Tag log lines by module (`[Interaction]`) so logcat can filter them. Never log per frame.

## 10. ADR template

```markdown
# ADR-NNN: <decision title>
Date: YYYY-MM-DD · Status: proposed | accepted | superseded by ADR-MMM

## Context
What forces this decision: constraints, target headsets, team size, deadlines.

## Decision
What we will do, in one or two sentences.

## Alternatives considered
Each option with why it was not chosen.

## Consequences
What becomes easier, what becomes harder, and what we must now watch.
```
