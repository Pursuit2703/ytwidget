# Changelog

All notable changes to this project are documented here. The format is
based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/). Earlier
history is in `git log`.

## [Unreleased]

### Added

- `ytwidget-ctl volume-up` / `volume-down` change the player's own volume by 5 % a call, for
  hotkeys. They read the current volume from the daemon and send `set_volume`, so no backend
  change or restart is needed.
- `ytwidget-ctl toggle|play|pause|next|previous`, installed by `setup.sh`. Hotkeys built on
  `playerctl` did nothing whenever mpv was not running (after the idle shutdown or a daemon
  restart), because the player only shows up there while mpv runs. This talks to the daemon
  directly and starts it if it is down.
- Next and previous walk through Recent when nothing is queued. Previous goes to an older
  track, next goes back to a newer one, and next on the newest track stops. A real queue or
  playlist keeps its own order. The walk reads a frozen copy of Recent, because starting a
  track moves it to the top and would otherwise bounce between two songs.
- IPC target `omar.ytwidget.card` (`open`, `close`, `toggle`) for a search hotkey:
  `omarchy-shell omar.ytwidget.card open` opens the mini card with the search box focused,
  not the full player, and never closes a card that is already open.

### Changed

- Esc in the mini card's search box closes the card straight away. It used to leave the
  box first and needed a second Esc.
- Pressing Enter on a search result in the mini card plays it and closes the card.
  Clicking a result still leaves the card open.
- The full player's close button moves to the top-right corner of the window, like other
  apps, and is shown at every window size. It used to sit in the sidebar header, on the
  left, and only appeared in the search row on narrow windows. On a wide window it sits over
  the right pane, whose own "hide this pane" button moves left to make room, so the window
  close is never mistaken for it.

### Fixed

- Spectrum went dead after the playback stream moved to another sink (for example when
  a surround toggle routes it through a virtual sink): the recorder lost its link and a
  blocking read waited forever. Reads now time out, the stream is re-checked every 1.5 s
  even in silence, and the recorder restarts when the stream changes sink or goes quiet
  while playing.

### Added

- Karaoke mode (K, the mic in the player bar, the Karaoke button on the
  lyrics page, or the mic in the mini card's lyrics tab): the song fills the
  window, the line being sung fills with the cover colour across its timing,
  the next line is already shown, and a count-in runs before the first line
  and through long breaks. Lyric match, language, timing and "try another"
  stay on screen.
- Timed lyrics in the bar run as one continuous strip (title, every line,
  breaks as a note). The speed follows each line's timing and eases between
  lines, so it never snaps back to the start of a line.
- Full player matches the design boards: Search in the sidebar and a "+" for
  a new playlist, ranks and play counts in Most played, numbered playlist
  tracks with column heads and the saved date, 16:9 search results with the
  queue button always there, time of day and play counts in Recent, a
  hideable now-playing pane with "Add to playlist", the whole queue beside
  the lyrics, "playing from <list>" (backend now reports `queue_source`), the
  player bar's tools in a "⋯" menu on narrow windows, and a karaoke settings
  sheet with a count-in you can skip with Space.

- New full player layout: a sidebar with the library, a now-playing pane
  with Up next, and a player bar along the bottom. It is a normal window that
  tiles, floats and maximises, and it adapts to its width: the pane goes
  below 1100 px, the sidebar becomes an icon rail below 760 px, and below
  560 px the views move to tabs along the bottom.
- Colours follow the cover art: the accent, the player bar and the panes
  take their tint from the playing track's thumbnail (falls back to the
  theme accent for greyscale art). The mini card follows it too.
- "Play on…" in the player bar: pick the output device for this app's own
  stream.
- Remove a track from a saved playlist from its row menu.
- Bar spectrum colour setting (`ambientColor`): on an island bar showing its
  islands it uses the islands' colour; on a plain or transparent bar it keeps
  the light/dark text colour.

### Changed

- On a left or right bar the mini card opens beside the bar, level with the
  note icon and kept on screen, and sizes to its pane: it grows for search
  results and shrinks for a short queue.
- On a left or right bar the widget is always icon-only and the wide-chip
  toggle is hidden; title and full rows don't fit a side bar.
- Mini card: no "Now playing" label, bigger cover art. The tool row keeps
  per-song actions as tiles (video, karaoke when the song has timed lyrics,
  EQ) and puts the bar options (spectrum, lyrics in the bar, wide chip)
  behind one "Bar" tile with switches. Open on YouTube and a new "Copy link"
  (the plain song link, no timestamp) sit under the full-player button.

### Fixed

- After the backend restarts, pressing play picks the song up where it was
  instead of from the start (the resume point now travels with the load, so
  mpv can't drop it).

- The ambient strip's measuring timer no longer runs while the strip is
  hidden on a side bar.
