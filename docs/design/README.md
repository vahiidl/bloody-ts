# Bloody TS design, version 3

Open [bloody-ts.html](bloody-ts.html) in a browser. It is one file and loads nothing from the network. The bar at the top switches the theme, **Default** or **Compact**, the **Grid**, a monospace or text font, and square corners. **Try it** opens a screen at full size, where buttons, menus and the dock respond.

One screen alone: `bloody-ts.html#screen=server&theme=catppuccin-latte&size=compact&grid=1`. More switches: `font=text`, `corners=square`, `info=0` closes the details, `hover=1` shows a hovered row, message and tile, `set=small` is a quiet server with one other person, the case that easily looks empty, and `set=big` has 30 bookmarks and more than 100 channels (`y=700` scrolls them). Add a name after a colon for a person or channel: `screen=pm:Nora`, `screen=other:Minecraft`. The narrow version starts below 720 px.

This is the target, so many screens show features that do not exist yet. Show a part in the app only when its feature works.

## The idea: one ground, one lit sheet

Version 2 was four gray boxes side by side, split by lines, with one text size and an accent washed out to near white. Version 3 has two planes:

- **The ground** carries everything you navigate with: rail, sidebar, details. They have no fill of their own and no line between them.
- **The sheet** lies on it and holds what you read. It is the theme's own background, inset by `frame`, with rounded corners and a faint rim. It is the only large lit area.
- **The dock** is one card on the ground, under rail and sidebar.
- **Menus and dialogs** float: one step lighter, with a clearer rim. No shadow.

## Rules

1. **One frame everywhere.** Home and Settings use the same frame, so nothing jumps when they open. The dock is never covered by a page. Headers have no line below them. All header centres are on one line. The title of a page, and its button, stand on the lines of its content. Only the Close of Settings stays at the sheet's edge.
2. **A card has a reason.** It groups controls that belong together, or it is one thing you can press. It has a fill and no outline. Lists of people, messages and facts are not cards.
3. **A row that can be hovered has no divider. A row with a divider is never hovered.** The hover fill reaches past the content on both sides, `inset` in the sidebar and menus, `reach` on the sheet, and has rounded corners. A menu divider keeps `menu_pad` free above and below.
4. **One set of steps for every surface.** Hover, pressed, selected, button, divider and field outline are measured from the surface they stand on, see Colour. A button is measured from the hovered row, so it is visible on the row in every state.
5. **One signal per state.**

   | State | Signal | Not |
   | --- | --- | --- |
   | Your voice is in this channel | Green headset in place of its icon. A neutral ear on a server you only listen to | Bar, fill, the word Joined |
   | Shown now | Row filled with an accent tint, its icon in the accent | Bar, outline, semibold |
   | Pointer over it | Neutral fill | |
   | Keyboard focus | 2 px accent ring. This is the only use of a ring in the accent | |
   | Talking | Green ring on the picture. Compact: green bars in its place | Bold name, second icon |
   | Mic or sound off, others | Quiet gray icon at the right | Red |
   | Your mic or sound off | The dock button in soft red with a red icon, and the words | Solid red |
   | Unread | Number in the accent, semibold name | |
   | New messages | The word New at the left, then one accent line | |
   | You talk on this server | Full tint and a green headset, bottom right | |
   | You only listen on this server | Full tint and a neutral ear, bottom right | Green |

   A state the pointer or the keyboard adds may join another: a selected row can be hovered and focused.
6. **The accent is the theme's own colour, unchanged.** It is moved only if it falls below 3:1 on a surface. It marks the main button, focus, links, what is shown, what is on, and what is unread. Everything else is neutral. At most one filled accent button per card or dialog.
7. **Colour also comes from people and servers.** Six tints, none of them green, red or yellow. People are circles, servers are squares. A server at rest has a quiet tint of its own colour, a connected one the full colour. The card of a person or server, and the start of a private chat, carry their tint.
8. **Green is live voice, nothing else.** Red is your own mic or sound being off, a refusal, or a destructive action. Yellow is uncertain. Each also has an icon or words, because some themes are gray.
9. **Three levels of text.** Titles are semibold: 22, or 16 for a page and a section. Names and controls are 14, in full ink. Side information is 12 or `dim`. Semibold is only for titles, names of people and servers beside other text, buttons, and unread. A setting's name is regular. No capitals. This also works in a monospace font, where weight and size are the only differences.
10. **Space groups things.** Small steps inside a group, `section` between groups. A heading stands close to its own card and far from the one above.
11. **A chat fills the sheet, a page is centred.** In channels, server chat and private chat the header, messages, reply strip, receiver and field all start and end at `gutter`. There is no longest line. Home and lists use `page_max`, Settings `set_max`, connecting `ask_max`, each in the middle.
12. **A menu or dialog names who it acts on.** Destructive commands come last, in red, and Cancel has the focus. A menu starts with what is used daily. What needs rights is behind **Manage**, which opens beside its row.
13. **Say who will read it.** While there is text, the line above the field names the receiver and the server. Keep every existing draft guard:
   - A saved draft stays locked until the display check confirms it was shown. If that fails, offer Check and Copy. On X11 it can be edited and copied, not sent.
   - Sending again needs the same connection, that conversation open, the channel joined, and a second step that names the receiver. Private receivers are shown with their ID there.
   - An unconfirmed message is handled, not discarded, and a copy is kept. Discard asks once more.
   - Closing with unsent messages starts on Cancel. Discarding takes two steps.
   - A draft never moves to another connection.
14. **Opening a page changes nothing.** Home and Settings keep the connection and the mic as they are. Closing Settings returns to where you were.
15. **Say where you talk, in words.** See The dock.

## The dock: who can hear me?

One glance must answer this, in both sizes. The first part has two lines:

| | Text | |
| --- | --- | --- |
| Line 1 | `You talk in` | 12 px, `live`, with a green headset on the rail line |
| Line 2 | `Night Shift · Lounge` | 14 px semibold, `ink` |

- The words are `You are in`, in `dim` with a gray headset, whenever nobody can hear you: mic or sound off, paused, away, no mic, listening only. While you whisper they are `You whisper to` and the name. While the connection is lost they are `Reconnecting to`.
- Too long for one line: the server moves up behind the first words, and the channel has line 2 for itself. The channel is cut last.
- Then one line of `dock_ear` for each other server: ear, `Listening to Alder Crew`, and **Talk**, which moves your voice there. If the name would be cut, Talk goes: the button **Talk here** also stands above the field when you look at that server. A recording and a whisper to you use the same kind of line, so they never replace where you talk.
- The latency is in the server's details. The dock shows it only when it is the problem.
- Compact, the line with your name: the state has its room first (60 for `Mic off` and `All off`), then the name is cut. A name that would get less than 48 goes, the picture and the state stay.

## Messages

- **Actions.** The toolbar starts 12 px after the end of the text, centred on its last line, so it is near the text and never on it. For a message of one line it also clears the name and time. It is part of the row: the row stays hovered while the pointer goes to it, and it does not move until the pointer leaves the row. If it does not fit, one More button takes the place of the picture or the time and opens the same actions. Nothing wraps again on hover.
- **Date and New.** The date stands after a short line of `rule_lead`, then a divider to the right gutter. New stands at the left gutter, then a line in the accent.
- **Long text** wraps at the gutter and gets the line height `msg_wrap`. A long address breaks. Code keeps its lines and scrolls sideways.
- **The start card** is as wide as its text, at most `start_max`, and stands at the left gutter. A channel you are not in shows the same card with Join, and its field says that you must join to write.
- **Reactions** carry the Bloody TS mark in the toolbar, with "Only Bloody TS users see reactions" on hover and focus. Each emoji has a name for screen readers.

## Home

- Tiles only while every row of them is full: three in a row if three of `tile` fit and the number divides by three, else two for an even number. Otherwise, always in Compact, and above 12 servers, they are rows.
- The rows have **Filter servers** above them when they are long or Compact, and the saved folders as headings.
- A connected server says **Open** instead of Connect, and `You talk in Lounge` or `You listen here` instead of the last visit.
- Three quiet links end the page: import, public servers, microphone.
- The rail keeps Home on top and Add at the bottom. The servers scroll between them and the shown one is scrolled into view.

**Right behaviour of a bookmark in the app.** A click on a tile or row selects it. Only Connect, a double click, and Enter on the focused bookmark join. The three dots are a target of their own, 32 or 28, that keeps the click and the key for itself. Their menu: Connect, Edit, Move to folder, Copy invite link, Remove.

## Dialogs and layers in the app

- A dialog takes the real focus when it opens: Cancel if the action can't be undone, else its first field or the chosen row. The ring is drawn only where the focus is.
- Tab and Shift Tab go round inside it. Nothing behind it takes a click, a key or the wheel.
- Escape closes only the top layer, and so does a click beside it: menu, then dialog, then details over the sheet. It never does the action.
- Then the focus returns to what opened it, such as the person's row.

## Large windows

- From 1920 wide the sidebar and details are wider, and Home and Settings start 6% of the height below the header.
- Details stand beside the sheet, open until the user closes them, while the sheet keeps `sheet_min`: from 1240 wide, Compact 1116. In a narrower window they open on request over the sheet, and Escape, a click beside them or Close shuts them.
- A chat with few messages sits at the bottom, just above the field. It begins with a card: the picture, the name, and who can read it. The empty part above is calm sheet, not an unfinished list.

## Features and where they live

The main screen stays calm: rare actions are in menus and settings, and a state shows only while it lasts. [FEATURES.md](../FEATURES.md) gives each feature its label, its screens and its place in the building order.

| Place | What is there |
| --- | --- |
| Dock | Voice, mic, sound. While they last: whispering, recording with its Stop button, do not disturb, connection lost |
| Your picture | Away, do not disturb, hide private details, nickname, soundboard, small voice window, record |
| Server name | Details, offline messages, files, notifications, invite link, bookmark, disconnect. Manage: create channel, bans and complaints, privilege key |
| Right click on a channel | Join, details, files, invite link, notifications. Manage: create, edit, delete |
| Right click on a person | Message, poke, volume, mute, details, contact and note. Manage: groups, move, complain, kick, ban |
| Right click on a message | Reply, react, save, open or copy the link, preview, copy |
| Message field | Clip and emoji. The clip puts a file in this channel's files and sends its link. Private and server chat have no clip, because TeamSpeak keeps files per channel |
| Header | Search in kept messages, details |
| Beside Find | The bell: the Inbox with unread, mentions and reminders of every connected server. Private unread, only while that group is scrolled away: it jumps back to it |
| Sidebar | Offline messages, only while one is unread |
| Home | Servers, public servers, contacts, client identity, saved messages |
| Settings | Talking: voice, whisper, soundboard, recording. App: appearance, notifications, sounds, shortcuts. Your data: privacy, client identity, backup, about |

Three rules for them:

- **Say who can see it.** The Bloody TS mark stands beside everything that only Bloody TS users see. Without the mark, every TeamSpeak client sees it.
- **Send what others can read.** A reply is a quoted line, formatting is BBCode, an emoji is a character. Nothing depends on the receiver using this app.
- **Load nothing by itself.** A preview waits for a click, because its site then learns the user's address.

Lists that come from the server have four states: empty, loading, not allowed, failed. See Shared parts, or `screen=files:empty`, `:loading`, `:denied`, `:error`, also for `mail` and `bans`. What this computer keeps has no permission and no server to fail: `search:error` and `saved:error` say that the messages could not be read here, and `search:off` leads to Privacy. `inbox:empty`, `contacts:empty` and `soundboard:empty` are the other empty ones.

Find stays above the scrolling channels. If the server's name would be cut, the number of people goes to the details. Compact Find shows `Find  Ctrl K` on hover and focus.

Fixed sizes of the small panels, the same in both densities: emoji 344 wide with 36 px cells, sound buttons 40 high, small voice window 224 wide with 28 px rows, reactions 24 high. The soundboard is as wide as rail and sidebar, less 16.

**Not drawn, on purpose:** what needs a TeamSpeak 6 server or an account (screen and camera sharing, calls, groups outside a server, sync), editing and deleting sent messages, richer profiles, server folders, 3D sound, plug-ins, the permission editor and server settings. FEATURES.md says why.

## Two sizes

Default gives people pictures and room. Compact is a second layout, not a smaller copy: message text is one step smaller, all other text keeps its size.

| | Default | Compact |
| --- | --- | --- |
| Message | Picture, name and time, then text | Time, name in its tint and text on one line, each in its own column |
| Person in the list | Picture with a green ring when talking | One state mark: talking, mic off, sound off, away, or a small ring |
| Find | A field above the channels | An icon in the server header |
| Dock | Two lines of text in each part | Two lines for where you talk, one for you. The soundboard is in your own menu |
| Servers on Home | Tiles, or rows, see Home | Rows with a filter, address beside the name |
| Smallest click target | 24 px | 24 px |

## Values

Logical pixels at 100%, multiplied by the desktop scale. Rows and fields grow with the line height when text is larger. In narrow windows `gutter` becomes `pad` and there is no `frame`.

| Name | Default | Compact | What it is |
| --- | --- | --- | --- |
| **Frame** | | | |
| `rail` | 64 | 48 | Server rail |
| `side` | 264 | 216 | Sidebar. Also the settings menu |
| `side_large` | 304 | 240 | Sidebar in windows 1920 wide or more |
| `info` | 304 | 248 | Details |
| `info_large` | 344 | 288 | Details in windows 1920 wide or more |
| `frame` | 8 | 4 | Ground left visible around the sheet and the dock |
| `head` | 48 | 40 | Header of the sheet. The sidebar header is head plus twice the frame, so both centres are on one line |
| `dock_link` | 52 | 40 | Dock, where you talk: two lines of text in both sizes |
| `dock_ear` | 24 | 20 | Dock, one line for each server you only listen to, and for a recording |
| `dock_me` | 56 | 36 | Dock, you and your buttons |
| **Lines** | | | |
| `pad` | 16 | 12 | Side edge to icons, headings and right-hand counts. Sidebar, details, menus |
| `gutter` | 24 | 16 | The sheet’s edge to everything in a chat, the least for pages, and the inside of a card |
| `inset` | 8 | 4 | Side edge to the coloured part of a row |
| `reach` | 12 | 8 | How far the coloured part of a row on the sheet goes past its content, on both sides |
| `icon` | 20 | 16 | Icon size and the width of its slot |
| `step` | 28 | 24 | Icon slot plus 8. A name starts this far after its icon, and each tree level moves this far |
| **Gaps** | | | |
| `section` | 40 | 28 | Above a section heading |
| `block` | 16 | 12 | Between blocks inside a section |
| `group_gap` | 16 | 8 | Above a sidebar heading |
| `menu_pad` | 6 | 4 | Inside menus, and above and below their dividers |
| **Rows** | | | |
| `row` | 32 | 24 | Channel, person, conversation, settings menu |
| `group` | 28 | 24 | Sidebar heading |
| `find` | 32 | 24 | Find in the sidebar. Compact: an icon in the header |
| `list_row` | 56 | 32 | Contacts, files, public servers. Compact: bookmarks too |
| `opt` | 64 | 44 | One setting |
| `menu_row` | 32 | 24 | Menu command |
| **People and servers** | | | |
| `person` | 20 | 16 | Tree and private messages. The same width as an icon. Compact: a state mark, no picture |
| `face` | 40 | 24 | Chat and lists. Compact: lists only, chat has no pictures |
| `face_gap` | 12 | 8 | Picture to text |
| `dock_face` | 36 | 24 | You, in the dock |
| `big_face` | 72 | 48 | Details, and the start of a conversation |
| `badge` | 40 | 32 | Server in the rail and on its tile |
| `badge_gap` | 10 | 6 | Between servers |
| `count` | 20 | 16 | Unread number, height and least width |
| **Chat** | | | |
| `start_max` | 720 | 600 | Widest card at the start of a conversation. It is as wide as its text |
| `rule_lead` | 40 | 32 | Line before the date. New has none |
| `rule_gap` | 16 | 8 | Above and below the date and New |
| `msg_gap` | 14 | 0 | Between two authors, on top of 2 above and below every message |
| `line_pad` | 0 | 3 | Above and below each message line. Compact lines are 24 high |
| `time` | 40 | 40 | Time column. Default shows the time beside the name |
| `name` | 0 | 112 | Name column. 80 in narrow windows |
| `msg_wrap` | 24 | 20 | Line height of a paragraph that wraps |
| `bar` | 32 | 28 | Message toolbar. It starts 12 after the end of the text, on that line |
| `comp` | 52 | 36 | Message field, one line. Each further line adds line, up to 8, then it scrolls |
| `comp_pad` | 16 | 12 | Message field edge to its text |
| `comp_gap` | 24 | 12 | Below the message field |
| `banner` | 40 | 32 | Notice above the message field |
| **Controls** | | | |
| `btn` | 36 | 28 | Button |
| `btn_pad` | 16 | 12 | Button edge to text |
| `btn_small` | 30 | 24 | Button in a row or on a tile |
| `btn_small_pad` | 12 | 8 | Its edge to text |
| `ib` | 32 | 28 | Icon button |
| `hit` | 36 | 28 | Height of the clickable area around a switch or a word button. It is 44 wide |
| `field` | 40 | 32 | Text field and choice |
| `field_pad` | 12 | 8 | Field edge to text |
| `lab_gap` | 6 | 4 | Label to field |
| `knob` | 16 | 12 | Slider thumb. The line it sits in is 24 high in both |
| `menu` | 256 | 216 | Menu width |
| `menu_head` | 52 | 36 | Who or what the menu is about |
| `dialog` | 480 | 400 | Dialog width |
| `inbox` | 620 | 520 | Inbox width |
| `dialog_pad` | 24 | 16 | Inside a dialog |
| `note` | 12 | 8 | Inside a notice |
| **Pages** | | | |
| `sheet_min` | 600 | 600 | Sheet that must be left before details stand beside it |
| `page_max` | 1040 | 1040 | Widest page of lists and tiles |
| `set_max` | 760 | 680 | Widest settings page |
| `ask_max` | 480 | 480 | Connecting, failed, first start |
| `key_row` | 40 | 32 | Settings: one shortcut, one sound |
| `page_top` | 32 | 20 | Above the first section. At least 6% of the height in windows 1920 wide or more |
| `card_pad` | 8 | 4 | Above and below the rows in a card |
| `control` | 240 | 200 | Settings: the right-hand column every control ends in |
| `tile` | 300 | 300 | Smallest width of a server tile. Three or two in a row, only when every row is full |
| `tile_h` | 132 | 132 | Its height |
| `tile_gap` | 16 | 12 | Between tiles |
| `tile_pad` | 16 | 12 | Inside a tile |
| `col_nick` | 144 | 112 | Lists: nickname column |
| `col_visit` | 168 | 152 | Lists: last visit, where someone is |
| `col_action` | 92 | 80 | Lists: the button column |
| `fact` | 112 | 96 | Details: label column |
| `fact_gap` | 8 | 4 | Details: between lines |
| **Text** | | | |
| `body` | 14 | 14 | Names, controls, lists |
| `line` | 20 | 18 | Its line height |
| `msg` | 15 | 14 | Message text |
| `msg_line` | 22 | 18 | Its line height |
| `small` | 12 | 12 | Times, counts, notes, sidebar headings. Line 16 |
| `head_text` | 16 | 14 | Header title and section heading, semibold. Line 24 in both |
| `title` | 22 | 18 | Dialog, person and server names, semibold |
| `title_line` | 28 | 24 | Its line height |
| **Corners** | | | At most the desktop’s own rounding, square when that is 0 |
| `r_row` | 6 | 4 | Rows, keys |
| `r_ctl` | 8 | 6 | Buttons, fields, hovered messages and list rows |
| `r_panel` | 12 | 8 | Sheet, dock, cards, menus, dialogs, message field |
| `r_badge` | 12 | 8 | Servers |

## Grid

| Line | What is on it | Position |
| --- | --- | --- |
| rail | Logo, servers, signal, your picture: centres | `rail` / 2 |
| S1 | Sidebar icons and headings, server name, dock text | `rail` + `pad` |
| S2 | Sidebar names, pictures of people in a channel, icons of sub-channels | S1 + `step` |
| S3 | Names of people in a channel | S2 + `step` |
| SR | Counts and state icons: right edges. The dock's last icon ends `frame` earlier | sidebar end - `pad` |
| M1 | Chat: header icon, pictures or times, field edge. Pages: title, text, cards | chat: sheet + `gutter`. Page: centred |
| M2 | Default: message and list text | M1 + `face` + `face_gap` |
| M2, M3 | Compact chat: name, text | M1 + `time` + 8, then + `name` + 8 |
| MR | Chat: field edge, last header button. Pages: cards, buttons | chat: sheet end - `gutter`. Page: M1 + its width |
| D1, DR | Text and controls in the details | details + `pad`, end - `frame` - `pad` |

A sidebar row stands `inset` (8 or 4) from the sidebar's edges. That is its outer distance. Its inner room, from the fill to the icon, is 8 in both sizes. An icon button is wider than its icon. The icon sits on the line and the button reaches past it.

## Colour

`step(from, to, k)` is the smallest whole-percent mix of `from` toward `to` whose contrast with `from` is at least `k`. It stops earlier if black or white text would drop below 4.65:1 on the result. It needs only `mix` and `contrast` from `theme.blood`.

### Surfaces

| Role | Dark | Light |
| --- | --- | --- |
| `ground`: rail, sidebar, details | step(background, black, 1.12) | step(background, ink, 1.12) |
| `sheet`: chat, pages | background | background |
| `card`: on the sheet | step(sheet, ink, 1.09) | step(sheet, ink, 1.05) |
| `dock`: the dock and cards on the ground | step(ground, ink, 1.12) | sheet |
| `float`: menus, dialogs, message toolbar | step(sheet, ink, 1.20) | sheet |
| Field fill | the other plane shows through: `ground` on sheet, card and float, `sheet` on ground | same |
| `rim`: outline of `float` | step(float, ink, 1.40) | step(float, ink, 1.35) |
| `sheet_rim` | step(sheet, ink, 1.12) | step(sheet, ink, 1.10) |

A near-black theme has no room below its background. If `ground` differs by less than 1.09, `ground` is the background and `sheet` is step(background, ink, 1.12).

### States, the same for every surface `s`

| Role | Dark | Light |
| --- | --- | --- |
| Row hover | step(s, ink, 1.13). On ground 1.18 | step(s, ink, 1.09). On ground 1.12 |
| Row pressed | step(s, ink, 1.28) | step(s, ink, 1.19). On ground 1.22 |
| Selected | step(s, accent, 1.36) | step(s, accent, 1.24) |
| Selected and hovered | step(s, accent, 1.50) | step(s, accent, 1.34) |
| Selected and pressed | step(s, accent, 1.70) | step(s, accent, 1.48) |
| Button | step(**row hover**, ink, 1.24) | step(**row hover**, ink, 1.17) |
| Button hover, pressed | step(button, ink, 1.14), 1.28 | same |
| Divider | step(s, ink, 1.18) | step(s, ink, 1.14) |
| Field outline | line(s, ink, 1.80) | line(s, ink, 1.60) |
| Field outline, hover | line(s, ink, 2.40) | line(s, ink, 2.10) |
| Checkbox and radio that are off, 1 px | line(s, ink, 3.00) | same |
| `dim_on`: `dim` on a pressed or selected row, a button, a chip | `dim`, moved until 4.6:1 on all of these fills | same |
| Track of a switch or slider that is off | step(s, ink, 1.90) | step(s, ink, 1.70) |

`line` is `step` without the stop for text, because an outline carries none. A field is known by its fill, its label or its words, so its outline can stay quiet. A checkbox and a radio have only their outline, so only those get 3:1.

Held down: a key button takes the pressed button fill, and the thumb of a switch is 2 px wider.

If the accent alone cannot reach the selected step, because it is as bright as the surface, the rest of the step goes toward ink. A field with the focus has a 2 px accent outline. The message field nearly always has the focus, so there it is 1 px.

### Text and signals

| Role | Value |
| --- | --- |
| `ink` | foreground, 7:1 on every surface and state |
| `dim` | mix(sheet, ink, 58), light 62, at least 4.6:1 |
| `faint`: disabled only | mix(sheet, ink, 42), at least 3:1 |
| `accent` | the theme's accent, moved only below 3:1. Text on it is black or white. Hover 12%, pressed 24% away from that text |
| `link` | accent, at least 4.6:1 |
| `live`, `alert`, `warn` | green, red, yellow, at least 4.6:1. Without hue they become `ink` |
| Your mic off | step(dock, red, 1.45), hover 1.65, icon in `alert` |
| Notices | step(sheet, red or yellow, 1.30), light 1.16 and 1.12 |
| Veil behind a dialog | black at 50%, light 35% |

### People and servers

Six hues: accent, mix(cyan, accent, 45), mix(accent, magenta, 50), magenta, mix(magenta, orange, 50), orange.

| Use | Dark | Light |
| --- | --- | --- |
| Picture, connected server | mix(sheet, hue, 78), near-black letters | hue, darkened until white letters reach 4.8:1 |
| Server at rest | step(card, hue, 1.50), letters in the hue at 4.6:1 | step(card, hue, 1.22) |
| Card of a person or server on the ground | step(ground, hue, 1.40), its plain button step(card, ink, 1.40) | 1.14 and 1.22 |
| Start of a private chat on the sheet | step(sheet, hue, 1.18) | step(sheet, hue, 1.10) |
| Name in Compact chat | hue at 4.6:1 | same |

Checked with 38 palettes: every Omarchy theme here, cove dark and light, and both built-in ones. `dim` is at least 4.6:1 on every resting and hovered surface, `dim_on` on every selected, pressed and button fill, `ink` at least 5.8:1.

## Building it in Blood

Everything is a filled rectangle, a rounded rectangle, a 1 px line, text, a one-colour icon or a flat dark layer behind a dialog. There are no shadows, gradients or blur. Text sizes are 12, 14, 15, 16, 18 (Compact titles) and 22, and 24 for letters in a large picture.

- Draw the ground once for the whole window, then the sheet as one rounded rectangle. That is less filling than four panels with their lines.
- Compute the roles once per theme change. A surface is one struct with ten colours, and there are five of them.
- One row routine takes the surface and the state and draws the fill. Lists do not draw their own.
- Clip the scrolling chat to the sheet's content below its header, so the round corners stay clean.
- Keep the values in one struct with two instances, picked once per frame.
- Menus open at their row, stay 8 px inside the window, end above the dock and scroll if they are too long. In narrow windows they are a sheet above the dock.
- Lists drop columns by the width of the content, not of the window: nickname below 720 px, last visit below 560 px. The visit then moves under the name. Connect stays.
- Below 560 px of content a setting's slider or choice moves under its words. A switch stays at the right.
- At 800 px wide everything still stands beside each other: rail, sidebar and sheet. One column starts below 720 px.
