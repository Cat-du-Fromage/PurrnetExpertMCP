# Serialization and BitPacker

**Official sources**: `systems-and-modules/bitpacker-serialization/networking-custom-classes-structs-and-types.md`, `async-serialization-packing.md`, `delta-packers.md`, `systems-and-modules/code-stripping.md`, `systems-and-modules/network-manager/network-assets.md`.

- PurrNet generates packers at compile time via its IL post-processor; check installed version, assembly references, and codegen before writing a manual packer.
- Interfaces & attributes in `PurrNet.Packing`:
  - `IPackedAuto`: opt-in automatic codegen packing (including for Broadcast structs outside `NetworkBehaviour`).
  - `IPackedSimple` (`Serialize(BitPacker)`): single-method custom packing.
  - `IPacked` (`Write(BitPacker)` / `Read(BitPacker)`): split custom write/read packing.
  - `IStandaloneSerializable`: self-serializable type whose serializer must not cascade into base/derived serializers.
  - `IAsyncPackable`: async pre-pack / post-unpack hooks returning **`ValueTask<IAsyncPackable>`** (C#-verified; see `serialization-advanced.md`).
  - **Custom static extension serializers**: static extension methods on `BitPacker` (registered via `[RegisterPackers]` / `RegisterPackersAttribute`) let you serialize third-party types without editing them; use `[PackerDependencies(typeof(...))]` to declare dependent packers and `[DontDeltaCompress]` (`DontDeltaCompressAttribute`) to opt fields/types out of delta packing.
- **`Unity.Mathematics` BitPacker (`v1.26.0+`)**: built-in Mathematics addon (`Addons/Mathematics/PackMathematicsTypes.cs`) adds efficient packers for `float2`/`float3`/`float4`, `quaternion`, and related `Unity.Mathematics` types.
- **Manual `BitPacker` & safety limits**: allocate via `using var packer = BitPackerPool.Get();` to avoid GC; read and write **in the exact same order**. PurrNet enforces **`DeserializationLimits`** (default **`16 MiB`** allocation cap) to protect against maliciously crafted lengths — still validate domain bounds and collection counts explicitly.
- Collections affect delta compression; inspect with Bandwidth Profiler and **Tools → PurrNet → Analysis → DeltaPacker Analysis**.
- **`NetworkID`, `Transform`, and `GameObject` references**: PurrNet natively packs `Transform` and `GameObject` (`PackNetworkIdentity.WriteTransform`/`WriteGameObject`) **only when on or descended from a spawned `NetworkIdentity`** (parent `NetworkID` + child path; unresolvable transforms warn and unpack to `null`). For unspawned or cross-scene references, use `NetworkID` / `GlobalNetworkID` / `SyncLazyRef<T>`; for PurrDiction state, use `PredictedObjectID` / `PredictedComponentID`.
- Verify IL2CPP/AOT stripping and generated packers in real Player builds, not only Editor.

## Tests
Binary round-trip, malformed/oversized payloads (`DeserializationLimits`), boundary values, enum/schema changes, GC allocations (`BitPackerPool`), IL2CPP builds, large collections, multi-client, and late join.
