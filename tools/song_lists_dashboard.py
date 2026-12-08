#!/usr/bin/env python3
"""Show the song lists of your music automations on a Home Assistant dashboard.

Finds every automation made from the "Play Music at a Set Volume and Restore
It" blueprint and adds two sections to a dashboard:

  * Scheduled music: automations with a time trigger, sorted by day and time.
  * Calendar days: automations that only play on calendar days, named after
    their calendar keyword (e.g. "Ekadashi"), soonest first, with the date of
    the next matching event.

Each card lists the songs in playing order, starting with the shared opening
song if the automation uses one. Home Assistant can't show an automation's
song list on a dashboard by itself, so run this again after changing a list.
Running it again replaces the sections it added before; the rest of the
dashboard is left alone.

Usage:
  python3 song_lists_dashboard.py --url http://homeassistant.local:8123 --dashboard dashboard-music
  python3 song_lists_dashboard.py ... --category Prayers   # only automations in this category
  python3 song_lists_dashboard.py ... --dry-run            # show the cards, change nothing

Options can also come from the environment: HA_URL, HA_TOKEN (or a token file,
default ~/.ha_token), HA_DASHBOARD and HA_CATEGORY. Create the token under your Home
Assistant profile -> Security -> Long-lived access tokens. The dashboard must
already exist and use the "sections" view type.

Needs Python 3.9+ and the websockets package (pip install websockets).
"""
import argparse
import asyncio
import datetime
import json
import os
import re
import sys
import urllib.error
import urllib.request

try:
    import websockets
except ImportError:
    sys.exit("This script needs the websockets package: pip install websockets")

BLUEPRINT_FILE = "play_music_with_volume"
MARK = "song_lists_dashboard"  # tags the sections this script owns
DAYS = ["mon", "tue", "wed", "thu", "fri", "sat", "sun"]
DAY_NAMES = dict(zip(DAYS, ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]))
EXT = r"\.(mp3|m4a|aac|flac|wav|ogg)$"


def parse_args():
    p = argparse.ArgumentParser(description="Show music automation song lists on a dashboard.")
    p.add_argument("--url", default=os.environ.get("HA_URL", "http://homeassistant.local:8123"),
                   help="Home Assistant address (default: $HA_URL or http://homeassistant.local:8123)")
    p.add_argument("--token-file", default=os.path.expanduser("~/.ha_token"),
                   help="file holding a long-lived access token (default: ~/.ha_token; $HA_TOKEN wins)")
    p.add_argument("--dashboard", default=os.environ.get("HA_DASHBOARD"),
                   help="dashboard URL path, e.g. dashboard-music (default: $HA_DASHBOARD)")
    p.add_argument("--category", default=os.environ.get("HA_CATEGORY"),
                   help="only automations in this automation category, e.g. Bhakti (default: $HA_CATEGORY, all)")
    p.add_argument("--view", type=int, default=0, help="which view of the dashboard, counting from 0")
    p.add_argument("--dry-run", action="store_true", help="print the cards instead of saving them")
    a = p.parse_args()
    if not a.dashboard:
        p.error("give --dashboard (the part of the dashboard's address after the host, e.g. dashboard-music)")
    a.url = a.url.rstrip("/")
    a.token = os.environ.get("HA_TOKEN")
    if not a.token:
        try:
            a.token = open(a.token_file).read().strip()
        except OSError:
            p.error(f"no token: set HA_TOKEN or put a long-lived access token in {a.token_file}")
    return a


def song_title(media_id):
    """A readable name from a media path."""
    name = re.sub(EXT, "", media_id.rsplit("/", 1)[-1], flags=re.I)
    name = re.sub(r"^\d{2,5}[- ]+", "", name)                    # leading track numbers
    name = name.split(" ｜ ")[0].split(" _ ")[0]                  # video-site suffixes
    name = re.sub(r"\s+(With Lyrics|Lyrical Video).*$", "", name, flags=re.I)
    return name[:70] + "…" if len(name) > 71 else name


def opening_template(helper):
    """Template for the opening song line: the file name, or the album folder
    when the file is only "01 Track 1" or similar. It updates by itself when
    the helper changes."""
    return ("{% set p = states('" + helper + "').split('/') %}"
            "{% set f = p[-1] | regex_replace('" + EXT.replace("\\", "\\\\") + "', '') %}"
            "{% set d = p[-2] if p | count > 1 else '' %}"
            "{{ (d.split(' ｜ ')[1] if ' ｜ ' in d else d) if f is match('\\\\d+ Track') else f }}")


def card(entity_id, inputs, heading):
    lines = []
    if inputs.get("play_opening_song") and inputs.get("opening_song_helper"):
        lines.append("*Opening:* " + opening_template(inputs["opening_song_helper"]))
    if inputs.get("playlist_media"):
        lines.append("Playlist: " + song_title(inputs["playlist_media"].get("media_content_id", "")))
    else:
        for s in inputs.get("songs") or []:
            lines.append(song_title(s.get("media", {}).get("media_content_id", "")))
    body = "\n".join(f"{i}. {line}" for i, line in enumerate(lines, 1)) or "*No songs*"
    limit = inputs.get("max_duration_minutes")
    if limit and limit < 120:
        body += f"\n\n<small>Stops after {limit} min at most.</small>"
    status = f"{{{{ '' if is_state('{entity_id}', 'on') else ' · ⏸ off' }}}}"
    return {"type": "markdown", "content": f"**{heading}**{status}\n\n{body}"}


def first_time_trigger(inputs):
    trig = inputs.get("automation_trigger") or []
    for t in trig if isinstance(trig, list) else [trig]:
        if isinstance(t, dict) and t.get("trigger", t.get("platform")) == "time":
            ats = t.get("at")
            at = ats if isinstance(ats, str) else (ats or [""])[0]
            days = t.get("weekday", DAYS)
            days = [days] if isinstance(days, str) else days
            if at and ":" in at:
                return (DAYS.index(days[0]), at[:5]), " ".join(DAY_NAMES[d] for d in days)
    return None


class HA:
    def __init__(self, url, token):
        self.url, self.token = url, token

    def get(self, path):
        req = urllib.request.Request(self.url + path, headers={"Authorization": "Bearer " + self.token})
        with urllib.request.urlopen(req, timeout=20) as r:
            return json.loads(r.read())

    async def ws(self, messages):
        ws_url = re.sub(r"^http", "ws", self.url) + "/api/websocket"
        async with websockets.connect(ws_url, max_size=None) as w:
            await w.recv()
            await w.send(json.dumps({"type": "auth", "access_token": self.token}))
            if json.loads(await w.recv()).get("type") != "auth_ok":
                sys.exit("Home Assistant refused the token.")
            out = []
            for i, m in enumerate(messages, 1):
                if callable(m):
                    m = m(out)
                await w.send(json.dumps({"id": i, **m}))
                while True:
                    r = json.loads(await w.recv())
                    if r.get("id") == i:
                        break
                if not r.get("success"):
                    sys.exit(f"Home Assistant error: {r.get('error', {}).get('message', r)}")
                out.append(r.get("result"))
            return out


def next_dates(ha, calendar_entity, cache):
    """Start dates of the calendar's events in the coming year, by title."""
    if calendar_entity not in cache:
        today = datetime.date.today()
        q = f"?start={today}T00:00:00&end={today + datetime.timedelta(days=400)}T00:00:00"
        try:
            events = ha.get(f"/api/calendars/{calendar_entity}{q}")
        except urllib.error.HTTPError:
            events = []
        cache[calendar_entity] = sorted(
            ((e["start"].get("date") or e["start"].get("dateTime", ""))[:10], e.get("summary") or "")
            for e in events)
    return cache[calendar_entity]


def short_name(name):
    """"Play Durga Aaradhana on Fridays" -> "Durga Aaradhana"."""
    days = "monday|tuesday|wednesday|thursday|friday|saturday|sunday"
    out = re.sub(r"^play\s+", "", name, flags=re.I)
    out = re.sub(rf"\s+(on|every)\s+({days})s?(\s+(morning|evening|night))?$", "", out, flags=re.I)
    return re.sub(r"\s{2,}", " ", out).strip() or name


def category_members(ha, category):
    """Entity ids of the automations in an automation category."""
    cats, ents = asyncio.run(ha.ws([
        {"type": "config/category_registry/list", "scope": "automation"},
        {"type": "config/entity_registry/list"}]))
    ids = [c["category_id"] for c in cats if c["name"].lower() == category.lower()]
    if not ids:
        sys.exit(f"No automation category named {category!r}. Have: " + ", ".join(c["name"] for c in cats))
    return {e["entity_id"] for e in ents if (e.get("categories") or {}).get("automation") == ids[0]}


def collect(ha, only=None):
    scheduled, calendar_days, cache = [], [], {}
    for s in ha.get("/api/states"):
        if not s["entity_id"].startswith("automation.") or "id" not in s["attributes"]:
            continue
        if only is not None and s["entity_id"] not in only:
            continue
        try:
            cfg = ha.get(f"/api/config/automation/config/{s['attributes']['id']}")
        except urllib.error.HTTPError:
            continue  # defined in YAML outside automations.yaml
        bp = cfg.get("use_blueprint") or {}
        if BLUEPRINT_FILE not in bp.get("path", ""):
            continue
        inputs = bp.get("input") or {}
        name = s["attributes"].get("friendly_name") or cfg.get("alias", s["entity_id"])
        keyword = (inputs.get("calendar_keyword") or "").strip()
        when = first_time_trigger(inputs)
        if inputs.get("calendar_entity"):
            heading = keyword or name
            nxt = next((d for d, title in next_dates(ha, inputs["calendar_entity"], cache)
                        if keyword.lower() in title.lower()), "")
            if nxt:
                d = datetime.date.fromisoformat(nxt)
                heading += f" · next {d:%a} {d.day} {d:%b}"
            calendar_days.append(((nxt or "9999", heading.lower()), card(s["entity_id"], inputs, heading)))
        elif when:
            sort_key, days = when
            scheduled.append((sort_key, card(s["entity_id"], inputs, f"{days} {sort_key[1]} · {short_name(name)}")))
        else:
            scheduled.append(((9, name), card(s["entity_id"], inputs, name)))
    scheduled.sort(key=lambda x: x[0])
    calendar_days.sort(key=lambda x: x[0])
    return [c for _, c in scheduled], [c for _, c in calendar_days]


def sections(scheduled, calendar_days):
    out = []
    if scheduled:
        out.append({"type": "grid", "column_span": 2, "cards": [
            {"type": "heading", "heading": "Scheduled music · song order",
             "icon": "mdi:playlist-music", "tag": MARK},
            *[{**c, "grid_options": {"columns": 6}} for c in scheduled]]})
    if calendar_days:
        out.append({"type": "grid", "column_span": 2, "cards": [
            {"type": "heading", "heading": "Calendar days · song order",
             "icon": "mdi:calendar-star", "tag": MARK},
            *[{**c, "grid_options": {"columns": 4}} for c in calendar_days]]})
    return out


def main():
    a = parse_args()
    ha = HA(a.url, a.token)
    try:
        only = category_members(ha, a.category) if a.category else None
        scheduled, calendar_days = collect(ha, only)
    except urllib.error.URLError as e:
        sys.exit(f"Can't reach Home Assistant at {a.url}: {e}")
    new = sections(scheduled, calendar_days)
    if a.dry_run:
        print(json.dumps(new, indent=2, ensure_ascii=False))
        return

    def save(results):
        cfg = results[0]
        views = cfg.get("views") or []
        if a.view >= len(views):
            sys.exit(f"The dashboard has no view {a.view}.")
        view = views[a.view]
        if view.get("type") != "sections":
            sys.exit("The view must use the 'sections' view type.")
        keep = [s for s in view.get("sections", [])
                if not any(c.get("tag") == MARK for c in s.get("cards", []))]
        view["sections"] = keep + new
        return {"type": "lovelace/config/save", "url_path": a.dashboard, "config": cfg}

    asyncio.run(ha.ws([{"type": "lovelace/config", "url_path": a.dashboard}, save]))
    print(f"Updated {a.dashboard}: {len(scheduled)} scheduled, {len(calendar_days)} calendar-day automations.")


if __name__ == "__main__":
    main()
