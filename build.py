from pathlib import Path
from html import escape, unescape
from urllib.parse import quote
import re

PUBLIC = Path("public")
BASE_URL = "https://rplp-projects.netlify.app"
COMPANY_URL = "https://raleighparkinglotpainting.com/"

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
<p>Professional Parking Lot Striping Since 1985</p>
<p>Dedicated to Quality, Built on Family, Focused on Your Business.</p>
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
<p>Raleigh Parking Lot Painting LLC | Family-run since 1985</p>
<p>Dedicated to Quality, Built on Family, Focused on Your Business.</p>
<a href="{COMPANY_URL}">Official Company Website</a>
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


# Automatically insert relevant RPLP project photographs

photo_library = {
    "flowserve": [
        (
            "DavidWithLinelaserFlowserve.jpg",
            "Laser-guided parking lot striping equipment at the Flowserve project in Raleigh, NC"
        ),
        (
            "FlowserveADA_finished.jpg",
            "Completed accessible parking spaces and access aisles at Flowserve in Raleigh, NC"
        )
    ],
    "rdu": [
        (
            "David_Graco3400_RDU.jpg",
            "Professional pavement marking equipment at Raleigh-Durham International Airport"
        ),
        (
            "David_With_Bensink_RDU.jpg",
            "Raleigh Parking Lot Painting crew equipment at RDU Airport"
        )
    ],
    "amazon": [
        (
            "Amazon500s_2.png",
            "Raleigh Parking Lot Painting project at an Amazon facility"
        )
    ],
    "costco": [
        (
            "CostcoStart-scaled.jpg",
            "Beginning a Raleigh Parking Lot Painting project at Costco"
        ),
        (
            "CostcoTAZ2_800x.jpg",
            "Parking lot painting project at Costco"
        )
    ],
    "crosswalk": [
        (
            "David_Jeremy_Crosswalk1.jpg",
            "Raleigh Parking Lot Painting crew working on pedestrian crosswalk markings"
        ),
        (
            "David_Jeremy_Crosswalk2.jpg",
            "Professional pedestrian crosswalk pavement marking project"
        )
    ],
    "laser": [
        (
            "CornerLaser_2.jpg",
            "Laser equipment used for pavement marking layout"
        )
    ],
    "stencil": [
        (
            "Stencils_In_Progress.jpg",
            "Professional pavement marking stencil work in progress"
        )
    ],
    "layout": [
        (
            "Measuring-scaled.jpg",
            "Measuring pavement for parking lot marking layout"
        ),
        (
            "SnapLine-scaled.jpg",
            "Layout preparation for parking lot line striping"
        )
    ],
    "practical guide": [
        (
            "David_Graco_cropped.jpg",
            "Professional Graco parking lot striping equipment"
        ),
        (
            "The Crew.jpg",
            "The family-owned Raleigh Parking Lot Painting crew"
        )
    ]
}


# Explicit assignments for the four established articles, then automatic matching.
photo_library["ada"] = [("ADA_Space_ECR_Raleigh-scaled.jpg", "Example of accessible parking pavement markings in Raleigh")]
photo_library["crew"] = photo_library["practical guide"]
photo_library["coca-cola"] = [("DavidLaser_Coca-Cola_forAI.jpg", "Laser-guided pavement marking work at Coca-Cola"), ("David_Jeremy_Coca-ColaTruck_cropped.jpg", "RPLP crew at a Coca-Cola facility")]
photo_library["airport"] = photo_library["rdu"] + [("DavidTarmac_1.png", "Pavement marking work on an airport tarmac"), ("DavidTarmac_2.png", "Airport pavement marking work in progress")]
photo_library["preparation"] = [("JeremyHydraulicBroom.jpg", "Hydraulic broom used for pavement preparation"), ("DavidSweepingFlipped.png", "Pavement sweeping before marking")]
photo_library["numbers"] = [("MoreNumbers.jpg", "Example of pavement number markings")]
photo_library["curb"] = [("Navy_David_Curb-scaled.jpg", "Crew member painting a curb")]
photo_library["equipment"] = [("David_Graco_cropped.jpg", "Professional Graco parking lot striping equipment"), ("CornerLaser_2.jpg", "Laser equipment used for pavement marking layout")]

from collections import Counter
from hashlib import sha256
usage = Counter()
project_keywords = ["flowserve", "rdu", "airport", "amazon", "costco", "coca-cola"]
subject_keywords = ["ada", "crosswalk", "laser", "stencil", "layout", "preparation", "numbers", "curb", "equipment", "crew"]

def matches(keyword, text):
    return bool(re.search(r"\b" + re.escape(keyword) + r"\b", text))

def choose_photos(title, body, video_id):
    title = title.lower()
    body = body.lower()
    selected = []
    def add(photos, illustrative=False, rotate=False):
        if rotate:
            photos = sorted(photos, key=lambda item: (usage[item[0]], sha256((video_id + item[0]).encode()).hexdigest()))
        for filename, alt in photos:
            if len(selected) >= 2:
                break
            if (image_dir / filename).is_file() and filename not in [x[0] for x in selected]:
                selected.append((filename, alt, illustrative))
                usage[filename] += 1
    if "clayton baptist" in title:
        add(photo_library["ada"] + photo_library["layout"], True)
    elif "practical guide" in title:
        add(photo_library["practical guide"], True)
    elif "parking lot striping excellence" in title:
        add(photo_library["rdu"])
    else:
        for keyword in project_keywords:
            if matches(keyword, title):
                add(photo_library[keyword])
        # Body-only mentions are useful signals, not proof of the depicted job.
        for keyword in project_keywords:
            if matches(keyword, body):
                add(photo_library[keyword], True, True)
        relevant = [photo for keyword in subject_keywords if matches(keyword, title + " " + body) for photo in photo_library[keyword]]
        add(relevant, True, True)
    fallback = list(dict.fromkeys(photo for photos in photo_library.values() for photo in photos))
    add(fallback, True, True)
    return selected

for file in sorted(PUBLIC.glob("videos/*/index.html")):
    content = file.read_text(encoding="utf-8")
    if "<!-- RPLP project photographs -->" in content:
        continue
    heading = re.search(r"<h1\b[^>]*>(.*?)</h1>", content, re.IGNORECASE | re.DOTALL)
    title = plain_text(heading.group(1)) if heading else ""
    article_match = re.search(r"<article\b[^>]*>(.*?)</article>", content, re.IGNORECASE | re.DOTALL)
    body = plain_text(article_match.group(1)) if article_match else plain_text(content)
    selected_photos = choose_photos(title, body, file.parent.name)

    photo_blocks = []

    for filename, alt_text, illustrative in selected_photos:
        if not (image_dir / filename).is_file():
            continue

        photo_blocks.append(f"""
<figure style="margin:30px 0;text-align:center;">
    <img
        src="/images/{quote(filename)}"
        alt="{escape(alt_text)}"
        loading="lazy"
        style="width:100%;max-width:850px;height:auto;border-radius:8px;"
    >
    <figcaption style="font-size:14px;color:#555;margin-top:8px;">
        {escape(alt_text)}{ " — Illustrative company photograph; not necessarily taken at this project." if illustrative else ""}
    </figcaption>
</figure>
""")

    if not photo_blocks:
        continue

    sections = list(re.finditer(
        r"<h2\b[^>]*>",
        content,
        re.IGNORECASE
    ))

    if not sections:
        continue

    insertions = []

    for index, block in enumerate(photo_blocks):
        position = sections[min(index * 2, len(sections) - 1)].start()
        insertions.append((position, block))

    for position, block in reversed(insertions):
        content = content[:position] + block + content[position:]

    content = content.replace(
        "</article>",
        "<!-- RPLP project photographs -->\n</article>",
        1
    )

    file.write_text(content, encoding="utf-8")
    print(f"Inserted project photographs: {file.parent.name}")

print("RPLP project photograph insertion complete.")
