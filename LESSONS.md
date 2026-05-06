# Lessons Learned — VidBrief

> Project-specific patterns, danger zones, and gotchas. Loaded at session start.

## Danger zones

- **`templates/pdf_template.py` ReportLab layout** — KeepTogether flowables cause cascading page-break failures when applied to content-heavy sections (e.g., Technical Summary sub-sections). The symptom is a near-empty trailing page with 500+pt blank space. Root cause: `BaseDocTemplate` templates don't auto-cycle — must set `autoNextPageTemplate` on PageTemplate. Lesson: prefer HTML/CSS rendering (Playwright) for multi-page structured content; it handles flow and widows/orphans natively.
- **`BaseDocTemplate.addPageTemplates`** — Adding multiple PageTemplates does NOT auto-cycle them. You must either set `autoNextPageTemplate="later"` on the first template, or insert `NextPageTemplate` flowables into the story. Without this, all pages use the first template's frame.
- **Windows path encoding** — ReportLab `drawString` text uses canvas coordinates, not flowable layout. Manual word-wrapping requires `stringWidth()` from `reportlab.pdfbase.pdfmetrics`. Unicode em dashes (`—`) and smart quotes in docstrings break Windows cp1252 console output — stick to ASCII characters in comments and error messages.
- **Playwright vs WeasyPrint on Windows** — WeasyPrint requires GTK/Pango native libraries that are painful to install on Windows. Playwright bundles Chromium and works reliably with `python -m playwright install chromium`. ~300MB download but zero config.
- **CSS file loading in Playwright** — `set_content()` with `file://` URLs can fail on Windows with backslash paths. Embed CSS inline in a `<style>` tag instead of using `<link>` — works reliably across all platforms.

## API / library quirks

- **`youtube-transcript-api` v1.2+** — Instance-based API: `YouTubeTranscriptApi().fetch(video_id)`, not the old static `get_transcript()`. Returns `FetchedTranscript` iterable of `FetchedTranscriptSnippet` objects with `.text`, `.start`, `.duration` attributes.
- **`HexColor.hexval()`** — Returns `0x7F8C8D` format, not `#7f8c8d`. Convert with `.hexval().replace("0x", "#")` for HTML/CSS usage.
- **`BaseDocTemplate.build()`** — Does NOT accept `onFirstPage`/`onLaterPages` kwargs (that's `SimpleDocTemplate`). Use `PageTemplate(onPage=callback)` instead.

## Decisions made

- **2026-05-04 — Switched from ReportLab to Playwright/HTML** — ReportLab's flowable system (KeepTogether, PageBreak, Frame positioning) was too brittle for dense multi-section reports. Playwright + embedded CSS gives native HTML flow, widows/orphans via CSS, and reliable cross-platform rendering at the cost of a Chromium download.
- **2026-05-04 — Single-column sequential layout** — Original 2-column Table approach failed because ReportLab can't split table cells across pages. Sequential flow with CSS section breaks is more maintainable.
- **2026-05-04 — 3-pass structure kept over blog format** — Blog-style single-pass output was looser and harder to scan. The structured 3-pass format (Technical Summary, Surprising Insights, Critical Review) better fits the "summary" use case.
