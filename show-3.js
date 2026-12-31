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
  background:#1c0f1a;font-family:Heebo,Arial,sans-serif;font-size:1.125rem;line-height:1.6}
.stage .tag{position:absolute;top:14px;inset-inline-start:16px;font-size:.95rem;color:#e4cfc0}
.stage h2{margin:0;max-width:none;font:900 clamp(2.5rem,5.4vw,4.3rem)/1.05 Heebo,Arial,sans-serif;color:#ffd98a;text-align:center}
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
.stage h2{align-self:end}.stage .info{grid-column:2;grid-row:1/3}
.stage .pics{align-self:start;display:flex;flex-wrap:wrap;gap:8px}
.stage .pics img{display:block;flex:1.32 1 0;min-width:0;width:0;height:auto;aspect-ratio:460/348;object-fit:cover;border-radius:6px}
.stage .pics img:nth-of-type(3){flex-grow:.725;aspect-ratio:252/348}
.stage .pics small{flex:1 0 100%;font-size:.875rem;color:#cdb6a8}
.stage p{margin:0 0 10px}.stage .who{color:#e4cfc0;font-size:1.0625rem}
.stage ul{list-style:none;display:flex;flex-wrap:wrap;gap:10px;margin:16px 0;padding:0}
.stage li{padding:8px 16px;border:1px solid #a8707c;border-radius:6px;line-height:1.35}.stage li b{display:block;font-size:1.2rem;color:#fff}
.stage a{display:inline-block;margin-top:6px;padding:12px 24px;border-radius:8px;background:#ffd98a;color:#1c0f1a;font-weight:700;text-decoration:none}
.stage a:hover{background:#fff}.stage a:focus-visible{outline:3px solid #fff;outline-offset:3px}
@media(max-width:760px){.stage{grid-template-columns:1fr;padding:46px 22px 30px}.stage .info{grid-column:1;grid-row:auto}}
.stage.tall{grid-template-columns:1fr;gap:16px;margin:0;padding:48px 20px 24px;font-size:1rem;line-height:1.5}
.stage.tall h2{font-size:2.5rem}.stage.tall .info{grid-column:1;grid-row:auto}
.stage.tall .pics img:not(:first-child){display:none}
.stage.tall .who{font-size:.95rem}.stage.tall ul{margin:12px 0;gap:8px}.stage.tall li{padding:6px 8px;font-size:.95rem;flex:1}.stage.tall li b{font-size:.9375rem;white-space:nowrap}
.stage.tall a{display:block;text-align:center;padding:11px 12px}
.stage.tall .stop{font-size:.875rem;top:10px;inset-inline-end:8px}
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
<div class="pics"><img src="show-photos/1.jpg" width="460" height="348" alt="שחקן ושחקנית כורעים זה מול זה על הבמה"><img src="show-photos/2.jpg" width="460" height="348" alt="שחקנית בחליפה לבנה מרימה יד על הבמה"><img src="show-photos/3.jpg" width="252" height="348" alt="ארבעת השחקנים שוכבים על הרצפה, ראש אל ראש"><small>צילומים: דוד קפלן, שחר הילה מרוז</small></div>
<div class="info"><p>זוג במשבר, במאי שמנסה לביים את החיים שלו, ותיאטרון בתוך תיאטרון. מחזה מצחיק ושנון על אהבה, על ישראל ועל מה שקורה בחדר החזרות.</p>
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
// הפרסומת לאורך, קבועה בצד שמאל של דף הבית והמדורים. במסך צר אין לה מקום, ושם נשארת זו שבתוך העמוד
function showSide(){
  const box = showBox();
  if (!box) return;
  box.classList.add("tall");
  const side = document.createElement("div");
  side.className = "side"; side.append(box);
  const main = document.getElementById("main");
  main.classList.add("with-side"); main.append(side);
}
// אותה פרסומת בגדול, מיד כשנכנסים לדף הבית. פעם אחת ביום לכל מבקר, ונסגרת ב-X, ב-Esc או בלחיצה מחוץ לה
function showPopup(){
  const today = new Date().toLocaleDateString("en-CA");
  try { if (localStorage.getItem("show-seen") === today) return; } catch { return; }
  const box = showBox();
  if (!box || document.querySelector("dialog[open]")) return;
  document.head.insertAdjacentHTML("beforeend", `<style>
#show{width:min(1000px,calc(100% - 24px));max-height:calc(100dvh - 24px);background:#1c0f1a;border-radius:12px;overflow:auto;box-shadow:0 0 0 2px #ffd98a,0 30px 90px #000c}
#show::backdrop{background:#0b0610d9;animation:dim .4s}
#show[open]{animation:pop .55s cubic-bezier(.16,1,.3,1)}
@keyframes dim{from{opacity:0}}@keyframes pop{from{opacity:0;transform:scale(.72) translateY(60px)}}
#show .stage{margin:0;border-radius:0;padding:76px 48px 48px;min-height:min(560px,calc(100dvh - 24px))}
#show .stage h2{font-size:clamp(3.2rem,8vw,6rem)}
#show .stage .tag{top:22px}
#show .stage .stop{top:18px;inset-inline-end:78px}
#show .top{position:sticky;top:0;z-index:2;height:0}
#show .x{position:absolute;top:12px;inset-inline-end:12px;width:52px;height:52px;border:0;border-radius:50%;background:#ffd98a;color:#1c0f1a;cursor:pointer;display:grid;place-items:center}
#show .x svg{width:26px;height:26px;stroke:currentColor;stroke-width:3.2;stroke-linecap:round}
#show .x:hover{background:#fff}#show .x:focus-visible{outline:3px solid #fff;outline-offset:3px}
@media(max-width:760px){#show .stage{padding:72px 22px 28px}#show .stage p{line-height:1.45}}
@media(prefers-reduced-motion:reduce){#show[open],#show::backdrop{animation:none}}
</style>`);
  const win = document.createElement("dialog");
  win.id = "show";
  win.setAttribute("aria-label", "פרסומת להצגה השתקפויות");
  const x = document.createElement("button");
  x.type = "button"; x.className = "x"; x.autofocus = true;
  x.setAttribute("aria-label", "סגירת הפרסומת");
  x.innerHTML = `<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M5 5l14 14M19 5L5 19"/></svg>`;
  x.onclick = () => win.close();
  const top = document.createElement("div");   // נשאר למעלה גם כשגוללים בתוך הפרסומת
  top.className = "top"; top.append(x);
  win.append(top, box);
  win.onclick = e => { if (e.target === win) win.close(); };
  win.onclose = () => { document.body.classList.remove("lock"); win.remove(); };
  document.body.append(win);
  document.body.classList.add("lock");
  win.showModal();
  try { localStorage.setItem("show-seen", today); } catch {}
  stat("פרסומת/השתקפויות קפצה", "פרסומת קופצת: השתקפויות", true);
}
