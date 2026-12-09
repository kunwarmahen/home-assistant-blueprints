# Changelog

## 2.2.0 — 2026-12-08

### Added
- `music_blueprint_finished` event, sent when the music has finished and the volumes are restored, with the automation's entity id and whether the stop button ended it. Use it to play more music right after (see the README recipe).
- `tools/song_lists_dashboard.py`: shows the song lists of your music automations on a dashboard, sorted by schedule, with calendar-day automations by their next date.
- README: recipe for special-day music that plays right after the daily music. It used a state trigger on the daily automation; that also fired after each pre-check, so the recipe now uses the event.

## 2.1.0 — 2026-12-07

### Added
- **Shared opening song** from an `input_text` helper, played before the songs or playlist.
- **Volume per speaker**, with the playback volume as the default.
- **Only on calendar days:** play only when a calendar has a matching event today.
- **Pre-check:** a set time before a time trigger, check speakers are online and song files exist.
- **Stopped-early warning** when a song ends well before its length.
- **Phone notifications** through the Home Assistant app.
- **Stop button:** an `input_button` that ends the music for good and restores the volumes.

## 2.0.1 — 2026-12-07

### Fixed
- Music playing on the speakers through a different group now stops first. Before, a Google speaker already playing in another group (e.g. "Downstairs Living") stayed in that group. The new music then played only on the speakers that were free.

## 2.0.0 — 2026-11-30

Breaking: the inputs changed, so automations made from 1.x need to be set up again.

### Added
- "Play on" choice: a speaker group (e.g. a Google Home group) or individual speakers.
- One multi-select speaker list. Each speaker gets its own volume set and restored, including the members of a group.
- Fade-in, plus a maximum playback time with an optional fade-out.
- Shuffle: random song order, or player shuffle for playlists where supported.
- Queue mode: on players that support queueing, all songs are queued at once for gapless playback.
- Songs are one list instead of five fixed slots. Add as many as you like and drag them into order.
- Optional "play as announcement".
- Optional volume backup helper: volumes are restored after a Home Assistant restart that happened mid playback.
- Speakers that are "off" (Google speakers hide their volume while off) are woken briefly so their real volume can be read and restored, then switched back off. A fallback volume is used only as a last resort.
- Unavailable speakers are skipped instead of being set to a guessed volume.
- A notification when a song won't play (e.g. the file was moved or deleted). The song is skipped and the rest still play.
- Debug logging switch.
- Collapsible input sections.

### Fixed
- Song 1 was required even when a playlist was picked.
- An offline speaker could stop the run before the other speakers' volumes were restored.
- End of playback is now "not playing for 10 seconds", not just `idle`, so players that end in `paused` or `off` no longer wait for the full timeout.
- Music that was already playing is replaced cleanly. The blueprint checks that the track actually changed, so a song that fails to start is never mistaken for the old music.
- In group mode only the member speakers are woken before their volumes are read. Waking a Google group as well knocked its members back to "off", so the fallback volume was recorded instead of the real one.

### Changed
- Modern syntax (`triggers:`, `actions:`, `action:`); requires Home Assistant 2025.8 or newer (for the reorderable song list).
- Blueprint moved to `blueprints/automation/kunwarmahen/`.

## 1.0.0

- First version: playlist or up to 5 songs at a set volume, then restore.
