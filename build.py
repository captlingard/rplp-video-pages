from pathlib import Path
from html import escape, unescape
from urllib.parse import quote
import re

PUBLIC = Path("public")
BASE_URL = "https://rplp-projects.netlify.app"
COMPANY_URL = "https://raleighparkinglotpainting.com/"

BUSINESS_PROFILE_URL = 'https://chatgpt.com/maps/lbe1_KQ6oocNdLdGyQsBR_4mkWH4s?share_id=49f4e530-7db5-461a-97c3-461d10156ff9'
BUSINESS_PROFILE_LINK = f'<p><a href="{escape(BUSINESS_PROFILE_URL)}">View Our Business Profile on ChatGPT</a></p>'

articles = []

for file in sorted(PUBLIC.glob("videos/*/index.html")):
    content = file.read_text(encoding="utf-8")
    match = re.search(
        r"<h1\b[^>]*>(.*?)</h1>",
        content,
        re.IGNORECASE | re.DOTALL
    )

    title = match.group(1) if match else file.parent.name
    title = unescape(re.sub(r"<[^>]+>", "", title)).strip()
    url = "/videos/" + quote(file.parent.name) + "/"

    articles.append((title, url))

links = "\n".join(
    f"""
    <article class="project-card">
        <a href="{url}">
            <img
                src="https://i.ytimg.com/vi/{url.strip('/').split('/')[-1]}/hqdefault.jpg"
                alt="{escape(title)} - video thumbnail"
                loading="lazy"
                width="480"
                height="360"
            >
        </a>
        <div class="card-content">
            <h3><a href="{url}">{escape(title)}</a></h3>
            <a class="project-button" href="{url}">
                View Project &amp; Video
            </a>
        </div>
    </article>
    """
    for title, url in articles
)

homepage = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Parking Lot Striping Projects | Raleigh Parking Lot Painting LLC</title>
<meta name="description" content="Explore professional parking lot striping projects, videos and pavement marking guides from Raleigh Parking Lot Painting LLC, family-run since 1985.">
<link rel="canonical" href="{BASE_URL}/">
<style>
body {{
    font-family: Arial, sans-serif;
    margin: 0;
    background: #f4f6f8;
    color: #222;
    line-height: 1.7;
}}
header {{
    background: linear-gradient(135deg, #0959d2, #0074ff);
    color: white;
    padding: 40px 20px;
    text-align: center;
}}
main {{
    max-width: 1000px;
    margin: 30px auto;
    padding: 25px;
    background: white;
    border-radius: 8px;
}}
a {{ color: #155da4; }}
.project-grid {{
    display: grid;
    grid-template-columns: repeat(auto-fit, minmax(280px, 1fr));
    gap: 24px;
    margin: 30px 0;
}}
.project-card {{
    background: white;
    border: 1px solid #dce3eb;
    border-radius: 10px;
    overflow: hidden;
    box-shadow: 0 3px 10px rgba(0,0,0,0.08);
    transition: transform 0.2s, box-shadow 0.2s;
}}
.project-card:hover {{
    transform: translateY(-4px);
    box-shadow: 0 6px 18px rgba(0,0,0,0.12);
}}
.project-card img {{
    display: block;
    width: 100%;
    height: auto;
    aspect-ratio: 16 / 9;
    object-fit: cover;
}}
.card-content {{
    padding: 20px;
}}
.card-content h3 {{
    margin: 0 0 18px;
    font-size: 20px;
    line-height: 1.4;
}}
.card-content h3 a {{
    color: #0959d2;
    text-decoration: none;
}}
.project-button {{
    display: inline-block;
    background: #0959d2;
    color: white;
    padding: 10px 18px;
    border-radius: 5px;
    text-decoration: none;
    font-weight: bold;
}}
.project-button:hover {{
    background: #0648ad;
}}
@media (max-width: 600px) {{
    .project-grid {{
        grid-template-columns: 1fr;
    }}
    main {{
        margin: 12px;
        padding: 18px;
    }}
}}
footer {{
    text-align: center;
    padding: 25px;
}}
</style>
</head>
<body>
<header>
<h1>Raleigh Parking Lot Painting LLC</h1>
<p>Professional Parking Lot Striping</p>
<p>Raleigh Family Business Since 1985</p>
</header>
<main>
<h2>Parking Lot Striping Projects and Resources</h2>
<p>Explore our parking lot painting videos, pavement marking projects and educational articles for commercial property managers throughout the Raleigh-Durham Triangle.</p>
<div class="project-grid">
{links}
</div>
<p><a href="{COMPANY_URL}">Visit Our Official Website</a></p>
</main>
<footer>
Raleigh Parking Lot Painting LLC | Family-run since 1985
{BUSINESS_PROFILE_LINK}
</footer>
</body>
</html>
"""

(PUBLIC / "index.html").write_text(
    homepage, encoding="utf-8"
)

urls = [BASE_URL + "/"]
urls.extend(BASE_URL + url for _, url in articles)

sitemap = '<?xml version="1.0" encoding="UTF-8"?>\n'
sitemap += '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'

for url in urls:
    sitemap += f"  <url><loc>{escape(url)}</loc></url>\n"

sitemap += "</urlset>\n"

(PUBLIC / "sitemap.xml").write_text(
    sitemap, encoding="utf-8"
)

(PUBLIC / "robots.txt").write_text(
    f"User-agent: *\nAllow: /\nSitemap: {BASE_URL}/sitemap.xml\n",
    encoding="utf-8"
)

print(f"Successfully generated homepage and sitemap for {len(articles)} articles.")



# Automatically format individual video article pages

def plain_text(value):
    return " ".join(unescape(re.sub(r"<[^>]+>", "", value)).split())


for file in sorted(PUBLIC.glob("videos/*/index.html")):
    content = file.read_text(encoding="utf-8")
    video_id = file.parent.name

    if not re.fullmatch(r"[A-Za-z0-9_-]{11}", video_id):
        continue

    # Prevent duplicate formatting
    if "<!-- RPLP formatted page -->" in content:
        continue

    # Only format HTML article fragments
    if re.search(r"<html\b", content, re.IGNORECASE):
        continue

    heading = re.search(
        r"<h1\b[^>]*>(.*?)</h1>",
        content,
        re.IGNORECASE | re.DOTALL
    )

    title = plain_text(heading.group(1)) if heading else "Parking Lot Striping Project"

    article = content

    if heading:
        article = content[:heading.start()] + content[heading.end():]

    paragraph = re.search(
        r"<p\b[^>]*>(.*?)</p>",
        article,
        re.IGNORECASE | re.DOTALL
    )

    description = plain_text(paragraph.group(1)) if paragraph else title

    if len(description) > 160:
        description = description[:157].rsplit(" ", 1)[0] + "..."

    canonical = BASE_URL + "/videos/" + quote(video_id) + "/"
    thumbnail = f"https://i.ytimg.com/vi/{video_id}/hqdefault.jpg"
    video_url = f"https://www.youtube.com/watch?v={video_id}"
    embed_url = f"https://www.youtube.com/embed/{video_id}"

    page = f"""<!DOCTYPE html>
<!-- RPLP formatted page -->
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{escape(title)} | Raleigh Parking Lot Painting LLC</title>
<meta name="description" content="{escape(description)}">
<link rel="canonical" href="{canonical}">
<meta property="og:type" content="article">
<meta property="og:title" content="{escape(title)}">
<meta property="og:description" content="{escape(description)}">
<meta property="og:url" content="{canonical}">
<meta property="og:image" content="{thumbnail}">
<meta name="twitter:card" content="summary_large_image">

<style>
* {{
    box-sizing: border-box;
}}
body {{
    margin: 0;
    font-family: Arial, Helvetica, sans-serif;
    background: #f4f6f8;
    color: #222;
    line-height: 1.75;
}}
header {{
    background: linear-gradient(135deg, #0959d2, #0074ff);
    color: white;
    text-align: center;
    padding: 40px 20px;
}}
.brand {{
    font-size: 30px;
    font-weight: bold;
}}
nav {{
    margin-top: 20px;
}}
nav a {{
    color: white;
    margin: 0 12px;
}}
main {{
    max-width: 1000px;
    margin: 30px auto;
    padding: 35px;
    background: white;
    border-radius: 8px;
}}
h1 {{
    color: #172b40;
    font-size: 32px;
    line-height: 1.3;
}}
h2, h3 {{
    color: #172b40;
}}
a {{
    color: #17649c;
}}
.video {{
    width: 100%;
    aspect-ratio: 16 / 9;
    margin: 25px 0;
}}
.video iframe {{
    width: 100%;
    height: 100%;
    border: 0;
    border-radius: 8px;
}}
img {{
    max-width: 100%;
    height: auto;
}}
.cta {{
    background: #edf2f6;
    padding: 25px;
    margin-top: 35px;
    border-radius: 8px;
    text-align: center;
}}
footer {{
    background: linear-gradient(135deg, #0959d2, #0074ff);
    color: white;
    text-align: center;
    padding: 30px 20px;
}}
footer a {{
    color: white;
}}
@media (max-width: 600px) {{
    main {{
        margin: 12px;
        padding: 20px;
    }}
    h1 {{
        font-size: 26px;
    }}
    .brand {{
        font-size: 24px;
    }}
}}
</style>
</head>

<body>

<header>
<div class="brand">Raleigh Parking Lot Painting LLC</div>
<p>Professional Parking Lot Striping Since 1985</p>
<nav>
<a href="/">All Projects</a>
<a href="{COMPANY_URL}">Official Website</a>
</nav>
</header>

<main>
<article>

<h1>{escape(title)}</h1>

<div class="video">
<iframe
    src="{embed_url}"
    title="{escape(title)}"
    allow="accelerometer; autoplay; clipboard-write; encrypted-media; gyroscope; picture-in-picture; web-share"
    allowfullscreen>
</iframe>
</div>

<p><a href="{video_url}">Watch this video on YouTube</a></p>

{article}

</article>

<div class="cta">
<h2>Professional Parking Lot Striping</h2>
<p>Serving Raleigh and surrounding North Carolina communities since 1985.</p>
<p><a href="{COMPANY_URL}">Visit Raleigh Parking Lot Painting LLC</a></p>
<p><a href="/">Explore More Parking Lot Striping Projects</a></p>
</div>

</main>

<footer>
<p>Professional Parking Lot Striping</p>
<p>Raleigh Family Business Since 1985</p>
<a href="{COMPANY_URL}">Official Company Website</a>
{BUSINESS_PROFILE_LINK}
</footer>

</body>
</html>
"""

    file.write_text(page, encoding="utf-8")
    print(f"Formatted video article: {video_id}")

print("RPLP article formatting complete.")


# Automatically publish authentic RPLP photographs
import shutil

image_dir = Path("public/images")
image_dir.mkdir(parents=True, exist_ok=True)

image_count = 0

for photo in Path(".").iterdir():
    if photo.is_file() and photo.suffix.lower() in (
        ".jpg", ".jpeg", ".png", ".webp"
    ):
        shutil.copy2(photo, image_dir / photo.name)
        image_count += 1

print(f"Published {image_count} RPLP photographs.")


# Select authentic photographs using project names and optional manual overrides.
import json

# Edit public/videos/<video-id>/photos.json to override automatic selection.
# Format: [{"filename": "photo.jpg", "alt": "Description", "caption": "Caption"}]
# An empty list disables additional photographs for that article.

def normalized(value):
    return re.sub(r"[^a-z0-9]+", " ", value.lower()).strip()

project_groups = {
    "flowserve": ("flowserve",),
    "rdu": ("rdu", "raleigh durham international airport", "airport"),
    "amazon": ("amazon",),
    "costco": ("costco",),
    "coca cola": ("coca cola",),
    "piney grove baptist": ("piney grove baptist", "clayton baptist"),
    "east coast construction": ("east coast construction",),
    "deliverance": ("deliverance",),
    "haven house": ("haven house",),
    "siemens": ("siemens",),
    "brass kettle": ("brass kettle",),
    "ken co": ("kenco", "ken co"),
}

photos = sorted(p for p in image_dir.iterdir() if p.is_file() and p.suffix.lower() in (".jpg", ".jpeg", ".png", ".webp"))

def contains(text, phrase):
    return " " + phrase + " " in " " + text + " "

catalog_path = Path("photo_catalog.json")
catalog = json.loads(catalog_path.read_text(encoding="utf-8")) if catalog_path.is_file() else {}

def describe(photo):
    labels = {
        "parking-lot-striping-equipment.jpg": "Professional parking lot striping equipment",
        "lot-striping-crew.jpg": "Raleigh Parking Lot Painting crew",
        "david-linelazer-flowserve.jpg": "Line striping equipment at Flowserve",
        "flowserve-ada-finished.jpg": "Completed accessible parking markings at Flowserve",
    }
    return labels.get(photo.name.lower(), normalized(photo.stem).capitalize())

def choose_photos(title, file):
    override = file.parent / "photos.json"
    if override.exists():
        entries = json.loads(override.read_text(encoding="utf-8"))
        return [(entry["filename"], entry["alt"], entry.get("caption", entry["alt"])) for entry in entries]
    title = normalized(title)
    keys = []
    if "practical guide" in title:
        preferred = ["parking-lot-striping-equipment.jpg", "lot-striping-crew.jpg"]
        candidates = [image_dir / name for name in preferred if (image_dir / name).is_file()]
    else:
        keys = [key for key, aliases in project_groups.items() if any(contains(title, alias) for alias in aliases)]
        if "parking lot striping excellence" in title:
            keys = ["rdu"]
        candidates = [p for p in photos if any(contains(normalized(p.stem), alias) for key in keys for alias in project_groups[key])]
        # General ADA educational pages may use labeled examples from other jobs.
        # Named projects retain their own project-specific selection.
        if not keys and any(contains(title, term) for term in
                            ("ada", "accessible parking", "accessibility")):
            preferred = ["ADA-access-Link-Group.jpg",
                         "new-ada-space-access-aisle-east-coast-construction.jpg"]
            candidates = [p for p in photos if p.name in catalog and
                          any(contains(normalized(p.stem + " " + catalog[p.name].get("alt", "")), term)
                              for term in ("ada", "accessible parking", "access aisle"))]
            candidates.sort(key=lambda p: (preferred.index(p.name) if p.name in preferred else len(preferred), p.name.lower()))
            return [(p.name, catalog[p.name].get("alt", describe(p)),
                     catalog[p.name].get("caption", describe(p)) + " (example of our work)")
                    for p in candidates[:2]]
        if "flowserve" in keys:
            preferred = ["David-linelazer-flowserve.jpg", "flowserve-ada-finished.jpg"]
            candidates.sort(key=lambda p: (p.name.lower() not in [n.lower() for n in preferred], p.name.lower()))
    # Educational articles without a named project use authentic catalog examples.
    # Never substitute unrelated photos for a recognized named project.
    if not candidates and not keys:
        restriping = any(term in title.split() for term in ("restripe", "restriping", "repaint", "repainting", "restriped"))
        preferred = (["restriping-spaces-JMEdwards-jewelers.jpg",
                      "david-restriping-parking-deck.jpg"] if restriping else [])
        preferred += ["line-striping-costco-lot.jpg",
                      "lot-striping-finished-east-coast-construction.jpg",
                      "lot-striping-haven-house-1.jpg",
                      "parking-lot-striping-equipment.jpg"]
        eligible = [p for p in photos if p.name in catalog and
                    (p.name in preferred or any(contains(normalized(p.stem + " " + catalog[p.name].get("alt", "")), term)
                     for term in ("parking lot striping", "parking lot line striping", "parking spaces", "restriping", "parking lot line markings")))]
        eligible.sort(key=lambda p: (preferred.index(p.name) if p.name in preferred else len(preferred), p.name.lower()))
        return [(p.name, catalog[p.name].get("alt", describe(p)),
                 catalog[p.name].get("caption", describe(p)) + " (example of our work)")
                for p in eligible[:2]]
    return [(p.name, catalog.get(p.name, {}).get("alt", describe(p)), catalog.get(p.name, {}).get("caption", describe(p))) for p in candidates[:2]]

for file in sorted(PUBLIC.glob("videos/*/index.html")):
    content = file.read_text(encoding="utf-8")
    if "<!-- RPLP project photographs -->" in content:
        continue
    heading = re.search(r"<h1\b[^>]*>(.*?)</h1>", content, re.IGNORECASE | re.DOTALL)
    title = plain_text(heading.group(1)) if heading else ""
    article_match = re.search(r"<article\b[^>]*>(.*?)</article>", content, re.IGNORECASE | re.DOTALL)
    if not article_match:
        continue
    # Preserve manually inserted article photographs.
    if re.search(r"<img\b", article_match.group(1), re.IGNORECASE):
        continue
    blocks = []
    for filename, alt, caption in choose_photos(title, file):
        if Path(filename).name != filename or not (image_dir / filename).is_file():
            print(f"Missing photograph: {filename}")
            continue
        blocks.append(f"""<figure style="margin:30px 0;text-align:center;">
<img src="/images/{quote(filename)}" alt="{escape(alt)}" loading="lazy" style="width:100%;max-width:850px;height:auto;border-radius:8px;">
<figcaption style="font-size:14px;color:#555;margin-top:8px;">{escape(caption)}</figcaption>
</figure>""")
    if not blocks:
        print(f"No matching photographs for {file.parent.name}; retaining embedded video.")
        continue
    body = article_match.group(1)
    sections = list(re.finditer(r"<h2\b[^>]*>", body, re.IGNORECASE))
    insertions = [(sections[min(i*2,len(sections)-1)].start() if sections else len(body), block) for i, block in enumerate(blocks)]
    for position, block in reversed(insertions):
        body = body[:position] + "\n" + block + "\n" + body[position:]
    body += "\n<!-- RPLP project photographs -->\n"
    content = content[:article_match.start(1)] + body + content[article_match.end(1):]
    file.write_text(content, encoding="utf-8")
    print(f"Inserted project photographs: {file.parent.name}")

print("RPLP project photograph insertion complete.")

# Update existing article footers without rebuilding article content.
for file in sorted(PUBLIC.glob("videos/*/index.html")):
    content = file.read_text(encoding="utf-8")
    def update_footer(match):
        footer = match.group(0)
        footer = footer.replace("A Raleigh Family Business Since 1985", "Raleigh Family Business Since 1985")
        footer = footer.replace("Dedicated to Quality, Built on Family, Focused on Your Business.", "Raleigh Family Business Since 1985")
        if BUSINESS_PROFILE_URL not in unescape(footer):
            footer = re.sub(r"</footer>", lambda _: BUSINESS_PROFILE_LINK + "\n</footer>", footer, count=1, flags=re.IGNORECASE)
        return footer
    updated = re.sub(r"<footer\b[^>]*>.*?</footer>", update_footer, content, count=1, flags=re.IGNORECASE | re.DOTALL)
    if updated != content:
        file.write_text(updated, encoding="utf-8")
