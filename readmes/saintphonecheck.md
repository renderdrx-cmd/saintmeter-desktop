# saintphonecheck

a free vst3 plug-in for windows that sends the stereo mix of your daw to your
phone, over your own wifi. you load it on a track, the editor shows a qr code,
you scan it once, and the mix plays in the phone's browser. no account, no
cloud, nothing leaves your network.

site: https://saintmarzi-repos.freebuff.site/saintphonecheck · repo:
https://github.com/renderdrx-cmd/saintphonecheck

## download

version 0.4.0, windows x64.

- [saintphonecheck-0.4.0-windows-x64.zip](https://github.com/renderdrx-cmd/saintphonecheck/releases/download/v0.4.0/saintphonecheck-0.4.0-windows-x64.zip) - the plug-in and its readme. newer builds are on the [releases page](https://github.com/renderdrx-cmd/saintphonecheck/releases/latest).

works in any daw that loads vst3: fl studio, ableton live, cubase, reaper,
studio one, bitwig, and the rest. it is not tied to one daw.

## install

1. unzip the file.
2. copy the `saintphonecheck.vst3` folder into `C:\Program Files\Common Files\VST3\`.
3. open it in the daw as an insert on the master, or on any stereo track.
4. the first start asks for a firewall rule: **allow it on private networks**.
   without that rule the phone cannot reach the plug-in. the plug-in never
   changes firewall rules itself.
5. open the editor and scan the qr code with the phone camera. the page shows
   `waiting for sound`, then `playing`, with a level that moves.

the computer and the phone must be on the same wi-fi, and the network must let
the two talk to each other. guest wifi often does not.

if the page says `playing` and you hear nothing, check the silent switch on the
side of the iphone, then raise the volume.

## what it does

- stereo in, stereo out. the audio passes through unchanged: the plug-in only
  reads the buffers. latency reported to the host: 0.
- the local server starts when the editor opens, and stops when the plug-in is
  removed.
- the editor shows the qr code, the phone address as text, and how many phones
  are playing (`2 phones connected`).
- the phone page is served by the plug-in itself. it needs no app and no
  account.
- nothing leaves your network. the plug-in makes no request outside it.

## the two paths to the phone

- **lossless pcm**, the default: 48 khz stereo f32. the page reads it as a
  plain http body and plays it behind a jitter buffer. nothing is compressed.
  on a lan this is about 3 mbit/s.
- **opus**, the fallback for weak wifi: 48 khz stereo, 320 kbps, over webrtc
  with local candidates only. no stun, no turn, no server outside the lan.
- a resampler takes the host rate: 44.1, 48 and 96 khz all arrive as 48 khz on
  the phone.
- the jitter buffer starts at 150 ms, has a 120 ms floor, grows by 10 ms when
  the queue gets thin and shrinks by 5 ms a second when it does not. if the
  queue empties, the last block repeats with a short fade and the stutter
  counter goes up by one. the sound does not stop.

## the phone page

- a small line: `stutter: 0 · buffer: 120 ms`. send that number with a report
  if the sound drops out.
- a meter: peak left and right, and short-term loudness in lufs. the number is
  read twice a second and costs the sound clock nothing.
- a `mono` button. it sums left and right at half each. press it again for
  stereo. the stream and the buffer do not change, so there is no gap.
- more than one phone at the same time. a new phone does not push out a phone
  that is already playing. the editor counts them.
- reconnect without a new scan. the page keeps a session token, so after a
  screen off or a wifi blip it shows `reconnecting`, asks again by itself, and
  goes back to `playing`. if it cannot, after about 40 seconds it shows one
  line: `scan the code again to connect`.

## what it needs

- windows 10 or 11, 64-bit.
- a daw that loads vst3.
- a phone on the same wi-fi.

## known limits

- the build is not code signed. windows may show a warning about an unknown
  publisher on the first start: choose *more info*, then *run anyway*.
- it was tested in a harness, not on a real phone over a real wi-fi. the
  numbers in the repo come from chromium on one computer, with a test tone in
  place of the daw. a real daw, a real iphone or android, and a real firewall
  prompt still have to be tried on a windows machine.
- the iphone needs one tap on the page to start, because ios blocks sound
  until the user touches the screen. after that it is not asked again.

## license

mit. free to use, change and share. the license is declared in `Cargo.toml`;
the repo has no `LICENSE` file yet.

## feedback

straight to the maker, by email: renderdrx@gmail.com.
