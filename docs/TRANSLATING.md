# Translating Bloody TS

Choose **Settings → Appearance → Language**. **Same as system** reads the first nonempty value of `LC_ALL`, `LC_MESSAGES` and `LANG`. A regional tag such as `de_AT.UTF-8` tries `de-AT`, then `de`, then English. Choose English explicitly to override the desktop. The app remembers the override across restarts and server switches. Settings search also accepts English.

The native client, its control help, notifications and the Omarchy bar share the catalogue. The bar uses the shell language until the client publishes an override. The desktop launcher picks its comment using the desktop locale.

## Add a language

1. Copy [en.txt](../native/blood/locales/en.txt) in the same folder to a file named after the language, for example `pl.txt` or `pt-PT.txt`. Use UTF-8. Put the language's own name in the right column of `@name`.
2. Each line contains the English key, **one tab** and your translation. Change the right column only. Lines beginning with `# ` give context. Keep meaningful spaces and punctuation. No markup, control codes or literal newlines. Keep keyboard combinations, command names, product names and URL schemes intact.
3. Translate complete thoughts. Move named slots such as `{name}` and `{channel}` into natural word order. Keep the same slots with the same spelling and repetitions. The program inserts the user's data afterwards. A brace in a nickname cannot turn into another substitution.
4. For plurals, use the same English plural key for every category. For example, `{count} messages @one` has the English value `{count} message`. Add rows ending in `@zero`, `@two`, `@few` or `@many` where [CLDR integer cardinal rules](https://www.unicode.org/cldr/charts/latest/supplemental/language_plural_rules.html) require them. Keep `{count}` in each form. Polish needs few and many, Slovenian needs two and few, and Arabic needs all six. If a form is missing, the shipped English fallback uses English singular only at 1.
5. Check just your file with Python 3 from the repository root. The command accepts a file outside the repository too. Its filename must still be a language code such as `pl.txt`.

```sh
python3 native/blood/locales/pack.py --file native/blood/locales/pl.txt
```

This command reads the English source and one translation without running the build or changing files. It lists missing keys, unknown keys, placeholder differences, incorrect plural forms and over-long labels together. It also checks tabs, duplicate keys and control characters. A nonzero exit means there are issues to review. Lengths are approximate display columns. See the table below for actual layout constraints.

## Integer plural categories

Include every listed form. The last column also applies to regional variants of these languages. The runtime uses whole numbers. Keep `other` as a fallback even for languages where all whole numbers normally use another form.

| Language files | Required suffixes |
|---|---|
| bg, da, de, el, en, et, fa, fi, hu, nb, nl, sv, tr | @one, @other |
| cs, hr, lt, ro, sk | @one, @few, @other |
| es, fr, it, pt, pt-BR | @one, @many, @other |
| ga, mt | @one, @two, @few, @many, @other |
| lv | @zero, @one, @other |
| pl, ru, uk | @one, @few, @many, @other |
| sl | @one, @two, @few, @other |
| zh-CN, ja, ko | @other |
| ar | @zero, @one, @two, @few, @many, @other |

The `pt` file is European Portuguese. Only 1 takes the singular. Brazilian Portuguese (`pt-BR`) uses the singular for 0 and 1. Simplified Chinese uses `zh-CN` for `zh_CN`, `zh_SG`, `zh-Hans` and bare `zh`. A Traditional Chinese locale falls back to English if its own catalogue is missing. Arabic displays Arabic-Indic digits in formatted numbers. Keep Latin digits in addresses and identifiers.

Submit just the new text file. The native build discovers files in `native/blood/locales`. The picker sorts by each language's own `@name`. Type the first few letters to jump to a language, or scroll through the list. Missing entries produce build warnings and fall back to the base language, then English. Invalid entries stop packing. The maintainer regenerates the embedded catalogue, desktop comments and Omarchy JSON files and checks completeness before release.

```sh
python3 native/blood/locales/pack.py
python3 native/blood/locales/pack.py --check
python3 -B native/blood/locales/test_pack.py
```

## What stays in its original language

- TeamSpeak protocol names, codes and identifiers, shortcut bindings, shell commands, file paths and date input syntax stay literal.
- Server messages and diagnostics, chat, user names, channel names, group names and names from audio devices stay exactly as supplied. The app translates its own surrounding labels and error explanations.
- Logs, copied diagnostic reports, benchmark output and internal action names stay in English so they can be compared across installations.

## Writing source text

Use `tr(c.lang,"Open")` for a fixed label, `phrase(a.lang,"as {name}",["name",name.clone()])` for a value, and `counted(l,n,"{count} person","{count} people")` for a whole-number count. Add the source to the English file, with a short comment for an ambiguous word. Include dynamic menu choices explicitly. The packer resolves legacy wording and menu punctuation in `locales/aliases.py` from the same translation at build time. Keep state, shortcuts and permission checks keyed by stable actions. Pass names, incoming text, roster data and server diagnostics as data. Avoid assembling prose with fragments.

Keys ending in `(heading)` name settings pages or sections. Use a noun there and an active status for the matching plain key. The parenthesis is context for translators and never appears on screen.

For a count and another placeholder in the same sentence, use `counted_fields`. Translate the entire sentence in each form. The packer stores shared keys and compressed columns. The app expands only the chosen translation on load or language change.

Search accepts English and translated keywords, including relative dates such as `Yesterday` and `Last week`. Translate `In`, `From`, `Before`, `After`, `Is` and `Has` as short filter names without a colon. Keep the date example `YYYY-MM-DD` literal. The hint supplies the translated word through `{yesterday}`.

Use `number_text`, `local_digits`, `local_date`, `local_visit` and `local_size` at display time. Keep stored dates, IDs and addresses in their original format. Current dates use the Gregorian calendar, and clocks use local 24-hour time. Languages with different calendar or decimal conventions may need more formatter work.

## Glossary

Use **je** in Dutch and **du** in German. Write short actions using familiar gaming vocabulary. Use the same verb for the same action throughout the UI.

| English | Nederlands | Deutsch | فارسی |
|---|---|---|---|
| Channel | Kanaal | Channel | کانال |
| Server | Server | Server | سرور |
| Poke | Porren | Anstupsen | تلنگر |
| Whisper | Fluisteren | Flüstern | نجوا |
| Push to talk | Push-to-talk | Push-to-Talk | فشار برای صحبت |
| Mute microphone | Microfoon dempen | Mikro stummschalten | قطع میکروفن |
| Mute sound | Geluid dempen | Ton stummschalten | قطع صدا |
| Away | Afwezig | Abwesend | دور از دسترس |
| Bookmark | Bladwijzer | Favorit | نشانک |
| Identity | Identiteit | Identität | هویت |

## Space and font checks

Test Default and Compact at 800 px with a monospace font. For an expanded, accented test language launch a private profile with `LC_ALL=qps` and **Same as system**. This test language stays out of the picker. Menus measure labels, multiline rows can wrap, and action labels can shrink. Prefer a shorter natural verb over a small font. There is no reliable character limit across scripts.

| Constrained text | Default / Compact maximum or budget in logical pixels | Longest form to aim for |
|---|---|---|
| Retry in the upload row | 92 / 80 outer, 84 / 72 inner | One verb, such as ‘Opnieuw’ |
| Theme choices System, Dark, Light | Three cells sharing at most 320, with two gaps | One short word per cell |
| Interface size choices Default, Compact | Two cells sharing at most 320, with one gap | One size name per cell |
| Same as system and language names | At most 320 including arrow and padding | One line, use the native short name |
| Omarchy bar Add, Remove, Try again | At most 140 and at most one third of the card | One short action |
| Open and Connect on Home | Measured label plus the standard side padding | One short verb |
| Dock status | 76 / 102 px at standard widths, up to 114 px without Soundboard in Default | Keep it short, including the F6 key in a prompt. Test with `BLOODY_TS_DOCK_WIDTHS=1 blood test --release -k "dock status widths" --show-output` in `native/blood`. |
| Timestamp | Measured against 00:00 with a 40 px minimum | Five positions in 24-hour time |

Fontconfig picks installed faces. No fonts ship with this change. Check accented Latin, Greek, Cyrillic, Arabic, Han, kana and Hangul. Noto Sans, Noto Sans Arabic, Noto Sans CJK and Noto Color Emoji are useful system options. Without a matching face some characters appear as missing-glyph boxes. The selected CJK language chooses the regional Han face, including when switching while running. If the matching script is unavailable, the interface uses English and preserves your choice for the next start. Appearance reports missing basic, emoji, CJK or Arabic coverage. If Persian itself cannot be displayed, its font advice is in English. Restart after adding fonts.

Persian and Arabic use a right-to-left layout. Write translations in reading order. Leave names, addresses, shortcut keys and code in their original order. The client handles mixed-direction substitutions and reads each message’s first strong letter to align it. Keep digits in addresses, keys and IDs unchanged. The translations are drafts awaiting review by speakers of each language.

If you use an input method, the underlined text is still being composed. Confirm it in the input method before sending. Escape cancels the composition first. Chinese, Japanese and Korean text wraps without spaces. Keep the original opening and closing punctuation with the translated words.
