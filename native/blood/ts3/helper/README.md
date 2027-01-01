# Opt-in Bloody TS process

Build from [the combined workspace](../README.md#build-and-test-offline).
Launch one sibling process per generation using an absolute executable
path, dedicated anonymous pipes and this exact argument vector after argv[0].

```text
--ts3 --server-pin HEX
--ts3 --server HEX
--ts3 --server first-use
```

HEX is the trusted operator's 64 lowercase hex digits for the selected
endpoint, as defined in the [driver contract](../README.md#helper-integration).
Keep it separate from the endpoint and JSON. The desktop uses `--server`
for host names and an explicit first use, then pins the verified identity.
The strict `--server-pin` form requires a numeric address. The existing test relay is a different executable.
The helper changes fd 0 and 1 to nonblocking and ignores SIGPIPE in its
own process. Use Linux x86-64 pipes, never shared terminal descriptors.

For `--server`, an unported DNS name uses `_ts3._udp` service discovery in the helper. Explicit ports, localhost and numeric addresses skip discovery. Missing records fall back to the original host. A root target indicates an unavailable service. Address selection uses increasing priority and weighted choice within a group, with IPv4 preferred. Resolution changes only the outgoing numeric endpoint.

Unsolicited self moves can include a plain explanation in the `roster` event's optional `error` field. Kicks and bans from the server end the connection and carry the reason in `disconnected`. Each automatic reconnect starts a new helper, generation and pinned login. A channel restore uses the normal tagged join and stored credentials.

## Framing and shutdown

Send one UTF-8 JSON object per LF. Use the existing connect, join, send
and disconnect [shapes](../README.md#helper-integration) and positive
session numbers. Start with connect. Keep stdin open to stay active.
No banner precedes the existing JSON events on stdout. There are no
payload diagnostics. The process calls `ts3.run` once for a readable
generation. A fresh generation requires fresh pipes and a new process.

* Exclude raw CR, NUL, empty records and lines above 1 MiB excluding LF.
  The first record and any later partial line each have a 2 s absolute
  deadline. Both schema violations and partial EOF fail framing.
  A valid connect rejected by the SDK carries the SDK's own reason.
* Stop on matching disconnect or EOF. Read buffered frames before
  interpreting HUP as EOF. Drop unsubmitted work on stop. At startup,
  a matching disconnect or EOF already readable with a valid connect
  prevents open. The pre-open check reads through would-block or EOF,
  with a ceiling of 256 reads of at most 16 KiB. Exhaustion fails closed.
  At a matching disconnect, immediately stop submitting work. Finish
  checking buffered input in the same call until EOF or would-block,
  even if the disconnect ends in the fourth read. The entire check
  has the same 256-attempt cap as pre-open. Exhaustion exits 4.
  A malformed complete record or a partial record at EOF exits 2.
  At would-block, discard any unfinished suffix and exit without
  waiting for later bytes or a writer close.
  Other generations with readable headers and repeated valid connects
  cannot change the active generation or replace the endpoint.
* Ordinary active checks perform one nonblocking write and up to four
  16 KiB reads. The driver takes one queued request per turn. Input holds up
  to 16 queued requests totaling 2 MiB excluding LF, plus connect and a
  partial record. The session accepts one operation at a time. Do not
  enqueue speculative work or replay on loss.
* Output holds up to 15 ordinary lines totaling 2 MiB and a separate
  1 KiB terminal slot, both counting LF. Each short write advances the
  head offset. New frames never interrupt a partial frame. Stop after
  500 ms without output progress or 2 s on a single head. After driver
  cleanup allow at most 1 s for final drain. Poll waits outside callbacks
  are at most 10 ms. These are monotonic budgets subject to scheduling.
* After binding, the driver attempts one `disconnected` event after
  cleanup. The process never repeats it from the return value. Before
  a readable positive generation and operation there is no event.
  A blocked or broken sink may lose the terminal. Handle missing events
  and truncated output as transport loss, never as delivery confirmation.

| Exit | Meaning |
| --- | --- |
| 0 | Matching cancellation or clean EOF, including EOF before connect |
| 2 | Invocation, framing or input deadline failure |
| 3 | SDK refusal, transport failure or SDK timeout |
| 4 | Pipe setup, I/O, capacity, terminal delivery or drain failure |

Output failure takes priority. A terminal event already read remains
authoritative for its generation. Exit alone never indicates login.

## Passwords and identity

Connect and join also accept the two additional fields `password` (canonical standard Base64 of the SHA-1 digest of UTF-8 bytes) and `remember` (boolean). Never log or put this reusable digest on a command line. The helper reads remembered credentials by fingerprint and channel ID, using channel zero for the server. It saves only after confirmed membership, and forgets a rejected stored digest. An unsuccessful save produces `password_error`.

An authenticated server refusal 1028 includes the verified server fingerprint in `server` on the disconnected event. Pin the retry to that fingerprint. A channel refusal 781 carries the failed join ID. Both report `wrong: true` when a digest was tried. Room snapshots include `locked` and preserve predecessor order within each parent.

On a security challenge the helper emits `security` with session, best numeric level, target as decimal text and attempts. Disconnect or EOF cancels work. A separate `--identity show -`, `--identity export PATH` or `--identity import PATH` invocation returns one public status line. The UI confirms replacement before invoking import. Export requires a new file.

## Voice controls

The desktop and helper use the same pipes for text and voice. After joining,
send a setup command scoped to the current session and joined room.

```json
{"op":"voice","session":7,"room":1,"action":"setup","input":"","output":"","on":true,"sound":true,"activation":false,"threshold":13}
```

With the same op, session and room, send the following actions. There is
no text operation ID. The helper ignores stale sessions and other rooms.

| Action | Fields and effect |
| --- | --- |
| setup | Select SDL names in input and output, empty for auto. Set focus with on, playback with sound, and mode as below. Starts muted unless resume_device names the exact unique input previously enabled for this session during a channel move. |
| devices | Refresh input and output names. |
| gain | Set input_gain and output_gain to 0–200 percent, default 100. Set noise and automatic_gain independently, both default false. Include the same fields in setup. Send tone on setup, levels, gain and listen with even (incoming levelling), preset (0 Flat, 1 Clear voices, 2 Less bass, 3 Night, 4 Custom) and bass, warm, mid, presence and high (−9 to 9 dB). |
| test | Set on while focused with meter and playback enabled. Stops transmission and plays capture locally. Starting and stopping both leave server microphone muted. Supply a fresh test_id and wait for the corresponding testing=true status before indicating local capture. Focus loss and leaving the meter stop testing. |
| mic, sound | Set on to enable that function. On mic enable, a nonempty input requires an exact match to the unique microphone name from setup. |
| focus | Set on to window focus. Losing focus releases a local PTT hold. Activation and global PTT continue. |
| ptt | Set on for press, false for release. Use a new hold_id per press and set background for desktop holds only. A matching stopped_hold in a voice event reports automatic closure without revoking microphone permission. |
| whisper | While focused and unmuted, set on with targets containing uid and ticket for people or room and name for channels. For a group whisper supply exactly one target with group (server, channel, commanders or everyone) and scope (1 current, 2 parent, 6 subchannels, 4 family, 0 whole server). Server and channel groups require group_id and name from whisper_groups on the current roster. The commanders list contains roster tickets. Release with on=false. Renew as for PTT. |
| record | Start with on, an absolute new .wav path in path and optional include_mic. Stop with on=false. Use a fresh record_id for each command. Set tracks for separate WAVs. |
| pause | Use the active record_id, on to pause and off to resume. |
| renew | Send the same hold_id every 250 ms while held. A one-second gap ends capture. Desktop holds expire after 10 seconds below threshold or 90 seconds total, with a local warning at 80 seconds. Renewals never start capture. |
| levels | Replace all local gains with levels, an array of up to 256 objects containing uid (server-scoped), volume (0–200), muted and optional priority. Include the same snapshot with setup. Supply friends and blocked as scoped UID arrays and policy 0 for everyone except blocked, 1 for friends or 2 for nobody. |
| mode | Set activation and threshold (1–100, default 13) for the quadratic RMS meter. |
| meter | Set on while showing input level. |

Each event carries session and room. `devices` lists inputs and outputs.
`voice`, `whisper_empty`, `device_lost` and `voice_error` replace the current snapshot of
mic, mic_device (the unique name selected at setup, empty if unknown or ambiguous),
sound, talking, whispers (scoped user IDs), record_id, record_state, record_frames (20 ms units), record_paused,
record_message and error (display text). Recording states are idle (0),
awaiting confirmation (1), recording (2) and clearing the server flag (3).
Roster people include a recording flag. A lost
device requires a new setup. The helper publishes `level` at most ten times
per second during monitoring. It drops meter readings under backpressure
and coalesces consecutive unsent talking snapshots behind the pipe head.
On `whisper_empty` show a short notice. Even with an empty list, send whisper off at key release to restore activation. Audio failures leave the text connection active.

Run the combined `./test` for offline verification. Its anonymous-pipe
reader models the bounded multi-read scheduling above. The staged helper
has a descriptor-free connection fixture in place of dialing. No production
fixture flag exists. Do not run the real helper with a usable endpoint
as part of offline testing. The stop-boundary regressions use Linux
packet-mode pipes and require permission to enlarge a private pipe
to 1 MiB. No global limit changes are needed on the test host.

## Channel files

The `files` request contains `session`, `id`, `kind`, `room`, `target`, `body`, `ticket` and `password`. Paths start at the channel root. The operations are `list`, `mkdir`, `rename` (new path in `body`), `delete`, `put` (size in `ticket`), `get`, `picture` (room zero) and `stop` (server transfer number in `ticket`). The connection helper reuses the joined channel credential or a remembered channel password for the verified server. Requests use a separate return code from messages and joins.

A matching `files` event returns either an error, a bounded list, or the negotiated transfer. The app supplies the local path and sends the latter through the stdin pipe of a separate `--transfer` helper. Keep transfer events private. They contain one-time server keys. The data connection uses the original server IP and the negotiated TCP port. Closing stdin cancels the transfer. Download staging files are created with mode 0600. A successful transfer publishes the file with a no-replace link, or atomic rename after explicit confirmation. Empty local paths are reserved for bounded in-memory server pictures.

A voice request with action `quality` and `on` true starts two-second reports on that helper. False, park, setup, join and disconnect stop them. A `quality` event contains `session`, `elapsed` and `ping` in nanoseconds (zero ping means no fresh response), UDP payload byte counts `received` and `sent`, and `packets` and `lost` for incoming voice and whispers in the preceding interval. Both packet counts zero means no voice sample. These counters do not report the far end's reception.
