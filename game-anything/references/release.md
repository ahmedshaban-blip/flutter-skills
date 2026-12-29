# Release

## Store and showcase kit

Inspect the playable build at its public entry. Capture a real decision and result for the store page. Confirm the intended audience, rights and release scope. Publishing requires explicit authorization.

Store and showcase kit


## Store and showcase kit

Give someone a reason to play within five seconds. Lead with the action that makes the game worth opening. The store page puts an actual frame, the title, the pitch and the play link together. Show the world playing out its rules in the trailer and stills.

### Write copy from the player's point of view

Write one familiar title and one line per shipped locale. The portfolio requires `en` and `zh-CN`. The title should be easy to say and recall. The pitch uses an actual verb and a visible goal or stake. Keep claims within the current build. Keep domain terms when the game already makes their meaning clear.

| | English | 简体中文 |
| --- | --- | --- |
| Title | Cargo Rescue | 太空救援 |
| Pitch | Tow three stranded ships back to their landing pad. | 把三艘失去动力的飞船拖回停机坪。 |

Read each version aloud. Ask a newcomer what they expect to do after seeing the hero. Point each locale's play link to the real browser entry in that language and finish a run through it.

### Choose the frames

1. **Opening.** Capture the full world before input on the declared platforms and in each shipped language. Keep separate mid-play and result evidence. Use the actual shipped build at normal speed.
2. **Store screenshots.** Pick four to six distinct beats. Use the opening, the first physical action, a visible change during play and the result. Use extra slots for a distinct challenge or setting when the build has one. Pair the same moment in both locales. Write short captions that describe what happened or what a player can do. The page keeps captions in HTML so they stay legible at small sizes.
3. **Covers.** A store card is the first thing a stranger sees. Make it look like a released game: polished key art with the title on it, never a cropped screenshot and never art without a title. See "Make the covers and the GIF" below.

Keep the full screenshots for the gallery. The showcase still crops a real frame for its own capsule; for the hub card and store listings, use the covers from `npx --no-install ga pack`.

### Make the covers and the GIF

For a registry cover, declare the complete composition's provenance in
`store/cover.json.registrySource` and add `--registry-cover` to `npx --no-install ga pack <game-dir>`.
Write this official cover before capturing release media or running release verification. The command
writes `game/assets/cover.webp` and updates the asset ledger and `ga.json`. Adding or replacing the
official cover changes the build and release fingerprints. Recapture and verify again if the cover changes.
The preview and public registry both use the declared package cover.
Cover handoff

`npx --no-install ga pack <game-dir>` works inside the game's `store/` folder.

**1. Key art.** Put two images with no text in them in `store/`: `keyart-16x9.png` (at least 1280 × 720) and `keyart-3x4.png` (at least 900 × 1200). Draw the 3:4 one for the tall shape; do not crop the wide one. Show the core action mid-moment, in the game's own look. Leave the top quarter calm, because the title goes there, and keep faces out of the bottom eighth. Only original characters and props.

If the person asks for drawn key art, run `npx --no-install ga pack <game-dir> --keyart`. It takes a screenshot of the game, writes `store/keyart-job/prompt.md` from the game's pitch, genre and look, and hands both to an image tool (`codex` by default, or the command in `GA_IMAGE_COMMAND`). Add `--no-run` to only write the job. Put a one-line `keyart.scene` in `store/cover.json` to say which moment to draw. Look at both images before going on; draw again if any text, letter or interface crept in. The tool never runs without `--keyart`.

**2. Covers.** Run `npx --no-install ga pack <game-dir>`. It sets the title in code on both ratios in the shipped locales.

| File | Size |
| --- | --- |
| `store/cover-16x9.<locale>.png` and `.webp` | 1920 × 1080 |
| `store/cover-3x4.<locale>.png` and `.webp` | 1200 × 1600 |
| `store/hub-cover.<locale>.webp` | 640 × 360, within the hub budget |
| `store/pack-sheet.jpg` | all four covers side by side for review |

The title comes from each locale table's `title`, or from `store/cover.json` `title.en` / `title.zh-CN`. Anything after a colon or dash is dropped. The logo may have at most four English words or eight Chinese characters; give a shorter `title` in `store/cover.json` if it is longer. The font is the style pack's display face (or `font.file` / `font.stylePack` in `store/cover.json`); Chinese falls back to the heaviest system Chinese face.

The tool measures the real logo on the page and refuses a cover when the logo leaves its safe box, is smaller than 8% of the cover height, or does not stand out from the art (3:1). The fill, rim and outline colours must also differ from each other by 3:1. `store/cover.json` can set `colors` (`fill` as one colour or `[top, bottom]`, `rim`, `stroke`), `logo.box` per ratio as `[x0, y0, x1, y1]` fractions (never in the bottom 20%), `logo.tilt` in degrees and `logo.scrim` from 0 to 0.7. Look at `store/pack-sheet.jpg` at card size before you keep it.

**3. Gameplay GIF.** Write a short script that plays the game with real clicks and keys: `export default async function (page, { seed, lang }) { ... }`, using the browser automation `page`. Then:

```sh
npx --no-install ga pack <game-dir> --gif <game-dir>/store/play-steps.mjs --from 2 --to 12 --size 960x600 --lang en
```

The game opens with `?seed=` and a seeded `Math.random`, so the same seed deals the same run. The window must be 2–20 seconds. `--from` and `--to` count from the start of the recording, or from the moment the script calls `mark()` (it is passed in with `seed` and `lang`). Mark the beat you want to show, so a slow machine that reaches it late still cuts the same moment. The tool writes `store/play.gif` and `store/play.webp`, each at most 3 MB, shrinking the width if needed, plus `store/play-sheet.jpg` with one frame per second for review. It refuses a window with a blank frame (99.5% one colour), with visible motion in fewer than half of its seconds, or with more than 4 seconds standing still. Pick the moment that shows the game's core action and its consequence. `--skip-covers` makes only the GIF. 3D games record far more smoothly with the installed desktop browser, which can use the graphics card: set `GA_CHROMIUM_CHANNEL=chrome`. Clicks on pulsing buttons can wait forever for the button to hold still, so prefer keys, or `page.mouse.click` at the button's position.

`store/pack-report.json` records the titles, sizes, measured logo box, contrast, key art hashes, font source, seed, window and motion for review.

You can re-record storefront media after `npx --no-install ga verify`. Keep editable storefront exports in `store/` and put files the game loads in `game/` so verification tracks runtime changes.

### Cut the trailer

Run `npx --no-install ga record <package> --serial --trusted-input --json` on the build you're releasing. The recorder emits `qa/video/recording.json` and clips. The manifest records the build digest and SHA-256 fingerprints for the generated media, along with each clip's language, device, input, and terminal state. Play back the clips before choosing timestamps. Begin on a recognizable decision or motion. Show input, a world response and an ending within 15–30 seconds. Cut a shorter excerpt for hub browsing, at most 20 seconds. Each cut's `from` and `to` use seconds within the exported clip. Check the clip itself when the recording report lists source timestamps for an earlier cut.

The bundled cutter produces silent H.264 MP4 from the selected windows. It checks for `ffmpeg` with libx264 and can cut in the verification browser with canvas and MediaRecorder. Use `--browser-only` to exercise the browser path, or `--ffmpeg <path>` to check a specific binary. Leave a little room inside the duration limits for frame boundaries and review the exports at normal speed. Verify the opening, every cut and the landing. Check the cover and preview together against the 3,000,000-byte hub budget.

### Build the kit

Put `plan.json` at the evidence root containing the screenshot files and the recording folder. All input file paths are relative to the plan, except `clip` which is relative to its recording manifest. For local previews, `copy.<locale>.play` resolves relative to the output pages or uses a full HTTP(S) URL.

| Plan field | Value |
| --- | --- |
| `id` | The same ID used for the hub card. |
| `palette` | The style pack's six-digit colors for `ink`, `surface`, `accent` and `onAccent`. Use a readable accent and foreground pair for the play link. |
| `copy` | `en` and `zh-CN` entries with `title` and `pitch`. Add `play` for a local preview. |
| `shots` | Four to six objects, each with `files` and `captions` keyed by `en` and `zh-CN`. An input frame can serve both locales when it has no localized text. |
| `shotIndexes` | Public showcase only. Paths to screenshot indexes such as `qa/shots/path.json` or capture manifests such as `qa/video/recording.json`. Every chosen screenshot needs a fingerprint for the current build. Screenshot indexes list paths relative to the evidence root. |
| `release` | Public showcase only. The published HTTPS lobby URL ending in `/hub/`. |
| `cover` | `shot` is the 1-based screenshot index. `locale` selects the shared hub cover. Optional `focus` is `[x, y]` in normalized source coordinates, default `[0.5, 0.5]`. Optional `zoom` runs from `1` to `2`, where `1` uses the largest 16:9 crop. Set `pixelArt: true` for nearest-neighbor resampling. |
| `videoLocale` | `en` or `zh-CN` to identify the language visible in the cuts. |
| `trailer`, `preview` | Ordered arrays of cuts, for example `{"recording":"qa/video/recording.json","clip":"win-desktop.webm","from":2.2,"to":8.0}`. A clip must be listed in that manifest. |

From the installed workspace, build into a new folder.

```sh
npx --no-install ga showcase /path/to/plan.json --out /path/to/new-showcase
```

For a public showcase, add `--game /path/to/game`. The game ID, screenshots, recording files and deployed launcher must match the current build. The command uses the published launcher for each locale's Play link. Leave `play` out of public plans to use that URL directly. Open both links and play through once during release review.

The kit contains `index.html`, `zh-CN.html`, `media/` with the localized stills, capsules and trailer, `hub/assets/<id>/cover.webp`, `hub/assets/<id>/preview.mp4` and the measured `showcase.json`. Use a loopback server or the team's preview host to check both pages at desktop and phone sizes. Keep raw QA screenshots, recordings and commercial references local. Copy the two approved hub files into `gamehub/assets/<id>/` when staging a hub update.

### Release checklist

Keep the release package within the allowed layout. Move development and review files
to a separate evidence directory, preserving their paths. Verify the game with
`--evidence-dir`. For catalogue publication the default directory is
`.ga-tmp/release-evidence/<id>/` beside the registry. Share the current-build acceptance
and reviews separately with the maintainer. Package layout
· Submission workflow

If verification defers a local agent policy, have a maintainer inspect the files shown by
`ga trust <dir> --list`, approve them with `ga trust <dir>`, and rerun `ga verify <dir>` locally.
Share the resulting report for the reviewed build. Community CI does not use these approvals.

- [ ] The staged page opens in both languages. The play links launch the reviewed build and the game runs through a result and retry on the supported devices.
- [ ] The title, pitch and captions match the release. A newcomer can describe what they will do.
- [ ] The visual reviewer saw the four bilingual opening views, mid-play and result from this build, plus the selected capsule and the store layouts. Record the verdict or keep it pending.
- [ ] `npx --no-install ga pack` covers exist in the shipped languages and both shapes, and the GIF shows the core action. The trailer plays, the hub preview and cover fit the measured limits, and screenshots and video match that exact build. Check media rights and required credits before staging public files.
- [ ] The existing six release checks and owner decision have evidence for this build. Record outstanding issues and their owners. Confirm the support or feedback route and prepare a short build note when sharing an update.
- [ ] Open the staged delivery with the actual links and media once. Publish only when authorized, then verify it from the destination.


## 从玩家反馈到可复现问题

维护者用一条记录串起原始报告、受影响 build、最小复现、修复复测和版本说明。每轮先看存档可能被覆盖或无法继续的报告，为其记下负责人、当前状态和下一次要补的证据。相同 build、触发条件和症状的报告可挂到同一记录，保留每次报告的平台和来源。

普通问题沿用仓库 Issue。涉及隐私、安全或权利的证据私下交维护者，内部记录只保留受控副本的索引。截图可缺，记录「未提供」及可用的文字证据。转发前遮掉账号、私聊和带令牌的链接，存档及完整日志按需私下取用。 现有社区渠道 · 反馈表 · 种子复现表

### 维护者日常记录

```text
工单 ID / 收到时间和时区 / 负责人 / 状态 / 下一步
来源与玩家原话：
游戏 ID / 报告版本 / 实际入口或发布渠道 / build 标识：
设备和系统版本 / 浏览器版本或离线包 / 输入方式 / 语言和方向：
起始场景、种子或时钟 / 新局或存档（格式、槽位、最后检查点）：
按顺序的动作和必要时机：
预期与依据 / 实际可见结果 / 当前进度与影响范围：
截图或日志索引（注明来自哪个 build，缺失则写未提供）：
复现 build / 对照组 / 结果和次数 / 归属及证据：
候选 build / 原步骤与相邻路径复测 / 存档和回滚对照：
待验证的平台和语言 / 发布说明草稿 / 发布后的复测和结论：
```

### 复现、修复与收口

1. **锁定玩家打开的版本。** 记录原入口、报告时间、版本和能取到的发布包标识。在仓库根目录对对应的本地包运行 `node harness/cli/ga.mjs build-id <package>`，把输出中的 `game`、`version`、`entry`、`digest` 连同证据记下。对有验收报告的包核对 `qa/verification.json` 的 `buildDigest`，外部包同时记录发布提交。用能确认对应原入口的构建做基线。身份无法确认时标「原 build 待确认」，在其他版本上的结果单独记。
2. **保住进度后缩短步骤。** 先按项目支持的方式导出或复制原存档，记录存档格式、存储位置或源站、检查点和当前进度。用副本和隔离的测试槽位、浏览器配置或测试账号复现。怀疑覆盖时暂停该路径的测试写入，保留原件和现有备份。保留可能影响结果的种子、时钟、语言、设备和前置状态，逐项删除多余动作。记每次的预期、实际和是否复现。用同一 build 的未触发路径做对照。 `window.__GA__` 或 headless 重放能帮助定位规则；触控、绘制、浏览器存储和实际加载入口需要走玩家操作路径。
3. **按证据分工。** 对比客户端收到的动作、同一初态下的规则输出，以及加载的内容 ID 或版本。动作未到达、画面与状态不符、语言切换或存档读写出错，先交客户端。问题跟着特定关卡、文案、素材或数据记录走，先交内容。共享模拟在正确输入和内容下仍违反有版本的设计或领域规则，交规则，并附规则 ID 和反例。暂时分不清就记录候选原因和能区分它们的下一项检查。
4. **用候选 build 复测。** 拿原存档副本跑同一组最小步骤，再加载、继续操作、保存并重开，核对进度、已解锁内容和下一步能否完成。补新档和相邻路径作为回归对照。若有迁移，验证各受影响的旧格式可读，迁移失败保留原件和可用备份，重试不会重复改写已迁移的数据。记录实际设备、语言、结果及未验证项。环境重放快照可能绑定 build，跨版本玩家存档兼容性需要用项目自己的存档入口验证。 Game API 与快照
5. **回滚前检查最近的进度。** 记录已知可用的回滚 build、回滚条件和恢复人。候选出现无法继续、存档丢失或读写回归时先暂停继续放量。保存候选已经写出的最新有效存档副本，用回滚 build 确认可读、进度齐全且可继续保存。保留升级前备份用于恢复核对。回滚 build 读不到最新档或会丢字段时，保留现有档，暂停回滚，记录可选的兼容修复或恢复方案交发布负责人决定。
6. **发草稿并追踪上线证据。** 给内部记录补齐候选 build、复测、适用的发布证据和回滚结果。起草玩家看得见的改动、受影响版本与实际验证过的恢复步骤，按交付语言写。发布负责人确认授权和该游戏已有的发布目的地后，按现有渠道处理。待上线的修复保留复验状态。获准发布后从实际入口核对 build，在受影响平台重跑原步骤和继续存档路径，根据结果关闭或重开工单。 发布条件

### 桌面演练 · 山脚收件点

以下游戏、build、见闻和存档为本地假设素材。游戏按磨坊、果园、窑场的路线配送三件包裹，每次交付保存进度。标识 `drill-a`、`drill-b`、`drill-r` 是演练工件名。

**收到记录**　演练工单 `DEMO-07`，2026-12-03 19:00 +08:00，由客户端维护者跟进。原话「我交完磨坊那件后切到英语，进度又从零开始了。」受影响入口是虚构的浏览器版，报称桌面 macOS、浏览器和系统版本未知、鼠标、`zh-CN`，版本 `0.4.0-demo`（`drill-a`）。截图未提供。玩家看见进度从 1/3 变为 0/3，下一站回到磨坊。重复配送可能覆盖最近检查点，影响人数未知。

**最小复现**　保留原始副本 `{"version":1,"seed":42,"route":"ridge-round","delivered":["mill"]}`。用 `drill-a` 从该副本继续后直接切到 `en`，停在画面变化后的第一步。按游戏的语言切换约定，应继续前往果园，进度 1/3；演练中的客户端重建了当前局，变为 0/3，存档仍记录 1/3。对照组在同一个 `drill-a` 中跳过语言切换，直接交付果园，进度到 2/3。演练中的路线和交付规则相同，变化来自语言切换回调重建了回合。归属客户端，优先修切换路径并保护原档。

**确认修复方案与回滚**　`0.4.1-demo`（`drill-b`）的切换回调保留当前局，只更新语言，存档格式继续用 v1。从原始副本载入 1/3，切到英语仍是 1/3；交付果园、保存后重开为 2/3，下一站窑场。最新副本 `{"version":1,"seed":42,"route":"ridge-round","delivered":["mill","orchard"]}` 交回 `0.3.9-demo`（`drill-r`），可从 2/3 交付窑场并保存到 3/3。另用假设的 v2 副本触发拒读，演练结论是停在回滚前并保留两份存档。真实桌面及手机浏览器、存储、按键和画面均为「待验证 (browser)」。内部状态为「候选待实测」，等待受影响入口和存档续玩的实测证据。

**版本说明草稿 · 审核和实测后发布**

- **简体中文**　0.4.1 修复了 0.4.0 中从简体中文切换到英语时配送进度跳回起点的问题。更新后切换语言时，已完成的配送会保留，可以继续前往下一站。
- **English**　Version 0.4.1 fixes an issue in 0.4.0 that sent you back to the first delivery stop when switching from Simplified Chinese to English. After updating, you can switch languages and continue to your next stop.
