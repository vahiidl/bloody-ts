# Bloody TS logo

**Drip** is a headset whose microphone is a drop. It is one path in one colour, always the text colour of the theme it stands on.

| File | Use |
| --- | --- |
| `drip.svg` | 32 px and larger |
| `drip-16.svg`, `drip-20.svg`, `drip-24.svg`, `drip-28.svg` | Each drawn on its own pixel grid. Use `drip-20.svg` for 40 px too |
| `wordmark.svg`, `wordmark-on-dark.svg` | The mark with the name, letters outlined from Adwaita Sans (SIL Open Font License 1.1) |
| `Mark.qml` | The mark for the Omarchy bar. It replaces `integrations/omarchy/Mark.qml` and takes the same `font` and `color` |


In small drawings the drop stands half a pixel left of the middle, so its point is one full pixel.

## In the app

`native/blood/assets/logo.svg` holds the mark at 16, 20, 24, 28, 36 and 64 px side by side. The build renders it once, and `logo_at` in `logo.blood` paints the largest one that fits in `theme.ink`. A new size needs a new cell there and in `LOGO_SIZES`.

## Launcher icon

The desktop entry has `Icon=bloody-ts`, which also gives the window its icon.

**Omarchy.** After a theme change Omarchy fills every `<icon name>.svg.tpl` in the current icon set with the theme's colours, and the launcher reloads them. The installer puts `bloody-ts.svg.tpl` in `papercraft`, `arcade` and each set of the user's own under `~/.config/omarchy/icons`, removes our own fixed SVG, which Omarchy would otherwise keep, and lets Omarchy draw the icon. The tile has the text colour and the mark the background colour. With the set `original`, or a set added later, the fixed picture shows.

**Elsewhere.** `bloody-ts.svg`, a light mark on a dark tile, reads on any wallpaper. `bloody-ts-symbolic.svg` is for panels that colour icons themselves.
