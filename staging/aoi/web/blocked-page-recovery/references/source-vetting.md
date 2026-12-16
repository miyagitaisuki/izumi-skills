# Source vetting — is this URL actually public?

Use before adding any URL to an allowlist, corpus, or cited report. Goal: prove
the page serves its real content to an anonymous visitor, with no login,
paywall, or CAPTCHA.

## Step 1 — probe the exact URL you will crawl

```bash
D="$LOCALAPPDATA/hermes/cache/scratch/probe"; mkdir -p "$D"
UA="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/124 Safari/537.36"
code=$(curl -sL -m 30 -A "$UA" -o "$D/p.html" -w '%{http_code}' "$URL")
t=$(grep -o -i '<title>[^<]*' "$D/p.html" | head -1 | sed 's/<title>//I')
echo "$code | $(wc -c < "$D/p.html") | $URL | $t"
```

Probe the deep route (the paper/test/article page), not only the site root: a
public overview commonly fronts a gated detail route.

## Step 2 — grep for gate markers and content markers

Gate markers (any hit = treat as gated until proven otherwise):

| Language | Markers |
|---|---|
| EN | `log in to keep reading`, `sign in to continue`, `subscribers only`, `upgrade`, `VIP` |
| ZH | `请登录`, `登录后查看`, `付费`, `会员`, `VIP` |
| JA | `ログインが必要`, `会員限定`, `有料` |

Content markers (must be present, or the page is an empty shell):

- a known heading or question number (`問題1`, `Question 1`, `Q1`)
- a phrase you already saw in the search snippet
- a numeric count that should be on the page (question totals, sections)

A gate marker inside a nav/footer is weaker evidence than a gate marker in the
body; check the surrounding text before deciding.

## Step 3 — render it and read the visible text

JS-rendered sites return HTTP 200 with a small shell (often the *same* byte
size for every route) and no content in the HTML. Only the browser tells you
what a visitor sees:

```python
goto_url(url); wait_for_load(); time.sleep(2)
t = js("document.body.innerText") or ""
print(len(t), t[:300])
print("content:", "<expected phrase>" in t, "| gate:", [w for w in ["Log in","登录","VIP"] if w in t])
```

Interpretation:

- body under ~500 chars + a login dialog → gated; drop it.
- body shows questions/answers → public; record it.
- body shows only a "coming soon / updating" line → placeholder; drop it.
- content only in `<img>` tags → not text-extractable; drop it for text pipelines.

## Enumerating a site's pages

Prefer the sitemap over guessing URL patterns:

```bash
curl -sL "https://host/sitemap.xml"            # may be an index
curl -sL "https://host/sitemap-papers.xml"     # then the child sitemap
```

Grep the child sitemap for the path segment you need (level, year, month) to
get canonical URLs. A 403 on `sitemap.xml` does not mean the pages are blocked
— verify a real page directly before concluding anything.

## Search-result redirect links

A search backend may return opaque redirect URLs (`/go/v1/<token>`) instead of
the real address. They are not fetchable and reveal no domain. Recover the
canonical URL by:

1. re-querying with `site:<domain> <keywords>` once you have a candidate domain;
2. rephrasing the query — a different backend often returns plain URLs;
3. reading the site's sitemap (above).

Then verify the recovered URL with Steps 1–3; never allowlist a URL you have
not fetched yourself.

## CAPTCHA

Baidu, Yandex, Mojeek, and Bing routinely challenge a fresh automated browser
(slider, SmartCaptcha, 403, empty results). This is a hard stop: do not solve
or work around it. Use the search tool for discovery and direct fetches for
verification, and say in the report which sources were rejected and why.

## Allowlist discipline

Write only domains that passed Steps 1–3 for the pages you intend to crawl.
Record partially public domains (public overview, gated detail) with an
explicit comment so the next agent does not crawl the gated route.
