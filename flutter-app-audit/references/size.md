# App size

Read this when: app size, assets, fonts or tree shaking are in scope.

Size findings need the bytes they save, or an explicit reason the bytes are unknown. A build is a request-only action: run `flutter build appbundle --release` or `--analyze-size` only when he asks, and say which build and which ABI the numbers come from.

## What ships, and what to check by reading

- **Assets**: every entry in `pubspec.yaml`'s assets ships, including the folder entry that pulls in everything under it. Compare the entries with the paths the code references: `rg -n "assets/" lib` and the detection output's asset list. An asset nothing references is a finding with its file size.
- **Images**: a PNG or a JPEG where WebP would do, an image at 4x the size it is drawn, an image with no downscale. Name the file, its bytes, and the size it is drawn at.
- **Fonts**: a full font family where two weights are used; a font with no subsetting; a CJK or Arabic font shipping every glyph; a font used only for one wordmark.
- **Icons**: icon fonts, unused glyphs, tree shaking of icons disabled.
- **Native**: per-ABI libraries from plugins, an SDK that ships every architecture, a plugin with a large native dependency for a small feature.
- **Dart**: code generation output committed, a large generated mapper, a package imported for one function, deferred imports that are not used where they would help.
- **Debug artifacts**: debug symbols, `.dSYM`, mapping files, or an unminified release.

## Release build checks

- `--split-debug-info` and `--obfuscate` for a release, with the symbols archived somewhere they can be read later.
- Icon tree shaking on, unless a dynamic icon name forces it off, which is a finding about that icon.
- Android App Bundle rather than a universal APK, and ABI splits where the store allows.
- `flutter build web --release` with deferred loading for a large first route, and the renderer choice stated.

## Reporting

One line per item, with the bytes when a build or a file gave them, and the saved bytes when the fix is obvious. When no build was run, say the size is unmeasured and name the command that would measure it. Never estimate a byte count you did not see.

## Common false positives

- An asset used only by a platform folder or a generated file.
- A font weight that a theme picks by name at runtime.
- A native library that the store splits per ABI already.
