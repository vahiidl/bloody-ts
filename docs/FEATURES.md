# TeamSpeak 3, TeamSpeak 6, Discord and Bloody TS

Compared on 31 December 2026. “Today” covers the native Bloody TS client at `30343a8`. “Works” means an implementation exists for the stated scope. It does not certify every server or desktop. See the [native guide](../native/blood/README.md) for limits.

Two isolated clients on a local TS3 server exercised connection, private messages, formatting, emoji, link actions, reactions, save, search, jump and channel joining. Files, permissions, offline mail and settings were inspected without changing server data. Other entries use the client and helper source. Live audio quality, privileged changes, transfers, failures, external services and interoperability with official clients were not tested.

A later drawing pass compared the native client with `8269869` on a private 2560×1440 Wayland display. All 36 screenshots matched pixel for pixel across Default and Compact in light and dark, including the Add server dialog, Ctrl+K results and chat with emoji. The [native guide](../native/blood/README.md) explains how to check for increases in drawing work.

Letters and numbers refer to the sources at the end. **\*** means that the page refused automated reading, so the original comparison used its search summary. **?** means not confirmed: it may well exist. **Common**, and any other cell without a letter, is general knowledge without an official page behind it.

Labels describe how a feature can work. A feature can combine several mechanisms. A blank label means no specific dependency is flagged.

| Label | Works for | Others see |
| --- | --- | --- |
| **A** | A compatible TS3 server, subject to permission | The same thing in any client |
| **B** | Only you, on this computer | Normal text, or nothing |
| **C** | Bloody TS users among each other, through TeamSpeak's plugin messages | No standard client UI for the extra event |
| **D** | Needs a TeamSpeak 6 server, an account or an additional service | Depends on the service |

"Where" names the screen in [the design](design/bloody-ts.html). Open one with `#screen=name`.

## Connecting

| | TS3 | TS6 | Discord | Today | Label | Where |
| --- | --- | --- | --- | --- | --- | --- |
| Bookmarks, names, recent servers | Yes P | Yes 3 | Servers joined by account | Works | | `home` |
| Import from a local TeamSpeak 3 client | Source | ? | Different model | Review local bookmarks, folders, identities, contacts by UID and compatible whisper keys. Read-only [binary and text SQLite, INI and XML import](TS3-IMPORT.md) includes Flatpak. Imported bookmarks inherit the TS3 default and identity nickname when unspecified. Readable passwords need explicit opt-in and confirmation at sign-in | | Servers → Import from TeamSpeak 3 |
| Per-bookmark default channel, identity and audio profiles | Yes P | ? | Different model | Works. Multiple named bookmarks can share an address, each with a nickname, identity, default channel and voice profile. One login per address at a time. Devices, levels, talk mode, shortcuts and sounds follow playback | **B** | `home` |
| Public server directory | Common | ? | Discovery | Partly. Two offline test entries | **D** | Home |
| Lasting identity, import, export, level | Common | ? | Account instead | Works. Multiple named identities with separate keys, contacts, history, drafts and server trust. Copy the full ID from the row menu. Reassign bookmarks to the default identity when deleting another identity | | `profile` |
| Server and channel passwords, remembered | Common | ? | No, permissions | Works | | `srvpass`, `roompass` |
| Warning when a server's identity changes | ? | ? | Does not apply | Works | | `trust` |
| Reconnect by itself, back to your channel | Common | ? | Common | Works after a drop, with backoff and an attempt to rejoin by ID. Initial failures need a manual retry | **A** | `lost` |
| `_ts3` SRV and TSDNS names | Yes V\* | ? | Does not apply | Tries TS3 SRV, then TSDNS, then direct lookup for host names without a port | **A** | `failed` |
| Links that open the app, with channel | Common | ? | Account invites | Works. Copy channel link omits passwords. Desktop, chat and pasted ts3server links review the address, channel and nickname before connecting or switching voice | **B** | `add` |
| Several servers at once | Common | ? | One voice call, all chats | The dock separates the voice server from the viewed server with fixed Listen, Talk here and Leave controls. Chat identifies a different sending name. Per-person volume and mute work on listening servers. Leaving returns to an open server with a seven-second Reconnect option. Talk here or a successful channel join transfers voice. Sound groups per-bookmark listening, volume and mute. A global sound switch and one microphone destination apply across servers | **A** | `multi`, server rail |
| Order of servers | ? | ? | Yes O | Works. Drag a server onto another | **B** | Drag in the rail |
| Server folders | ? | ? | Yes O | Works. Group by dropping on another server in Home or the rail, reorder at the edges, edit names and colours, collapse with up to four server initials and combined unread and mention marks | **B** | Server rail and menus |
| Bookmarks and settings on every computer | Yes, myTeamSpeak Y\* | ? | Yes, account | Local backup and restore for bookmarks, folders, settings, profiles and contacts. Optional password-encrypted private keys. No account sync | **D** | Settings → Backup |

## Channels and server

| | TS3 | TS6 | Discord | Today | Label | Where |
| --- | --- | --- | --- | --- | --- | --- |
| Channel tree in the server's order, spacers, join | Common | Common | Voice channels | Works. A collapsed channel shows up to three speaking portraits and the number of additional speakers | | `server` |
| Selective channel subscriptions | Yes P | ? | Different model | Works. Choose Selected channels in the server menu to enable per-channel following. Unfollowed channels hide people and counts. Private replies to unseen senders use a fresh identity lookup. The joined channel stays visible. Choices return by server identity. Unseen rosters have no count. Notification rules stay separate | **A**, **B** | Server and channel menus |
| Topic, description, limit, codec | Yes P | ? | Topic | Works. Expand More details for codec and quality | **A** | `server`, `other` |
| Server details, welcome message, ping | Common | ? | Does not apply | Server details includes address, ping and the welcome message. Host messages follow the log, dialog and disconnect modes. PNG and JPEG banners require a click or prior approval for the same server and URL | **A** | `servinfo` |
| Connection quality | Yes P | ? | Yes | Dock signal shows a rolling minute from normal traffic, including time with the panel closed. Shorter histories show their duration. Without speech only ping is rated. Copy includes variation, incoming loss and UDP traffic. Outgoing loss is unavailable | **B** | `quality` |
| Create, edit, delete channels | Yes P | ? | Common | Works where allowed, including channel moves | **A** | `channelnew`, `channeledit`, `channeldelete` |
| Channel files, send and download | Yes P | Yes 6 | Files in messages F\* | Works where allowed. Folder management, chooser, multi-file drop, paste copied files or pictures, review, rename, fixed paging and Clear all with Undo. Ready files stay in their original channel until explicitly moved. Upload permission warnings, a Transfers view in Files with progress, speed, pause, retry, Open folder and partial download resume (uploads restart), and inline image previews. Enter and the send arrow submit the same batch. After every upload is confirmed, the caption goes in the same post as the first file link. Refusal keeps the caption and offers Send text only or Remove picture. The sender sees a local preview alongside the channel file link. Private chats explain the limitation | **A** | `files`, clip in the message field |
| Edit the server's settings, temporary passwords | Yes P | Temporary passwords 1 | Common | Editable settings and time-limited guest invitations with a start channel, where permitted | **A** | Server settings |

## Voice

| | TS3 | TS6 | Discord | Today | Label | Where |
| --- | --- | --- | --- | --- | --- | --- |
| Talk, push to talk, voice activation, devices | Common | Yes 6 | Yes K | Works. Device selection and a local mic test are available before connecting | | `voice` |
| Push to talk while a game is in front | Common | Common | Yes K | The first use of the key after joining offers desktop use. Voice also has a switch under Push to talk. Uses the desktop shortcut portal where available on Wayland or X11. Voice offers Add and Undo for Hyprland. Mouse side buttons work in the focused app and with Hyprland bindings. Other desktops choose their own trigger. Desktop holds stop after 10 seconds below threshold or 90 seconds total, with a local tone and a visible warning at 80 seconds | | `keys` |
| Incoming voice balance | | | | Automatic peak limiting, optional Even out voices before individual volume, priority speakers lower others by 12 dB | | Voice and person menu |
| Playback equaliser | | | | Flat, Clear voices, Less bass, Night and five custom bands with a local test sound | | Sounds → Equaliser |
| Volume and mute per person | Yes P (mute), R (volume) | ? | Yes O | Works | | `person` |
| Whisper lists | Yes P, W | ? | No | Named people and channels or a group whisper to server groups, channel groups, Channel Commanders or everyone. Choose this channel, parent, subchannels, channel family or server. The dock names the active list. Server-wide warnings appear beside Save. Drafts survive Settings navigation. The dock marks empty lists and pauses activation until release. Includes receive rules, focused keys, Commander toggle and CC badges | **A** | `whisper`, `whispering` |
| Noise reduction, echo cancelling | Yes R (part) | Yes 6 | Yes N\* | Available. Echo cancellation is experimental | **B** | `voice` |
| Record, one file or one per person | Yes P, R | Yes 5 | ? | Yes. Mixed or separate synchronized WAVs, pause, timer and shortcuts. The timer opens controls and Stop ends recording | **A**, **B** | `record`, `recording` |
| Soundboard through your own mic | Plug-ins | ? | Yes K | Works. A dock panel keeps chat visible. Three built-ins and local WAV clips replace mic audio during play. The headphones on each dock tile preview that clip privately with the mic off | **A** | `sounds` |
| Moderated channel, ask to talk | Common | ? | Stage channels | Works where allowed. Ask to talk and allow a request | **A** | `moderated` |
| Small voice window over a game | ? | ? | Overlay, Windows G | Works with desktop-dependent stacking and a regular window fallback | **B** | `mini` |
| Own mic, sound and other keys | Yes P | ? | Yes K | Works. Push to talk, mute microphone, mute sound and hold to mute can use the desktop shortcut portal. Shortcuts includes a 0–500 ms focused talk release delay, whisper reply, mode, channel and volume keys. The dock distinguishes hold to mute from Mic off. Failed requests show a reason and Retry on the row. On Hyprland, Copy gives the Lua or .conf binding for a registered action. Focused keys work without the portal | **B** | `keys` |
| Screen and camera sharing | No | Yes 1, 3. Screens need a TS6 server, says one user 2 | Yes S\* | Missing. TS3 alone cannot deliver native TS6 streams | **D** | |
| Calls outside a server | No | Yes 5 | Common | Missing. No off-server signalling service | **D** | |
| 3D sound | Yes P | ? | No | Optional per-person position map for stereo headphones. Left/right timing and level, distance and rear shading. Recording stays mono. Off by default | **B** | Person menu → 3D sound |

## Chat

| | TS3 | TS6 | Discord | Today | Label | Where |
| --- | --- | --- | --- | --- | --- | --- |
| Channel, server and private messages | Common | Yes 6 | Common | Works, with guards for the receiver. Ctrl+U groups held input by chat and can put it back at its verified destination. Closing asks only about unsent messages and running uploads, even in search or settings. | | `server`, `pm` |
| Several messages in a row under one name | Common | ? | Common | Works | | `server` |
| Click links, select and copy text | Common | Common | Common | Works. Link actions and text selection | **B** | `messagemenu` |
| Bold, italic, code, shown and sent | Common, BBCode | Yes 4 | Yes M\* | Works for a subset of BBCode and Markdown. Recipients render according to their client | **A** | `replied` |
| Emoji picker and `:names:` | ? | Yes 3 | Common | Works. Picker and named shortcuts | **B** | `emoji` |
| Reply | ? | Yes 4 | Yes M | Sends a plain quote. Click it to highlight the one matching earlier message in this chat, then use Back to reply. Missing or ambiguous matches show a notice | **A** | `reply`, `replied` |
| Mentions and own keywords | ? | Yes 3 | Yes O | Matches local names and keywords. In channel chat, suggestions for other rooms open a private draft on request | **B** | `replied`, `alerts` |
| Pictures and link previews | ? | ? | Attachments M | Immediate local preview of sent pictures, received channel pictures on click or automatically by preference, enlarged viewer, one-time web image previews. No general page embeds | **B** | `preview` |
| Keep history on this computer | Common | Yes 1 | On their servers | Works. Opt in to local unencrypted storage for 7, 30 or 90 days | **B** | `privacy` |
| Search messages | ? | ? | Yes M\* | The Messages tab searches the session and retained history. Narrow to this chat, person, conversation, date or links. Back to results restores the query, filters and selection. Saved messages and privacy settings are here too | **B** | `search` |
| Save a message | ? | Pinned messages 1 | Yes, with reminders I | Local saves and timed reminders work even with history off. Set a time alone or a date and time. Snooze adds time to an upcoming reminder or runs from now if due. Inbox offers Undo for upcoming changes. No shared pin | **B** | `saved` |
| Unread, Mentions and Reminders | ? | ? | Yes O | Works across connected servers. The bell counts private messages and mentions outside Quiet. Other activity shows a dot. The welcome is excluded. Reading mentions keeps other messages unread. Due reminders stay on the bell until Open, Snooze or Done. Jump to the first unread message without moving voice, return to the list, mark conversations read or mark unread from a received message | **B** | Bell on Home and beside Find, Ctrl+I, message menu |
| Offline messages | Yes P | ? | Messages wait anyway | Works where allowed. Separate server mailbox with read, compose, reply and delete | **A** | `inbox`, `mailnew` |
| Reactions | No native support | ? | Yes M | Bloody TS peers in private chats and joined channels | **C** | `react`, `replied` |
| Typing indicator | Private chat | ? | Common | Native private notices and Bloody TS channel notices. Sending is opt-in | **A**, **C** | `replied`, `privacy` |
| Edit and delete sent messages | No | Edit yes 5 | Yes M | Missing. Peer corrections cannot recall the original on other clients | **C** | Not drawn |
| History from before you came, groups outside a server | No | Yes 6 | Common | Missing | **D** | |

## People and running a server

| | TS3 | TS6 | Discord | Today | Label | Where |
| --- | --- | --- | --- | --- | --- | --- |
| Recent activity | ? | ? | ? | Server menu, People and mail, shows the last 128 observed joins, leaves, moves, kicks and name changes on this connection. Filter by person or event, then open a person or channel. In memory only | **B** | `servermenu` |
| Menus on people, channels, server, yourself | Common | Common | Common | Works. Includes management actions where available | **A** | `menu`, `channelmenu`, `servermenu`, `self` |
| Poke | Yes P | ? | No | Works. Reply opens a private message | **A** | `poke`, `poked` |
| Away with a message, change nickname | Yes P | ? | Status D\* | Change while connected. The client also shows the name accepted at login and retries a taken nickname once | **A** | `away`, `self` |
| Friends, blocked, own name for someone, notes | Common | Contacts, own names 1, 3 | Names and notes yes L\* | Works. Local contacts keyed by UID | **B** | `contacts`, `contact` |
| Profile pictures and group icons | Yes P | Common | Common | Choose, drop or paste a picture. Drag and zoom to crop, or Reset to centre. Preview the channel-list size beside your nickname. Set or remove it where permitted. Displays avatars and channel icons. Shows up to three server and channel group icons in the tree. Hover for names or open Person details | **A** | Your name → My profile → My picture |
| Groups: see and give | Yes P | ? | Roles | Works where allowed. Bind one of your server groups to a customizable join or leave shortcut | **A** | `person`, `groups` |
| Move, kick, ban | Yes P | ? | Common | Ctrl and Shift select people to move, kick or message together. Bans remain individual | **A** | `move`, `kick`, `ban` |
| Ban list, complaints | Yes P | ? | Bans | Works where allowed. Includes complaint submission and review | **A** | `bans`, `complaints`, `complain` |
| Privilege key | Common | Yes 1 | No | Redeem a key or, with permission, list, create, copy and remove one-use keys for server and channel groups | **A** | `privkey` |
| Edit permissions and inspect their sources | Yes P | ? | Common | Filterable effective permissions and sources for visible people in their current channel or yourself in a chosen channel. Direct editors for groups, channels and people. No channel-specific per-person editor | **A** | Permissions |
| Richer profiles | myTeamSpeak badges | ? | Common | Person details combines the avatar, description, groups, country, online and idle times, shared current channel, local volume, note and nickname. Server fields appear when available. No myTeamSpeak account badges | **C** | Person menu → Person details |

## The app

| | TS3 | TS6 | Discord | Today | Label | Where |
| --- | --- | --- | --- | --- | --- | --- |
| Search with Ctrl+K or Ctrl+F | ? | ? | Yes K | Everything fills one scrolling list with ranked names and message excerpts. Counted links open each category, and saved messages show a bookmark. Filter by type, revisit recent choices or use Ctrl+Enter to join a channel | **B** | `find` |
| List of all shortcuts | ? | ? | Yes K | Works. Ctrl+/ shows commands, fixed gestures and an In other apps switch for each desktop shortcut | **B** | `shortcuts` |
| Notifications and sounds | Common | Yes 1 | Yes D | Works in-app. Desktop alerts require a notification service | **B** | `alerts` |
| Choices per server and channel | ? | ? | Yes D | Works. Server and channel rules plus timed quiet for servers, channels and private chats. Crossed bells show the end time. Change the duration or turn it off from the menu. Unread marks still count | **B** | `notify` |
| Do not disturb | ? | Yes 1 | Yes, with a timer D | Works. 15 minutes, 1 hour, 8 hours, until local midnight or until turned off. Notifications lists active quiet periods across restarts | **B** | `dnd`, `alerts` |
| Sound packs | Yes, from the community Z | ? | ? | Three built-in sets, WAV folder import, per-event selection and preview. Optional low background noise during playback silence has a level slider and starts off | **B** | Settings → Sounds |
| Hide private details while streaming | ? | ? | Yes T\* | Works. Settings → Privacy → Hide private details. Esc restores the view | **B** | `streamer`, `privacy` |
| Themes | Yes, skins Z | Yes 6 | Yes E | System follows live Omarchy colors, type, scale and corners, or the desktop light or dark preference. Manual Dark and Light in Appearance | | `look` |
| Message text and spacing | ? | ? | Yes E | Appearance previews text at 12–22 px and extra spacing at 0–10 px in either layout. Ctrl+plus and Ctrl+minus resize chat. Ctrl+0 restores the layout default | **B** | `look` |
| Two sizes | ? | ? | Display controls E | Works. Default and Compact | **B** | `look` |
| Omarchy bar and local controls | — | — | — | Event-driven headset, speaker list, voice controls and bookmarks. Optional keep running on window close. [CLI reference](../native/blood/packaging/README.md#omarchy-and-keyboard-bindings) | **B** | Settings → Appearance |
| Plug-ins | Yes P | ? | Bots | Missing | **B** | Not drawn |

## How the peer features work, and their limits

### Searching messages

Use the buttons or type a query such as `from:"Alex Lee" in:Lobby after:2026-03-01 before:2026-04-01 has:link notes`. Use quotes for names containing spaces. Up and Down move through suggestions. Enter or Tab accepts one. Click a filter to remove it. Dates use the local calendar and exclude the named day. With history off, only messages still in this session are available. Turning history on adds messages kept on this computer for the selected period.

### Reactions and typing

Only Bloody TS users see reactions and channel typing. Settings → Privacy lets you disable reactions, hide typing notices and opt in to sending typing notices. Sending starts off.

On the local TS3 server, `clientchatcomposing clid=…` produced a private `notifyclientchatcomposing` event with the sender’s client ID and UID. We use that native notice for private chats. For channel typing and all reactions, TS3’s plugin interface [P] delivered `notifyplugincmd`, separately from chat. We use `plugincmd` with name `bloodyts` and target mode 0 for the joined channel or 2 for one client. A client without reaction support received just one text event for each actual message. We never fall back to sending text. We skip server-wide chat and channels you have not joined.

TS3 has no shared message ID or native reactions. The version 1 plugin data contains the channel ID (zero for a private chat), then `t` for typing or an add/remove action, receipt time in seconds, SHA-256 digest of the server-scoped sender UID and original message, and an emoji name. An action must identify exactly one live message in that conversation within five seconds of the supplied time. Repeats, delayed delivery or different clocks can prevent a match. People who join later miss earlier actions. Local history can restore previously seen reactions but cannot synchronise them. A server acknowledgement confirms the command only. It cannot tell us whether the other person runs Bloody TS.

Plugins can read or imitate these commands, which reveal the app in use. The helper checks the server-provided sender identity, live connection and room and limits incoming activity to three per sender and twelve total per second. The UI limits each person to five reactions per message and each message to 64. Typing expires after five seconds and sends at most once per 3.5 seconds while editing. Server flood policies still apply.

The TS6 beta material reviewed here [1, 3] describes chat features such as pinned messages. It does not establish a reaction protocol or channel typing on TS3 servers. TS6 account and community chat have no verified mapping onto these TS3 events, so we claim no TS6 interoperability for the extensions.

## States in the design

The design shows empty, loading (after half a second), not allowed and failed states. They are drawn once under Shared parts, and as `#screen=files:empty`, `files:loading`, `files:denied` and `files:error`. The same works for `inbox`, `bans`, `search` and `saved`. A command you may not use is left out of a menu if the server says so beforehand, and is explained in words if it refuses afterwards.

## Sources

**Read in full or in large part**

- **P** TeamSpeak 3 plugin interface: [functions](https://raw.githubusercontent.com/teamspeak/ts3client-pluginsdk/master/include/ts3_functions.h), [definitions](https://raw.githubusercontent.com/teamspeak/ts3client-pluginsdk/master/include/teamspeak/public_definitions.h), [more definitions](https://raw.githubusercontent.com/teamspeak/ts3client-pluginsdk/master/include/teamspeak/public_rare_definitions.h). It shows what the official client can do, not how its windows look. Setting away and nickname goes through general variables, which the headers do not explain
- **1** [TeamSpeak 6 beta 1](https://community.teamspeak.com/t/teamspeak-6-0-0-beta1-screen-camera-sharing-communities-design-overhaul/54925) and **3** [beta 3](https://community.teamspeak.com/t/teamspeak-6-0-0-beta3-foundation-i-update/62417/1), first page of each thread
- **2** [A user's answer](https://community.teamspeak.com/t/is-teamspeak-6-backwards-compatible/57425): TeamSpeak 6 connects to TeamSpeak 3 servers, and screen sharing needs a TeamSpeak 6 server. Not an official statement
- **6** [teamspeak.com](https://www.teamspeak.com/en/) feature page
- **K** [Discord on shortcuts](https://discord.com/blog/how-to-use-keyboard-shortcuts-on-discord-create-custom-keybinds)

- **I** [Discord bookmarks and reminders](https://discord.com/blog/discord-patch-notes-november-9-2026)

**Additional references**

The original search summaries are marked with an asterisk in the tables. The update also checked releases 4, 5, [5.3](https://community.teamspeak.com/t/teamspeak-6-0-0-beta5-3-quality-of-life-hotfix/66024), 3.5.0, W, Z and Discord’s notification guide, display guide, overlay, message API and folder guide. Support pages linked alongside them may still be summary-only.

- TeamSpeak: **4** [beta 4](https://community.teamspeak.com/t/teamspeak-6-0-0-beta4-foundation-ii-update/64497), **5** [beta 5](https://community.teamspeak.com/t/teamspeak-6-0-0-beta5-foundation-iii-update/65513), **R** client release notes [3.3.0](https://forum.teamspeak.com/threads/139989-Pre-Release-TeamSpeak-Client-3-3-0) and [3.5.0](https://community.teamspeak.com/t/teamspeak-3-client-3-5-0/3964), **V** [SRV names](https://support.teamspeak.com/hc/en-us/articles/360002711418-Does-TeamSpeak-3-support-DNS-SRV-records), **W** [whisper lists](https://community.teamspeak.com/t/whispers/26509), **Y** [myTeamSpeak sync](https://support.teamspeak.com/hc/en-us/articles/360002712518-myTeamSpeak-Sync-I-lost-my-Items-Bookmarks-Identities-etc), **Z** [skins and sound packs](https://community.teamspeak.com/c/teamspeak-3/skins/22?page=4)
- Discord: **B** [soundboard](https://support.discord.com/hc/en-us/articles/12612888127767-Discord-Soundboard-Guide-Using-Adding-and-Managing-Sounds), **D** [status](https://support.discord.com/hc/en-us/articles/227779547-Changing-Online-Status) and [do not disturb](https://discord.com/blog/how-to-manage-your-discord-desktop-notifications), **E** [display settings](https://discord.com/blog/making-discord-on-desktop-look-just-right-display-settings-to-ease-the-eyes), **F** [files](https://support.discord.com/hc/en-us/articles/25444343291031-File-Attachments-FAQ), **G** [overlay](https://discord.com/blog/how-to-use-discords-in-game-overlay-to-talk-while-playing-on-pc), **H** [notifications](https://support.discord.com/hc/en-us/articles/215253258-Notifications-Settings-101), **L** [limits for notes](https://support.discord.com/hc/en-us/articles/33694251638295-Discord-Account-Caps-Server-Caps-and-More), [bookmarks](https://support.discord.com/hc/en-us/articles/26442819646999-Message-Bookmarks-and-Reminders) and [friend nicknames](https://support.discord.com/hc/en-us/articles/12620128861463-New-Usernames-Display-Names), **M** [messages](https://docs.discord.com/developers/resources/message) and [formatting and search](https://support.discord.com/hc/en-us/articles/31232432266647-Discord-Commands-Shortcuts-and-Navigation-Guide), **N** [noise](https://support.discord.com/hc/en-us/articles/360040843952-Krisp-FAQ), **O** [folders](https://discord.com/blog/9-tips-for-hanging-out-on-discord), **S** [voice and streaming](https://support.discord.com/hc/en-us/articles/33030151293079-Discord-Voice-Video-Streaming-Guide), **T** [streamer mode](https://support.discord.com/hc/en-us/articles/218485407-Streamer-Mode-101)

**Limits of the comparison**

- TS6 beta 5 documents multitrack recording and direct calls. A TS6 feature announcement alone does not establish that it works on a TS3 server.
- TS6 support for whisper lists, channel typing, reactions and message search on a stock TS3 server remains unconfirmed here.
- The direct-sharing notes do not establish which addresses participants see.
