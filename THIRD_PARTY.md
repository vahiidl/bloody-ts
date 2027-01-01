# Third-party notices

Starter files from the Omarchy app templates (Omacut, Monologue, and the other
Omarchy apps), Copyright (c) David Heinemeier Hansson, under the [MIT licence](LICENSE).

* The documentation wordmark contains outlines from Adwaita Sans
  ([SIL Open Font License](docs/design/logo/OFL.txt)).
* [Blood 0.0.30](https://github.com/anomalyco/blood/releases/tag/v0.0.30)
  links its runtime into both programs. The build copies the matching MIT licence,
  Unicode licence and complete third-party notices to `licences/Blood/`.
* The TS3 implementation uses public protocol facts and the version tuple
  from ReSpeak tsdeclarations. The [MIT notice](native/blood/ts3/wire/docs/tsdeclarations-LICENSE-MIT)
  ships in every build. The [version signature and terms](native/blood/ts3/README.md#license-and-terms-note)
  are separate from the software licence. No official client or server is bundled.
* Linux packages include SDL's zlib licence, a list of library versions,
  Debian copyright and licence files for each bundled library and the referenced
  Debian common licences. See `licences/` beside the executable. The AppImage
  includes the [type 2 runtime](https://github.com/AppImage/type2-runtime/tree/20251108)
  with its notice and the terms for musl, FUSE, Squashfuse, zstd and zlib.
* Keep `linux-library-sources.tar` alongside the downloads. It contains the
  Debian source packages and patches for the bundled shared libraries, the SDL
  source and the runtime, FUSE and Squashfuse sources. See the [build recipe](.github/linux/build.Dockerfile)
  and [source collector](.github/linux/sources). Shared libraries are in
  `lib/` beside the executable. To replace one with a compatible modified
  build, use a private extracted copy and run `./bloody-ts`. Extract an
  AppImage with `--appimage-extract` first. The installer's integrity check
  applies to unmodified downloads.
