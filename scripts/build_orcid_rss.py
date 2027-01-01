import html
import json
from datetime import datetime, timezone
from email.utils import formatdate

ORCID_ID = "0009-0007-4628-1871"
PROFILE_URL = f"https://orcid.org/{ORCID_ID}"
FEED_URL = "https://nvo987.us/orcid.xml"


def main() -> None:
    with open("/tmp/orcid-activities.json", "r", encoding="utf-8") as f:
        data = json.load(f)

    now_rfc2822 = formatdate(datetime.now(timezone.utc).timestamp(), usegmt=True)
    groups = (
        data.get("activities-summary", {})
        .get("works", {})
        .get("group", [])
        or []
    )

    items = []
    for g in groups[:20]:
        summaries = g.get("work-summary") or []
        if not summaries:
            continue
        s = summaries[0]
        title = (
            ((s.get("title") or {}).get("title") or {}).get("value")
            or "ORCID activity"
        )
        put_code = s.get("put-code", "")
        year = ((s.get("publication-date") or {}).get("year") or {}).get("value")
        link = f"{PROFILE_URL}#work-{put_code}" if put_code else profile_url_fallback(PROFILE_URL)
        desc = f"Year: {year}" if year else "ORCID work entry"

        items.append(
            "    <item>\n"
            f"      <title>{html.escape(str(title))}</title>\n"
            f"      <link>{html.escape(link)}</link>\n"
            f'      <guid isPermaLink="false">orcid-{ORCID_ID}-work-{html.escape(str(put_code))}</guid>\n'
            f"      <description>{html.escape(desc)}</description>\n"
            "    </item>"
        )

    rss = (
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<rss version="2.0" xmlns:atom="http://www.w3.org/2005/Atom">\n'
        "  <channel>\n"
        f"    <title>ORCID Activities — {ORCID_ID}</title>\n"
        f"    <link>{PROFILE_URL}</link>\n"
        "    <description>Public ORCID works feed</description>\n"
        "    <language>en</language>\n"
        f"    <lastBuildDate>{now_rfc2822}</lastBuildDate>\n"
        f'    <atom:link href="{FEED_URL}" rel="self" type="application/rss+xml" />\n'
        + ("\n".join(items) + "\n" if items else "")
        + "  </channel>\n"
        "</rss>\n"
    )

    with open("orcid.xml", "w", encoding="utf-8") as f:
        f.write(rss)


def profile_url_fallback(url: str) -> str:
    return url


if __name__ == "__main__":
    main()
