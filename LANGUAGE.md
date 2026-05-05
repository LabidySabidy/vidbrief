# Domain Language — VidBrief

> Use these terms exactly. Avoid synonyms or paraphrasing in code, comments, UI, docs, or chat.

## Core concepts

| Term | Definition | Notes |
|---|---|---|
| VidBrief | The CLI tool itself — one-word, capital-V, capital-B | Used in docs; in code: `vidbrief.py` |
| source video | The YouTube video being processed | "source" not "input" or "target" when referring to the video itself |
| transcript | Raw text extracted from the source video via youtube-transcript-api | Always lowercase; returned as a single string of concatenated segments |
| pass | One complete LLM invocation against the transcript | Numbered sequentially: first pass, second pass, third pass |
| Surprise Extraction | First pass — extracts surprising, counterintuitive, or non-obvious insights | Internal name: `surprise_pass` |
| Technical Summary | Second pass — structured 11-section technical breakdown with a topic checklist | Internal name: `summary_pass` |
| Critical Review | Third pass — reviewer perspective: what's weak, what's missing, what's overstated | Internal name: `review_pass` |
| briefing data | The structured dict produced by parsing all 3 passes | The contract between LLM output and PDF renderer — `render_pdf()` consumes this |
| report | The final 1-page PDF output | Not "brief" or "summary" — reserved for the PDF artifact |

## Avoided terms (don't use these)

| Don't say | Say this instead | Why |
|---|---|---|
| summary (for the PDF) | report | "summary" is already the Technical Summary pass |
| prompt (for the .txt file) | prompt template | disambiguates from the prompt text sent to the API |
| analysis | (use the specific pass name) | Too vague — say Surprise Extraction, Technical Summary, or Critical Review |
| video ID | video URL | We accept full URLs, not bare IDs; youtube-transcript-api handles extraction |

## Acronyms

| Acronym | Stands for | Pronunciation |
|---|---|---|
| LLM | Large Language Model | "ell-ell-em" |
| CLI | Command-Line Interface | "see-ell-eye" |

## Naming conventions in code

- **Files**: snake_case for Python modules
- **Variables**: snake_case
- **Functions**: snake_case, verb-led (`fetch_transcript`, `run_pass`, `render_pdf`)
- **CLI flags**: kebab-case (`--url`, `--output`)
- **Dict keys**: snake_case in code; the pdf_template.py contract dictates exact key names for `briefing_data`

## External authorities

When usage conflicts with this glossary, these win (in order):
1. The `pdf_template.py` contract (Python signature + expected dict shape)
2. DeepSeek API docs (model name, parameter names)
3. youtube-transcript-api library conventions
