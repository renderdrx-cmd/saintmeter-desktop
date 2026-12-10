# saintmeter desktop

the saintmeter app as a native window for mac and windows. it runs the same single
html file as the website. the meter works fully offline, and your audio files never
leave the device. the only network call is the update check.

- one static file: `dist/index.html`
- tauri v2 shell, no npm, no bundler, no framework
- dark window (#191919), resizable, 1080 x 720 by default, 720 x 520 minimum
- the app opens straight in the meter, not in the website landing view

## what it is

- free and fully open source: [github.com/renderdrx-cmd/saintmeter-desktop](https://github.com/renderdrx-cmd/saintmeter-desktop)
- nothing is uploaded: the audio file stays on your device and is never sent anywhere
- no account, no sign-up, no tracking
- install and use it right away
- feedback goes straight to the maker by email: renderdrx@gmail.com

## coming next

- `1.5.0` - configurable shortcuts: every shortcut except play can be set in settings
- `1.6.0` - history: the last readings stay in the app after a restart, and are removed on uninstall
- `1.7.0` - uninstall details: show exactly what the uninstall button removes
- `2.0.0` - the fully native rust app: same meter, no webview, much smaller download

this is a plan and can change. the native app is being built at
[github.com/renderdrx-cmd/saintmeter-native](https://github.com/renderdrx-cmd/saintmeter-native).

## download

there are two builds. only the webview build is ready to download today.

### webview build

this repo, tauri. small download, it uses the system webview. this is the older way
of shipping the app.

- mac: `.dmg` and `.zip`, apple silicon and intel. the zip holds the same app.
- windows: `.exe` and `.msi` installers, plus a portable `.zip`.

installers are in the [releases](https://github.com/renderdrx-cmd/saintmeter-desktop/releases).

### native build

rust, no webview. the real app: same meter, smaller and faster, no browser engine
inside. it is not released yet, it is only in development at
[github.com/renderdrx-cmd/saintmeter-native](https://github.com/renderdrx-cmd/saintmeter-native).

the webview downloads in this repo will be removed once the native build is released,
so there is only one app to download.

## mac install

1. open the dmg, then drag saintmeter to applications.
2. first start: right click the app, then choose open.
3. if mac says the app is damaged or cannot be verified, open the terminal and run:

```sh
xattr -dr com.apple.quarantine /Applications/saintmeter.app
```

   then start the app again.

the zip file holds the same app, if the dmg gives trouble. unzip it, then drag
saintmeter to applications.

why this happens: the build is not signed with a paid apple certificate. the app is
signed ad hoc, so it starts on the machine that built it, but a downloaded copy is
marked by macos and can be blocked. the command above only removes the download flag
for this one app. it does not turn off your protection and it does not change the app.

## windows install

run the installer. smart screen may show "windows protected your pc". choose "more
info", then "run anyway".

the build is not code signed either. only allow this one file. do not turn off your
protection in general.

## settings

a small gear sits in the top right corner of the app window. it opens:

- theme: dark (default) or light. the choice is kept between starts.
- close to tray (windows only): off by default. when on, the close button hides the
  window and a tray icon stays, with a menu to open the window again or to quit.
- stay in dock (mac only): on by default. when on, the close button hides the window
  and the app keeps running; click the dock icon to open it again. turn it off to quit
  on close.
- tooltips: off by default. when on, a label or a button explains itself on hover.
- feedback and report: open your mail app. feedback goes by email to renderdrx@gmail.com.
- uninstall saintmeter: asks first, then removes the app, its settings, its cache and its data.

the version is a small gray number at the top left of the window.

the gear is not in the web app. the code that adds it lives in `src-tauri/src/settings.js`,
and tauri runs that file before the page loads.

## measurement check

the meter is measured against ffmpeg 7.0.2 `ebur128=peak=true`. five test files were
made with ffmpeg itself: a short sine, pink noise, a quiet dynamic file, a loud
limited file and an intersample peak file. all are 48 khz stereo.

| file | integrated lufs (ffmpeg / app) | lra (ffmpeg / app) | true peak dbtp (ffmpeg / app) |
|---|---|---|---|
| sine 1 khz -6 db, 6 s | -27.1 / -27.07 | 0.0 / 0.00 | -27.1 / -27.07 |
| pink noise, 10 s | -33.0 / -33.03 | 0.1 / 0.09 | -22.4 / -22.37 |
| quiet dynamic, 12 s | -26.2 / -26.19 | 20.1 / 20.06 | -15.1 / -15.11 |
| loud limited, 10 s | -7.8 / -7.81 | 0.1 / 0.14 | -1.6 / -1.63 |
| intersample peak, 4 s | -2.6 / -2.59 | 0.0 / 0.00 | 0.4 / 0.42 |

the largest difference is 0.04 lu for integrated, 0.04 lu for lra and 0.03 db for
true peak. the app shows one decimal, so the screen numbers are identical to ffmpeg.

how it is measured:

- k weighting as two biquads (shelf at 1682 hz, high pass at 38 hz), per channel, summed.
- integrated: 400 ms blocks, 100 ms step, -70 absolute gate, then -10 relative gate.
- lra: 3 s short term window every 100 ms, -70 and -20 gates, 0.01 lu histogram,
  10% and 95% percentiles.
- true peak: 8x oversampling, 24 taps per phase, every phase normalised to unity gain.

the test files, all 48 khz stereo:

- sine: 1 khz sine at -6 db, 6 s.
- pink: pink noise, 10 s.
- quiet dynamic: pink noise with three levels, 12 s.
- loud limited: pink noise at +20 db, then `alimiter=limit=1.0`, 10 s.
- intersample peak: 997 hz sine at amplitude 1.05 in a float wav, 4 s. it reads
  0.4 dbtp, so the oversampling is proven, not just the sample peak.

reference run for any file:

```sh
ffmpeg -hide_banner -nostats -i FILE.wav -af ebur128=peak=true -f null - 2>&1 | tail -8
```

## run locally

you need rust and the tauri cli. there is no javascript build step.

```sh
python3 -m pip install pillow      # only to make the icons
python3 tools/make_icons.py
cargo install tauri-cli --version "^2" --locked
cd src-tauri && cargo tauri dev
```

the icons are not in the repository. the release workflow makes them before the build.

## build installers

```sh
cd src-tauri && cargo tauri build
```

mac gives a `.dmg` and a `.app`, windows gives a `.msi` and a `.exe`.

## release

push a tag, or start the `release` workflow by hand with a tag as input.
the version comes from `src-tauri/tauri.conf.json`.

```sh
git tag v<version>
git push origin v<version>
```

the workflow builds three jobs:

- macos-apple-silicon: the `.app` bundle, signed ad hoc, then a `.dmg` and a `.zip`
- macos-intel: the same for intel macs
- windows: `.msi` and `.exe` (nsis)

the mac jobs sign with `codesign --sign -` and then check it with
`codesign --verify --deep --strict`. the job stops if the check fails.

## files

```
dist/index.html        the app page, copied from the site before each build
src-tauri/             rust shell, config, capabilities
src-tauri/src/settings.js   gear, panel, tray and dock for the app window
tools/make_icons.py    draws the app icon in every size
.github/workflows/     release build for mac and windows
```
