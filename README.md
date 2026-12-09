# Home Assistant Blueprints

## 🎵 Play Music at a Set Volume and Restore It

[![Open your Home Assistant instance and show the blueprint import dialog with this blueprint pre-filled.](https://my.home-assistant.io/badges/blueprint_import.svg)](https://my.home-assistant.io/redirect/blueprint_import/?blueprint_url=https%3A%2F%2Fgithub.com%2Fkunwarmahen%2Fhome-assistant-blueprints%2Fblob%2Fmain%2Fblueprints%2Fautomation%2Fkunwarmahen%2Fplay_music_with_volume.yaml)

Plays a playlist or a list of songs, in the order you arrange them, at a set volume, then puts every speaker back to the volume it had before. It was built for daily devotional music on Google Home speakers, so it **replaces whatever is already playing**.

### Features

- 🔊 **Group or individual speakers.** Play on a speaker group (e.g. a Google Home group) so the speakers stay in sync, or send the music to individual speakers.
- 🎚️ **Per-speaker volume.** Each speaker plays at the playback volume (default 0.35) or at its own volume if you give it one, and is restored to its *own* original volume afterwards, including the speakers inside a group.
- 🎶 **Playlist or songs.** Pick a playlist, or build a song list as long as you like. Drag songs into the order you want, or shuffle them.
- 🪔 **Shared opening song.** Several automations can start with the same song, set once in a text helper. Change it there and every automation follows.
- 📅 **Only on calendar days.** Play only when a calendar has an event whose title contains a word, e.g. "Ekadashi". Pair it with a daily time trigger for special-day music, or start it when another music automation finishes, to play right after it ([recipe](#special-day-music-after-the-daily-music)).
- 🌅 **Fade in**, and a **maximum playback time** with an optional **fade out**.
- 📋 **Queue mode.** On players that support queueing (Music Assistant, Sonos, ...), all songs are queued at once for gapless playback. Other players, including Google Cast, play them one after another.
- 🛟 **Restart-safe.** With the optional backup helper, volumes are restored even if Home Assistant restarts mid playback.
- 🔔 **Tells you when something's wrong**, in Home Assistant and optionally on your phone:
  - a song won't start (file moved or deleted; it's skipped),
  - a song stops well before its end (damaged file, or a format the speaker can't fully play),
  - the **pre-check**, a set time before the music, finds a speaker offline or a song file missing.
- ⏹️ **Stop button.** An `input_button` that ends the music for good (not just the current song) and puts the volumes back.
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
| | Only on calendar days | Optional calendar. If set, the music only plays on days with a matching event. Running the automation by hand always plays. |
| | Calendar event title contains | E.g. `Ekadashi`. Not case sensitive. Empty = any event. |
| | Pre-check before playing | Minutes before a time trigger to check speakers and song files (0 = off). Only on the trigger's weekdays. |
| Speakers | Play on | **Speaker group** or **Individual speakers**. |
| | Speaker group | The group entity to play on (group mode only). |
| | Speakers | The individual speakers whose volume is set and restored. In group mode, list the group's member speakers here. Google groups don't tell Home Assistant who their members are. Leave it empty to use the group's own volume. |
| | Playback volume | Volume while playing (default 0.35). |
| | Volume per speaker | Optional list of speaker + volume. Speakers not listed use the playback volume. |
| | Fallback restore volume | Last resort, if a speaker's real volume can't be read even after waking it. Default 0.6. |
| Music | Playlist | Optional. If set, the songs are ignored. |
| | Songs | Played top to bottom when no playlist is set. **Add** picks a song, the **drag handle** reorders, the pencil changes and the bin removes. |
| | Start with the opening song | Play the shared opening song first. |
| | Opening song helper | An `input_text` (max length 255) holding the song's media path, e.g. `local/Music/Prayers/evening.mp3`, or a full `media-source://` id. |
| | Shuffle | Random song order (the opening song stays first); for playlists, turns on player shuffle where supported. |
| Playback options | Fade-in time | Seconds to raise the volume from 0. 0 = off. |
| | Maximum playback time | Stop after this many minutes (default 120). |
| | Fade-out time | Seconds to lower the volume when the time limit stops the music. |
| | Queue all songs at once | Gapless playback on players that support queueing (default on). |
| | Play as announcement | For players that support announcements (pause, play, resume). |
| Advanced | Volume backup helper | An `input_text` helper (**set max length to 255**) for restart-safe restore. |
| | Notify when something goes wrong | Song didn't start, stopped early, or the pre-check found a problem (default on). |
| | Also notify these phones | Phones with the Home Assistant app. |
| | Stop button | Optional `input_button`; pressing it stops the music and restores the volumes. |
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

#### Special-day music after the daily music

To play extra music on certain days (e.g. Ekadashi) right after your daily automation finishes:

1. Add the special days to a calendar, e.g. a **Local Calendar** with an all-day event titled "Ekadashi" on each date.
2. Create a second automation from this blueprint with the special-day songs, the same speakers, and:
   - **Trigger:** the `music_blueprint_finished` event from each daily automation, as below.
   - **Only on calendar days:** your calendar. **Calendar event title contains:** `Ekadashi`.

```yaml
triggers:
  - trigger: event
    event_type: music_blueprint_finished
    event_data:
      automation: automation.evening_prayer_monday
      stop_pressed: false   # leave out to also play after the stop button
  - trigger: event
    event_type: music_blueprint_finished
    event_data:
      automation: automation.evening_prayer_tuesday
      stop_pressed: false
```

Every automation made from this blueprint sends `music_blueprint_finished` once its music has finished and the volumes are back, with `automation` (its entity id) and `stop_pressed` (`true` if the stop button ended it). It isn't sent for pre-checks or for runs skipped by the calendar. Don't trigger on the automation's state instead: a pre-check is a short run too, so the special-day music would start before the daily music.

On other days the special-day automation stops at the calendar check without touching the speakers. If two calendar-day automations can match on the same day, they'll fight over the speakers, so keep their events on different days.

### Song lists on a dashboard

Home Assistant can't show an automation's song list on a dashboard by itself. [`tools/song_lists_dashboard.py`](tools/song_lists_dashboard.py) adds two sections to a dashboard, listing the songs of every automation made from this blueprint in playing order:

- **Scheduled music:** automations with a time trigger, sorted by day and time.
- **Calendar days:** automations that only play on calendar days, soonest first, with the date of each one's next event.

Each card marks automations that are switched off. The opening-song line follows its helper by itself; for everything else, run the script again after changing a song list. It replaces only the sections it added before.

```bash
pip install websockets
python3 tools/song_lists_dashboard.py \
  --url http://homeassistant.local:8123 \
  --dashboard dashboard-music \
  --category Prayers    # optional: only automations in this category
```

- The token comes from `$HA_TOKEN` or `~/.ha_token`. Create one under your **profile → Security → Long-lived access tokens**.
- `--dashboard` is the part of the dashboard's address after the host. The dashboard must already exist and use the **sections** view type.
- Add `--dry-run` to see the cards without changing anything. Run with `--help` for all options.

### How it works

1. Wakes any of the listed speakers that is "off" (Google speakers hide their volume while off), records each speaker's real volume, and saves it to the backup helper if you set one. Unavailable speakers are skipped. In group mode only the member speakers are woken here, because waking a Google group as well knocks its members back to "off". The group starts when the music plays.
2. Stops anything the speakers are already playing, including music started on a different group.
3. Sets each speaker to its playback volume, or to 0 when fading in, then plays the opening song (if set) and the playlist or songs.
4. Treats playback as finished when the player has stopped playing for 10 seconds, so short gaps between tracks don't count. Stops early when the maximum playback time is reached, with an optional fade-out.
5. Restores every speaker's original volume, switches speakers that were off back off, and clears the backup helper.

If Home Assistant restarts mid playback, the automation also runs on startup. It waits a minute for the speakers to come back, restores the saved volumes, and clears the helper.

### Notes and limitations

- **Song files from video sites.** Files with a 48 kHz soundtrack and embedded cover art (common in YouTube downloads) can stop partway on Google speakers. The "stopped early" notification flags them; re-encoding to a standard 44.1 kHz MP3 without cover art fixes it.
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
