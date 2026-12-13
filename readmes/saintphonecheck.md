# saintphonecheck

a free vst3 plug-in for windows and macos that sends the stereo mix of your daw
to your phone, over your own wifi. you load it on a track, the editor shows a qr code,
you scan it once, and the mix plays in the phone's browser. no account, no
cloud, nothing leaves your network.

in the test setup the delay is about 90 to 150 ms. the buffer sits at 60 ms on a
good line and grows by itself, up to 400 ms, when the wi-fi gets bad. your own
number depends on your network. the phone page shows the real total delay and
the round-trip time.

site: https://saintmarzi-repos.freebuff.site/saintphonecheck · repo:
https://github.com/renderdrx-cmd/saintphonecheck

## download

version 0.6.1, windows x64 and macos universal.

- [saintphonecheck-0.6.1-windows-x64.zip](https://github.com/renderdrx-cmd/saintphonecheck/releases/download/v0.6.1/saintphonecheck-0.6.1-windows-x64.zip) - the plug-in and its readme.
- [saintphonecheck-0.6.1-macos.zip](https://github.com/renderdrx-cmd/saintphonecheck/releases/download/v0.6.1/saintphonecheck-0.6.1-macos.zip) - the same plug-in for mac, apple silicon and intel.

newer builds are on the [releases page](https://github.com/renderdrx-cmd/saintphonecheck/releases/latest).

works in any daw that loads vst3: fl studio, ableton live, cubase, reaper,
studio one, bitwig, and the rest. it is not tied to one daw.

## install

1. unzip the file for your system.
2. windows: put the `saintphonecheck.vst3` folder into `C:\Program Files\Common Files\VST3\`. macos: put `saintphonecheck.vst3` into `~/Library/Audio/Plug-Ins/VST3/`.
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
- the audio needs the code from the qr. the address carries a short code at
  the end (`?s=…`), and a device that opens the address without it sees the
  page and hears nothing. a sample rate change in the daw mid-session now
  follows, so the phone keeps playing at the right speed.
- nothing leaves your network. the plug-in makes no request outside it.

## the two paths to the phone

- **lossless pcm**, the default: 48 khz stereo f32. the page reads it as a
  plain http body and plays it behind a jitter buffer. nothing is compressed.
  on a lan this is about 3 mbit/s.
- **opus**, the fallback for weak wifi: 48 khz stereo, 320 kbps, over webrtc
  with local candidates only. no stun, no turn, no server outside the lan.
- a resampler takes the host rate: 44.1, 48 and 96 khz all arrive as 48 khz on
  the phone.
- the jitter buffer sits at 60 ms on a good line and never goes below it. it
grows only when audio arrives too late: a repeated block raises it at once by
50 ms, up to 400 ms. after 5 s without a repeat it comes back down, so a weak
line keeps its buffer and a good line keeps the floor. in the test setup this
gives a delay of about 90 to 150 ms.
- if the queue empties, the last block repeats with a short fade and the
  stutter counter goes up by one. the sound does not stop.

## the phone page

- `latency: 136 ms total · 21 ms rtt`: the audio in the buffer plus what the
  browser adds on its own, then the round trip to the plug-in. the rtt shows on
  both paths, and the total alone until the first answer arrives. send the line
  with a report if the sound drops out.
- a small line: `stutter: 0 · buffer: 60 ms`.
- a meter: peak left and right, and short-term loudness in lufs. the peak
  holds its value until the display reads it, so the number is a true peak.
  the number is read twice a second and costs the sound clock nothing.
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
- macos 11 or newer, apple silicon and intel.
- a daw that loads vst3.
- a phone on the same wi-fi.

## known limits

- it was tested in a harness, not on a real phone over a real wi-fi. the
  numbers in the repo come from chromium on one computer, with a test tone in
  place of the daw. a real daw, a real iphone or android, and a real firewall
  prompt still have to be tried on a windows machine.
- the iphone needs one tap on the page to start, because ios blocks sound
  until the user touches the screen. after that it is not asked again.

## license

mit, 2026. free to use, change and share. the repo has a `LICENSE` file.

## feedback

straight to the maker, by email: renderdrx@gmail.com.
