# Authentication, refusal, and trust

**Official sources**: `systems-and-modules/network-manager/authentication.md`, `network-manager/connection-and-player-events.md`.

## Non-negotiable rules
- An unauthenticated `Connection` **is not a `PlayerID`**. Never send player-scoped objects, RPCs, or broadcasts before authentication completes, and do not initialize gameplay sessions inside transport connection callbacks.
- For custom authentication, inherit `AuthenticationBehaviour<T>` (`GetClientPayload()` returning `Task<AuthenticationRequest<T>>`, `ValidateClientPayload(Connection conn, T payload)` returning `Task<AuthenticationResponse>`, `UnAuthenticateClient(Connection conn)`) and declare `[RegisterNetworkType(typeof(AuthenticationRequest<Payload>))]` in the same assembly as the payload.
- Validate payloads **server-side**: token expiration, signature, audience, replay/single-use, and rate limits. Never ship server secrets in the Unity client.
- For structured denial reasons, inherit `AuthenticationBehaviour<TRequest, TDenial>` (`AuthenticationResponse<TDenial>.Accept(...)` / `.Deny(reason)`, `OnDeniedByServer(DenialKind kind, TDenial? reason)`) and listen to `NetworkManager.onAuthenticationDenied(Connection, DenialKind, ByteData?)`. Ensure `TDenial` is serializable and handle timeouts/ACKs cleanly.
- Distinguish authentication denial from post-auth server kicks via `ClientDisconnectInfo.wasKicked` on `NetworkManager.onClientDisconnected` (`v1.26.0+`).
- Authentication does not replace per-action authorization on RPCs, spawns, movement, or inventory. Protect reconnection cookies and identity persistence (and note `HostMigrationRules.sharePlayerCookiesWithPeers` when using Host Migration).
- Tie lobby/session state to `onPlayerJoined` **after** authentication, not `onClientConnectionState`.

## Adversarial tests
Missing/invalid/expired token, forged client payload, pre-auth gameplay RPC attempts, duplicate account login, mid-handshake disconnect, server kick (`wasKicked`), and re-authentication.
