# saintmeter desktop

the saintmeter app as a native window for mac and windows. it runs the same single
html file as the website, fully offline. no network, no accounts, no telemetry.
your audio files never leave the device.

- one static file: `dist/index.html`
- tauri v2 shell, no npm, no bundler, no framework
- dark window (#191919), resizable, 1080 x 720 by default, 720 x 520 minimum
- the app opens straight in the meter, not in the website landing view

## download

installers are in the [releases](https://github.com/renderdrx-cmd/saintmeter-desktop/releases).
for mac there is a `.dmg` and a `.zip`. the zip holds the same app.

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
- uninstall saintmeter: asks first, then removes the app, its settings, its cache and its data.

the version is a small gray number in the bottom left corner of the window.

the gear is not in the web app. the code that adds it lives in `src-tauri/src/settings.js`,
and tauri runs that file before the page loads.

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

```sh
git tag v1.0.1
git push origin v1.0.1
```

the workflow builds three jobs:

- macos-apple-silicon: the `.app` bundle, signed ad hoc, then a `.dmg` and a `.zip`
- macos-intel: the same for intel macs
- windows: `.msi` and `.exe` (nsis)

the mac jobs sign with `codesign --sign -` and then check it with
`codesign --verify --deep --strict`. the job stops if the check fails.

## files

```
dist/index.html        the app, the same file as the website
src-tauri/             rust shell, config, capabilities
src-tauri/src/settings.js   gear, panel, tray and dock for the app window
tools/make_icons.py    draws the app icon in every size
.github/workflows/     release build for mac and windows
```
