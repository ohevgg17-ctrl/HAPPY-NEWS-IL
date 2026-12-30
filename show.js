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
  background:#1c0f1a;font-family:Assistant,Arial,sans-serif;font-size:1.125rem;line-height:1.6}
.stage .tag{position:absolute;top:14px;inset-inline-start:16px;font-size:.95rem;color:#e4cfc0}
.stage h2{margin:0;max-width:none;font:900 clamp(2.9rem,6.6vw,5.2rem)/1 "Frank Ruhl Libre",David,serif;color:#ffd98a;text-align:center}
.stage .water{display:block;position:relative;height:1em;margin-top:.02em;transform:scaleY(-1);-webkit-mask:linear-gradient(#0000 12%,#000b);mask:linear-gradient(#0000 12%,#000b);user-select:none}
.stage .water i{position:absolute;inset:0;font-style:normal;animation:ripple 1.9s ease-in-out infinite alternate}
@keyframes ripple{from{transform:translateX(calc(var(--a)*-1))}to{transform:translateX(var(--a))}}
.stage::before{content:"";position:absolute;inset:-60% -10%;background:radial-gradient(26% 44% at 50% 38%,#b23a57b3,#0000 100%);animation:light 9s ease-in-out infinite alternate}
@keyframes light{from{transform:translateX(38%) rotate(-7deg)}to{transform:translateX(-30%) rotate(9deg)}}
.stage>*{position:relative}
.stage .stop{position:absolute;top:8px;inset-inline-end:12px;padding:6px 10px;border:0;border-radius:6px;background:none;color:#e4cfc0;font:inherit;font-size:.95rem;cursor:pointer}
.stage .stop:hover{color:#fff;text-decoration:underline}.stage .stop:focus-visible{outline:3px solid #fff}
.stage.still::before,.stage.still .water i,.stage.away::before,.stage.away .water i{animation-play-state:paused}
@media(prefers-reduced-motion:reduce){.stage::before,.stage .water i{animation:none}.stage .stop{display:none}}
.stage p{margin:0 0 10px}.stage .who{color:#e4cfc0;font-size:1.0625rem}
.stage ul{list-style:none;display:flex;flex-wrap:wrap;gap:10px;margin:16px 0;padding:0}
.stage li{padding:8px 16px;border:1px solid #a8707c;border-radius:6px;line-height:1.35}.stage li b{display:block;font-size:1.2rem;color:#fff}
.stage a{display:inline-block;margin-top:6px;padding:12px 24px;border-radius:8px;background:#ffd98a;color:#1c0f1a;font-weight:700;text-decoration:none}
.stage a:hover{background:#fff}.stage a:focus-visible{outline:3px solid #fff;outline-offset:3px}
@media(max-width:760px){.stage{grid-template-columns:1fr;padding:46px 22px 30px}}
</style>`);
  const box = document.createElement("aside");
  box.className = "stage";
  box.setAttribute("aria-label", "פרסומת להצגה השתקפויות");
  const li = next.map(d => { const t = new Date(d); return `<li><b>${t.toLocaleDateString("he-IL", {day:"numeric", month:"long"})}</b>${t.toLocaleDateString("he-IL", {weekday:"long"})}, ${d.slice(11)}</li>`; }).join("");
  // ההשתקפות חתוכה לפסים, וכל פס זז קצת אחרי הקודם, כמו אדוות במים
  const N = 24;
  const water = Array.from({length: N}, (_, i) => `<i style="clip-path:inset(${i / N * 100}% -20% ${100 - (i + 1.15) / N * 100}% -20%);--a:${(.012 + (1 - i / N) * .06).toFixed(3)}em;animation-delay:${(i * -.23).toFixed(2)}s">השתקפויות</i>`).join("");
  box.innerHTML = `<span class="tag">פרסומת</span>
<button class="stop" type="button">עצירת התנועה</button>
<h2>השתקפויות<span class="water" aria-hidden="true">${water}</span></h2>
<div><p>זוג במשבר, במאי שמנסה לביים את החיים שלו, ותיאטרון בתוך תיאטרון. מחזה מצחיק ושנון על אהבה, על ישראל ועל מה שקורה בחדר החזרות.</p>
<p class="who">מאת ובבימוי: דליה שימקו. עם אייל שכטר, תומר גלרון, יולי מובצ'ן ודליה שימקו.</p>
<ul>${li}</ul>
<p class="who">תיאטרון תמונע, שונצינו 8, תל אביב. 70&nbsp;דקות, 80&nbsp;₪.</p>
<a href="${SHOW.link}" target="_blank" rel="noopener">לפרטים ולכרטיסים</a></div>`;
  box.querySelector("a").addEventListener("click", () => stat("פרסומת/השתקפויות", "פרסומת: השתקפויות", true));
  const stop = box.querySelector(".stop");
  stop.onclick = () => { stop.textContent = box.classList.toggle("still") ? "הפעלת התנועה" : "עצירת התנועה"; };
  // לא מנפישים כשהפרסומת מחוץ למסך
  new IntersectionObserver(([e]) => box.classList.toggle("away", !e.isIntersecting)).observe(box);
  return box;
}
