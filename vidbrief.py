"""
VidBrief -- YouTube video to structured PDF briefing.

Usage:
    python vidbrief.py https://youtu.be/VIDEO_ID
"""

import base64
import json
import os
import re
import sys
import zlib
from datetime import datetime

import click
import requests
from dotenv import load_dotenv
from openai import OpenAI
from playwright.sync_api import sync_playwright
from youtube_transcript_api import YouTubeTranscriptApi

# ---------------------------------------------------------------------------
# Configuration
# ---------------------------------------------------------------------------
load_dotenv()

DEEPSEEK_API_KEY = os.getenv("DEEPSEEK_API_KEY")
if not DEEPSEEK_API_KEY:
    click.echo("ERROR: DEEPSEEK_API_KEY not set in .env file.", err=True)
    sys.exit(1)

DEEPSEEK_CLIENT = OpenAI(api_key=DEEPSEEK_API_KEY, base_url="https://api.deepseek.com")
MODEL = "deepseek-chat"

HERE = os.path.dirname(os.path.abspath(__file__))
PROMPTS_DIR = os.path.join(HERE, "prompts")
TEMPLATES_DIR = os.path.join(HERE, "templates")
CSS_PATH = os.path.join(TEMPLATES_DIR, "style.css")
OUT_DIR = "generated-reports"


# ---------------------------------------------------------------------------
# YouTube helpers
# ---------------------------------------------------------------------------

def extract_video_id(url: str) -> str:
    if "youtu.be/" in url:
        return url.split("youtu.be/")[-1].split("?")[0]
    if "v=" in url:
        return url.split("v=")[-1].split("&")[0]
    raise ValueError(f"Cannot extract video ID from URL: {url}")


def fetch_transcript(url: str) -> str:
    yt = YouTubeTranscriptApi()
    return " ".join(seg.text for seg in yt.fetch(extract_video_id(url)))


def fetch_video_title(url: str) -> str:
    video_id = extract_video_id(url)
    try:
        r = requests.get(
            "https://www.youtube.com/oembed",
            params={"url": f"https://www.youtube.com/watch?v={video_id}",
                    "format": "json"},
            timeout=10,
        )
        r.raise_for_status()
        return r.json()["title"]
    except Exception:
        return video_id


def sanitize_filename(title: str) -> str:
    slug = re.sub(r"[^a-zA-Z0-9]+", "-", title.lower()).strip("-")
    slug = re.sub(r"-+", "-", slug)
    if len(slug) > 100:
        slug = slug[:100].rstrip("-")
    return f"{slug}.pdf"


# ---------------------------------------------------------------------------
# Prompt loading
# ---------------------------------------------------------------------------

def load_prompt_template(name: str) -> str:
    path = os.path.join(PROMPTS_DIR, f"{name}.txt")
    if not os.path.exists(path):
        raise FileNotFoundError(f"Prompt template not found: {path}")
    with open(path, "r", encoding="utf-8") as f:
        return f.read()


# ---------------------------------------------------------------------------
# LLM call
# ---------------------------------------------------------------------------

def run_pass(prompt: str) -> str:
    """Send a prompt to DeepSeek and return the response text."""
    response = DEEPSEEK_CLIENT.chat.completions.create(
        model=MODEL,
        messages=[{"role": "user", "content": prompt}],
        temperature=0.4,
        max_tokens=4096,
    )
    finish = response.choices[0].finish_reason
    if finish == "length":
        click.echo(
            "WARNING: LLM response truncated. Output may be incomplete.", err=True
        )
    content = response.choices[0].message.content.strip()
    # Strip markdown fences if present
    if content.startswith("```"):
        nl = content.find("\n")
        if nl != -1:
            content = content[nl + 1:]
        if content.endswith("```"):
            content = content[:-3].strip()
    return content


# ---------------------------------------------------------------------------
# Mermaid diagram rendering
# ---------------------------------------------------------------------------

def _mermaid_to_img_url(diagram_text: str) -> str:
    payload = json.dumps({"code": diagram_text})
    compressed = zlib.compress(payload.encode(), level=9)
    encoded = base64.urlsafe_b64encode(compressed).rstrip(b"=").decode()
    return f"https://mermaid.ink/img/{encoded}"


def process_mermaid(html: str) -> tuple[str, int]:
    """Replace <pre class=\"mermaid\"> blocks with <img> via mermaid.ink."""
    pattern = re.compile(r'<pre\s+class="mermaid"\s*>(.*?)</pre>', re.DOTALL)

    def _replace(m):
        diagram = m.group(1).strip()
        diagram = diagram.replace("&lt;", "<").replace("&gt;", ">")
        diagram = diagram.replace("&amp;", "&").replace("&quot;", '"')
        try:
            url = _mermaid_to_img_url(diagram)
            return f'<img src="{url}" alt="Diagram" style="max-width:100%">'
        except Exception as e:
            click.echo(f"WARNING: Mermaid render failed: {e}", err=True)
            return f"<pre><code>{diagram}</code></pre>"

    result, count = pattern.subn(_replace, html)
    return result, count


# ---------------------------------------------------------------------------
# HTML report assembly
# ---------------------------------------------------------------------------

def build_html_report(
    video_title: str,
    transcript_chars: int,
    est_tokens: int,
    surprise_html: str,
    summary_html: str,
    review_html: str,
    mermaid_count: int,
) -> str:
    """Assemble the 3 passes into a full HTML document with banner and stat bar."""
    ts = datetime.now().strftime("%Y-%m-%d %H:%M")

    with open(CSS_PATH, "r", encoding="utf-8") as f:
        css = f.read()

    # Count items for stat bar
    n_insights = len(re.findall(r"<\s*h3", surprise_html, re.IGNORECASE))
    n_findings = len(re.findall(r"(?i)unsupported|single-anecdote|hand-waved|contradicted|missing.context", review_html))
    # Extract well-supported % from review
    well_match = re.search(r"Well.supported.*?(\d+)%", review_html)
    well_pct = well_match.group(1) if well_match else "?"

    stats = [
        (f"{transcript_chars // 1000}K", "Transcript"),
        (str(n_insights or "?"), "Insights"),
        (str(n_findings or "?"), "Findings"),
        (f"{well_pct}%", "Well-Supported"),
        (f"{est_tokens // 1000}K", "Est. Tokens"),
    ]
    stat_html = "".join(
        f'<div class="stat"><span class="stat-value">{v}</span>'
        f'<span class="stat-label">{l}</span></div>'
        for v, l in stats
    )

    html = f"""<!DOCTYPE html>
<html lang="en">
<head><meta charset="utf-8"><style>{css}</style></head>
<body>

<div class="title-banner">
    <div class="banner-title">{video_title}</div>
    <div class="subtitle">Youtube Video Summary (WIP)</div>
    <div class="meta">Generated {ts}  |  AI-Generated Briefing  |  Page 1</div>
</div>

<div class="stat-bar">{stat_html}</div>

<div class="article-body">

{summary_html}

<div class="section-break"></div>
<h2>SURPRISING INSIGHTS</h2>
{surprise_html}

<div class="section-break"></div>
<h2>CRITICAL REVIEW</h2>
{review_html}

</div>
</body></html>"""
    return html


# ---------------------------------------------------------------------------
# PDF rendering
# ---------------------------------------------------------------------------

def render_pdf(html: str, output_path: str) -> None:
    with sync_playwright() as p:
        browser = p.chromium.launch()
        page = browser.new_page()
        page.set_content(html, wait_until="networkidle")
        page.pdf(
            path=output_path,
            format="Letter",
            margin={"top": "0", "right": "0", "bottom": "0", "left": "0"},
            print_background=True,
        )
        browser.close()


# ---------------------------------------------------------------------------
# CLI
# ---------------------------------------------------------------------------

@click.command()
@click.argument("url")
def main(url: str) -> None:
    """VidBrief -- YouTube video to structured PDF briefing."""

    click.echo("VidBrief -- starting pipeline...")

    # Output path
    title = fetch_video_title(url)
    os.makedirs(OUT_DIR, exist_ok=True)
    output_path = os.path.join(OUT_DIR, sanitize_filename(title))
    click.echo(f"      Output: {output_path}")

    # Step 1: Transcript
    click.echo("[1/5] Fetching transcript...")
    try:
        transcript = fetch_transcript(url)
    except Exception as e:
        click.echo(f"ERROR: Failed to fetch transcript: {e}", err=True)
        click.echo("HINT: Video must have captions enabled and be public.", err=True)
        sys.exit(1)
    transcript_chars = len(transcript)
    click.echo(f"      Transcript: {transcript_chars:,} chars")

    # Step 2-4: 3 LLM passes
    passes = [
        ("summary", "Technical Summary"),
        ("surprise", "Surprising Insights"),
        ("review", "Critical Review"),
    ]
    results = {}
    total_prompt_chars = 0

    for i, (name, label) in enumerate(passes, 2):
        click.echo(f"[{i}/5] Running {label} pass...")
        try:
            template = load_prompt_template(name)
            prompt = template.replace("{transcript}", transcript)
            total_prompt_chars += len(prompt)
            raw = run_pass(prompt)
            # Process any Mermaid diagrams
            processed, _ = process_mermaid(raw)
            results[name] = processed
        except Exception as e:
            click.echo(f"ERROR: {label} failed: {e}", err=True)
            sys.exit(1)

    # Estimate tokens
    total_response = sum(len(v) for v in results.values())
    est_tokens = (transcript_chars + total_response) // 4

    # Render
    click.echo("[5/5] Rendering PDF...")
    # Count total Mermaid diagrams across all passes
    mermaid_total = sum(
        len(re.findall(r'<img[^>]*mermaid\.ink', results[k])) for k in results
    )
    try:
        html = build_html_report(
            video_title=title,
            transcript_chars=transcript_chars,
            est_tokens=est_tokens,
            summary_html=results["summary"],
            surprise_html=results["surprise"],
            review_html=results["review"],
            mermaid_count=mermaid_total,
        )
        render_pdf(html, output_path)
    except Exception as e:
        click.echo(f"ERROR: PDF rendering failed: {e}", err=True)
        sys.exit(1)

    click.echo(f"Done! Report saved to: {output_path}")


if __name__ == "__main__":
    main()
