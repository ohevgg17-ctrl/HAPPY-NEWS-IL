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

ARTICLES = ["olympic-2026", "movement-brain"]      # כתבות מקוריות שלנו: שם הקובץ בלי .html

for name in ("index.html", "info.html", "privacy.html", *(f"{a}.html" for a in ARTICLES)):
    page = Path(name)
    text = page.read_text("utf-8")
    old = re.search(r'<link rel="canonical" href="(https://[^"]+/)', text)[1]
    page.write_text(text.replace(old, SITE), "utf-8")

home = Path("index.html").read_text("utf-8")
for file, (cat, title, about) in PAGES.items():
    url, page = f"{SITE}{file}.html", home
    for pattern, new in [
        (r'<html lang="he" dir="rtl">', f'<html lang="he" dir="rtl" data-cat="{cat}">'),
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

urls = [SITE] + [f"{SITE}{f}.html" for f in [*PAGES, *ARTICLES, "info"]]
Path("sitemap.xml").write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
                               + "".join(f"<url><loc>{u}</loc></url>\n" for u in urls) + "</urlset>\n", "utf-8")
Path("robots.txt").write_text(f"User-agent: *\nAllow: /\n\nSitemap: {SITE}sitemap.xml\n", "utf-8")
print(f"נוצרו {len(PAGES)} עמודי מדורים ומפת אתר עם {len(urls)} כתובות")
