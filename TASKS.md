# Tasks — VidBrief

> Granular task list. Each task ID is `T-NNN`.

## Active

- [ ] T-007 — Add error handling: video with no captions → clear error message
- [ ] T-008 — Add error handling: DeepSeek API key missing → clear error message
- [ ] T-009 — Add error handling: network failure mid-pipeline → don't lose progress
- [ ] T-010 — Test with a second video (different topic, different length)
- [ ] T-011 — Verify all PLAN.md acceptance criteria pass

## In progress

(None)

## Done

- [x] T-001 — Spike: validate youtube-transcript-api with a real ~2-hour technical talk (2026-05-04)
- [x] T-002 — Spike: validate DeepSeek handles 30K+ token input with structured output (2026-05-04)
- [x] T-003 — Create `requirements.txt` with pinned dependencies (2026-05-04)
- [x] T-004 — Create `.env.example` with `DEEPSEEK_API_KEY` placeholder (2026-05-04)
- [x] T-005 — Create `vidbrief.py` skeleton: Click CLI with `--url` and `--output` args (2026-05-04)
- [x] T-006 — Add `.env` loading via python-dotenv to `vidbrief.py` (2026-05-04)

## Blocked

(None)

## Format conventions

- Task IDs increment monotonically across the project's lifetime — never reuse an ID, even for deleted tasks.
- A task is "active" if it's queued and ready; "in progress" if a session is currently working on it; "done" if its acceptance criteria are met; "blocked" if it can't proceed without resolving a dependency.
- Move tasks between sections as state changes. Don't delete completed tasks — they're a record.
- For larger tasks (>1 session of work), spawn subtasks under it rather than letting it grow.
