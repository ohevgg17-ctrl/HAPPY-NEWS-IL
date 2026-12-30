// מדידת מבקרים ב-GoatCounter, בלי עוגיות ובלי פרטים מזהים.
// כאן כותבים את הקוד שבחרתם בהרשמה (החלק שלפני .goatcounter.com). כשהוא ריק, שום דבר לא נמדד
const STATS = "happynewsil";
window.goatcounter = {no_onload: true, no_events: true, endpoint: "https://" + STATS + ".goatcounter.com/count"};
const waiting = [];
// path: מה נספר. event: פעולה (קריאה, שיתוף, שמירה) ולא כניסה לעמוד
function stat(path, title, event = false){
  if (!STATS) return;
  if (goatcounter.count) goatcounter.count({path, title, event});
  else waiting.push([path, title, event]);
}
if (STATS) {
  const s = document.createElement("script");
  s.src = "count.js"; s.async = true;
  s.onload = () => waiting.splice(0).forEach(x => stat(...x));
  document.head.append(s);
}
