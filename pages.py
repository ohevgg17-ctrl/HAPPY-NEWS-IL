"""יוצר עמוד לכל מדור מתוך index.html, ומפת אתר לגוגל. מריצים אחרי כל שינוי ב-index.html: python3 pages.py"""
import re
from pathlib import Path

# כשמחברים דומיין GitHub יוצר קובץ CNAME, והכתובות מתעדכנות לפיו בהרצה הבאה
CNAME = Path("CNAME")
SITE = f"https://{CNAME.read_text().strip()}/" if CNAME.exists() else "https://ohevgg17-ctrl.github.io/HAPPY-NEWS-IL/"

PAGES = {
    "heroes": ("גיבורים בינינו", "סיפורי גבורה והצלת חיים", "סיפורים על אנשים בישראל ובעולם שהצילו חיים: חובשים, מתנדבים, שכנים ועוברי אורח שלא היססו."),
    "community": ("קהילה", "חדשות טובות מהקהילה", "יוזמות, מתנדבים ואנשים טובים מכל הארץ: חדשות טובות מהקהילה בישראל."),
    "music": ("מוזיקה", "שירים חדשים וחדשות מוזיקה", "שירים חדשים, קליפים, דואטים והופעות: חדשות המוזיקה הישראלית והחסידית."),
    "culture": ("תרבות", "חדשות תרבות טובות", "סרטים, הצגות, ספרים ותערוכות: החדשות הטובות של עולם התרבות בישראל."),
    "science": ("מדע", "תגליות וחדשות מדע", "תגליות, מחקרים וחלל בעברית: חדשות מדע שמעוררות תקווה וסקרנות."),
    "health": ("בריאות", "חדשות טובות בבריאות", "טיפולים חדשים, מחקרים וסיפורי החלמה: חדשות טובות מעולם הבריאות."),
    "environment": ("סביבה", "חדשות טובות על הסביבה", "טבע, אקלים וקיימות: חדשות טובות על הסביבה בישראל ובעולם."),
    "technology": ("טכנולוגיה", "חדשות טכנולוגיה טובות", "המצאות, סטארטאפים וחידושים: חדשות הטכנולוגיה הטובות מישראל."),
    "sport": ("ספורט", "חדשות ספורט טובות", "ניצחונות, שיאים וישראלים שמצליחים בעולם: החדשות הטובות של הספורט."),
    "olympic": ("ספורט אולימפי", "הישגים ישראליים בספורט אולימפי ופראלימפי", "מדליות, שיאים והספורטאים שכדאי להכיר: ג'ודו, שחייה, שייט, אתלטיקה, טאקוונדו וספורט פראלימפי."),
    "animals": ("בעלי חיים", "סיפורים על בעלי חיים ואימוץ כלבים", "סיפורים וחדשות טובות על בעלי חיים, ומקומות לאימוץ כלבים בכל הארץ."),
}

ARTICLES = ["olympic-2026", "movement-brain", "anemones", "volunteering",
            "first-minutes", "strangers-help", "golden-arm",
            "talk-to-strangers", "small-kindness", "repair-cafe",
            "earworm", "music-chills", "choir-hearts",
            "slow-looking", "books-years", "ben-yehuda-words",
            "voyager-light-day", "water-bears", "ancient-dates",
            "nature-two-hours", "short-nap", "laughter",
            "ozone-comeback", "cranes-hula", "city-trees",
            "drip-irrigation", "pill-camera", "solar-price",
            "fair-finish", "home-crowd", "runners-high",
            "shared-gold", "la28-new-sports", "goalball",
            "dog-gaze", "elephant-names", "cat-slow-blink"]      # כתבות מקוריות שלנו: שם הקובץ בלי .html

for name in ("index.html", "info.html", "privacy.html", *(f"{a}.html" for a in ARTICLES)):
    page = Path(name)
    text = page.read_text("utf-8")
    old = re.search(r'<link rel="canonical" href="(https://[^"]+/)', text)[1]
    page.write_text(text.replace(old, SITE), "utf-8")

# ראש העמוד בכל כתבה שלנו: לוגו שחוזר לדף הבית, ותפריט המדורים כמו בשאר האתר
WAVE = """url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' width='120' height='20'%3E%3Cpath d='M0 10q15-8 30 0t30 0 30 0 30 0V20H0z' fill='%231273c4'/%3E%3C/svg%3E")"""
TOP = f"""<!--ראש העמוד: נוצר ב-pages.py-->
<style>
.mast{{background:{WAVE} 0 100%/120px 20px repeat-x,linear-gradient(#f8eed9,#f8eed9);padding:8px 0 26px}}
.mast a{{display:flex;align-items:center;gap:12px;width:fit-content;max-width:1240px;color:var(--navy);text-decoration:none;font:900 clamp(1.7rem,3.4vw,2.5rem)/1.15 var(--serif)}}
.wide{{max-width:1240px;margin:auto;padding-inline:20px}}
.mast img{{width:84px;height:84px}}
.mast span{{display:grid}}.mast small{{font:600 1rem Assistant,Arial,sans-serif;color:var(--muted)}}
.menu{{background:var(--sea);position:sticky;top:0;z-index:5}}
.menu .wide{{display:flex;gap:2px;overflow-x:auto;scrollbar-width:none}}
.menu a{{color:#fff;padding:8px 15px 12px;font:700 1.0625rem/1.55 Assistant,Arial,sans-serif;white-space:nowrap;text-decoration:none}}
.menu a:hover{{background:#0d5da0}}
.menu a:first-child{{background:var(--sun);color:var(--navy)}}
.menu a:focus-visible{{outline-color:#fff;outline-offset:-4px}}
@media(max-width:600px){{.mast img{{width:60px;height:60px}}.mast small{{font-size:.85rem}}}}
:target{{scroll-margin-top:70px}}
</style>
<header class="mast"><div class="wide"><a href="./"><img src="sun.svg" alt="" width="84" height="84"><span><bdi>חדשות טובTO</bdi><small>הדברים הטובים שקורים בישראל</small></span></a></div></header>
<nav class="menu" aria-label="מדורים"><div class="wide"><a href="./">דף הבית</a>{"".join(f'<a href="{f}.html">{c[0]}</a>' for f, c in PAGES.items())}</div></nav>
<!--/ראש העמוד-->"""
for name in (*ARTICLES, "info", "privacy"):
    page = Path(f"{name}.html")
    text, n = re.subn(r"<!--ראש העמוד.*?<!--/ראש העמוד-->", lambda _: TOP, page.read_text("utf-8"), count=1, flags=re.S)
    assert n == 1, name
    page.write_text(text, "utf-8")

# פתיחת דף הבית כתובה גם בתוך הקובץ, כדי שגוגל והגולש יראו כותרת עוד לפני שהכתבות נטענות
home = Path("index.html").read_text("utf-8")
OPEN = r"<!--פתיחה-->.*?<!--/פתיחה-->"
start = "<!--פתיחה--><section class=\"hero\"><div class=\"wrap\"><h1>חדשות טובות מישראל</h1><p>סיפורים טובים שכדאי להכיר. מתחלפים כל שעתיים.</p></div></section><!--/פתיחה-->"
home, n = re.subn(OPEN, lambda _: start, home, count=1, flags=re.S)
assert n == 1
Path("index.html").write_text(home, "utf-8")
home = re.sub(OPEN, "", home, flags=re.S).replace('<div id="list" class="wrap" hidden>', '<div id="list" class="wrap">')
for file, (cat, title, about) in PAGES.items():
    url, page = f"{SITE}{file}.html", home
    for pattern, new in [
        (r'<html lang="he" dir="rtl">', f'<html lang="he" dir="rtl" data-cat="{cat}">'),
        (r'<div id="list" class="wrap">', f'<div id="list" class="wrap" data-c="{cat}">'),
        (r'<div class="bar" id="bar"><img id="barpic"', f'<div class="bar band" id="bar"><img id="barpic" src="look/{file}.webp"'),
        (r"<title>.*?</title>", f"<title>{title} | חדשות טובTO</title>"),
        (r'(<meta name="description" content=")[^"]*', rf"\g<1>{about}"),
        (r'(<meta property="og:title" content=")[^"]*', rf"\g<1>{title} | חדשות טובTO"),
        (r'(<meta property="og:description" content=")[^"]*', rf"\g<1>{about}"),
        (r'(<meta property="og:url" content=")[^"]*', rf"\g<1>{url}"),
        (r'(<link rel="canonical" href=")[^"]*', rf"\g<1>{url}"),
        (r'<script type="application/ld\+json">.*?</script>\n', ""),
        (r'<h1 id="heading" aria-live="polite">.*?</h1>', f'<h1 id="heading" aria-live="polite">{cat}</h1>'),
    ]:
        page, n = re.subn(pattern, new, page, count=1, flags=re.S)
        assert n == 1, (file, pattern)
    Path(f"{file}.html").write_text(page, "utf-8")

# עמוד הקרדיטים לצילומים: כל צילום עם credit ב-news.json
import json, html
esc = html.escape
rows = []
for n in json.loads(Path("news.json").read_text("utf-8"))["items"]:
    c = n.get("credit")
    if c and not n.get("hidden"):
        lic = f'<a href="{esc(c["url"])}" target="_blank" rel="noopener license"><bdi>{esc(c["lic"])}</bdi></a>' if c.get("url") else f'<bdi>{esc(c["lic"])}</bdi>'
        rows.append(f'<li><img src="{esc(n["image"])}" alt="" width="120" height="75" loading="lazy"><div><b>{esc(n["title"])}</b>'
                    f'<span>{esc(c["what"])}. צילום: <bdi>{esc(c["by"])}</bdi>, <a href="{esc(c["page"])}" target="_blank" rel="noopener">ויקישיתוף</a>, {lic}</span></div></li>')
info = Path("info.html").read_text("utf-8")
head, foot = info[:info.index("<body>")], '<p><a href="info.html">אודות ויצירת קשר</a></p>\n</main>\n<script src="stats.js"></script>\n<script>stat("/קרדיטים לצילומים", "קרדיטים לצילומים");</script>\n</body>\n</html>\n'
head = re.sub(r"<title>.*?</title>", "<title>קרדיטים לצילומים | חדשות טובTO</title>", head)
head = re.sub(r'(<meta name="description" content=")[^"]*', r"\g<1>הצלמים, המקור והרישיון של הצילומים באתר חדשות טובTO.", head)
head = head.replace("info.html", "photo-credits.html").replace("</style>", "li{display:flex;gap:14px}li img{flex:none;width:120px;height:75px;object-fit:cover;border-radius:4px}\n</style>")
Path("photo-credits.html").write_text(head + f"""<body>
{TOP}
<main>
<h1>קרדיטים לצילומים</h1>
<p>הצילומים בעמוד הזה פורסמו בוויקישיתוף ברישיון שמאפשר להשתמש בהם. תודה לכל הצלמים. חתכנו והקטנו את התמונות כדי להתאים אותן לאתר, והן זמינות באותו רישיון של הצילום המקורי. הצלמים והמצולמים אינם קשורים לאתר.</p>
<ul>
""" + "\n".join(rows) + "\n</ul>\n" + foot, "utf-8")

urls = [SITE] + [f"{SITE}{f}.html" for f in [*PAGES, *ARTICLES, "info", "photo-credits"]]
Path("sitemap.xml").write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
                               + "".join(f"<url><loc>{u}</loc></url>\n" for u in urls) + "</urlset>\n", "utf-8")
Path("robots.txt").write_text(f"User-agent: *\nAllow: /\n\nSitemap: {SITE}sitemap.xml\n", "utf-8")
print(f"נוצרו {len(PAGES)} עמודי מדורים ומפת אתר עם {len(urls)} כתובות")
