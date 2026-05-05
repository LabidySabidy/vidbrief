# Plan — VidBrief v1

## Goal
One command: `python vidbrief.py --url "<youtube-url>" --output report.pdf` produces a polished 1-page PDF briefing from any captioned YouTube talk.

## Approach
Straight single-file pipeline (`vidbrief.py`): extract transcript → run 3 sequential LLM passes through DeepSeek → parse responses into a structured dict → hand off to `templates/pdf_template.py` for rendering. Prompt templates live in `prompts/` as `.txt` files, kept outside the codebase so they can be iterated without touching logic. The pipeline stays under 500 lines by offloading PDF layout details to the pre-existing template.

## Phases

0. **Spike — validate risky assumptions** — Throwaway script to confirm: (a) youtube-transcript-api returns usable text for a ~2-hour video, (b) DeepSeek accepts 30K+ token input and returns structured output without truncation. ~15 minutes, delete after.
1. **Project skeleton** — `vidbrief.py` with Click CLI, `.env` loading, placeholder structure
2. **Transcript fetching** — YouTube URL → transcript text via youtube-transcript-api
3. **LLM integration** — DeepSeek API call wrapper, loading prompt templates from `prompts/`, running 3 passes sequentially
4. **Response parsing** — Parse each pass response into `briefing_data` dict matching the `render_pdf()` contract
5. **PDF handoff** — Wire briefing data to `templates/pdf_template.py` → `render_pdf()`, output to `--output` path
6. **End-to-end hardening** — Error handling, progress output, edge cases (no captions, long transcripts, API failures)

## Files that will change

| File | Change | Phase |
|---|---|---|
| `spike_test.py` | Throwaway validation script | 0 |
| `vidbrief.py` | Main pipeline — created | 1-6 |
| `.env.example` | Template for DEEPSEEK_API_KEY | 1 |
| `prompts/surprise.txt` | Surprise Extraction prompt template | 3 |
| `prompts/summary.txt` | Technical Summary prompt template | 3 |
| `prompts/review.txt` | Critical Review prompt template | 3 |
| `templates/pdf_template.py` | Pre-existing — dropped in, not modified | (pre-existing) |
| `requirements.txt` | Dependencies | 1 |

## Acceptance criteria

- [ ] `python vidbrief.py --url "<url>" --output report.pdf` runs end-to-end without errors
- [ ] Works with a real 45-90 minute technical YouTube talk
- [ ] PDF is 1 page, properly formatted via the template
- [ ] Missing or unusable transcript produces a clear error, not a traceback
- [ ] DeepSeek API key missing → clear error message pointing to `.env`
- [ ] Core pipeline (`vidbrief.py`) is under 500 lines
- [ ] Prompt templates are plain `.txt` files — no code changes needed to iterate prompts

## Not in scope

- Web UI, API server, or any network listener
- Multi-language transcripts
- Caching transcripts or LLM responses
- Playlist/batch processing
- YouTube videos without captions (clear error only)
- Configuration beyond `.env` API key
- Tests (v1 is a personal tool — add tests if/when it becomes fragile)

## Open questions

- Exact shape of `briefing_data` dict — will be defined by `templates/pdf_template.py` contract once provided. Don't block on it.
- DeepSeek token limits and transcript truncation strategy — validate during Phase 0 spike.

## Current step

Pipeline code written (`vidbrief.py`, `pdf_template.py`, prompts). Needs end-to-end testing with a real video.

## Notes

None yet.
