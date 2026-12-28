# Packages

Data file, read by `scripts/pick.py`. Checked against pub.dev on 2026-12-28.

## Packages

| pkg | version | published | adds | cost | platforms | verdict |
|---|---|---|---|---|---|---|
| animations | 3.0.0 | 2026-08-19 | Material motion: container transform, shared axis, fade through | B | all | adopt for those three transitions only; needs Flutter 3.44 or newer |
| flutter_animate | 4.5.2 | 2024-11-25 | declarative effect chains on any widget | B | all | cautious: two years old and published before the material_ui split, so check it resolves before adopting |
| skeletonizer | 3.0.0 | 2026-09-11 | skeleton screens built from your real widgets | B | all | adopt |
| smooth_page_indicator | 3.0.0 | 2026-08-21 | animated page dots | A | all | adopt, or draw dots with core widgets |
| super_sliver_list | 0.4.1 | 2024-03-26 | exact scroll offsets and cheap jumps in huge lists | A | all | conditional: still 0.x and last published 2024, verify it compiles on your Flutter |
| lottie | 3.8.2 | ~2026-11-03 | After Effects animation playback | B | all | adopt for one-shot assets, never a loop behind content |
| rive | 0.15.0 | ~2026-12-25 | interactive state machines | B | all | adopt, pin the version, still 0.x |
| flutter_svg | 2.6.0 | ~2026-12-12 | SVG rendering with path access for draw-on | B | all | adopt when a draw-on needs SVG paths |
| shimmer | 4.0.0 | 2026-08-21 | shimmer wrapper effect | B | all | redundant: skeletonizer covers the same job with real layout |
| motion | 2.0.4 | 2026-11-25 | device sensors: accelerometer, gyroscope, magnetometer | A | mobile | do not use for UI motion |
| path_drawing | 1.0.1 | 2022-08-04 | SVG path parsing helpers | A | all | do not use |
| flutter_staggered_animations | 1.1.1 | 2022-08-23 | per-item entrance helpers | A | all | dropped |
| sliding_up_panel | 2.0.0+1 | 2021-04-27 | sliding panel sheet | A | all | dropped |

## Notes

- **`motion` is not a popmotion port.** The name is misleading: pub.dev's `motion` 2.0.4 is a Flutter *plugin* (`plugin: true`) that exposes device sensors through `motion_platform_interface` and `motion_web`, with `vector_math` for the maths. It animates nothing. If a request sounds like popmotion's spring or tween API, it belongs in core Flutter physics or in `animations`, not here.
- **`path_drawing` and the two dropped packages cannot resolve on Dart 3.** Each declares `sdk: '>=2.12.0 <3.0.0'`, so `pub` refuses them on any Dart 3 project. `path_drawing` is also four years old. Draw paths with `PathMetric` from the SDK, or use `flutter_svg` when the path comes from a file.
- **`flutter_staggered_animations` and `sliding_up_panel` are dropped** for the same reason, and both jobs are core Flutter: one controller with `Interval` for stagger, `DraggableScrollableSheet` for a panel.
- **`flutter_animate` is the one judgement call.** It is pleasant for one-off decorative effects and it is 4.5.2 from 2024-11-25, older than the Material extraction. If it resolves against `material_ui`, use it for a single marketing moment; if not, `TweenAnimationBuilder` covers most of it.
- **Dates marked `~`** come from pub.dev's relative "N days ago" on 2026-12-28, not from an exact publish timestamp.
- **Platform column.** `all` means a pure Dart package with no plugin registration, so it runs on Android, iOS, web, macOS, Windows and Linux. A row would name a platform limit if one existed.
- Re-check a row before adopting it: `curl -s https://pub.dev/api/packages/<name> | jq '.latest.version, .latest.published'`.
