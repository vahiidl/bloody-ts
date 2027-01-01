# How Bloody TS works

Start in [native/blood](../native/blood). The desktop and the connection helper are separate programs. You can run the desktop with `--preview` to explore a fictional server without making a network connection.

## Follow one message

1. [main.blood](../native/blood/main.blood) selects the launch mode. [events.blood](../native/blood/events.blood) handles keyboard and pointer input, helper events and deadlines.
2. The desktop keeps one conversation and draft context per destination. Before submitting text it checks the recipient and the draft against the displayed state. Start with [chat_input.blood](../native/blood/chat_input.blood) and [send_readiness.blood](../native/blood/send_readiness.blood). Preserve these checks when changing focus or navigation.
3. [connections.blood](../native/blood/connections.blood) manages simultaneous connections. [helper.blood](../native/blood/helper.blood) starts a sibling `bloody-ts-helper` for a connection and exchanges newline-delimited JSON over private pipes. Events belong to one generation of a connection. A reconnect starts a new generation.
4. [ts3/helper](../native/blood/ts3/helper) resolves the server address and translates those records into calls to the [TS3 driver](../native/blood/ts3/driver). [session](../native/blood/ts3/session) handles commands, membership and replies. [wire](../native/blood/ts3/wire) handles UDP, identity verification and reliable transport.
5. The helper sends events back to the desktop. The desktop updates chat state, unread counts and the displayed conversation. Optional message history uses local SQLite. The helper handles [voice](../native/blood/ts3/voice) separately so drawing a slow frame need not interrupt audio.

## Follow one frame

The event loop waits for input, a connection update or the next deadline. In [presentation.blood](../native/blood/presentation.blood), `attempt_display` measures the window and composer before calling `desktop`. [desktop.blood](../native/blood/desktop.blood) picks the page and layers. Controls in [ui.blood](../native/blood/ui.blood) draw into a canvas and register hit areas for the same layout.

[paint.blood](../native/blood/paint.blood) draws text runs and pixels. Linux can present changed regions through shared buffers. Each reused buffer must also repair the regions changed since its last use. The displayed geometry and input targets become current together after presentation. See [interaction.blood](../native/blood/interaction.blood) for how a press stays attached to the control the user saw.

## Where to start

| Change | Entry point |
| --- | --- |
| A label or translation | [Translation guide](TRANSLATING.md) and [locales](../native/blood/locales) |
| A button, menu or page | [Design rules](design/README.md), then the corresponding page and its tests |
| Protocol behaviour | [TS3 package guide](../native/blood/ts3/README.md) and [offline fixtures](../native/blood/ts3/tests) |
| Desktop integration | Linux providers in `native/blood/linux_*.blood`, [native ports](../native/blood/ports) and [Omarchy plugin](../integrations/omarchy) |
| Build or install | [bin](../bin), [packaging](../native/blood/packaging) and [workflows](../.github/workflows) |

See [Contributing](../CONTRIBUTING.md) to build the app and run the offline tests.
