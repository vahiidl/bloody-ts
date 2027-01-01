# TS3 voice

This library runs on the main thread of the standalone TS3 helper process.
The desktop uses [newline JSON](../helper/README.md#voice-controls) to
configure the helper. It uses `voice.idle` and `voice.prepare` to defer
SDL audio initialization until setup. The helper services the microphone,
network and playback on each turn. The output queue drives the mixer when
a device is open. Its refill threshold covers one hardware callback plus a
5 ms service turn, clamped to 10–100 ms of 48 kHz input. SDL is asked
for 256 frames per callback. The negotiated size determines the actual
refill threshold. With no speaker the mixer follows a monotonic 20 ms timer.

## Helper integration

Add `Dep { name: "voice", allow_ffi: true }` to a TS3 workspace consumer
that also depends on wire and ts3session. Provide `voice.Audio`,
`voice.Opus`, `std.Unsafe`, `wire.Native` and `std.os.Libc` where required.
The helper owns the SDL event queue. Do not run this pump on the desktop
event queue or share a session between threads or connections.

1. `voice.init()` returns an optional linear Session with no open streams.
   Enumerate physical devices with `voice.devices(true)` for recording or
   `voice.devices(false)` for playback. Display each ID alongside its name.
2. After `ts3session.ready(s)` and `wire.set_client_id`, call
   `voice.start(mut v,mut c,s,input,output)`. Use zero input for playback
   alone. Call start again to switch devices. A missing device, unsupported
   channel or pending move fails closed. Each start mutes the microphone.
3. Pass actual focus with `voice.focus(mut v,focused)`. Only an explicit
   user action should call `voice.mute_mic(mut v,false)`. Use
   `voice.ptt(mut v,.Press)`, `.Repeat` and `.Release` for key edges.
   Use .Global only for a verified portal binding. The driver enforces
   an expiring hold for both sources. Focus loss only stops local PTT.
   Always deliver key-up. Alternatively, `voice.voice_activation(mut v,true)`
   opens the unmuted mic even without focus on the next tick and checks RMS with
   200 ms hangover. It sends one preceding 20 ms frame on activation to
   retain quiet onsets. Mute, route and mode changes clear that frame.
   `voice.mute_output(mut v,muted)` controls playback.
   Closing a gate immediately destroys its stream. Check the boolean
   result on PTT and output mute and stop on device failure.
4. Call `voice.tick(mut v,mut c,s,std.sys.Clock.now())` every driver loop
   (about 5 ms), after wire.tick and processing ordered session commands.
   Drain `voice.take_talking(mut v)` for client, scoped UID and active state,
   including self. Unknown whisper senders are dropped. Coalescing reports
   the current set of speakers. On false, clear indicators and refresh
   devices and membership. Changes to room, codec, encryption, or device
   stop the call. Require fresh selection and opt-in before transmitting.
5. Call `voice.stop(mut v,mut c)` before moves, transport teardown or a
   manual stop. Clear talking indicators on stop. Consume the session
   exactly once with `voice.shutdown(move v)`. Hardware updates are
   best-effort clientupdate commands tagged with return_code=voice.
   Local audio gates operate independently of the server response.

The capture path sends ordinary channel voice. Use `channel`, `whisper`
or `group_whisper` with `wire.voice_id(c,is_whisper)` for explicit packet
construction, then `wire.send_voice` with flags 0, 1 or 0x21 respectively.
The desktop list picker calls `voice.begin_whisper` through the helper.
A scoped UID and current ticket identify an individual. Channel ID and
name identify a room. Both incoming types use `decode`. A local 3.13.7
server confirmed untagged error 1804 for no listening targets.

A single group recipient uses 0x21 for both speech and the end marker.
The two bytes select audience (0 server group, 1 channel group, 2 Channel
Commanders, 3 everyone) and scope (1 current, 2 parent, 6 subchannels,
4 family, 0 whole server). The eight-byte ID is zero for commanders and
everyone. Allow 474 encoded bytes after the header. Check roles against
the live group lists and never substitute a channel broadcast. The local
server verified current channel and server-wide routing, Guest and absent
groups and absence of commanders. Nested scope delivery and a positive
Commander were not exercised on that server. The Commander update field
comes from tsproto-structs 0.2.0 Messages.toml.

The same server confirmed `clientupdate client_is_recording=1` and
`client_is_recording=0` with tagged replies and public roster updates on
another client. Wait for both confirmations before opening the WAV.
Write at playout cadence after output gain and add optional sent samples
only once. Recording follows local mute and ends with the voice session.

The engine supports mono 48 kHz, 960 samples every 20 ms. Opus Music
uses mono input and downmixed output. No legacy speech codecs are decoded.
Each of 32 simultaneous streams has a 12-frame queue and up to three
consecutive concealed frames. Small devices reserve two initial delay
steps including a full packet already in the SDL queue. Larger devices
reserve more steps to cover the callback period. The mixer sums in
i32. Playback applies optional per-speaker RMS levelling, priority ducking,
personal trim and placement, then master volume, the local board and the
five-band equaliser. A linked limiter looks ahead within the decoded
frame, with a ceiling of 26,000 divided by the simultaneous server count.
It adds no frame delay. Recording excludes the local soundboard copy and
playback EQ. Echo cancellation sees the output after limiting. SDL queues are capped at six frames.

Run `blood check`, `blood lint` and `blood test --release` in the TS3
workspace. Its `./test SCRATCH_OUT` also builds a disposable SDL dummy
fixture. The normal unit suite opens no audio devices.

## Protocol sources

These are independent Blood implementations and hand-written vectors. The
following local Cargo registry references identify the protocol facts used.

- ReSpeak tsproto-packets 0.1.0, src/packets.rs, PacketType, Flags,
  CodecType, AudioData and OutAudio describe Voice (0), VoiceWhisper (1),
  new protocol (0x20), clear flag (0x80) and big-endian fields. Clients
  send a u16 audio ID, codec byte (0–5), optional whisper targets and data.
  Lists use two u8 counts, u64 channel IDs then u16 clients. Group targets
  use two bytes and a u64. Both server formats insert the u16 speaker ID
  before the codec and omit targets. Only codecs 4 and 5 are Opus.
- ReSpeak tsproto 0.2.0, src/packet_codec.rs and algorithms.rs describe
  copying the outgoing transport ID into the audio ID, independent packet
  counters per type, optional voice encryption and clear shared MAC.
  Incoming audio ID is the sender sequence, independent of server UDP ID.
  The wire package retains its [existing framing](../wire/docs/SOURCES.md)
  including the local 500-byte limit, even for list whispers. Clear media
  has no integrity protection. Only allow it in explicitly clear channels.
- tsproto-structs 0.2.0 declarations/Enums.toml (CodecEncryptionMode) and
  Messages.toml (InitServer, ChannelList, ClientUpdate) define per-channel
  mode 0, forced clear 1, forced encryption 2, channel_codec,
  channel_codec_is_unencrypted and client hardware and mute fields.
- tsclientlib 0.2.0 src/audio.rs treats zero or one data byte as an end
  marker. This implementation sends one zero byte.

## System libraries

- libopus 1.6.1 opus.h and opus_defines.h define the encoder, decoder,
  packet duration, NULL packet concealment and application constants.
- SDL 3.4.22 SDL_audio.h, SDL_atomic.h and SDL_events.h define S16LE
  streams, atomic slots and audio device events on Linux x86-64.
  SDL bindings and stream ownership adapt the project's audio branch
  bloody-ts-audio-1689da38. The paired latency harness is excluded.

## Microphone processing

Capture is mono signed PCM at 48 kHz. Noise filtering uses a 512-point real-input spectrum, a 480-sample sine window and 240-sample overlap. The power tracker follows dips faster than rises to limit attenuation during speech. Gain changes are smoothed independently per bin. A one-fifth amplitude floor retains some background. The delay is 240 samples. Muting or switching the filter clears the overlap to keep samples out of the next capture.

Automatic level uses a running speech envelope and estimated quiet floor. It interpolates gain over the frame, limits peaks, and releases added gain during pauses. This adds no buffer. Both processors run on the helper thread in Blood. The meter and activation decision precede automatic gain. Local monitoring uses the processed samples but bypasses the encoder.

Both options start off. Tests with steady broadband noise showed improvement. Clicks and quiet fan noise underneath recorded speech were less reliable. Automatic level can change syllable dynamics. Listen through headphones before enabling it for a call.

### Echo cancellation requirements

Echo cancellation remains deferred. The fan and impulse results above do not establish robust suppression, especially with automatic level enabled. A microphone-only filter cannot identify speaker playback.

* Capture the actual speaker reference after per-person and output gains, including alert audio from the separate cue stream. Map it to the capture clock using device queue depths, latency estimates and drift correction. Reset on a route change.
* Subtract an adaptive estimate of the acoustic path before noise reduction and gain. Freeze adaptation when both sides speak, during clipping or on reference loss. Never monitor a live test back into an adaptive reference.
* Measure echo return loss enhancement, near-end distortion with simultaneous speech, reconvergence after device or room changes, delay and CPU. Start with known delayed and convolved speech in a synthetic loop. Headphones are the current option for avoiding acoustic feedback.

## Measuring speech over loopback

From the app workspace, run `benchmarks/voice BUILD/bloody-ts-helper OUTPUT`
with a local test server already on 127.0.0.1:9987 and an empty unlocked
voice channel besides the entry channel. Use a short path to a fresh output
directory for the private sockets and WAVs. Allow about a minute. Run
without builds or other benchmarks to avoid scheduling stalls.

Requires Python 3, NumPy, the ALSA speech and noise WAVs under
`/usr/share/sounds/alsa`, PipeWire with pw-cat, pw-loopback, pw-link and
pipewire-pulse, pactl, dbus-daemon and WirePlumber 0.5 with its policy
profile. The script runs a private session bus, audio graph and virtual
devices. It drives three production clients over the desktop helper
protocol. It creates no channels and discards the temporary identities.

A single four-channel capture samples both mic sources and the B and C
speaker monitors. Cross-correlation aligns input and playback at 48 kHz.
Delay includes the virtual graph and the codec. The recording offset
includes time before the test phrase. SI-SDR measures the aligned
waveform after a scalar gain fit. The simultaneous test measures each
source against the mix, so the other speaker contributes to its error.
The script reports missing 10 ms speech blocks, missing edges and
adjacent-sample steps above 40% of full scale as a click indicator.
These signal checks do not assess perceived sound quality. The harness
discards the captures if another person joins the test channel.
