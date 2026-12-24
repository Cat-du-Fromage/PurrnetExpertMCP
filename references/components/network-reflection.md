# NetworkReflection, NetworkBones, NetworkOwnershipToggle, NetworkServerToggle, NetworkLOD

Official: `plug-n-play-components/network-reflection-auto-sync.md`, `network-bones.md`, `network-ownership-toggle.md`.

## NetworkReflection
- Automatically syncs selected properties/fields **and reflected RPC methods** (`NetworkReflection.Methods.cs`, `[ReflectionRPCTarget]`, `ReflectedMethod`) on another component (including built-in Unity components). Defaults to `_ownerAuth = true`.
- Uses a version-controlled reflection cache configured at Project Settings → Multiplayer → PurrNet → **Reflection Cache Path**, rebuildable via **Tools → PurrNet → Misc → Rebuild Network Reflection Cache**.
- Good for simple state/method mirroring, **not** a license to sync every property every frame. Audit generated bandwidth, serialization support, lifecycle, and authority; avoid for sensitive, high-frequency, or predicted simulation state.

## NetworkBones
- Syncs skeletal/bone hierarchies instead of writing per-bone RPCs. Verify bone count and update rate in the installed package; profile bandwidth as bone count grows.

## NetworkOwnershipToggle & NetworkServerToggle
- Use `NetworkOwnershipToggle` for owner-gated local scripts/cameras/input and `NetworkServerToggle` for `isServer`-gated GameObjects/Behaviours on spawn. Verify host, ownership transfer, spawn/despawn, dedicated server, and reconnect semantics; never treat client toggling as security.

## NetworkLOD
- Throttles per-observer send rates by distance via `NetworkLODProfile` and `ILODScheduler` without removing observers or changing visibility. Inspect `NetworkLOD.cs` in the installed package before tuning profiles.
