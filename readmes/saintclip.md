# saintclip

a free clipping tool for windows. it keeps the last seconds of the screen and
the pc sound in memory, and a hotkey writes them to an mp4. a single exe, no
electron, no account, no cloud, no upload and no telemetry. the only network
use is the optional update check and the installer download from github
releases.

site: https://saintmarzi-repos.freebuff.site/saintclip · repo:
https://github.com/renderdrx-cmd/saintclip

## download

version 0.1.3, windows x64.

- [saintclip-0.1.3-setup.exe](https://github.com/renderdrx-cmd/saintclip/releases/download/v0.1.3/saintclip-0.1.3-setup.exe) - the installer, 2.7 mb.

newer builds are on the [releases page](https://github.com/renderdrx-cmd/saintclip/releases/latest).

## install

1. run the setup exe. it installs for your user only, with no admin rights, into `%LOCALAPPDATA%\Programs\saintclip`, and adds a start menu entry.
2. the installer can start saintclip in the tray when windows starts. the same switch is in settings, general.
3. the first start may show a windows smartscreen warning, because the exe is not code signed.
4. closing the window hides it to the tray. quit from the tray menu.
5. uninstall removes the program, its shortcuts and the autostart entry. the settings in `%APPDATA%\saintclip` and the clips in `%USERPROFILE%\Videos\saintclip` stay.

## what it does

- **the last seconds, saved with a hotkey.** f9 saves the last 30 seconds as an mp4, f10 saves its own length (default 60 s). up to 3 more clip keys can be added in settings. the main window has no save clip button: the hotkey saves the clip, and the status line shows the hotkey and the clip length. after a save notice expires, the status line returns to the recording hint with the hotkey and clip length. the encoded h.264 packets and aac frames wait in ram, up to 256 mb by default. saving does not encode again: the packets go straight into an mp4. a long recording spools its encoded data to disk while it runs and is stored as one card in the library.
- **intel quick sync, nvidia nvenc and amd amf.** hardware h.264 encoding through media foundation, with software h.264 as the fallback. quality, balanced, potato and custom profiles, with resolution (native, 4k, 1440p, 1080p, 720p), 30, 60, 120 or 144 fps, bitrate and encoder in the same place. options the encoder or monitor cannot do are greyed out with a reason.
- **game and microphone as two tracks.** separate audio tracks write the game sound and the microphone in one mp4 as two aac tracks; the player has a track switch. mono, push to talk (key v by default) and microphone noise suppression are there too. in `apps` mode the volume of one app can be set for the clip mix.
- **a player with a volume bar and fast open.** the volume bar sits at the mute icon in the clip player: hover opens it, click or drag sets the level, and the mouse wheel changes it in 5 % steps. a mute click remembers the old level; dragging to 0 is silent, and dragging up makes it audible again. long clips open in under a second, also a 30-minute clip: the audio is streamed in small chunks instead of being preloaded, so the memory peak stays low. the player releases its audio device cleanly on close.
- **voice clipping.** start a clip with a spoken phrase: "clip that", "clip this", "save clip" or "clip it". offline windows speech recognition, off by default, and no network is used.
- **editor, webcam and input overlay.** trim without a re-encode when the start is on a keyframe, slow motion (0.5x, 0.25x), text and stickers, with an export check. an editor export loads only the audio range of the trim instead of decoding the whole audio track first. a webcam picture and a keyboard/mouse overlay are drawn into the recorded video.
- **per-game folders and tags.** clips go into a folder for the game (`<save folder>/Valorant/...`, unknown games in `other games`), the game name becomes a tag, and `chess.com` is its own tag.
- **albums, tags, favourites and import.** search, filter pills and four sort orders over the gallery. clips go into albums and get free tags shown as chips, a star marks a favourite, multi select works on cards. import single files or whole folders, or import from medal. watched folders, "save clips to" and a storage limit are in settings.
- **delete asks first.** delete from the card menu, multi select or an album opens a confirmation dialog with the number of items. esc cancels.
- **photo cards and previews.** arrow buttons page through screenshots without leaving the photo view. videos without a cached preview now use the windows shell thumbnail while the card is visible.
- **fixes from 26 dec.** audio under load fills silence only after a real gap, and silent audio after a stalled capture thread is repaired. per-app volume capture is fixed, and specific apps mode captures only the selected apps. audio tracks are cut or padded to the video length to stop a/v drift. long recordings spool to disk instead of ram. leftover `.part` files from a crash carry the writer pid and are removed on startup and after a successful long save. the player no longer crashes on close. discord presence logs the activity reply so an accepted presence is traceable, and its ipc restart is repaired. voice clipping logs a too-quiet microphone and every recognition result with its confidence and command match.
- **updates and discord.** optional automatic updates: check, download and install from github releases, checked against the release size and sha-256. discord rich presence uses only the local discord pipe and sends nothing over the network.
- **everything stays on this pc.** no account, no cloud, no upload and no telemetry. the only network requests are the update check against the github releases api and the installer download from github releases. no other server is contacted.
- **the window follows windows.** dark or light, in the windows theme, drawn in one monochrome palette. the toast follows the system theme too, also when the theme switches while saintclip runs. the library sidebar shows the version (`v0.1.3`); click it to open settings, updates. the window works from 1024 x 560 logical pixels. f11 toggles fullscreen, esc leaves it.

## hotkeys

| Action | Default | What it does |
|---|---|---|
| Clip 1 | **F9** | saves the last `clip_seconds` (default 30 s). |
| Clip 2 | **F10** | saves its own length (default 60 s). |
| Screenshot | **F11** | saves a png into the clip folder. |
| Long recording | **F12** | start and stop a long recording as a normal file. |
| Bookmark | **F8** | sets a timestamp mark during a long recording. |
| Recording toggle | **F7** | pauses or resumes recording in mode "hotkey on/off". |
| Push to talk | **V** | hold to mix in the microphone, when push to talk is on. |

a hotkey is f1 to f12, with or without ctrl, alt, shift or win. push to talk
is one single key. if a key is taken, a message shows and the old hotkey stays
active.

## what it needs

- windows 10 (1903 or newer) or windows 11, x64.
- no extra runtime: the exe uses only windows system dlls.
- voice clipping needs a windows speech language pack (english preferred, then german).

## known limits

- no window or screen picker, only whole monitors. a monitor resolution change at runtime is not detected by itself.
- a long recording writes its encoded data to a temporary spool file on disk while it runs and is written as a normal mp4 when it stops. a spool file left by a crash is removed on the next start.
- imported, trimmed and older videos without a cached thumbnail use the windows shell thumbnail while visible. without a codec or provider the card shows a "no preview" placeholder.
- game detection is a heuristic: known process names or a fullscreen window of another process.
- per-app volume uses windows process loopback, windows 10 2004 or newer.
- hardware encoders run through media foundation. if one rejects input or fails, the next hardware encoder or the software fallback is used.
- voice clipping uses fixed command phrases only, not free speech. it pauses while the player or editor is open and during a long recording.
- editor trim is not available for multi-part sessions or photo cards.
- no code signing. windows smartscreen may warn on first start.
- the ui and the capture run on windows only. on other systems the source can be type-checked only.

## feedback

straight to the maker, by email: renderdrx@gmail.com.
