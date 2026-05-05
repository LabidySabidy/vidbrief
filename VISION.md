# Vision — VidBrief

## What this app is
A single-command Python CLI that turns a long technical YouTube talk into a structured, polished 1-page PDF briefing — no manual steps.

## Who it's for
Me. A senior engineer who watches 1-2 hour technical conference talks and wants the insights without 60 minutes of screen time.

## What problem it solves
"I find a promising conference talk, but I don't have an hour. Today I paste the transcript into NotebookLM, run 3 prompts one at a time, copy the outputs, and format by hand. It's tedious and I skip it half the time."

## How a user gets value
1. Run `python vidbrief.py --url "https://youtube.com/..." --output report.pdf`
2. VidBrief fetches the transcript, runs 3 structured LLM passes, and writes a single-page PDF
3. User opens `report.pdf` and gets a structured briefing: surprising insights, comprehensive technical summary, and critical reviewer perspective

## What it's not
- **Not a web app** — no browser UI, no API server, no deployment
- **Not a multi-user tool** — single user, local machine
- **Not a video downloader** — only works with videos that have captions
- **Not a video player/annotator** — text-in, text-out pipeline
- **Not a library/SDK** — it's a CLI, not importable

## Success looks like
- I run one command and get a readable, well-formatted PDF in under 30 seconds (LLM time included)
- I actually use it — replaces my NotebookLM manual flow entirely

## Current phase
v1 — working end-to-end pipeline. CLI → transcript → 3 LLM passes → PDF.

## Constraints worth knowing
- Python 3.11+, Windows + PowerShell (primary), macOS (secondary)
- DeepSeek API via OpenAI-compatible SDK, API key in .env
- Prompt templates live in `prompts/` as `.txt` files
- ReportLab PDF rendered by a pre-existing `templates/pdf_template.py` — exposes `render_pdf(data: dict, output_path: str) -> None`
- Core pipeline < 500 lines (excludes templates, config, and prompt files)
- No database, no network calls beyond YouTube transcript + DeepSeek API
