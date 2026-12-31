"""מעדכן את news.json: קורא כתבות מאתרי החדשות, בוחר את הטובות ושומר אותן.
GitHub מריץ את הקובץ הזה לבד. כתבות מימים קודמים נשארות בארכיון."""
import html, json, re, urllib.request
import xml.etree.ElementTree as ET
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timedelta, timezone
from email.utils import parsedate_to_datetime
from pathlib import Path
from urllib.parse import quote, urljoin
from zoneinfo import ZoneInfo

FILE = Path(__file__).with_name("news.json")
MAX_NEW = 300         # כמה כתבות חדשות לכל היותר בכל עדכון
MAX_PER_CATEGORY = 45 # וכמה לכל היותר מכל מדור, כדי שמדור אחד לא ישתלט
MAX_AGE_DAYS = 21     # כתבות ישנות יותר לא נכנסות
LONG_AGE_DAYS = {"זווית": 75, "וואלה מקומי": 75, "בעלי חיים": 240, "גיבורים בינינו": 180, "ספורט אולימפי": 180}  # מקורות שמפרסמים מעט, והכתבות בהם לא מתיישנות מהר
IL = ZoneInfo("Asia/Jerusalem")
ANIMALS = "בעלי חיים"
HEROES = "גיבורים בינינו"
OLYMPIC = "ספורט אולימפי"

M = "https://www.maariv.co.il/rss/"
Y = "https://www.ynet.co.il/Integration/StoryRss"
W = "https://rss.walla.co.il/feed/"
Z = "https://www.zavit.org.il/"
H = "https://www.hayadan.org.il/"
J = "https://www.jdn.co.il/?feed=rss2&s="
K = "https://rcs.mako.co.il/rss/"
# (שם המקור, כתובת, מדור קבוע או None, האם כל כתבה מתאימה גם בלי מילה חיובית)
FEEDS = [
    ("מעריב", M + "rssfeedsmozika", "מוזיקה", True),
    ("יוסמיוסיק", "https://yosmusic.com/feed/", "מוזיקה", True),
    ("יוסמיוסיק", "https://yosmusic.com/feed/?paged=2", "מוזיקה", True),
    ("JDN", "https://www.jdn.co.il/music/feed/", "מוזיקה", True),
    ("מעריב", M + "rssfeedsomanotvebama", "תרבות", True),
    ("ynet", "https://www.ynet.co.il/Integration/StoryRss538.xml", "תרבות", False),
    ("מעריב", M + "rssfeedskolnoa", "תרבות", True),
    ("מעריב", M + "rssfeedssafrot", "תרבות", False),
    ("מעריב", M + "rssfeedschadashotbaarez", None, False),
    ("מעריב", M + "rsshamekomon", None, False),
    ("מעריב", M + "rsseducation", None, False),
    ("מעריב", M + "rssfeedsbriotveyeoz", "בריאות", False),
    ("ynet", Y + "1208.xml", "בריאות", False),
    ("הידען", "https://www.hayadan.org.il/feed", "מדע", True),
    ("ynet", Y + "2142.xml", "מדע", True),
    ("ynet", Y + "3262.xml", "קהילה", False),
    ("וואלה מקומי", W + "13109", "קהילה", False),    # חינוך ורווחה
    ("וואלה מקומי", W + "13112", "קהילה", False),    # קהילה ותרבות
    ("וואלה מקומי", W + "13110", "סביבה", False),
    ("ynet", Y + "544.xml", "טכנולוגיה", False),
    ("מעריב", M + "rssfeedstechnologeya", "טכנולוגיה", False),
    ("גיקטיים", "https://www.geektime.co.il/feed/", "טכנולוגיה", False),
    ("גיקטיים", "https://www.geektime.co.il/feed/?paged=2", "טכנולוגיה", False),
    ("וואלה ספורט", W + "156", "ספורט", False),     # כדורגל ישראלי
    ("וואלה ספורט", W + "151", "ספורט", False),     # כדורסל
    ("וואלה ספורט", W + "13444", "ספורט", False),   # ישראלים ב-NBA
    ("וואלה ספורט", W + "325", "ספורט", False),     # ענפים נוספים
    ("וואלה ספורט", W + "152", "ספורט", False),     # טניס
    ("וואלה ספורט", W + "316", "ספורט", False),     # כדורגל עולמי
    ("ynet ספורט", "https://www.ynet.co.il/Integration/StoryRss3.xml", "ספורט", False),
    ("ONE", "https://www.one.co.il/rss", OLYMPIC, True),   # כל הספורט. נכנסים רק הישגים אולימפיים
    # גיבורים בינינו: אנשים שהצילו אנשים. הבחירה נעשית ב-is_hero ולא בסינון הרגיל
    ("JDN", J + quote("הציל"), HEROES, True),
    ("JDN", J + quote("הצילו"), HEROES, True),
    ("JDN", J + quote("חובש הציל"), HEROES, True),
    ("JDN", J + quote("חילצו"), HEROES, True),
    ("JDN", J + quote("החייאה"), HEROES, True),
    ("mako", K + "news-israel.xml", HEROES, True),
    ("mako", K + "news-world.xml", HEROES, True),
    # בעלי חיים: סדרת "חיות את הרגע", תגיות של זווית, וחיפוש בהידען
    ("זווית", Z + "?s=" + quote("חיות את הרגע") + "&feed=rss2", ANIMALS, True),
    ("זווית", Z + "tag/" + quote("בעלי-חיים") + "/feed/", ANIMALS, True),
    ("זווית", Z + "tag/" + quote("חיות-בר") + "/feed/", ANIMALS, True),
    ("הידען", H + "?s=" + quote("כלבים") + "&feed=rss2", ANIMALS, True),
    ("הידען", H + "?s=" + quote("בעלי חיים") + "&feed=rss2", ANIMALS, True),
    ("מעריב", M + "rssfeedsenvironment", "סביבה", False),
    ("זווית", "https://www.zavit.org.il/feed/", "סביבה", True),
    ("ynet", "https://www.ynet.co.il/Integration/StoryRss2.xml", None, False),
    ("וואלה", "https://www.walla.co.il/rss/feed/news/israel", None, False),
    ("ישראל היום", "https://www.israelhayom.co.il/rss.xml", None, False),
    ("סרוגים", "https://www.srugim.co.il/feed", None, False),
]

# ספורט אולימפי: עמודי הנושא של ynet. הבחירה נעשית ב-is_olympic
TOPICS = """ג'ודו שחייה התעמלות התעמלות_אמנותית שייט גלישת_רוח טאקוונדו אתלטיקה ספורט_נכים המשחקים_הפראלימפיים הוועד_האולימפי
אופניים סיוף טריאתלון מרתון חתירה שחייה_אמנותית היאבקות כדורעף_חופים סקי אליפות_אירופה אולימפיאדה ארטיום_דולגופיאט אנסטסיה_גורבנקו""".split()

# כתבה נכנסת אם יש בה מילה חיובית. הסימן * אומר: כל סיומת
GOOD = """נכנסת־לעולם הגיע־לישראל הגיעה־לישראל פריצת־דרך פורץ־דרך פורצת־דרך מתנדב* התנדב* מרגש* הציל הצילה הצילו ניצל ניצלה ניצלו
חילץ חילצה חילצו מדליה מדליית מדליות אליפות אלוף אלופת אלופי תרם תרמה תרמו תרומה תרומת תרומות
פיתחו פיתח פיתחה חוקרים־ישראלים זכה־בפרס זכתה־בפרס זכו־בפרס פרס־ישראל שיא־ישראלי הישג הישגים
החלים החלימה החלמה מחלים איחוד־מרגש התאחדו השראה פורחת פורחות פריחה פריחת כלניות סטארט־אפ סטארטאפ
אקזיט חנוכת נחנך נחנכה הנגשה מחווה גאווה־ישראלית ראשון־מסוגו ראשונה־מסוגה חסד
שדרוג מיזם משיק משיקה משיקים השיק השיקה השיקו בחינם זוכים זוכות זכייה פורחים מציל מצילה הצלת־חיים התרגשות נרגש* מאושר*
חוזר־לבמה חוזרת־לבמה חגגו חוגג חוגגת חוגגים להישאר מתרשם ניצחון ניצחה ניצחו זכתה־באליפות מקום־ראשון פסטיבל תערוכה
הצלחה חדשנות לראשונה חגיגה חגיגות הושק הושקה נפתח נפתחה נפתחו זכה זכתה זכו התנדבות קהילתי קהילתית מלגה מלגות יוזמה יוזמות""".split()

# מילה אחת מכאן מספיקה כדי לפסול את הכתבה
BAD = """השבתה מושבת נהרג* הרוג* נרצח* רצח רוצח* נפצע* פצוע* פצועים מת מתה מתו מוות מותו מותה נפטר* נספה נספתה נספו
פיגוע* טרור מחבל* טיל טילים רקט* ירי יריות יורה תקיפה תקיפת תקיפות תקף פצצ* פיצוץ רימון נשק מלחמה מלחמת חמאס חיזבאללה איראן
חוות׳ים קרב לחימה חטוף חטופים חטופה שבי טבח תאונה תאונת תאונות דקיר* אונס מינית מיניות מיני הטרדה התעללות התעלל* אלימות אלימ*
נעצר* מעצר חשוד* חשד* חשוד אישום נאשם* הורשע* משטרה המשטרתי משפט ריגול פשע פשיעה גניבה נגנב* הונאה
שריפה הצפות שיטפון סופה אסון טראומה משבר סכנה מסוכן* אזהרה מזהיר* חשש פוליטי* כנסת ממשלה ממשלת השר השרה ח״כ ח"כים ח"כ קואליציה
אופוזיציה בחירות נתניהו איזנקוט בנט לפיד ליברמן גולן בן־גביר סמוטריץ׳ הפגנה הפגנת הפגנות מחאה פלסטיני* מתנחל* בג״ץ בג"ץ יועמ"שית היועמ"שית
סרטן־בבית כלבת מחלה־קשה התאבד* אובדנ* גזענות הסתה הורוסקופ מזל פרסומת הפסד הודח* איום איומים סכנת היעלמות הלך־לעולמו הלכה־לעולמה הלכו־לעולמם הספד מתקפ* האקר* סייבר גרעיני* הברחות להברחות טראמפ תביעה נתבע* תבע תבעה חסמה
קורס קרס קריסה השתבש לוחם פוסט־טראומה באוקטובר מדאיג* אימה אלים ונדליזם מחיר־הכבד איום־קיומי מתעלל* עלוקה כישלון נכשל נכשלה סגירה פוטרו פיטורים
זינוק־של סיגריות נגיף לאשפוז להזדקן כולסטרול בגד בגידה תוקף תקפה תקפו שערורייה סערה הדיח חרם חרמות ערעור עבריין גנב גנבה סם סמים שלילי זיהום ז"ל שנפל שנפלו
נעדרת נעדרים פצועה התרעה התרעות כטב"ם כטב"מים זעם זועם* פשיטת־רגל התפטר*""".split()

# מילים שפוסלות רק כשהן בכותרת (בתקציר הן מופיעות גם בכתבות טובות)
BAD_TITLE = """נכנע* הפסיד* התפרק* ייעדר* בהנחיות רחפנים מאכזב* אכזבה ביקורת־חריפה תוכן־גולשים""".split()

# מילים תמימות שנראות לחיפוש כמו מילה רעה (בכירי = ב+כ+ירי, שמינית = ש+מינית)
INNOCENT = "בכירי מבכירי לבכירי שבכירי הבכירי שמיני השמיני שמינית השמינית בשמינית לשמינית להטיל".split()

# בספורט אלה מילים רגילות, ולכן בתקציר הן לא פוסלות. בכותרת הן כן
SPORT_OK = """הפסד* מההפסד קרב סערה משבר חשש פצוע* פצועים תקפה גולן נכשל כישלון שלילי סכנת הדיח הודח* אזהרה מזהיר* בחירות מדאיג*""".split()

# מילים טובות נוספות לכל מדור. הן נבדקות רק בכותרת
CAT_GOOD = {
    "ספורט": """ניצח* ניצחון ניצחונות גברה גברו הביס* חגג* אלוף אלופת אלופי זכה זכתה זכו זכייה העפיל* לגמר שיא שיאים שיאי
שלושער צמד כבש* דרמטי* מהפך נהדר* מצטיין מצטיינת להצטיין מדהימ* היסטורי* נבחר* מדליה מדליית מדליות הצגה כישרון חזר־לאימונים מוביל* צועדת""",
    "בריאות": "אושר אושרה תרופה־חדשה טיפול־חדש בדיקה־חדשה תקווה מהפכה מצילים אופק החדש פיתחו חדשה פותח שיפר* מצאו",
    "תרבות": "זוכה פרס לפרס המועמדים ספר־חדש ספרו־החדש ספרה־החדש סרטי־השנה",
    "טכנולוגיה": "גייסה גייס מגייסת גיוס ישראלית הישראלית הישראלי חדש חדשה",
}
# ומילים שפוסלות בכותרת רק במדור מסוים
CAT_BAD = {
    "ספורט": "נפרד* עזב לעזוב קנס* קנסה פוטר עונש הורחק* השפלה הושפל* נמלטו נשרף דורש קרע סקנדל לפרוש פרש יפרוש ייפרדו גרוע* זועף לעג* מלגלג* בעיות",
    "מדע": "מחלה מחלת מחלות דלקת נגיפים נכשלות נוטש* מומצא* מקפיא* מטלטל* שרפו הכחיד השמנה בזקנה קבורה קברו סרטן אלצהיימר לתקוף נשרפה חשיפה־לנגיפים",
    "בעלי חיים": "ביתור ביתרו מתפרק* החליפין נכחד* להיכחד הכחיד נסחר* ניסוי* כאב צייד לצוד קבורה מתאבל* לגבר* נשרף",
    "תרבות": "כאב נקמה פרקינסון מטרידה",
    "טכנולוגיה": "פרנואיד* נאלצ* לעצור אפשרות־לסרב להדאיג פיטורי גניב* מגניבות",
}

CATS = [
    ("מוזיקה", "מוזיקה מוזיקלי* זמר זמרת זמרים שיר שירים אלבום סינגל קונצרט תזמורת אירוויזיון לאירוויזיון ג׳אז להקה להקת"),
    ("ספורט", "מדליה מדליית מדליות אליפות אלוף אלופת נבחרת אולימפי* ספורטאי* כדורגל כדורסל שחיי* ג׳ודו התעמלות"),
    ("בריאות", "רופא* רפואי* רפואה בית־החולים סרטן מחלה חולים ניתוח טיפול תרופה החלים החלימה בריאות השתלה כליה"),
    ("סביבה", "טבע פריחה פריחת פורחות פורחת כלניות חיות ציפורים שמורת אקלים סביבה ים־המלח מיחזור צב צבים"),
    ("טכנולוגיה", "סטארטאפ סטארט־אפ הייטק טכנולוגיה טכנולוגי* אקזיט שבב רובוט* בינה־מלאכותית"),
    ("מדע", "חוקרים חוקרות מחקר מדען* מדעי* אוניברסיטת אוניברסיטה טכניון הטכניון ויצמן החלל קוונטי*"),
    ("תרבות", "סרט תיאטרון תערוכה הצגה ספר ספרים מוזיאון אמן אמנית פסטיבל קולנוע"),
]


def matcher(words):
    """בונה חיפוש של מילים שלמות בעברית, כולל אותיות שימוש (ו, ה, ב, ל, כ, מ, ש)."""
    parts = []
    for w in words:
        p = re.escape(w.rstrip("*")).replace("־", r"[\s־-]+")
        parts.append(p + (r"\w*" if w.endswith("*") else ""))
    return re.compile(r"(?<!\w)(?<!\w[\"״])(?:[והבלכמש]{0,3})(?:" + "|".join(parts) + r")(?![\w])")


# מילים שמעידות על חדשה טובה רק כשהן בכותרת. בתקציר הן מופיעות כמעט בכל כתבה
WEAK = """לראשונה נפתח נפתחה נפתחו משיק משיקה משיקים השיק השיקה השיקו הושק הושקה הצלחה חדשנות מיזם שדרוג זכה זכתה זכו הישג הישגים בחינם
ראשון־מסוגו ראשונה־מסוגה פיתח פיתחה פיתחו מאושר* פריחה פריחת אליפות אלוף""".split()
STRONG_RE = matcher([w for w in GOOD if w not in WEAK])
GOOD_RE, BAD_RE, BAD_TITLE_RE = matcher(GOOD), matcher(BAD), matcher(BAD_TITLE)
SCIENCE_RE = matcher("חוקרים חוקרות מחקר מדענים מדעי*".split())
HEALTH_RE = matcher("תרופה תרופות טיפול חיסון סרטן מחלה מחלת חולים רפואי* רפואה אלצהיימר".split())
NATURE_RE = matcher("אקלים מיחזור למיחזור פלסטיק סביבה טבע דגים דג אוניות חיות־בר בעלי־חיים ציפורים צמחים שורש יערות אלמוגים הדישון".split())
# כתבה שבכותרת שלה יש בעל חיים עוברת למדור בעלי חיים, אם היא באה ממדור כללי, מסביבה או ממדע
ANIMAL_RE = matcher("""כלב כלבה כלבים כלבות כלבי כלבלב* חתול חתולה חתולים חתולי גורים גורי בעלי־חיים חיות־בר חיית־בר חיית־מחמד חיות־מחמד
ציפור ציפורים צב־ים צבי־ים דולפין דולפינים דולפינן פיל פילים פילה ג׳ירפה ג'ירפה ג'ירפות נמר נמרים נמרה קוף קופים קופה־יפני סוס סוסים סוסה סוסון
ינשוף ינשופים נשר נשרים לווייתן לוויתן לווייתנים לוויתנים יעל יעלים זאב־ערבות זאבים שועל שועלים קיפוד קיפודים דורבן דורבנים עטלף עטלפים
איילים איילה סנאי סנאים גורילה גורילות שימפנז* חמור חמורים פלמינגו חולד חולדים דבורים פרפרים כריש כרישים לוטרה זיקית זיקיות ספארי גן־החיות""".split())
MOMENT = "חיות את הרגע:"   # סדרה קבועה של זווית, כל כתבה מציגה חיה אחת. בה בודקים רק את הכותרת
# כתבה שבכותרת שלה יש גם כלב וגם אימוץ נכנסת תמיד למדור בעלי חיים
DOG_RE = re.compile(r"כלב(?!ת)")
ADOPT_RE = re.compile(r"אימוץ|לאמץ|אומצ|מאמצ|בית חם|בית לכל החיים")

# סיפור גבורה: בכותרת יש הצלה, ובשום מקום אין מוות, פיגוע, פשע או פוליטיקה.
# מילים כמו "תאונה" ו"שריפה" מותרות כאן, כי מהן מצילים
RESCUE_RE = re.compile(r"מפגש המרגש|הציל(?:ה|ו)?(?!\w)|(?<!\w)(?:מ|ה)ציל(?:ו(?!\w)|יו|יה|יהם|ים את)|חילצ(?:ה|ו)(?!\w)|חילץ|ניצלו חי|חיי\w* ניצלו|חזר\w* לחיים|החזיר\w* לחיים|וחזר להכרה|ושבה להכרה|וניצלה? (?:בזכות|על ידי|בנס)|תרמ?ה? כליה")
LIFE_RE = re.compile(r"חיי[וה]|חיים|חייה|החייאה|חובש|לוחמי האש|כבא|שריפה|בוער|טבע|טביעה|נחנק|לכוד|נתקע|תאונ|קפוא|שוקע|הצפ|כליה")
HERO_BAD_RE = re.compile(r"נהרג|נהרגה|הרוג|נספ|ללא רוח חיים|נקבע מות|מותו|מותה|נפטר|(?<!\w)מת[הו]?(?!\w)|טרגדיה|אסון|פיגוע|(?<!\w)[הוב]?ירי(?!\w)|מחבל|טבח|רצח|נרצח|דקיר|מלחמ|ז\"ל|ע\"ה|כנסת|השרה?(?!\w)|נתניהו|בחירות|חשוד|נעצר|מעצר|קמפיין|תרומות|פוליטי|נגמר|ליגה|שער|משחק|אלבום|שיר|זמר|אנוש(?!י)|קורסת|מי יציל")
MEET_RE = re.compile(r"פגש|מפגש|סגירת מעגל")   # אם נפגשו עם המצילים, הסיפור נגמר טוב


def is_hero(title, summary):
    text = title + " " + summary
    return bool(RESCUE_RE.search(title) and LIFE_RE.search(text) and not HERO_BAD_RE.search(text)
                and ("מצב קשה" not in text or MEET_RE.search(title)))


# הישג של ספורטאי ישראלי בענף אולימפי או פראלימפי
SPORTS_RE = re.compile(r"אולימפ|פראלימפ|ג'ודו|שחיי|שחיין|התעמל|מתעמל|שייט|גליש|טאקוונדו|אתלט|קופץ לגובה|אצן|אצנ|מרתון|חתיר|סיוף|טריאתלון|כדורשער|קשתות|סקי מים|היאבק|אופניי|בריכות|השליחים|משחה|ג'ודאי|קיאק|מתאגרף|דולגופיאט|גורבנקו|שטיינברג|יסעור|קרקע")
WIN_RE = re.compile(r"מדלי|זהב|(?<!\w)[וב]?כסף ל|(?<!\w)[וב]?ארד|אלופ|אלוף|שיא(?:ים)? ישראלי|שבר[הו]? (?:את ה)?שיא|הישג|היסטוריה|זכה|זכתה|זכו|ספורטאי השנה|קפטנית|היהלום|תקווה")
ISRAEL_RE = re.compile(r"ישראל|דולגופיאט|גורבנקו|שטיינברג|יסעור|מילאד|קנטור|ראובני|פרימו|הרשקו|לניר|ששון|בראל|כפיר נוב|מילפלדר|פלג|שמחייב|ברקוביץ|וקסלר|גושן|שמש זכתה")
OLY_BAD_RE = re.compile(r"נהרג|נרצח|רצח|(?<!\w)מתה?(?!\w)|הלך לעולמו|לעולמו|פורש|פרישה|סמים|הורחק|הושע|אכזב|הפסד|פספס|ללא מדליה|תוכן גולשים|נגד |חשד|תקיפה|נאצי|היטלר|פוקר|הפלה|משבר|כדורגל|פתטי|נפצע|קשר השתיקה|חתם ב|שגריר|רודפים|השתגעה|הודח")


def is_olympic(title, summary):
    text = title + " " + summary
    return bool(WIN_RE.search(title) and SPORTS_RE.search(text) and ISRAEL_RE.search(text) and not OLY_BAD_RE.search(title))


# כתבה "אפורה": אין בה משהו רע, אבל היא גם לא חדשה טובה. נבדק רק בכותרת
GREY_RE = re.compile(r"משרות|(?<!\w)במבחן(?!\w)|המלצות|טרייד|נפגעות|מחלוקת|(?<!\w)כשל(?!\w)|ולא בזבל|סוף עידן|בלי טקס|גילח|קריב|על הכוונת|שהשאירה לנו טעם")
CAT_GREY_RE = {
    # הרכבים, תיקו, חוזים וחילופי דברים. ניצחונות, שיאים והישגים נשארים
    "ספורט": re.compile(r"הרכב|תיקו|ללא ניצחון|0:0|בתחתית|הקו האדום|חוזה|פיצוי|השינויים של|תגובה ראשונה|ערב \S+ רע|מענקי|לקראת|לפני המשחק|בסימן שאלה|יחמיץ|כשיר"),
    # הופעות וקליפים ישנים שעולים שוב
    "מוזיקה": re.compile(r"(?<!\d)(?:19\d\d|20[01]\d|202[0-5])(?!\d)|הדרישה|מחפשים שיר"),
}
TECH_RE = re.compile(r"ישראל|כחול.לבן|בחינם|לבעלי מוגבלו|נגישות|מציל|להציל|הציל")   # בטכנולוגיה: קשר לישראל או תועלת לאנשים, ולא פרסום של מוצר
GADGET_RE = re.compile(r"הגיע(?:ה)? לישראל|ישיר בישראל|סמארטפון|מסך |טסלה|מטא |מיוז")


def is_grey(title, summary, cat):
    if GREY_RE.search(title) or (cat in CAT_GREY_RE and CAT_GREY_RE[cat].search(title)):
        return True
    return cat == "טכנולוגיה" and (not TECH_RE.search(title + " " + summary) or bool(GADGET_RE.search(title)))


CAT_RE = [(name, matcher(words.split())) for name, words in CATS]


INNOCENT_RE = re.compile(r"(?<!\w)(?:" + "|".join(INNOCENT) + r")(?!\w)")
SPORT_OK_RE = matcher(SPORT_OK)
CAT_GOOD_RE = {c: matcher(w.split()) for c, w in CAT_GOOD.items()}
CAT_BAD_RE = {c: matcher(w.split()) for c, w in CAT_BAD.items()}


def is_good(title, summary="", cat=None, trusted=False):
    title, summary = INNOCENT_RE.sub(" ", title), INNOCENT_RE.sub(" ", summary)
    if cat == "ספורט":
        summary = SPORT_OK_RE.sub(" ", summary)
    if BAD_RE.search(title) or BAD_RE.search(summary) or BAD_TITLE_RE.search(title):
        return False
    if cat in CAT_BAD_RE and CAT_BAD_RE[cat].search(title):
        return False
    if trusted or (cat in CAT_GOOD_RE and CAT_GOOD_RE[cat].search(title)):
        return True
    # בספורט המילה הטובה צריכה להיות בכותרת, אחרת נכנסות גם ידיעות אפורות
    return bool(GOOD_RE.search(title) or (cat != "ספורט" and STRONG_RE.search(summary)))


def category(text):
    return next((name for name, rx in CAT_RE if rx.search(text)), "קהילה")


def get(url, limit=5_000_000):
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 (compatible; HappyNewsIL/1.0)"})
    with urllib.request.urlopen(req, timeout=25) as r:
        return r.read(limit)


def clean(text):
    text = re.sub(r"<[^>]+>", " ", html.unescape(text or ""))
    return re.sub(r"\s+", " ", html.unescape(text)).strip()


def shorten(text, n=600):
    text = re.sub(r"\s*הפוסט .{3,250} הופיע לראשונה ב.*$", "", text)   # חתימה אוטומטית של JDN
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


def big(url):
    """מעדיף גרסה גדולה וחדה של התמונה."""
    return url.replace("http://", "https://", 1).replace("h_438,w_778", "h_675,w_1200")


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
    oldest = datetime.now(IL) - timedelta(days=LONG_AGE_DAYS.get(fixed, LONG_AGE_DAYS.get(source, MAX_AGE_DAYS)))
    for item in ET.fromstring(get(url)).iter("item"):
        title = clean(item.findtext("title"))
        if title.startswith('"') and title.endswith('"') and title.count('"') == 2:
            title = title[1:-1]
        link = (item.findtext("link") or "").strip()
        raw = item.findtext("description") or ""
        body = item.findtext("{http://purl.org/rss/1.0/modules/content/}encoded") or ""
        summary = clean(raw)
        base = fixed
        if source == "הידען" and fixed != ANIMALS:       # אתר מדע שכותב גם על בריאות ועל סביבה
            fixed = "בריאות" if HEALTH_RE.search(title) else "סביבה" if NATURE_RE.search(title) else "מדע"
            trusted = fixed != "בריאות"
        adopt = bool(DOG_RE.search(title) and ADOPT_RE.search(title))
        moment = title.startswith(MOMENT)
        animal = adopt or moment or bool(ANIMAL_RE.search(title)) and base in (None, "סביבה", "מדע", "קהילה", ANIMALS)
        if base == ANIMALS and source == "הידען" and not animal:
            continue        # תוצאות החיפוש כוללות גם כתבות שרק מזכירות חיות
        hero = base in (None, "קהילה", "בריאות", HEROES) and is_hero(title, summary)
        olympic = base in ("ספורט", OLYMPIC) and is_olympic(title, summary)
        topic = ANIMALS if animal else fixed
        if not title or not link.startswith("http"):
            continue
        if base == OLYMPIC and not olympic:
            continue
        if not hero and (base == HEROES or not is_good(title, "" if moment else summary, topic, trusted or adopt or olympic)):
            continue
        try:
            when = parsedate_to_datetime(item.findtext("pubDate"))
            if when.tzinfo is None:
                when = when.replace(tzinfo=IL)
        except Exception:
            when = datetime.now(IL)
        if when < oldest:
            continue
        cat = fixed or category(title + " " + summary)
        if "/culture/music/" in link:
            cat = "מוזיקה"
        elif source == "זווית" and SCIENCE_RE.search(title + " " + summary):
            cat = "מדע"
        if not (hero or animal or olympic) and is_grey(title, summary, cat):
            continue
        if hero:
            cat = HEROES
        elif animal or base == ANIMALS:
            cat = ANIMALS
        elif olympic:
            cat = OLYMPIC
        out.append((when, {
            "date": when.astimezone(IL).date().isoformat(),
            "category": cat,
            "title": title, "summary": shorten(summary), "source": source, "link": link,
            "image": big(feed_image(item, raw + body)),
        }))
    return out


def same_story(n, others):
    """אותו הישג מאתר אחר: רוב המילים בכותרת זהות, והתאריכים קרובים."""
    words = lambda t: set(re.findall(r"\w{3,}", t))
    mine, day = words(n["title"]), datetime.fromisoformat(n["date"])
    for o in others:
        his = words(o["title"])
        if mine and his and abs((day - datetime.fromisoformat(o["date"])).days) <= 3 and len(mine & his) >= .6 * min(len(mine), len(his)):
            return True
    return False


def read_topic(topic):
    """קורא עמוד נושא של ynet ומחזיר הישגים ישראליים."""
    page = get("https://www.ynet.co.il/topics/" + quote(topic)).decode("utf-8", "ignore")
    oldest = datetime.now(IL) - timedelta(days=LONG_AGE_DAYS[OLYMPIC])
    out, slots = [], page.split('class="slotView"')[1:]
    if not slots:
        raise ValueError("מבנה העמוד השתנה")
    for s in slots:
        def part(rx):
            m = re.search(rx, s, re.S)
            return clean(m.group(1)) if m else ""
        title, summary = part(r'class="slotTitle"[^>]*>(.*?)</div>'), part(r'class="slotSubTitle"[^>]*>(.*?)</div>')
        link, image = part(r'href="(https://www\.ynet\.co\.il/[^"#]+)'), part(r'<img src="([^"]+)"')
        try:
            when = datetime.strptime(part(r'class="dateView">(.*?)<'), "%d.%m.%y").replace(tzinfo=IL, hour=12)
        except ValueError:
            continue
        if title and link and when >= oldest and is_olympic(title, summary):
            out.append((when, {"date": when.date().isoformat(), "category": OLYMPIC, "title": title,
                               "summary": shorten(summary), "source": "ynet ספורט", "link": link, "image": big(image)}))
    return out


def read_sport1():
    """ספורט1, ענפים נוספים: בעמוד יש כותרות, ואת התאריך והתמונה לוקחים מהכתבה עצמה."""
    page = get("https://sport1.maariv.co.il/other-industries/").decode("utf-8", "ignore")
    oldest = datetime.now(IL) - timedelta(days=LONG_AGE_DAYS[OLYMPIC])
    out, links = [], list(dict.fromkeys(re.findall(r'href="(https://sport1\.maariv\.co\.il/other-industries/article/\d+/)"', page)))
    if not links:
        raise ValueError("מבנה העמוד השתנה")
    for link in links[:25]:
        art = get(link).decode("utf-8", "ignore")
        def meta(name):
            m = re.search(r'<meta[^>]+property="' + name + r'"[^>]+content="([^"]*)"', art)
            return clean(m.group(1)) if m else ""
        title, summary, when = meta("og:title").split(" | ספורט")[0], meta("og:description"), meta("article:published_time")
        if not when or not is_olympic(title, summary):
            continue
        when = datetime.fromisoformat(when.replace("Z", "+00:00"))
        if when >= oldest:
            out.append((when, {"date": when.astimezone(IL).date().isoformat(), "category": OLYMPIC, "title": title,
                               "summary": shorten(summary), "source": "ספורט1", "link": link, "image": big(meta("og:image"))}))
    return out


def main():
    # כבוי מ-31.12.2026: אסור להעתיק לאתר כותרות, תקצירים או תמונות מאתרים אחרים.
    # כתבה חדשה נכנסת ל-news.json רק אחרי שנוסחה במילים שלנו, עם איור מ-art.py.
    raise SystemExit("העדכון האוטומטי כבוי: כל כתבה נכתבת במילים שלנו")
    data = json.loads(FILE.read_text("utf-8")) if FILE.exists() else {"items": []}
    known = {n["link"] for n in data["items"]} | {n["title"] for n in data["items"]}
    jobs = [(f[0], read_feed, f) for f in FEEDS] + [(f"ynet {t}", read_topic, (t,)) for t in TOPICS] + [("ספורט1", read_sport1, ())]
    found, working = [], 0
    with ThreadPoolExecutor(4) as pool:     # ארבעה מקורות במקביל
        for name, task in [(name, pool.submit(f, *args)) for name, f, args in jobs]:
            try:
                got = task.result()
                working += 1
                print(f"{name}: {len(got)} כתבות מתאימות")
                found += got
            except Exception as e:      # מקור אחד שנפל לא עוצר את השאר
                print(f"{name}: לא נקרא ({e})")
    if not working:
        raise SystemExit("אף מקור לא נקרא, news.json לא השתנה")

    fresh, per_cat = [], Counter()
    for _, n in sorted(found, key=lambda x: x[0], reverse=True):
        if n["link"] in known or n["title"] in known or per_cat[n["category"]] >= MAX_PER_CATEGORY:
            continue
        if n["category"] == OLYMPIC and same_story(n, [o for o in data["items"] + fresh if o["category"] == OLYMPIC]):
            continue
        per_cat[n["category"]] += 1
        known |= {n["link"], n["title"]}
        n["image"] = n["image"] or big(page_image(n["link"]))
        fresh.append(n)
        if len(fresh) == MAX_NEW:
            break

    if not fresh:      # אין חדש: לא משנים את הקובץ, וכך האתר לא נבנה מחדש לחינם
        print("לא נמצאו כתבות חדשות")
        return

    data["items"] = sorted(fresh + data["items"], key=lambda n: n["date"], reverse=True)
    data["updated"] = datetime.now(timezone.utc).isoformat(timespec="seconds")
    FILE.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", "utf-8")
    print(f"נוספו {len(fresh)} כתבות. סך הכול בארכיון: {len(data['items'])}")


if __name__ == "__main__":
    main()
