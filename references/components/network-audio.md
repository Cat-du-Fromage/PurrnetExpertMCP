# NetworkAudioSource

Official: `plug-n-play-components/network-audio-source.md`.

- Add `AudioSource` and `NetworkAudioSource` on the same GameObject. Inspector `_ownerAuth` defaults to **`true`** (owner-driven, or server when unowned); calling methods from a non-controller silently no-ops.
- If clips swap **at runtime** or `PlayOneShot(AudioClip, float)` uses dynamic clips, register those `AudioClip` assets in **`NetworkAssets`**. An immutable clip baked into a prefab does not require extra registration.
- Public wrappers: `Play()`, `Play(AudioClip)`, `Stop()`, `Pause()`, `UnPause()`, `PlayOneShot(AudioClip, float volumeScale = 1f)`; properties: `clip`, `volume`, `pitch`, `loop`, `mute`, `spatialBlend`, `minDistance`, `maxDistance`, `time`, `isPlaying`.
- **Sync behavior caveats**:
  - **`time` is NOT automatically sent every tick** — only explicit `time` assignments or play/late-join state sync playback position (avoid polling/writing `time` every frame).
  - Mixing reliable actions (play/stop/clip) with continuous property updates in the same tick **upgrades the batch to Reliable** — profile bandwidth when automating frequent `volume`/`pitch` changes.
- Do **not** call `NetworkAudioSource` from replayable PurrDiction `Simulate`; trigger one-shot sounds from `PredictedEvent` or verified views.
- Test late join for looping/current state, one-shots while clients observe, ownership transfer, and dynamically registered clips.
