# Classic Network Modules

**Official sources**: `systems-and-modules/network-modules/README.md`, `common-pitfalls.md`, `owner-only.md`, `sync-types/README.md`.

- Modules must be **fields or properties of a `NetworkIdentity`/`NetworkBehaviour`** (or statically nested inside another `NetworkModule`); never store modules in arrays or `List<SyncVar<T>>`, and never create undeclared dynamic modules at runtime.
- Initialize or configure modules in their field initializer, constructor, or `OnInitializeModules()` before network IDs are assigned and initial state is sent. Never reassign a module reference after spawn.
- Nesting modules into acyclic trees is supported; circular references (`A -> B -> A`) are forbidden. Use `public` or `[SerializeField]` for Inspector visibility depending on module type.
- Review `NetworkModule` lifecycle callbacks (`OnSpawned`, `OnOwnerChanged`, `OnDespawned`) and unsubscribe events cleanly; do not assume identical signatures to `NetworkBehaviour`.
- **Owner-only custom modules**: override **`public override bool ownerOnly => true;`** on your `NetworkModule` subclass (or pass `ownerOnly: true` to built-in Sync Types). `ownerOnly` is fixed for the module's lifetime; changing ownership does not automatically wipe the previous owner's cached local value.
- **Do not confuse** classic `NetworkModule` with PurrDiction `PredictedModule<TState>`, which supports dynamic modules reconciled across rollback history and enforces static roster ordering.

## Tests
Nested module trees, `public override bool ownerOnly => true;`, host vs dedicated server activation, late-join serialization, ownership transfer, pooling (`OnPoolReset`), and verifying no reassignment after spawn.
