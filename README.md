# VidBrief

One command turns a long YouTube talk into a dense, structured PDF briefing.

```
python vidbrief.py https://youtu.be/5ID22ACI7IM
```

## What it does

1. Fetches the transcript via `youtube-transcript-api`
2. Runs 3 structured LLM passes through DeepSeek:
   - **Technical Summary** — 11-section breakdown with tables
   - **Surprising Insights** — counterintuitive takeaways with verbatim quotes
   - **Critical Review** — claims categorized as unsupported, hand-waved, etc.
3. Renders a dense PDF with banner, stat bar, blockquotes, and tables

## Setup

```bash
# 1. Clone
git clone https://github.com/LabidySabidy/vidbrief.git
cd vidbrief

# 2. Install dependencies
pip install -r requirements.txt

# 3. Install Playwright browser (one-time)
python -m playwright install chromium

# 4. Add your DeepSeek API key
echo DEEPSEEK_API_KEY=sk-your-key-here > .env

# 5. Run
python vidbrief.py https://youtu.be/5ID22ACI7IM
```

Reports save to `generated-reports/<video-title>.pdf`.

## Requirements

- Python 3.11+
- DeepSeek API key ([platform.deepseek.com](https://platform.deepseek.com))
- Video must have captions enabled (auto-generated is fine)

## Files

```
vidbrief.py              # Main pipeline (320 lines)
prompts/
  summary.txt            # Technical Summary prompt
  surprise.txt           # Surprising Insights prompt
  review.txt             # Critical Review prompt
templates/
  style.css              # PDF stylesheet
generated-reports/       # Output directory (auto-created)
```

## Example output

Reports are written to `generated-reports/<video-title>.pdf`. No hosted sample — run it on any captioned video to generate one.
