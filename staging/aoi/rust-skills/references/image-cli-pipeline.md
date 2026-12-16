# Image/text pixel-processing CLIs in Rust

Guidance for a small native CLI that resamples or processes pixels (sprites, images). Always-on rules live in `SKILL.md`; this file is depth used when the task is actually image I/O + resampling.

## Premultiplied-alpha resampling (prevents halos/ringing)
Resampling straight (straight-alpha) RGBA lets a separable filter ring on transparent→opaque edges and darken thin outlines/diagonal lines. Correct order:
1. Premultiply: `rgb = rgb * alpha / 255` (u32 math), keep alpha.
2. Resize with Lanczos3 (or any filter) on the premultiplied buffer.
3. Unpremultiply: `rgb = premul * 255 / alpha` when alpha>0, else `(0,0,0,0)`; clamp each channel to `[0,255]`.
Rationale: with premultiplied colors the weighted average is a valid color blend; unpremultiplying at the end recovers straight color without dark fringes.

## Integer/precision notes
- Use u32 intermediates for `rgb*a/255` to avoid u8 overflow; round consistently.
- Unpremultiply guard `alpha == 0` → black+transparent (never divide by zero).
- Round width with `(w as f64 * h_out / h_src).round()` and `max(1)`.

## `image` crate 0.25 API gotchas
- `ImageOutputFormat` and `image::Result` are gone; use `ImageFormat::Png` and return `Result<T, Box<dyn std::error::Error>>`.
- `ImageBuffer::write_to` requires `Write + Seek`; wrap a `Vec<u8>` in `std::io::Cursor` before writing, then `into_inner()`.
- `get_pixel` returns `&Rgba<u8>`; destructure as `let &Rgba([r,g,b,a]) = ...` to copy bytes (a bare pattern binds `&u8` and fails to cast).
- PNG encode/decode via the `png` feature; `default-features=false` keeps builds lean.

## Build & idempotency
- Build/run heavy pixel CLIs with `cargo build --release`; debug loops over large images (e.g. 1432×2000 × many files) can exceed minutes.
- Make the tool idempotent: skip a target when the output exists and its mtime >= the source's; add `--force` to rebuild; print masters/produced/bytes.
- Unit tests to include: premultiply→unpremultiply round-trip on opaque, alpha=0 stays (0,0,0,0), exact aspect dims (e.g. 1432×2000→800 ⇒ 573×800), and clamp-to-255.

## Verify without trusting the build
- 1:1 parity per tier: count PNGs per tier == master count, no missing, exact dims, sum bytes.
- Independently QA alpha edges (e.g. PIL): count soft pixels (1..254), count harsh 0↔255 transitions, and check a transparent corner is (0,0,0,0) to confirm no halo/black fringe.