// הפרסומת להצגה "השתקפויות". מועד שעבר יורד לבד, ואחרי המועד האחרון הפרסומת נעלמת.
const SHOW = {
  link: "https://www.tmu-na.org.il/?CategoryID=220&ArticleID=6321",
  dates: ["2027-01-05T19:30", "2027-02-26T20:00"],
};
function showBox(){
  // השעה בישראל, באותה צורה של המועדים למעלה
  const now = new Date().toLocaleString("sv-SE", {timeZone:"Asia/Jerusalem"}).replace(" ", "T").slice(0, 16);
  const next = SHOW.dates.filter(d => d > now);
  if (!next.length) return "";
  if (!document.getElementById("show-css")) document.head.insertAdjacentHTML("beforeend", `<style id="show-css">
.stage{position:relative;overflow:hidden;display:grid;grid-template-columns:1fr 1.05fr;gap:20px 48px;align-items:center;margin-block:48px 0;padding:46px 48px 40px;border-radius:10px;color:#f7ecdc;
  background:radial-gradient(60% 90% at 76% 0,#6d2338 0,#0000 72%),#1c0f1a;font-family:Assistant,Arial,sans-serif;font-size:1.125rem;line-height:1.6}
.stage .tag{position:absolute;top:12px;inset-inline-start:16px;font-size:.95rem;color:#e4cfc0}
.stage h2{margin:0;max-width:none;font:900 clamp(2.9rem,6.6vw,5.2rem)/1 "Frank Ruhl Libre",David,serif;color:#ffd98a;text-align:center}
.stage h2 span{display:block;margin-top:.02em;transform:scaleY(-1);-webkit-mask:linear-gradient(#0000 25%,#0008);mask:linear-gradient(#0000 25%,#0008);user-select:none}
.stage p{margin:0 0 10px}.stage .who{color:#e4cfc0;font-size:1.0625rem}
.stage ul{list-style:none;display:flex;flex-wrap:wrap;gap:10px;margin:16px 0;padding:0}
.stage li{padding:8px 16px;border:1px solid #a8707c;border-radius:6px;line-height:1.35}.stage li b{display:block;font-size:1.2rem;color:#fff}
.stage a{display:inline-block;margin-top:6px;padding:12px 24px;border-radius:8px;background:#ffd98a;color:#1c0f1a;font-weight:700;text-decoration:none}
.stage a:hover{background:#fff}.stage a:focus-visible{outline:3px solid #fff;outline-offset:3px}
article .stage{grid-template-columns:1fr;padding:46px 26px 32px}
@media(max-width:760px){.stage{grid-template-columns:1fr;padding:46px 22px 30px}}
</style>`);
  const box = document.createElement("aside");
  box.className = "stage";
  box.setAttribute("aria-label", "פרסומת להצגה השתקפויות");
  const li = next.map(d => { const t = new Date(d); return `<li><b>${t.toLocaleDateString("he-IL", {day:"numeric", month:"long"})}</b>${t.toLocaleDateString("he-IL", {weekday:"long"})}, ${d.slice(11)}</li>`; }).join("");
  box.innerHTML = `<span class="tag">פרסומת</span>
<h2>השתקפויות<span aria-hidden="true">השתקפויות</span></h2>
<div><p>זוג במשבר, במאי שמנסה לביים את החיים שלו, ותיאטרון בתוך תיאטרון. מחזה מצחיק ושנון על אהבה, על ישראל ועל מה שקורה בחדר החזרות.</p>
<p class="who">מאת ובבימוי: דליה שימקו. עם אייל שכטר, תומר גלרון, יולי מובצ'ן ודליה שימקו.</p>
<ul>${li}</ul>
<p class="who">תיאטרון תמונע, שונצינו 8, תל אביב. 70&nbsp;דקות, 80&nbsp;₪.</p>
<a href="${SHOW.link}" target="_blank" rel="noopener">לפרטים ולכרטיסים</a></div>`;
  box.querySelector("a").addEventListener("click", () => stat("פרסומת/השתקפויות", "פרסומת: השתקפויות", true));
  return box;
}
