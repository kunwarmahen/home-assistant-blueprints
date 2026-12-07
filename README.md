# Home Assistant Blueprints

## 🎵 Play Music at a Set Volume and Restore It

[![Open your Home Assistant instance and show the blueprint import dialog with this blueprint pre-filled.](https://my.home-assistant.io/badges/blueprint_import.svg)](https://my.home-assistant.io/redirect/blueprint_import/?blueprint_url=https%3A%2F%2Fgithub.com%2Fkunwarmahen%2Fhome-assistant-blueprints%2Fblob%2Fmain%2Fblueprints%2Fautomation%2Fkunwarmahen%2Fplay_music_with_volume.yaml)

Plays a playlist or a list of songs, in the order you arrange them, at a set volume, then puts every speaker back to the volume it had before. It was built for daily devotional music on Google Home speakers, so it **replaces whatever is already playing**.

### Features

- 🔊 **Group or individual speakers.** Play on a speaker group (e.g. a Google Home group) so the speakers stay in sync, or send the music to individual speakers.
- 🎚️ **Per-speaker volume.** Each speaker is set to the playback volume and restored to its *own* original volume afterwards, including the speakers inside a group.
- 🎶 **Playlist or songs.** Pick a playlist, or build a song list as long as you like. Drag songs into the order you want, or shuffle them.
- 🌅 **Fade in**, and a **maximum playback time** with an optional **fade out**.
- 📋 **Queue mode.** On players that support queueing (Music Assistant, Sonos, ...), all songs are queued at once for gapless playback. Other players, including Google Cast, play them one after another.
- 🛟 **Restart-safe.** With the optional backup helper, volumes are restored even if Home Assistant restarts mid playback.
- 🔔 **Tells you when a song won't play.** If a file was moved or deleted, it's skipped and you get a Home Assistant notification naming the song.
- 🐞 **Debug logging** to the logbook, when you want it.

### Installation

**One click:** use the **Import blueprint** button above.

**Manual:** copy [`blueprints/automation/kunwarmahen/play_music_with_volume.yaml`](blueprints/automation/kunwarmahen/play_music_with_volume.yaml) to `config/blueprints/automation/kunwarmahen/` and reload automations.

Then go to **Settings → Automations & scenes → Blueprints** and create an automation from it.

Requires Home Assistant **2025.8** or newer.

### Configuration

| Section | Input | What it does |
|---|---|---|
| When | Trigger | When the music plays (time, button, sensor, any trigger). |
| Speakers | Play on | **Speaker group** or **Individual speakers**. |
| | Speaker group | The group entity to play on (group mode only). |
| | Speakers | The individual speakers whose volume is set and restored. In group mode, list the group's member speakers here. Google groups don't tell Home Assistant who their members are. Leave it empty to use the group's own volume. |
| | Playback volume | Volume while playing (default 0.35). |
| | Fallback restore volume | Last resort, if a speaker's real volume can't be read even after waking it. Default 0.6. |
| Music | Playlist | Optional. If set, the songs are ignored. |
| | Songs | Played top to bottom when no playlist is set. **Add** picks a song, the **drag handle** reorders, the pencil changes and the bin removes. |
| | Shuffle | Random song order; for playlists, turns on player shuffle where supported. |
| Playback options | Fade-in time | Seconds to raise the volume from 0. 0 = off. |
| | Maximum playback time | Stop after this many minutes (default 120). |
| | Fade-out time | Seconds to lower the volume when the time limit stops the music. |
| | Queue all songs at once | Gapless playback on players that support queueing (default on). |
| | Play as announcement | For players that support announcements (pause, play, resume). |
| Advanced | Volume backup helper | An `input_text` helper (**set max length to 255**) for restart-safe restore. |
| | Notify when a song won't play | Shows a notification when a song doesn't start (default on). |
| | Debug logging | Writes each run's details to the logbook. |

#### Recommended Google Home setup

- **Play on:** Speaker group → your Google Home group (e.g. `media_player.home_group`)
- **Speakers:** every speaker in that group
- **Volume backup helper:** create one under **Settings → Devices & services → Helpers → Text**, with maximum length 255.

#### Adding a song at the top

Say the list is *Song A, Song B* and you want *Evening prayer* to play first:

1. Open the automation and click **Add** under **Songs**.
2. Pick *evening_prayer.mp3*. It's added at the bottom.
3. Drag it by its handle to the top: *Evening prayer, Song A, Song B*.
4. Save.

### How it works

1. Wakes any of the listed speakers that is "off" (Google speakers hide their volume while off), records each speaker's real volume, and saves it to the backup helper if you set one. Unavailable speakers are skipped. In group mode only the member speakers are woken here, because waking a Google group as well knocks its members back to "off". The group starts when the music plays.
2. Sets each speaker to the playback volume, or to 0 when fading in.
3. Stops anything the speakers are already playing, including music started on a different group, then plays the playlist or songs.
4. Treats playback as finished when the player has stopped playing for 10 seconds, so short gaps between tracks don't count. Stops early when the maximum playback time is reached, with an optional fade-out.
5. Restores every speaker's original volume, switches speakers that were off back off, and clears the backup helper.

If Home Assistant restarts mid playback, the automation also runs on startup. It waits a minute for the speakers to come back, restores the saved volumes, and clears the helper.

### Notes and limitations

- **Pausing counts as finished.** A pause longer than 10 seconds ends the run and restores the volumes.
- A second trigger while music is playing is ignored (mode `single`). Don't change this to `restart` or `queued`: the new run would record the lowered volume as the "original".
- In **individual** mode each speaker plays separately, so they aren't perfectly in sync. Use a group for that.
- Google Cast doesn't support queueing, player shuffle or announcements. The blueprint detects this and falls back automatically. Songs are still shuffled by the blueprint itself.
- Upgrading from 1.x: the inputs changed, so set up your automation again. See the [CHANGELOG](CHANGELOG.md).

### Debugging

Turn on **Debug logging** and check **Settings → Logbook**, or open the automation's **Traces**.

### Use cases

- Daily devotional or prayer music
- Morning ambient or meditation tracks
- Scheduled playlists at a controlled volume

### License

[MIT](LICENSE). Contributions welcome.
