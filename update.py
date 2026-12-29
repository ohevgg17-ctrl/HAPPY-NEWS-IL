"""מעדכן את news.json: קורא כתבות מאתרי החדשות, בוחר את הטובות ושומר אותן.
GitHub מריץ את הקובץ הזה לבד. כתבות מימים קודמים נשארות בארכיון."""
import html, json, re, urllib.request
import xml.etree.ElementTree as ET
from datetime import datetime, timezone
from email.utils import parsedate_to_datetime
from pathlib import Path
from urllib.parse import urljoin
from zoneinfo import ZoneInfo

FILE = Path(__file__).with_name("news.json")
MAX_NEW = 12          # כמה כתבות חדשות לכל היותר בכל עדכון
IL = ZoneInfo("Asia/Jerusalem")

# (שם המקור, כתובת, מדור קבוע או None, האם כל כתבה מתאימה גם בלי מילה חיובית)
FEEDS = [
    ("ynet", "https://www.ynet.co.il/Integration/StoryRss2.xml", None, False),
    ("ynet ספורט", "https://www.ynet.co.il/Integration/StoryRss3.xml", "ספורט", False),
    ("וואלה", "https://www.walla.co.il/rss/feed/news/israel", None, False),
    ("ישראל היום", "https://www.israelhayom.co.il/rss.xml", None, False),
    ("זווית", "https://www.zavit.org.il/feed/", "סביבה", True),
]

# כתבה נכנסת אם יש בה מילה חיובית. הסימן * אומר: כל סיומת
GOOD = """פריצת־דרך פורץ־דרך פורצת־דרך מתנדב* התנדב* מרגש* הציל הצילה הצילו ניצל ניצלה ניצלו
חילץ חילצה חילצו מדליה מדליית מדליות אליפות אלוף אלופת אלופי תרם תרמה תרמו תרומה תרומת תרומות
פיתחו פיתח פיתחה חוקרים־ישראלים זכה־בפרס זכתה־בפרס זכו־בפרס פרס־ישראל שיא־ישראלי הישג הישגים
החלים החלימה החלמה מחלים איחוד־מרגש התאחדו השראה פורחת פורחות פריחה פריחת כלניות סטארט־אפ סטארטאפ
אקזיט חנוכת נחנך נחנכה הנגשה מחווה גאווה־ישראלית ראשון־מסוגו ראשונה־מסוגה חסד""".split()

# מילה אחת מכאן מספיקה כדי לפסול את הכתבה
BAD = """נהרג* הרוג* נרצח* רצח רוצח* נפצע* פצוע* פצועים מת מתה מתו מוות מותו מותה נפטר* נספה נספתה נספו
פיגוע* טרור מחבל* טיל טילים רקט* ירי יריות יורה תקיפה תקיפת תקיפות תקף פצצ* פיצוץ רימון נשק מלחמה מלחמת חמאס חיזבאללה איראן
חוות׳ים קרב לחימה חטוף חטופים חטופה שבי טבח תאונה תאונת תאונות דקיר* אונס מינית מיניות מיני הטרדה התעללות התעלל* אלימות אלימ*
נעצר* מעצר חשוד* חשד* חשוד אישום נאשם* הורשע* משטרה המשטרתי משפט ריגול פשע פשיעה גניבה נגנב* הונאה
שריפה הצפות שיטפון סופה אסון טראומה משבר סכנה מסוכן* אזהרה מזהיר* חשש פוליטי* כנסת ממשלה ממשלת השר השרה ח״כ ח"כים ח"כ קואליציה
אופוזיציה בחירות נתניהו איזנקוט בנט לפיד ליברמן גולן בן־גביר סמוטריץ׳ הפגנה הפגנת הפגנות מחאה פלסטיני* מתנחל* בג״ץ בג"ץ יועמ"שית היועמ"שית
סרטן־בבית כלבת מחלה־קשה התאבד* אובדנ* גזענות הסתה הורוסקופ מזל פרסומת הפסד הודח* איום איומים סכנת היעלמות סם סמים שלילי זיהום ז"ל שנפל שנפלו""".split()

CATS = [
    ("ספורט", "מדליה מדליית מדליות אליפות אלוף אלופת נבחרת אולימפי* ספורטאי* כדורגל כדורסל שחיי* ג׳ודו התעמלות"),
    ("בריאות", "רופא* רפואי* רפואה בית־החולים סרטן מחלה חולים ניתוח טיפול תרופה החלים החלימה בריאות השתלה כליה"),
    ("סביבה", "טבע פריחה פריחת פורחות פורחת כלניות חיות ציפורים שמורת אקלים סביבה ים־המלח מיחזור צב צבים"),
    ("טכנולוגיה", "סטארטאפ סטארט־אפ הייטק טכנולוגיה טכנולוגי* אקזיט שבב רובוט* בינה־מלאכותית"),
    ("מדע", "חוקרים חוקרות מחקר מדען* מדעי* אוניברסיטת אוניברסיטה טכניון הטכניון ויצמן חלל קוונטי*"),
    ("תרבות", "סרט מוזיקה זמר זמרת תיאטרון ספר ספרים מוזיאון אמן אמנית פסטיבל קולנוע"),
]


def matcher(words):
    """בונה חיפוש של מילים שלמות בעברית, כולל אותיות שימוש (ו, ה, ב, ל, כ, מ, ש)."""
    parts = []
    for w in words:
        p = re.escape(w.rstrip("*")).replace("־", r"[\s־-]+")
        parts.append(p + (r"\w*" if w.endswith("*") else ""))
    return re.compile(r"(?<!\w)(?<!\w[\"״])(?:[והבלכמש]{0,3})(?:" + "|".join(parts) + r")(?![\w])")


GOOD_RE, BAD_RE = matcher(GOOD), matcher(BAD)
CAT_RE = [(name, matcher(words.split())) for name, words in CATS]


def is_good(text, trusted=False):
    return not BAD_RE.search(text) and bool(trusted or GOOD_RE.search(text))


def category(text):
    return next((name for name, rx in CAT_RE if rx.search(text)), "קהילה")


def get(url, limit=5_000_000):
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 (compatible; HappyNewsIL/1.0)"})
    with urllib.request.urlopen(req, timeout=25) as r:
        return r.read(limit)


def clean(text):
    text = re.sub(r"<[^>]+>", " ", html.unescape(text or ""))
    return re.sub(r"\s+", " ", html.unescape(text)).strip()


def shorten(text, n=160):
    text = re.sub(r"\s*(\[(…|\.\.\.)\]|Read More).*", "…", text)   # זנב אוטומטי של חלק מהאתרים
    return text if len(text) <= n else text[:n].rsplit(" ", 1)[0] + "…"


def feed_image(item, raw):
    """מחפש תמונה בתוך הפיד עצמו."""
    for e in item.iter():
        tag = e.tag.split("}")[-1]
        url = e.get("url", "")
        if tag in ("enclosure", "content", "thumbnail") and url and (
            "image" in (e.get("type") or "") or e.get("medium") == "image" or tag == "thumbnail"
        ):
            return url
    m = re.search(r"<img[^>]+src=[\"']([^\"']+)", html.unescape(raw))
    return html.unescape(m.group(1)) if m else ""


def page_image(link):
    """אם אין תמונה בפיד: התמונה הראשית שהכתבה מגדירה לשיתוף."""
    try:
        page = get(link, 600_000).decode("utf-8", "ignore")
    except Exception:
        return ""
    for tag in re.findall(r"<meta[^>]+>", page):
        if re.search(r"[\"']og:image[\"']", tag):
            m = re.search(r"content=[\"']([^\"']+)", tag)
            if m:
                return urljoin(link, html.unescape(m.group(1)))
    return ""


def read_feed(source, url, fixed, trusted):
    out = []
    for item in ET.fromstring(get(url)).iter("item"):
        title = clean(item.findtext("title")).strip('"') if item.findtext("title") else ""
        link = (item.findtext("link") or "").strip()
        raw = item.findtext("description") or ""
        body = item.findtext("{http://purl.org/rss/1.0/modules/content/}encoded") or ""
        summary = clean(raw)
        if not title or not link.startswith("http") or not is_good(title + " " + summary, trusted):
            continue
        try:
            when = parsedate_to_datetime(item.findtext("pubDate"))
            if when.tzinfo is None:
                when = when.replace(tzinfo=IL)
        except Exception:
            when = datetime.now(IL)
        out.append((when, {
            "date": when.astimezone(IL).date().isoformat(),
            "category": fixed or category(title + " " + summary),
            "title": title, "summary": shorten(summary), "source": source, "link": link,
            "image": feed_image(item, raw + body).replace("http://", "https://", 1),
        }))
    return out


def main():
    data = json.loads(FILE.read_text("utf-8")) if FILE.exists() else {"items": []}
    known = {n["link"] for n in data["items"]} | {n["title"] for n in data["items"]}
    found, working = [], 0
    for feed in FEEDS:
        try:
            got = read_feed(*feed)
            working += 1
            print(f"{feed[0]}: {len(got)} כתבות מתאימות")
            found += got
        except Exception as e:      # מקור אחד שנפל לא עוצר את השאר
            print(f"{feed[0]}: לא נקרא ({e})")
    if not working:
        raise SystemExit("אף מקור לא נקרא, news.json לא השתנה")

    fresh = []
    for _, n in sorted(found, key=lambda x: x[0], reverse=True):
        if n["link"] in known or n["title"] in known:
            continue
        known |= {n["link"], n["title"]}
        n["image"] = n["image"] or page_image(n["link"])
        fresh.append(n)
        if len(fresh) == MAX_NEW:
            break

    data["items"] = sorted(fresh + data["items"], key=lambda n: n["date"], reverse=True)
    data["updated"] = datetime.now(timezone.utc).isoformat(timespec="seconds")
    FILE.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", "utf-8")
    print(f"נוספו {len(fresh)} כתבות. סך הכול בארכיון: {len(data['items'])}")


if __name__ == "__main__":
    main()
