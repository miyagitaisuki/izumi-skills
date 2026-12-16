# Vietnamese text normalization (Rust)

Recipe for normalizing Vietnamese display names (Zoom participant lists, Zalo contacts, export CSVs) so they compare and match reliably. Verified against the full Vietnamese alphabet, including double-diacritic letters.

## normalize_text pipeline

Apply in this exact order:

1. Replace NBSP (`\u{00a0}`) with a regular space.
2. NFC-normalize the whole string.
3. Lowercase.
4. Strip diacritics (see below).
5. Collapse whitespace runs to a single space and trim.

### Stripping diacritics

`đ`/`Đ` do not decompose under NFD, so map them to `d` explicitly before decomposing. Every other Vietnamese diacritic is a combining mark in `U+0300..=U+036F`; decompose to NFD and drop those.

```rust
fn strip_vietnamese_diacritics(s: &str) -> String {
    let s = s.replace(['đ', 'Đ'], "d");
    let mut out = String::with_capacity(s.len());
    for c in s.nfd() {
        if !(0x0300..=0x036F).contains(&(c as u32)) {
            out.push(c);
        }
    }
    out
}
```

Requires the `unicode-normalization` crate (`s.nfd()`).

## Gotchas

- `U+0300..=U+036F` is sufficient for the entire Vietnamese alphabet (all accented forms, including `ẩ`, `ớ`, `ỏ`, `ừ`, `ứ`, `ự`). Verify the range against your target alphabet before narrowing or widening it.
- `[char]` slices are not iterators: `chars[i..j].collect()` won't compile; use `chars[i..j].iter().collect()`.
- Prefer `s.replace(['đ', 'Đ'], "d")` over chained `.replace('đ', "d").replace('Đ', "d")` — the latter triggers `clippy::collapsible_str_replace`.

## MSSV (student ID) extraction

Recognize a student ID as a whitespace-delimited token that is either `SV` + one or more digits (e.g. `SV20123456`) or 6–12 digits (e.g. `2251010012`):

```rust
const MIN_MSSV_DIGITS: usize = 6;
const MAX_MSSV_DIGITS: usize = 12;
const MSSV_PREFIX: &str = "SV";

pub fn extract_mssv(input: &str) -> Option<String> {
    for token in input.split_whitespace() {
        if let Some(rest) = token.strip_prefix(MSSV_PREFIX) {
            if !rest.is_empty() && rest.chars().all(|c| c.is_ascii_digit()) {
                return Some(token.to_string());
            }
        }
        if (MIN_MSSV_DIGITS..=MAX_MSSV_DIGITS).contains(&token.chars().count())
            && token.chars().all(|c| c.is_ascii_digit())
        {
            return Some(token.to_string());
        }
    }

    None
}
```

`extract_mssv("2251010012 - Nguyen Van A") == Some("2251010012")`.
