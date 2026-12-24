# PurrNet Serialization: diagnostic path and recipes

**Docs**: [Custom types](https://purrnet.dev/docs/systems-and-modules/bitpacker-serialization/networking-custom-classes-structs-and-types), [Async](https://purrnet.dev/docs/systems-and-modules/bitpacker-serialization/async-serialization-packing), [Delta](https://purrnet.dev/docs/systems-and-modules/bitpacker-serialization/delta-packers), [SyncBigData](https://purrnet.dev/docs/systems-and-modules/network-modules/syncbigdata), [Type Hash Resolver](https://purrnet.dev/docs/tools/type-hash-resolver).

## Which mechanism to choose?

- Supported primitives, structs, classes, and `Unity.Mathematics` types (`v1.26.0+`): compile-time codegen packer.
- `IPackedAuto`: opt-in auto-packing, including Broadcast types outside `NetworkBehaviour`.
- `IStandaloneSerializable`: prevent serializer cascading into base/derived types.
- `IPackedSimple` / `IPacked`: custom manual serializer when exact wire format matters; inspect installed `Packer` / `BitPacker` signatures.
- `IAsyncPackable`: async pre-pack and post-unpack hydration (e.g., Addressables), returning **`ValueTask<IAsyncPackable>`**; mark non-networked fields `[DontPack]`.
- `SyncBigData`, `SyncFile<T>` (`SyncRawFile`, `SyncSpriteFile`, `SyncTextureFile`), `SyncAsset<T>` (`SyncTextureAsset`): rate-limited async byte/file/texture transfers; handle download progress and cancellation.

## Explicit `IAsyncPackable` flow

1. Store a stable, validated identifier (never rely on non-unique GameObject names).
2. `ValueTask<IAsyncPackable> PrepareForPackAsync()` gathers/prepares serializable data before sending.
3. Only packable fields cross the wire; `[DontPack]` fields are omitted.
4. `ValueTask<IAsyncPackable> PrepareAfterUnpackAsync()` resolves/loads local assets, handles cancellation or missing resources, and restores local references.
5. Test load failures, missing assets, platform/Addressables catalog differences, IL2CPP/AOT, and reconnects.

## Debugging type hash / "Type is not registered"

Open **Tools → PurrNet → Analysis → Type Hash Resolver**, enter the signed/unsigned decimal or `0x...` hash, and check the resolved type, assembly, and registration. Use **Tools → PurrNet → Analysis → DeltaPacker Analysis** to inspect delta-compressed payloads. Fix missing registrations via `[RegisterNetworkType]` or codegen assembly setup before falling back to reflection.

## Safety & reference constraints

Enforce max sizes, nesting limits, quotas, and timeouts on untrusted payloads. `Transform`/`GameObject` packing (`PackNetworkIdentity`) only resolves objects on or under a **spawned `NetworkIdentity`** — use `NetworkID`/`GlobalNetworkID`/`SyncLazyRef<T>` for cross-scene/unspawned references, and `PredictedObjectID`/`PredictedComponentID` in PurrDiction.

## Tests

Cold join, late join, ownership transfer, payload > MTU, truncated/corrupted input, interrupted download, Addressables release, IL2CPP build, and Bandwidth Profiler measurements.
