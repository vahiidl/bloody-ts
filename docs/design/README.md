# Interface design

Use the [offline sample](../../README.md#build) to check a change with fictional people and channels. Compare [Default](../screenshots/default-dark.png) and [Compact](../screenshots/compact-light.png) before adding a new control.

## Layout

- Keep the server rail, channel list and voice dock in place when changing pages. The dock always identifies where the microphone goes, even when the open chat belongs to another server.
- Give the reading area one background. Align the header, message column and composer. At narrow widths, let details open separately. A short status message must leave the text in place.
- Use one row per setting with a label on the left and controls aligned on the right. Keep dialog actions and validation errors visible when the fields scroll.
- Use the existing spacing and type sizes for the selected density. Respect the separate message text size. Compact should keep the same actions available.

## Interaction

Use the controls in [ui.blood](../../native/blood/ui.blood). Distinguish hover, press, selection and keyboard focus. Reserve red actions for destructive choices. Show speaking and mute states with shapes as well as colour. Use theme colours for the [logo](logo/README.md) and icons.

Register hit areas with the controls. Keep the target stable from press to release, even as the roster changes. Support Tab, arrow keys and Enter. Escape closes the top layer first. Return focus to the control that opened it. Never send text merely because a menu closed or the active server changed.

## Check a change

Test light and dark colours, both densities, a narrow window and a wide one. Include long names, translated labels, right-to-left text and missing pictures. Look for clipped focus rings, overlapping hit targets and stale pixels after closing a menu. Animations should stop drawing when they finish.
