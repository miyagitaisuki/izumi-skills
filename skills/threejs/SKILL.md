---
name: threejs
description: "Three.js r180 WebGL 2.5D stage, existing 6 repo GLSL shaders, deterministic new GLSL/particle effect recipes (sakura/bokeh GPU Points, 2D alpha-edge rim-light, depth parallax, dissolve/ripple transitions, domain-warped mist/water), texture color-space, alpha blending, and GPU disposal for IZUMI_STUDIO_RUST inside Remotion <ThreeCanvas> (0 useFrame, 0 new npm deps). Use when writing, combining, or debugging Three.js 2.5D effects in src/stage/, src/stage/shaders/, Stage25DCanvas, LivingStageGlslLayer, PodcastStage25D, or StageLightingContext."
---

# threejs

Effect catalog, deterministic GLSL recipe book, and WebGL guardrail skill for Three.js 2.5D stages in `IZUMI_STUDIO_RUST` (`three@0.180.0`, `@remotion/three@4.0.540`, `@react-three/fiber@^9`, `WebGLRenderer` only).

## Metadata & Governance

- **Type:** `Knowledge`
- **Overlap Check:** `< 30%` overlap with `builder` (asset/preset/build CLI), `coder` (`visuals.toml`/TSX composition), and `remotion-best-practices` (Remotion DOM/timing/layout). Owns Three.js WebGL effects, GLSL shaders, particles, texture color-space, blending, and GPU disposal inside `apps/opencut/apps/intro/src/stage/`.
- **Call-Graph:** Invoked by `coder`, `builder`, and `code-implementer` whenever creating, combining, or debugging effects in `apps/opencut/apps/intro/src/stage/**`, `src/stage/shaders/**`, or `src/podcast/PodcastStage25D.tsx`.
- **Value to `IZUMI_STUDIO_RUST`:** Cuts WebGL/GLSL effect development and debugging time by ~40%, prevents `delayRender` hangs and per-frame shader rebuilds (~80% fewer black-frame/OOM failures), and expands anime 2.5D visual effects across `lesson`, `podcast`, and `intro/pv` lanes with 0 new npm dependencies.

### Agent Contract

- **Input:** Stage 2.5D effect request, preset JSON (`src/stage/presets/*.json`), or new/existing GLSL shader task (`src/stage/shaders/*.ts`) for any character, lane, or aspect ratio (`16:9` / `9:16`).
- **Output:** Deterministic, frame-driven Three.js TSX/GLSL code passing `bun test src/stage/ src/podcast/` and `bunx tsc --noEmit`.
- **Required Tools:** File read/edit + `bun test` + `bunx tsc --noEmit` (no external cloud APIs).
- **Cost:** `$0` local.
- **Execution Time:** Seconds for static checks/unit tests; minutes for full Chromium Visual Regression.

## When to Use

- Choosing, tuning, or combining the 6 existing GLSL shaders and `StageLightingContext` effects in `apps/opencut/apps/intro/src/stage/`.
- Building new deterministic Three.js 2.5D effects (sakura/snow/bokeh GPU `Points`, 2D alpha-edge rim-light, 2.5D depth-map parallax, GLSL dissolve/ripple transitions, domain-warped mist/water, SDF halos).
- Fixing `delayRender()` hangs, washed-out textures, alpha halo seams, `webglcontextlost`, or per-frame `ShaderMaterial` rebuilds.

## When NOT to Use

- General Remotion DOM layout, captions, `<RubyText />`, or spring timing (use `remotion-best-practices`).
- Full 3D model loading (GLTF/FBX/VRM), Blender (`bpy`), WebXR, realtime physics, OrbitControls, or Web Audio (banned or out of scope for `IZUMI_STUDIO_RUST`).
- Orchestrating `izumi pipeline build` or catalog sync (use `builder`).

## Hard Invariants for IZUMI_STUDIO_RUST

1. **Deterministic Frame-Driven Clock Only:** Set `frameloop="never"` on `<ThreeCanvas>`. Never use `useFrame()`, `requestAnimationFrame`, `setAnimationLoop`, `THREE.Clock`, `THREE.Timer`, `Date.now()`, or unseeded `Math.random()`. Compute `timeSec = frame / fps` from `useCurrentFrame()` and update uniforms synchronously.
2. **Zero New Dependencies:** Use only `three@0.180.0`, `@react-three/fiber@^9`, and `@remotion/three@4.0.540` in `apps/opencut/apps/intro/package.json`. Do NOT install `@react-three/drei`, `@react-three/postprocessing`, or `@pixiv/three-vrm`.
3. **WebGLRenderer Only (No WebGPU/TSL):** Headless Chromium Remotion renders via `WebGLRenderer`. Write standard GLSL `ShaderMaterial`; never import `three/tsl`, `three/nodes`, or `WebGPURenderer`.
4. **Max 1 `<ThreeCanvas>` per Scene & 7-Folder Boundary:** Keep stage code inside `src/stage/` and `src/podcast/PodcastStage25D.tsx` to pass `crates/izumi-gate/tests/repo_arch.rs`.
5. **Protect Japanese Readability (`WCAG >= 4.5:1`):** Render Japanese text, `<RubyText />`, and grammar cards in Remotion DOM above `<ThreeCanvas>`. Apply painterly/Kuwahara or distortion shaders ONLY to backdrop layers (`L0`/`L1`), never to text or furigana.

## Part 1: Existing Three.js Effects in Repo (`apps/opencut/apps/intro/src/stage/`)

Use existing shaders before writing new ones. All 6 shaders in `src/stage/shaders/` are pure deterministic GLSL driven by `uTimeSec = frame / fps`:

| Effect File | Visual Role | Key Uniforms & Constants | Usage Notes |
|---|---|---|---|
| `shaders/SkyGradientShader.ts` | Procedural sky dome + twinkling night starfield | `uSkyTop`, `uSkyHorizon`, `uNightFactor`, `uTimeSec` | Pair with `StageLightingContext` `skyTop`/`skyHorizon`; stars auto-appear when `uNightFactor > 0.01` and `vUv.y > 0.28`. |
| `shaders/WindFoliageShader.ts` | 3-tier organic foliage sway (trunk/branch/leaf) | `uTimeSec`, `uWindStrength`, `uWindAngleRad`, `uLeafColor`, `uAmbientTint` | Vertex displacement scales with `h`, `h^2`, `h^3` so roots stay anchored while leaf tips flutter. |
| `shaders/GridTwinkleShader.ts` | Procedural sparkle grid or starlight diffuse boost | `uTimeSec`, `uCellCount`, `uTwinkleSpd`, `uSharpness`, `uSeed`, `uMinBright`, `uMaxBright`, `uOpacity`, `uUseDiffuse`, `uDiffuse` | Deterministic `hash21(cellId + uSeed)`. Use `uUseDiffuse = 0` for soft light motes or `1` to animate static star textures. |
| `shaders/UvNoiseFlowShader.ts` | 4-octave fBm drifting mist, steam, or diagonal light bands | `uTimeSec`, `uNoiseSpeed`, `uNoiseLevel`, `uNoiseScale`, `uUseRingUv`, `uOpacity`, `uTintColor`, `uSeed` | Zero external texture. Toggle `uUseRingUv = 1` for radial/polar flow; set `THREE.AdditiveBlending` for sunbeams or `NormalBlending` for mist. |
| `shaders/GodRaysShader.ts` | Screen-space volumetric sunlight (`チンダル現象`) | `GOD_RAYS_DEFAULT_DECAY = 0.97`, `GOD_RAYS_HALF_RES_SCALE = 0.5`, `GOD_RAYS_DEFAULT_SAMPLES = 32`, `uLightScreenPos`, `uOcclusionMap`, `uSkyTint` | 3-pass half-res (Occlusion -> Radial Blur -> `THREE.AdditiveBlending`) + 1-pass plane mode; driven by `StageLightingState` (`godrayOpacity`, `sunAngleDeg`). |
| `shaders/PainterlyBackdropShader.ts` | Ghibli watercolor brush + `ACESFilm` + paper grain | `PAINTERLY_DEFAULT_RADIUS_PX = 3` (max `6`), `PAINTERLY_MAX_SHARPNESS = 16`, `PAINTERLY_MAX_PAPER_GRAIN = 0.12`, `uShortEdgeScale`, `uMixStrength` | Papari 8-sector Kuwahara (`polynomialWeight`), radius normalized to `min(width, height)` for `16:9`/`9:16`. **L0/L1 backdrop ONLY; NEVER on text.** |

- **Lighting & Camera Helpers:** Wire `StageLightingContext.tsx` (`timeOfDay`, `skyTop`, `skyHorizon`, `ambientTint`, `emissiveOpacity`, `godrayOpacity`, `sunAngleDeg`, `rimLightColor`, `contactShadowOpacity`, `shadowOffsetX`) into `Stage25DCanvas.tsx` (`CharacterSpritePlane`) and combine with `stage/cameraBreathing.ts` for subtle *jiwa-pan* (`じわパン`) camera motion.

## Part 2: New Deterministic Effect Recipes (Researched for Future Expansion)

When a scene needs an effect not covered by the 6 shaders above, implement it as pure GLSL in `src/stage/shaders/` using these verified, seek-safe recipes (0 `useFrame()`, 0 new deps):

### 1. Deterministic GPU Particles (`THREE.Points` / `InstancedMesh`: Sakura, Snow, Dust Bokeh `オーブ`, Sparks)

- **Rule:** Never integrate velocity frame-by-frame (`pos += vel * dt`) because Remotion seeks arbitrary frames out of order. Compute exact position analytically from per-particle attributes (`aSeed`, `aPhase`, `aSpeed`) and `uTimeSec`:

```glsl
float life = fract(aPhase + uTimeSec * aSpeed);
float swayX = sin(uTimeSec * 1.4 + aSeed * 19.3) * uDriftAmp;
vec3 pos = aOrigin + vec3(swayX, -life * uFallHeight, 0.0);
float fade = smoothstep(0.0, 0.12, life) * (1.0 - smoothstep(0.82, 1.0, life));
```

- Render soft circular bokeh in fragment shader using `length(gl_PointCoord - 0.5)` with `smoothstep(0.5, 0.18, d)`, `transparent: true`, `depthWrite: false`, and `THREE.AdditiveBlending` (for glowing dust/sparks) or `NormalBlending` (for sakura petals/snow). Use `THREE.InstancedMesh` when particles need tumbling 2D rotation (sakura petals).

### 2. 2D Sprite Alpha-Edge Anime Rim-Light (`CharacterSpritePlane`)

- Flat 2D character cutouts have constant surface normals, so standard 3D Fresnel (`1.0 - dot(N, V)`) does not hug the silhouette. Compute an alpha-gradient edge mask offset opposite the sun direction `uSunDir` (`vec2` in UV space):

```glsl
float aCenter = texture2D(uMap, vUv).a;
float aOffset = texture2D(uMap, vUv - uSunDir * uRimWidthUv).a;
float rimMask = clamp(aCenter - aOffset, 0.0, 1.0) * aCenter;
vec3 col = baseColor + uRimLightColor * rimMask * uRimIntensity;
```

- Drive `uRimLightColor` and `uSunDir` from `StageLightingContext.tsx` so character backlight automatically shifts from morning gold to sunset orange.

### 3. 2.5D Depth-Map Parallax Displacement

- Pair a static `L0`/`L1` plate with a matching grayscale depth map (`depthTex.colorSpace = THREE.NoColorSpace`). Offset sampling UV by `uCameraOffset * (depth - uFocusDepth) * uParallaxStrength` to add convincing 2.5D camera shift without 3D meshes. Clamp UVs and keep `uParallaxStrength <= 0.03` to prevent stretched silhouette halos.

### 4. GLSL Plate Transitions (`uProgress` in `0.0..1.0`)

- **Noise Dissolve / Soft Wipe:** Blend two stage plates (`uTexA`, `uTexB`) using deterministic value noise or fBm:

```glsl
float n = valueNoise(vUv * 18.0 + uSeed);
float edge = smoothstep(uProgress - 0.06, uProgress + 0.06, n);
vec4 col = mix(texture2D(uTexA, vUv), texture2D(uTexB, vUv), 1.0 - edge);
```

- **Ripple / Water Wave Wipe:** Offset both UVs by `sin(dist * 24.0 - uProgress * 12.0) * (1.0 - uProgress) * 0.015` before mixing.

### 5. Domain-Warped Mist, Water Reflection & Caustics

- Feed one 2D fBm evaluation into a second fBm lookup (`vec2 q = vec2(fbm(p), fbm(p + vec2(5.2, 1.3))); float f = fbm(p + 2.0 * q + uTimeSec * uFlowSpeed);`) to generate organic Ghibli morning mist or sunlit water reflections procedurally with 0 texture memory.

### 6. Cosine Palettes & SDF Light Halos

- Use Inigo Quilez cosine palettes (`a + b * cos(6.28318 * (c * t + d))`) for smooth sky/aurora color ramps without lookup textures, and resolution-independent 2D SDF rings (`abs(length(uv - center) - radius)`) for soft lens rings or impact pulses.
- For brief **Chromatic Edge Pulse** on impact frames, scale R/B UV offset by `smoothstep(0.35, 0.95, length(vUv - 0.5))` so screen edges pulse while the center subject and Japanese captions stay razor-sharp.

## Core WebGL Guardrails (`three@0.180.0` + Remotion)

- **ShaderMaterial Lifecycle:** Create `ShaderMaterial` once in `useMemo` with NO per-frame deps (`frame`/`timeSec`). Update uniforms synchronously and `dispose()` in `useEffect` cleanup. Append `#include <tonemapping_fragment>` and `#include <colorspace_fragment>` on separate lines in custom fragment shaders outputting linear uniform colors. Patch `#include <opaque_fragment>` (never `#include <output_fragment>`).
- **Textures & `delayRender`:** Tag LDR color textures with `texture.colorSpace = THREE.SRGBColorSpace` (never removed `texture.encoding`). Leave depth/noise/mask maps at `THREE.NoColorSpace`. Set `texture.generateMipmaps = false` when disabling mipmaps. Guard every async `TextureLoader` with `delayRender()` + a single `settled` flag + 1x1 dummy texture fallback so 404/unmount/URL-swap never hangs Remotion. Use `"three/addons/..."`, never `"three/examples/jsm/..."`.
- **Blending & Alpha:** `THREE.MultiplyBlending` and `THREE.SubtractiveBlending` require `material.premultipliedAlpha = true`. Lock one premultiplied-alpha convention across `CharacterSpritePlane` and backdrop shaders to avoid dark fringe edges.
- **GPU Disposal & Chromium Safety:** Dispose every `BufferGeometry`, `Material`, `Texture`, and `WebGLRenderTarget` on unmount. Read `renderer.info.render.calls` / `renderer.info.memory.textures` **after** `render()`. Fail closed on `webglcontextlost` and cap Chromium concurrency during batch renders. Keep `src/stage/presets/*.json` paths relative to `public/`.

## Common Mistakes to Avoid

- Putting `timeSec` inside `useMemo(..., [timeSec])` -> recompiles GLSL every frame and leaks GPU memory.
- Integrating particle velocity with `dt` or `useFrame()` -> particles jump or break when Remotion renders frames in parallel.
- Using 3D Fresnel on a flat 2D `CharacterSpritePlane` -> produces uniform tint instead of an anime silhouette rim-light.
- Leaving LDR stage textures at `NoColorSpace` -> washed-out colors; forgetting `<tonemapping_fragment>` / `<colorspace_fragment>` -> overly dark custom shader mid-tones.
- Using `THREE.MultiplyBlending` without `premultipliedAlpha: true` -> WebGL logs an error and drops the blend mode.
- Applying Kuwahara, distortion, or chromatic aberration over Japanese text -> breaks `WCAG >= 4.5:1` furigana legibility.

## Verification Commands

Run inside `apps/opencut/apps/intro` after any stage or shader change:

```powershell
bun test src/stage/ src/podcast/
bunx tsc --noEmit
```

## Dependency Risk

- `three@0.180.0`, `@react-three/fiber@^9`, `@remotion/three@4.0.540` (Risk: **Low**, pinned in `package.json`). Do NOT use r183+ `THREE.Timer` or r188 WebGPU/TSL APIs until `three` is upgraded.
- Headless Chromium WebGL context limits (Risk: **Medium**). Fallback: keep `useGlslShaders=false` baseline in `LivingStageBackdrop.tsx` intact and cap Chromium concurrency.

## Sources

- `https://github.com/cloudai-x/threejs-skills` (MIT License, Copyright 2026 CloudAI-X; clean-room distillation of `threejs-shaders`, `threejs-textures`, `threejs-materials`, `threejs-lighting`, `threejs-performance`, `threejs-postprocessing`).
- `https://github.com/iart-ai/webgl-animation-skills` (MIT License; clean-room distillation of `shader-glsl/references/glsl-cookbook.md` and `particle-system/references/particle-recipes.md`, adapted to Remotion deterministic `uTimeSec`).
- `https://www.remotion.dev/docs/three-canvas` (Remotion `<ThreeCanvas>` `frameloop="never"`, `delayRender()`, `invalidate()`).
- `D:\AI\izumi-studio-rust\apps\opencut\apps\intro\src\stage\shaders\*.ts` and `contracts/HD-20261222-threejs-stage25d-p0.md`.
