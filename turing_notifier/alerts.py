import html
from pathlib import Path

from .constants import PUSHOVER_TITLE_MAX_CHARS


def render_alert_html(*, job_title: str, description_html: str) -> str:
    # Keep it simple and readable on mobile. We embed the upstream HTML as-is.
    safe_title = html.escape((job_title or "New job")[:PUSHOVER_TITLE_MAX_CHARS])
    return f"""<!doctype html>
<html lang="en">
  <head>
    <meta charset="utf-8" />
    <meta name="viewport" content="width=device-width, initial-scale=1" />
    <title>{safe_title}</title>
    <style>
      :root {{
        color-scheme: light dark;
      }}
      body {{
        margin: 0;
        font-family: -apple-system, BlinkMacSystemFont, Segoe UI, Roboto, Helvetica, Arial, sans-serif;
        line-height: 1.5;
      }}
      header {{
        padding: 16px 16px 8px 16px;
        border-bottom: 1px solid rgba(127,127,127,0.3);
      }}
      main {{
        padding: 16px;
        max-width: 920px;
      }}
      h1 {{
        font-size: 20px;
        margin: 0;
      }}
      .content {{
        margin-top: 12px;
      }}
      .content img {{
        max-width: 100%;
        height: auto;
      }}
      a {{
        word-break: break-word;
      }}
    </style>
  </head>
  <body>
    <header>
      <h1>{safe_title}</h1>
    </header>
    <main>
      <div class="content">
        {description_html or "<i>No description provided.</i>"}
      </div>
    </main>
  </body>
</html>
"""


def write_alert_file(alerts_dir: str, job_id: int, html_content: str) -> str:
    out_dir = Path(alerts_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    out_path = out_dir / f"{job_id}.html"
    out_path.write_text(html_content, encoding="utf-8")
    return str(out_path)

