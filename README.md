# 🎵 Play Music at Defined Volume (Home Assistant Blueprint)

This Home Assistant blueprint allows you to play music at a **controlled volume**, wait until playback finishes, and then **restore the original volume automatically**.

It supports:

* Playing a **playlist**, or
* Playing **1–5 individual songs sequentially**

All logic is reusable across multiple automations.

---

## ✨ Features

* 🔊 Plays music at a **defined volume**
* 🔁 Restores the **original volume after playback**
* 🎶 Supports:

  * Playlists
  * Up to 5 individual songs
* ⏱️ Waits for music to actually finish
* 🔧 Fully reusable via blueprint
* 🧩 Works with any Home Assistant media player

---

## 📦 Files

* `play_music_defined_volume.yaml` – Blueprint file
* `README.md` – This documentation

---

## 🚀 Installation

1. Copy the blueprint YAML file to:

```
config/blueprints/automation/
```

2. Restart Home Assistant **or** reload blueprints.

3. Go to:

```
Settings → Automations → Blueprints
```

4. Create a new automation using this blueprint.

---

## ⚙️ Configuration Options

When creating an automation, you can configure:

### Trigger

Choose **when** the music should play:

* Time
* Button
* Sensor
* Any Home Assistant trigger

### Media Player

Select the target media player.

### Playback Volume

Volume level to use during playback (0.0 – 1.0).

### Playlist (Optional)

Select a playlist to play.

* If selected → individual songs are ignored.
* If empty → songs below are used.

### Songs (Optional)

Select up to **five songs**:

* Song 1 is required if no playlist is selected.
* Songs play sequentially.

---

## 🧠 How It Works

1. Captures the current volume of the media player
2. Sets the playback volume
3. Plays either:

   * A playlist, or
   * Selected songs one after another
4. Waits until playback finishes
5. Restores the original volume

---

## 🛠 Debugging

The blueprint includes optional logging via `logbook.log`.
You can enable or remove debug logs as needed.

Logs appear under:

```
Settings → Logs → Logbook
```

---

## ⚠️ Notes & Limitations

* Media selectors must be filled once created (Home Assistant UI limitation)
* Some media players may report states differently (`idle`, `paused`)
* Timeouts are included to prevent automations from getting stuck

---

## 📌 Use Cases

* Daily devotional or prayer music
* Morning ambient or meditation tracks
* Scheduled playlists at controlled volume
* Special event or reminder sounds

---

## 🧩 Customization Ideas

* Add fade-in / fade-out
* Shuffle playlists
* Quiet-hours logic
* Convert to a script for unlimited tracks

---

## 🤝 Contributions

Feel free to adapt, improve, or extend this blueprint for your setup.

---

**Enjoy controlled, respectful music playback in Home Assistant 🎶**
