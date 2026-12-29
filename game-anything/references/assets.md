# Assets

## Check the part at the point of use

Start with a concrete gap. A camera that drifts through scenery needs collision handling. A beautiful authored flyover may interpolate poses without solving that problem. Compare the API, units, coordinate convention and ownership of the render loop. A small independent behavior often fits an existing scene better than a complete scene with its own camera.

When available, find_parts searches by behavior. Online lookup sends the search terms to the catalog only when requested. Keep private brief details out of the query. use_part provides local imports, dependency information, license and sometimes an example. Try an HTML example as a separate play_game entry when useful. Keep the game's own clock in charge and call the smallest useful function where the player will notice it. Compare with the part disabled at the same input. Record the difference, including any cost or loss of control. A demo run alone says nothing about the delivered game.

For models, check scale against the player's reach, pivot against the contact point, material color space, transparent edges and the cost of repeated instances. Check source permission for changes and redistribution including textures, typefaces and music. Keep notices and dependencies alongside the editable source. Run without the network and verify a missing optional decoration does not remove the only cue.

Source fit experiments compare cues, camera movement, limited capacity and spatial effects. The local index includes metadata about downloadable components. An indexed match needs a separate online download.

Import art and sound

### Make an asset matter to play

For a central part, inspect the real return value or shared geometry before choosing it. A moving platform can supply the actual landing surface. A decorative trail added after resolving the jump cannot. For a visual information game let the module be the readable forecast of a consequential rule. Check that players can distinguish the states before committing.

Publish gameState.partEffect = {id, signal, rule} at rest and after input when applicable. Use the installed ID, a short scalar sampled from the part or its shared input, and the actual affected rule value such as available reach. Read design.partLinks on play_game. Coverage can include idle animation. In a local test freeze just that signal and replay the same controls. Compare legal moves, timing, costs or information available before choosing. If only pixels change after resolution, describe the part as feedback. Remove test overrides from the delivered game.

For assets focus in an interactive game expose the actual installed instance on window.__GA__.parts keyed by its use_part ID. For example, window.__GA__ = {parts:{[id]:instance}}. Call instance.input(...) through that property on a physical action and read the real output into a rule. Preserve an existing __GA__.state if present. Run play_game from a deterministic opening through a consequential action. The host repeats the same inputs in two isolated pages, once normally and once muting instance.input. Publish outcome at every step and the real resource benefits in payoff. A score animation, signal label, cosmetic counter or partEffect alone does not demonstrate a changed reward. For parts without an input method use a small adapter with input that delegates to the real operation, keeping rules outside it. For purely decorative assets read the assets specialty without selecting interactive assets focus.

When the brief requires verification of the installed part, keep the received module and manifest intact. Compose its public interface in a game-owned adapter and pass its actual output into the rules. A fork remains editable, but its behavior cannot be credited to the original import. If the host reports unverified source, compare the receipt and source before investigating input registration.


## Import art and sound

Start with one asset in its real scene. Decide the camera, play-scale size, planted point and contact pose before importing the rest of the set. Author a held prop around its grip so its own origin and orientation line up with the character's attachment. Try the actual action and listen through the loop seam in the browser.

Use `npx --no-install ga assets import <package> <source> --recipe <file.json> --json`. Add `--license own` for original sources or supply the open licence, author and source URL. A file already listed under `game/assets/` inherits its manifest provenance. Save the recipe with the project so the same source and recipe can reproduce the bundle. Recipes and runtime contract

Owner-authorized imports identify the rights holder, an evidence pointer and the authorized
scope. The importer API takes `sourceKind: 'owner-authorized'`, `rightsHolder`,
`authorizationEvidence` and `scope: 'private' | 'public'`. Public redistribution also needs a
supported open licence. Keep private assets and the authorization document in the private
project workflow.

Load shipped paths from the returned entries. Use the engine's decoder for the model's `codec`. Put the prop at identity under the attachment node and use the exported pivot and collision dimensions in the appropriate coordinate space. For a trimmed sprite, use its reported pivot and output size. For a baked audio loop, loop the full audio file. New audio imports ship lossless FLAC with the same decoded samples and loop length.

Open `qa/asset-import/index.html` for textured and clay views, sampled clip poses, audio playback and configured budget measurements. Review the mesh at game scale on both target layouts. Compare the contact pose and the return to idle in motion. Use the package's gameplay screenshots for the visual review.

### Bind the art that carries play

Keep provenance for every shipped file. In `game/assets/manifest.json`, use `artReview` for the
key-art anchor and the few file-backed layers the owner and independent reviewer look at. Bind
the live backdrop and decisive cast, prop or UI art where they appear. Paths are relative to
`game/assets/`. List code-drawn cues in the art direction notes and judge them in the frames.

```json
{
  "anchor": "gen/keyart.png",
  "bindings": [
    {"role":"backdrop","path":"gen/orchard.png","at":["opening","contact"]},
    {"role":"prop","path":"gen/fruit/slice.png","at":["contact"]}
  ]
}
```

For host-generated art, import the key art with `ga art add` first, then import the scene layers
as its derivatives. For an open route, bind visible art from the family named in
`design/art-route.json` in both phases. Keep the route attempts and fallback reason there. Mixing
file-backed art with code for a precise state, outline or placement cue is fine.

Run `ga shots <dir> --art`. It replays the same input and checks whether each bound browser image
changes the declared frame when removed. Open the resulting frames to confirm that the layer it
measured is the object or surface the player needs. For mesh-led scenes, inspect the model in the
same state-matched frames and bind any decisive browser image such as its separately loaded texture.

To build a low-poly prop from a public release, follow modeling without an external editor. For an original prop, run `ga assets blender <dir> <recipe.json> --author <name>` using scripted modeling in a 3D editor. The `modeling/examples/` recipes are a workshop ladder and bench.


## Asset import recipes

The recipe is a JSON file passed to the existing CLI. Each import adds an `imports` record to `game/assets/manifest.json` with its source digest, recipe, provenance and output paths. Each output has a digest and `parentAsset` matching that record. When converting a listed asset, the record has `sourceAsset` and each output points back with `derivedFrom`. Generated image sets retain their single hero link. Imports write immutable bundles under `game/assets/imported/<id>/`. A repeat checks the output and preview file digests before reusing a bundle.

### Rigged GLB

```json
{
  "codec": "meshopt",
  "maxTexture": 512,
  "clips": { "RestPose": "idle", "PickUp": "pick-up" },
  "previewClips": ["idle", "pick-up"],
  "attachments": {
    "right-grip": { "node": "Hand.R", "translation": [0, -0.07, 0.03] }
  },
  "pivots": {
    "ground-contact": { "node": "Body", "translation": [0, -0.8, 0] }
  },
  "colliders": {
    "body": { "node": "Body", "shape": "capsule", "size": [0.22, 0.85] }
  }
}
```

- GLB uses glTF coordinates. `meshopt` is the default and `draco` is also supported. Install the matching browser decoder beside the runtime and carry its licence. Import reads authored skins and animation channels. Create and retarget the rig in your authoring tool.
- `clips` maps exact authored names to unique lowercase slugs. Clip names outside the mapping keep their authored names. `previewClips` selects up to six runtime names. By default the preview samples the first four clips with duration, at start, midpoint and last key time. Static models get a rest view. Inspect the complete action in gameplay when timing matters.
- Marker recipes name exact, unique nodes in the default scene. On a skinned model, attachments target joints. Each marker is an empty child node with a local `translation` and an optional unit quaternion `rotation` in `[x, y, z, w]` order. Defaults are identity. The marker follows its parent as clips play. Author the carried asset to fit its own grip origin and mount it with local identity. Use gameplay to check reach and contact. A pivot specifies an origin in the node's local space for the engine to use. The importer keeps the mesh's authored transform. Collider sizes are local `[width, height, depth]` for boxes, `[radius]` for spheres, and `[radius, cylinderLength]` for Y-up capsules. The consumer turns these into its physics engine's shapes and applies the relevant world transform and scale.
- The manifest model entry points to `parts.json`. This records clip names, durations and channel counts, skins and joint indices, texture sizes, node transforms and marker definitions. Use IDs from `extras.gaAsset` or the node index for lookup. 3D renderer exposes glTF extras in `node.userData`.
- To import a GLB with external images, add a `resources` object mapping each exact relative image URI to its lowercase SHA-256. Place those images at their URI paths beside the GLB. Use PNG, JPEG or WebP and include the image rights in the source provenance. Bytes and paths are verified and textures are embedded in the output. Geometry buffers must be embedded in the source. Example recipe entry `"resources": { "Textures/colormap.png": "<64 lowercase hex digits>" }`.
- The local review directory holds PNG contact sheets for four material views, four neutral clay views, and a joint and marker overlay on sampled poses. The HTML index also links the original per-model mesh diagram.

### Sprite sheet

```json
{
  "frames": [
    { "name": "idle", "rect": [0, 0, 64, 64], "pivot": [30, 56] },
    { "name": "cast", "rect": [64, 0, 64, 64], "pivot": [19, 56] }
  ]
}
```

Pass `--kind atlas` with a transparent PNG or WebP. Use `grid` such as `"4x2"` and optional `names` for equal cells in row-major order, or author explicit `frames`. Pivots are pixel coordinates relative to each source frame. A recipe-level `pivot` supplies a fallback. After trimming, use each output entry's `size` and `pivot` when placing it, including an anchor that lies outside the trimmed image. For `phaser`, divide its pixel pivot by `size.w` and `size.h` before `setOrigin`.

### Audio

```json
{ "loop": { "start": 0.25, "end": 4.25, "crossfade": 0.12 }, "lufs": -18, "truePeak": -2 }
```

Audio uses `ffmpeg` from `PATH` or `GA_ASSET_FFMPEG`. One-shots trim leading and trailing silence and retain internal pauses. A loop uses `[start, end)` in source seconds, snapped to 48 kHz PCM samples. The source must continue through `end + crossfade`. The equal-power crossfade mixes that continuation into the beginning at the original duration. The resulting WAV loops from sample zero to its end. The entry records the exact sample points, crossfade length and measured loudness and true peak. The loop uses constant gain to preserve the blend. Choose a matching beat or ambient texture around the seam and listen to multiple repeats.

### Platform limits

```json
{
  "desktop": { "bytes": 2000000, "triangles": 30000, "joints": 120, "textureEdge": 1024 },
  "mobile": { "bytes": 800000, "triangles": 8000, "joints": 64, "textureEdge": 512,
              "decodedTextureBytes": 1048576, "decodedAudioBytes": 1000000 }
}
```

Put platform limits like these in `design/asset-budgets.json` or in the recipe's `budgets` field. Limits are checked per imported bundle on every named platform, using the stricter limit where the package and recipe both specify it. An exceeded limit fails the import before the manifest changes. Any platform may set one or more of these limits.

| Field | Measured quantity |
| --- | --- |
| `bytes` | Sum of shipped files in the bundle, including metadata and the legacy model thumbnail. |
| `triangles`, `drawCalls` | Default-scene triangles, including instances, and primitive count as a base draw-call estimate. |
| `textureEdge`, `texturePixels` | Largest edge in pixels and total base-level texels, including output sprites. |
| `decodedTextureBytes` | Four bytes per base-level texel, excluding mipmaps and renderer allocations. |
| `joints` | Distinct skin joints in the model. |
| `spritePixels` | Total output raster pixels after trim and padding. |
| `decodedAudioBytes` | PCM frames × channels × four bytes, for a float playback buffer. |

Test aggregate scene cost separately when several assets appear or play together. Device performance also depends on lighting, screen resolution, shaders, animation and how the scene uses the assets.


## 开放资产来源目录

按游戏里物件实际占的像素选规格。俯视地块、室内动作道具、等距地面、立体材质和界面图标各用自己的尺寸与锚点。一处接缝、一个可操作物件和一条最长提示先进入切片，再扩大用量。来源图用来选材，游戏场景的布局、调色、角色和道具组合由自己的玩法决定。

### 按尺寸找发布项

| 家族与用途 | 源规格和首件样本 | 固定发布与署名 |
| --- | --- | --- |
| 农场作物状态 | 16×16。以作物图集首行第 2–6 列为状态样本，192×160 整图。先对齐根部再切状态，用同一土格搭接。 | 2018-09-09 发布 ZIP 和样本 SHA-256，留 **josehzz**，ZIP 中的 README 标 CC0。 [作物发布页](https://opengameart.org/content/farming-crops-16x16) |
| 农场外景模块 | 房舍、院地和围栏。32×32 正交格，320×128 无间隔整图。先取首行两个网格块和一个小件，验证边界能否拼成自家的院落。16×16 的同格外景可候选 Tiny Farm 1.0。 | 无间隔 Home Tile Set 以 2016-11-15 发布的 PNG 和 SHA-256 固定，作者标 CC0，留 **Chasersgaming**。Tiny Farm 的发布页标 CC0，归档字节待取，留 **Kenney**。 [院落模块发布页](https://opengameart.org/content/home-tile-set) · [16×16 备选发布页](https://kenney.nl/assets/tiny-farm) |
| 室内地面与陈设 | 16×16。160×112 整图，先抽原点旁两格及第一行第 8 格的小件，从房间里试地面连续性与遮挡。 | 2019-06-02 发布的 `minitileset.png`，按 SHA-256 固定，发布页标 CC0。保留作者所列 **Julie Damsgaard / Spring Spring / Spring Enterprises**。 [室内模块发布页](https://opengameart.org/content/interior-mini-tilesetsitting-inside-being-scared-of-people) |
| 高细节像素地形 | 32×32 正交格，512×224 整图。从第二行取中心和左右边块，拼 3×3 地面后试整数相机缩放。这个尺寸是此处的选材起点。 | 2016-07-05 发布的 `TileCollection.png`，按 SHA-256 固定，作者标 CC0，留 **g4mersylver**。 [高细节像素地形发布页](https://opengameart.org/content/nature-tilecollection-32x32) |
| 等距坡地与地面 | 64×32 地面菱形、64×48 源帧、一级高差 8 px。256×288 草地图集先抽首行两帧，按菱形中心放置，坡地实际落点另测。 | 2012-05-10 发布条目中的更新草地 PNG，按 SHA-256 固定，作者标 CC0，留 **Clint Bellanger**。 [等距地形发布页](https://lpc.opengameart.org/content/terrain-renderer) |
| 手机写实静态道具 | 一件木箱作可操作物，源为 1K glTF 加 BIN、三张 1024×1024 JPG。箱体与箱盖合计 5,176 三角面、两个 primitive。闭盖样本将二者合并成一个 primitive 再转内嵌 GLB。贴图降至 512 后，以手机上约 64–96 CSS px 投影宽检查留白、接地和板缝。 | `wooden_crate_02` 的 1K glTF 及四个依赖逐件锁 SHA-256，发布者标 CC0。留 **James Ray Cock**（建模）与 **Jurita Burger**（平面制作）。 [木箱发布页](https://polyhaven.com/a/wooden_crate_02) |
| 手机写实表面贴图 | 单个 1K 木板材质的 Diffuse、Normal GL、ARM。先转 512 方图，铺两块相邻地面确认接缝。一套三张 RGBA8 贴图的基级解码估算为 3 MiB，mipmap 另计。 | `wood_planks` 的三张 1K JPG 逐件锁 SHA-256，发布者标 CC0，留 **Amal Kumar**。 [木板发布页](https://polyhaven.com/a/wood_planks) |
| 通用手柄提示 | 48×27 RGBA PNG，先试 `generic_start_dark.png`。图标按屏幕尺度排版，紧邻本地化的操作名。实际绑定变更后同步换提示。触屏用游戏自己的可点控件。 | **Mr. Breakfast** 的发布库固定到 `b933eac1b6804c4e5bd25ed45a7dab1d8ce691bd`，带 CC0 原文。取通用 PNG，保留作者名。 [作者发布页](https://mrbreakfastsdelight.itch.io/mr-breakfasts-free-prompts) · [固定版本许可](https://github.com/mr-breakfast/mrbreakfasts_free_prompts/blob/b933eac1b6804c4e5bd25ed45a7dab1d8ce691bd/LICENSE) |
| 简体中文字体 | Regular OTF 8,331,336 B。用发布版简中区域子集作母本，按双语文案和运行时字符集转 WOFF2。手机上测试短按钮、长提示和数字混排。 | Noto Sans SC `Sans2.004`，提交 `523d033d6cb47f4a80c58a35753646f5c3608a78`，SIL OFL 1.1。保留源字体内嵌版权 **© 2014–2021 Adobe**、上游贡献署名和完整许可。 [发布项](https://github.com/notofonts/noto-cjk/releases/tag/Sans2.004) · [固定版本许可](https://github.com/notofonts/noto-cjk/blob/Sans2.004/LICENSE) |

### 取件与分发

1. 用发布页的附件、下载项或版本提交取得文件。用逐件来源锁核对下载字节、SHA-256，以及 ZIP 中确切成员。相同文件名更换字节时重新审查发行项和许可。保留源页、取件日、原始摘要、作者和许可文本。具体命令见样本配方。
2. CC0 的原文标题为 “CC0 1.0 Universal”。已选 CC0 源允许改编、商业使用和分发。署名按表留在游戏资产台账便于追溯。发布页截图、品牌标识和包内的其他组件逐项核对许可。写实源站的 CC0 覆盖下载资产，示例渲染图和站点内容适用其各自条款。 [CC0 原文](https://creativecommons.org/publicdomain/zero/1.0/legalcode.en) · [写实资产发布者许可](https://polyhaven.com/license)
3. OFL 1.1 §2 要求每份随包字体包含 “the above copyright notice and this license”。字体及子集保持 OFL，单独出售字体受 §1 约束。有保留字体名时按原文 §3 处理。示范对子集使用新家族名并保留原版权和作者信息。 [上游许可](https://github.com/notofonts/noto-cjk/blob/Sans2.004/LICENSE) · [OFL 子集 FAQ](https://openfontlicense.org/ofl-faq/#26-is-subsetting-a-webfont-considered-modification)
4. 用 `ga assets import` 处理透明图集、独立图标和 GLB。每个发布文件和可选降档版本进入 `game/assets/manifest.json`，注明来源。字体与独立贴图由工程工具处理，随后写入同一台账并用 `ga assets check` 核对。独立发布包随字体保留版权及完整 OFL，并在 `THIRD_PARTY_NOTICES.md` 记本游戏实际采用的资源、版本、作者、许可和改动。 导入接口

许可允许改编但对再分发另有约束的包留作参考。32×32 的 Pixel Art Top Down - Basic v1.2.3 的作者条款写明 “You may not redistribute it or resell it.” 此条不足以批准开放游戏包内可提取的素材。转码、压缩与重命名均保留原权利边界。 [Cainos 发布许可](https://cainos.itch.io/pixel-art-top-down-basic)

### 上机待验

在 1280×800 和 390×844 各用中英两种语言试玩，并补 320 px 窄屏。像素地面分别在移动相机和游戏内缩放下查漏光、串色、脚点漂移。写实件在正光和背光下检查法线方向、粗糙度和接地，测全场首载与绘制成本。文字检查真实最长文案、标点换行、动态字的回退、字框高度和按钮溢出。当前目录交付源字节证据和配方，实际可玩画面均为 **待验证 (browser)**。


## Which behavior belongs in this game?

The examples below use public interfaces available in the local GameHub library. They describe small experiments with editable modules. Keep the interaction, fictional meaning, timing and art direction in the game. A shorter implementation can be the better choice when the interaction is unusual.

### Short cues

An instrument needs continuous control over pitch and pressure. A discrete cue player fits a different problem, such as distinguishing a catch from an empty grab while looking elsewhere. In the local sound library a cue player can share a mixer with an existing instrument.

```js
// context is the game's unlocked AudioContext. effects is a connected GainNode.
const cues = createCuePlayer({context, output: effects, gain: 0.6});
function signalCatch(landed) {
  cues.play(landed ? 'good' : 'remove', {volume: 0.7});
}
// Call cues.dispose() when the scene is released.
```

Listen once without looking. Try five quick misses followed by a catch. If voices pile up, emit on an edge in the game state instead of each overlap frame. A correct answer that can only be heard needs a visible equivalent. If the sound competes with the beat the player is following, try removing it.

### Framing

A scripted camera move can disclose the direction of the next threat. Give the landing point enough screen time to plan the next input. An interpolator such as the local shot sampler takes a caller-owned camera and two poses.

```js
const shot = {
  from: [4, 2, 5], to: [1, 3, 6],
  lookFrom: [0, 0, 0], lookTo: [1, 1, -2],
  fovFrom: 42, fovTo: 52
};
sampleShot({camera, THREE, shot, progress: elapsedSeconds / 0.65, sway: 0});
```

Try committing at the beginning and end of the move. If the destination slides under a stationary pointer, hold the camera during aiming. A pose sampler cannot keep walls out of the view. A follow camera needs collision and look-ahead tested separately.

### Scarce capacity

A station is occupied for three beats. A new item expires after two. Pausing the first item is a decision only if the player can predict what they will give up. The local queue simulator retains work and exposes available actions.

```js
const jobs = [
  {id: 'a', work: 4, progress: 1, patience: 8, state: 'running', station: 0},
  {id: 'b', work: 2, patience: 2, urgent: true}
];
const line = createScheduler({jobs, stations: 1});
function choose(id) {
  if (!line.actions().some(action => action.id === id)) return;
  line.step(id);
  return line.snapshot();
}
```

Compare choosing `preempt` with choosing `tick` twice. Replay the same arrivals with a different first choice. Show remaining work and the impending loss before commitment. If time must pass during a long gesture, a turn simulator needs an explicit clock conversion. For a single customer without competing tasks, a timer may suffice.

### Local effects

Measure the volume an effect actually covers. A short patch of falling particles with a fixed floor works beside a shelter. A long tracking shot can leave that patch almost immediately. Move the emitter relative to the ground under the camera, or choose an effect designed for the whole route. Test with the camera at both limits and tilt the view upward. Moving the patch vertically with the camera can leave ground splashes floating in midair.

### Evidence

A demo can answer whether a look fits. In the game, compare an idle frame to an input on the same build. Observe both the called export and the result, such as a changed queue, a shifted view or a distinct sound. A render callback can run continuously while the player presses a key. Timing alone cannot establish what the key changed.


## Scripted models in a 3D editor

For original recipes, run `ga assets blender <dir> <recipe.json> --author <name> --json`.
Set `GA_BLENDER` for a custom executable. The command uses the bundled scripts, checks the triangle
and dimension budgets, saves review views outside the game and imports the GLB with original-work
provenance. Open the returned asset.preview gallery and use asset.entries to place the prop. The gallery stays beside the editor source unless a local gallery already exists. For a code-only project use
modeling without an external editor.

Set width, depth and height in meters. Give parts semantic names and a stable root ID. The origin is at ground center and exports as Y-up. For a moving hinge supply the intended pivot in that part's local transform and test it in-engine. Pass pack-approved sRGB swatches for `steel`, `sea` and `sand`. Give each model an explicit exported triangle limit. The library contains `ladder-stand`, `shop-bench`, `shed` and `character-blockout` families. The latter is an unrigged blockout intended for a later rigging hand-off.

From the repo root use the modelling executable selected by the probe. Example for macOS.

```sh
blender_exec=/Applications/Blender.app/Contents/MacOS/Blender
role_assets=integrations/skills/ga-assets/modeling
"$blender_exec" -b -t 4 --factory-startup --python-exit-code 2 \
  --python "$role_assets/scripts/build_asset.py" -- \
  "$role_assets/examples/shop-ladder.json" .ga-tmp/shop-ladder --views 320

node harness/cli/ga.mjs assets import "$package_dir" .ga-tmp/shop-ladder/shop-ladder.glb \
  --kind model --license own --source-kind made --author "Your studio"
node "$role_assets/scripts/contact-sheet.mjs" .ga-tmp/shop-ladder .ga-tmp/shop-ladder/contact.png
```

Repeat with `workshop-bench.json` and its own output directory. The ladder uses a stepped silhouette with timber treads and an open front. Its target is 0.83 × 0.72 × 1.29 m and at most 120 triangles. The workshop bench uses three separated slabs and one crossbar at 1.43 × 0.49 × 0.60 m and at most 96 triangles. Both are original workshop prop studies; place them in the scene for a camera check.

The build emits a meter bounds measurement, triangle count and eight matching views. The material row shows the applied swatches in the selected pack's flat-color style. Use real lit albedo/texture views when the pack has texture maps. The clay row helps expose proportions and protrusions. Load the actual imported GLB in the game camera to inspect placement, scale and clipping. For lower-resource hosts use the same bounds, pivot, budget and orbit evidence on open pack geometry or a code-built 3D renderer scene.


## Modeling with pack assets and 3D renderer

Choose a model from the approved family if its license permits redistribution and its silhouette, material slots and logical pivot meet the brief. For a shipped GLB run `ga assets import <dir> <source> --kind model` with the author, source URL and license for that specific model. Inspect the preview and stage the packaged GLB at the game camera.

For procedural shapes, hand the runtime a named group using its bundled 3D renderer. Work in meters with X width, Y up, Z depth. Put the root on the ground plane and build around it. The following original bench uses the style pack's ink, mid and surface swatches. Call `shopBench` with the selected pack's values and add the group to the game scene.

```js
export function shopBench(THREE, palette) {
  const bench = new THREE.Group();
  bench.name = 'workshop-bench';
  const paint = Object.fromEntries(['ink', 'mid', 'surface'].map((key) =>
    [key, new THREE.MeshStandardMaterial({ color: palette[key], roughness: 0.78 })]));
  function part(name, size, position, role) {
    const mesh = new THREE.Mesh(new THREE.BoxGeometry(...size), paint[role]);
    mesh.name = name;
    mesh.position.set(...position);
    bench.add(mesh);
  }
  for (const side of [-1, 1]) {
    part(side < 0 ? 'support-left' : 'support-right',
      [0.20, 0.456, 0.36], [side * 0.486, 0.228, 0], 'mid');
  }
  for (const i of [-1, 0, 1]) {
    part(`seat-${i + 2}`, [1.43, 0.144, 0.1372], [0, 0.528, i * 0.1764], 'surface');
  }
  part('crossbar', [1.087, 0.078, 0.113], [0, 0.18, 0], 'ink');
  return bench;
}
```

Record the runtime bounds from `new THREE.Box3().setFromObject(bench)` with its transform at the origin. This example should read approximately 1.43 × 0.60 × 0.49 m in XYZ, with the lowest point at Y = 0. Sum `index.count / 3` over indexed triangle meshes and `attributes.position.count / 3` over non-indexed ones. The six boxes total 72 triangles. Procedural geometry ships as code with source attribution for any reused components.

For orbit evidence use the same orthographic camera at 45°, 135°, 225° and 315° around the group center, with fixed elevation, scale, lights and background. Capture the materials used in the build, then set `scene.overrideMaterial` to one neutral `MeshStandardMaterial` and capture the same angles. Restore `null` and dispose of the temporary material. Name the outputs `material-045.png` through `material-315.png` and the corresponding `clay-*.png` so the contact-sheet script can assemble them. Also save an in-game crop showing ground contact and the player's projected action area.
