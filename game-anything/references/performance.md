# Performance

## Isolate the expensive moment

Time first visible scene and first accepted action separately. An animated loader can mask an unresponsive start. Record a crowded sequence and a second traversal. A stall only on first contact suggests compilation, decoding or lazy construction. Growing cost on every retry suggests leaked resources.

At 60 Hz a frame has roughly 16.7 ms. Inspect slow frames as well as the mean. Change one cost at a time. Reduce render scale while holding simulation constant to probe pixel load. Freeze nonessential updates while keeping the same picture to probe CPU work. Check object, texture, listener and audio voice counts after repeated restarts.

Replay the same difficult input after optimizing. Lowering particle density is often harmless until those particles are the only warning.

### When the HUD responds but the scene disappears

Compare the first frame with a moving view several frames later. If a reused offscreen target loses geometry after a fullscreen pass, inspect WebGL’s `DEPTH_WRITEMASK` immediately before clearing depth. A pass that leaves `depthMask(false)` can prevent the next clear from replacing old depth. Restore depth writes before clearing that target and replay the movement. If the mask was already enabled, inspect the active framebuffer, clipping planes and face culling before changing the art.

### Further reading

recipes

Smooth browser play


## Smooth browser play

Route performance work when the request sets a device or responsiveness target, the build hitches,
or the chosen mechanic brings a costly scene, effect or asset set. A solo builder can measure it.
For a team, technical art owns asset costs and the build owner owns loading, frame pacing and
renderer counters. Bring the measured cold opening and busiest play route to the slice review.

1. Use the current playable build at normal speed. Keep the same seed, opening and action route for before and after. Include a move that starts the effect or reaches the busiest scene you are investigating. Run the laptop and phone profiles serially.
2. Read the first playable frame, opening downloads and idle and play frame times. Check the heaviest responses and record the route. For a 3D renderer, collect its actual draw calls, submitted instances and resident texture estimate from the same frames.
3. Pick the largest measured cost. In a browser trace, look for long script tasks, layout and garbage collection. Use renderer counters and a graphics capture to check whether drawing or resolution dominates. Change one thing and rerun the route. Preserve the opening goal, action response and signature moment.
4. On a phone, try a cold opening, the busiest move and a longer run with audio. Record the browser, device, renderer, and where anything hitches. A CPU slowdown on the host is a comparison profile. The phone supplies its own GPU, memory, browser and thermal behavior.

Run:

```sh
npx --no-install ga verify <package> --only perf --json
```

Use `--only input,env,determinism,perf` when the play route also needs live input and environment
replay evidence. Record which probes ran, their measurements and budget verdicts, and the separate
physical device result when available. Tune the route and mark the opening as described in
Browser measurement. Choose a fix from the
renderer and loading recipes.

The harness tests exercise a small Canvas opening, missing play evidence, and an expensive WebGL effect. Run them with `node --test --test-concurrency=1 harness/cli/test/perf.test.mjs`. To inspect the expensive case directly, run `node harness/cli/test/fixtures/perf-over/materialize.mjs <new-directory>` and profile that directory. The fixture generator creates the oversized responses in the new directory.


## Browser measurement

The diagnostic makes two cold visits to the package's normal browser URL, using the default locale and seed 17. The laptop uses 1280 × 800 at 1× and runs the host CPU at full speed. The phone uses 390 × 844 at 2× with touch and a 4× CPU slowdown applied using the browser’s profiling interface. Both use the same local server. Record the verification browser version and GPU renderer from the report when comparing builds. Set `GA_CHROMIUM_CHANNEL=chrome` when installed browser profiling is the browser you want to measure. [the verification browser CPU emulation](https://chromedevtools.github.io/devtools-protocol/tot/Emulation/#method-setCPUThrottlingRate)

### Pick the route

The default route takes the first reachable non-idle `data-ga-action` control. Set `perf.actions` in `ga.json` to choose up to 12 legal control IDs in order. Include a move that puts the scene under the load you want to test. The laptop clicks and the phone taps. The sample checks that state changed during the route. A blocked route leaves play timing pending. Record a second route for a different pressure point and keep results distinct. A route follows the live controls and their timing.

For a canvas, opening splash or deferred view, mark the first frame with the actual scene drawn and its first control enabled. Declare the mark required so a splash alone cannot stand in for the game.

```json
{
  "perf": {
    "seed": 17,
    "firstFrameMark": true,
    "actions": ["send-out", "raise-sail"]
  }
}
```

```js
paintOpeningWorld();
enableFirstControl();
performance.mark('ga:first-playable-frame');
```

The opening timer reports the latest of first contentful paint, the Game API plus two animation frames, and the mark when supplied. With a required but missing mark, the result is pending. The unmarked timer is an approximation for packages whose API appears before their world is ready. A complete idle or play sample captures at least 72 consecutive animation-frame intervals. The play sample starts before input and stays open until the route finishes. If a sample times out, 24 or more intervals can show an overage and a passing result still needs a complete sample. p95 is the nearest-rank 95th percentile of frame intervals. The report includes the slowest interval because a rare hitch can fall outside p95. These are browser scheduling measurements. Use a trace to attribute CPU or GPU work. [Paint Timing](https://w3c.github.io/paint-timing/)

### Read bytes and counters

- Opening bytes count response bodies for HTTP requests started by the first playable frame. Requests already in flight have up to 2.5 seconds to finish after the opening is detected. The isolated context disables the cache and blocks service workers. The report lists actual received body bytes, decoded bytes, the eight largest responses and missing bodies.
- The gzip and Brotli targets use per-response estimates from decoded bodies at gzip level 6 and Brotli quality 4. Source code, text formats and known compressible exports get compressed when smaller. Compressed media and unknown binary formats keep their decoded body size in the estimate. JavaScript and assets use decoded body sizes. Assets include fetched game data, media and other binaries. HTML, CSS, JavaScript and WebAssembly have separate treatment in the byte totals. Inline assets count inside their containing response. Requests started after the opening and streaming traffic outside HTTP response bodies are outside this number. Compare deployed response headers and a real network when diagnosing a slow download. [browser automation request timing and sizes](https://playwright.dev/docs/api/class-request)
- For 3D, the game supplies `window.__GA_PERF__()` and returns `{ drawCalls, instances, textureBytes }` from the last completed render frame. Other renderers can supply the same counters. The diagnostic compares the largest observed value across idle and play. Draw calls include scene, shadow and post-processing passes. Instances count submissions of instanced objects, summed across draws. Texture bytes estimate allocated GPU texture storage, including mip levels, faces, layers and render targets. Missing data remains pending. A known overage stays visible even when other counters or opening resources are missing.

### Starting targets

These are harness diagnostic targets for an opening and short play sample. Set the dimension from `look.dimension`. Packages without this field use 3D when `engine` is `3d`, or 2D otherwise. The strictest applicable startup limit wins. The table shows laptop / phone and uses KiB for transfer and decoded body sizes.

| Dimension | First frame (ms) | Gzip (KiB) | Brotli (KiB) | JS (KiB) | Assets (KiB) | p95 idle and play (ms) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 2D | 1500 / 2400 | 2500 / 1750 | 2400 / 1650 | 750 / 600 | 3000 / 2200 | 25 / 34 |
| 2.5D | 1800 / 3000 | 3400 / 2400 | 3200 / 2250 | 1100 / 900 | 4400 / 3200 | 25 / 34 |
| 3D | 2200 / 3800 | 4800 / 3350 | 4550 / 3150 | 1700 / 1400 | 6500 / 4800 | 25 / 34 |

| Template and workflow | First frame (ms) | Gzip (KiB) | Brotli (KiB) | JS (KiB) | Assets (KiB) |
| --- | ---: | ---: | ---: | ---: | ---: |
| Room management · `management-sim` | 1550 / 2600 | 2600 / 1850 | 2450 / 1750 | 850 / 700 | 3500 / 2500 |
| Card roguelite · `roguelite-run` | 1350 / 2100 | 1900 / 1250 | 1800 / 1200 | 600 / 450 | 2500 / 1600 |
| Builder sandbox · `builder-route` | 1500 / 2300 | 2200 / 1450 | 2050 / 1350 | 700 / 550 | 2700 / 1900 |

| Dimension | Draw calls per frame | Instanced submissions per frame | Texture memory (MiB) |
| --- | ---: | ---: | ---: |
| 2D with counters | 180 / 100 | 3000 / 1500 | 64 / 32 |
| 2.5D with counters | 280 / 150 | 5000 / 2500 | 96 / 48 |
| 3D | 400 / 200 | 8000 / 4000 | 128 / 64 |

Compare repeated runs on the same host before treating a marginal difference as a regression. If a shared machine is busy, rerun once when idle. If the verification browser reports software rendering, gather another run on an available hardware-backed browser and keep both results with their renderer labels.


## Rendering and loading recipes

| What the measurement shows | Change to try | Replay after the change |
| --- | --- | --- |
| Heavy opening assets | Give the opening a small art set. Split later scenes, resize oversized source images, and pack frequently drawn sprites on a shared atlas with padded gutters. | Cold start, first visit to the deferred area, sprite edges at phone DPR |
| Heavy opening JavaScript | Split later features using dynamic imports. Import the engine pieces this scene uses. Warm a frequently needed module during a quiet moment if its first use hitches. | Cold start and first use of the split feature |
| Slow audio startup | Keep the first responsive cue small and available after the browser's user gesture. Decode music and longer audio after the opening or stream it. Preload a ceremony cue shortly before the game needs it. | First click or tap, first ceremony, mute and resume |
| Too many draw calls | In a batched 2D renderer, keep sprites that share a texture and blend mode together. In a 3D renderer, share materials, use `InstancedMesh` for repeated geometry and combine static objects by spatial chunk. | Same crowd or particle burst and camera framing, including shadows |
| Too many submitted instances | Cull by spatial chunk and use lower levels of detail in the distance. Limit particles that pile up outside the action. Build the silhouette and impact at the camera's usual distance before flattening distant detail. | Busiest shot and a camera pan to check where detail switches |
| Too much texture memory | Resize textures to the visible pixel footprint. Use KTX2/Basis with a GPU-compressed upload format where supported. Dispose unneeded textures and render targets and verify their storage leaves the resident inventory. | Cold opening, repeated scene switches, and the same close-up |
| Uneven frame times | Use the trace to find the longest frame's work. On the CPU, pool recurring effects, avoid large synchronous tasks, and update off-screen work less often. For drawing cost, try lower shadow resolution, fewer passes or a smaller render buffer. | Same action and effect on both profiles, alongside the original visual target |

### Replay the expensive decision

Record a short input trace where the visible scene is busiest. In a stockroom, include a delivery,
simultaneous restocking and the closing result. Compare the same trace before and after a graphics
change. Save the device, rendering path, viewport, locale and motion setting. Record which frame
improved and check that both runs resolve the same state and rewards.

### 3D renderer counters

Publish a small snapshot after drawing each frame. With more than one render pass, set `renderer.info.autoReset = false`, reset the info once before the complete frame, and read `renderer.info.render.calls` afterward. For a normal single-pass renderer, read it right after `renderer.render(scene, camera)`. [3D renderer WebGLRenderer.info](https://threejs.org/docs/pages/WebGLRenderer#info)

For opaque instanced meshes, wrap the render and shadow callbacks where the meshes are created. Keep a ledger of live texture allocations where the renderer or asset loader allocates and disposes them. [3D renderer render and shadow callbacks](https://threejs.org/docs/pages/Object3D.html#onBeforeShadow)

```js
renderer.info.autoReset = false;
let instances = 0;
let textureBytes = 0;
const allocations = new Map();
let perf;
window.__GA_PERF__ = () => perf;

function watchOpaqueBatch(mesh) {
  for (const hook of ['onBeforeRender', 'onBeforeShadow']) {
    const previous = mesh[hook];
    mesh[hook] = function (...args) {
      previous.apply(this, args);
      instances += this.count;
    };
  }
}

function setTextureAllocation(key, bytes) {
  textureBytes += bytes - (allocations.get(key) ?? 0);
  if (bytes) allocations.set(key, bytes);
  else allocations.delete(key);
}

function draw() {
  renderer.info.reset();
  instances = 0;
  renderer.render(scene, camera); // Or run the complete composer here.
  perf = { drawCalls: renderer.info.render.calls, instances, textureBytes };
}
```

Call `watchOpaqueBatch(mesh)` once per opaque batch. Count actual submitted instances for custom geometry and extra passes, including two-sided transparent draws. Update `setTextureAllocation` after upload, resize and disposal. Use a shared key for each reused GPU allocation and pass zero on disposal. Avoid traversing the scene every time the sampler calls. [3D renderer InstancedMesh](https://threejs.org/docs/pages/InstancedMesh)

For an uncompressed RGBA8 texture, add `width × height × 4` bytes for every allocated mip level, face and layer. A full 2D mip chain adds about one third. A block-compressed texture uses the upload format's byte count per block for each level, including small levels rounded up to one block. Include color and depth targets and account for their actual formats and samples. Estimate from decoded or GPU format dimensions. Disk size measures the download, while `renderer.info.memory.textures` counts textures. [3D renderer texture memory](https://threejs.org/manual/pages/textures.html#memory-usage)

Choose a GPU compression format supported by the renderer and verify the decoded fallback. If the format or rendering scale changes the composition or what a player sees, capture the updated desktop and phone opening in both locales, plus a mid-play and result frame for review. [3D renderer KTX2Loader](https://threejs.org/docs/pages/KTX2Loader.html)
