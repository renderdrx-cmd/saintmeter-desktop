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

## the builds are not signed

these builds are not code signed and not notarized. that is on purpose. you get a
warning the first time you open them.

**mac:** open the dmg, drag saintmeter to applications, then right-click the app and
choose "open" the first time. if macos still blocks it, open system settings, privacy
and security, and choose "open anyway".

**windows:** run the installer. smart screen may show "windows protected your pc".
choose "more info", then "run anyway".

do not disable your protection in general. only allow this one app that you got from
this repository.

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
git tag v1.0.0
git push origin v1.0.0
```

the workflow builds three jobs and uploads the installers to the release for that tag:

- macos-apple-silicon: `.dmg` (aarch64)
- macos-intel: `.dmg` (x86_64)
- windows: `.msi` and `.exe` (nsis)

## files

```
dist/index.html        the app, the same file as the website
src-tauri/             rust shell, config, capabilities
src-tauri/src/settings.js   gear, panel, tray and dock for the app window
tools/make_icons.py    draws the app icon in every size
.github/workflows/     release build for mac and windows
```
