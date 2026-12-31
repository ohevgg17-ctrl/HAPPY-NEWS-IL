// לייקים לכתבות, בלי הרשמה. המספרים שמורים ב-Firebase במסמך אחד (counts/likes), כך שכל כניסה לאתר קוראת אותו פעם אחת.
// הדפדפן זוכר מה סומן, ולכן כל מכשיר נותן לייק אחד לכתבה. אם המספרים לא נטענים, הכפתורים לא מופיעים.
(() => {
  const DOCS = "projects/happy-news-il/databases/(default)/documents", KEY = "?key=AIzaSyA-mJR0C3pj1ZPGEVb0bT-1sW4EP3GTP3E";
  const API = "https://firestore.googleapis.com/v1/" + DOCS, NAME = DOCS + "/counts/likes";
  let count = {}, on = false, mine = new Set();
  try { mine = new Set(JSON.parse(localStorage.getItem("likes") || "[]")); } catch {}
  const all = () => document.querySelectorAll("[data-like]");

  function paint(b){
    const id = b.dataset.like, n = Math.max(count[id] || 0, mine.has(id) ? 1 : 0), text = n ? n.toLocaleString("he-IL") : "";
    b.hidden = !on;
    b.classList.toggle("liked", mine.has(id));
    b.setAttribute("aria-pressed", mine.has(id));
    b.setAttribute("aria-label", "לייק: " + b.dataset.title + (n ? ". " + (n === 1 ? "לייק אחד" : text + " לייקים") : ""));
    b.title = mine.has(id) ? "ביטול הלייק" : "לייק";
    b.querySelector("span").textContent = b.dataset.long ? "אהבתי" + (n ? " · " + text : "") : text;
  }
  function mark(id, add){
    add ? mine.add(id) : mine.delete(id);
    count[id] = Math.max(0, (count[id] || 0) + (add ? 1 : -1));
    try { localStorage.setItem("likes", JSON.stringify([...mine])); } catch {}
    all().forEach(b => b.dataset.like === id && paint(b));
  }
  const busy = new Set();
  async function toggle(id, title){
    if (busy.has(id)) return;
    busy.add(id);
    const add = !mine.has(id);
    mark(id, add);
    try {
      const r = await fetch(API + ":commit" + KEY, {method: "POST", body: JSON.stringify({writes: [{
        update: {name: NAME, fields: {last: {stringValue: id}}}, updateMask: {fieldPaths: ["last"]},
        updateTransforms: [{fieldPath: "n.`" + id + "`", increment: {integerValue: add ? "1" : "-1"}}]}]})});
      if (!r.ok) throw r.status;
      if (add) stat("לייק/" + id, "לייק: " + title, true);
    } catch (e) {
      mark(id, !add);
      alert("הלייק לא נשמר. נסו שוב בעוד רגע.");
    }
    busy.delete(id);
  }
  window.likeButton = (id, title, long) => {
    const b = document.createElement("button");
    b.type = "button"; b.className = "like"; b.dataset.like = id; b.dataset.title = title;
    if (long) b.dataset.long = 1;
    b.append(document.createElement("span"));
    b.onclick = () => toggle(id, title);
    paint(b);
    return b;
  };
  document.head.insertAdjacentHTML("beforeend", `<style>
.like[hidden]{display:none!important}
.like,.mini button.like:not(.rm){--h:url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 24 24' fill='none' stroke='black' stroke-width='2' stroke-linejoin='round'%3E%3Cpath d='M12 20.5S3.5 15.4 3.5 9.2A4.7 4.7 0 0 1 12 6.4a4.7 4.7 0 0 1 8.5 2.8c0 6.2-8.5 11.3-8.5 11.3z'/%3E%3C/svg%3E");display:inline-flex;align-items:center;justify-content:center;gap:6px;cursor:pointer}
.like::before,.mini button.like:not(.rm)::before{content:"";flex:none;width:19px;height:19px;background:currentColor;-webkit-mask:var(--h) center/contain no-repeat;mask:var(--h) center/contain no-repeat}
.like.liked,.mini button.like.liked:not(.rm){--h:url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 24 24' stroke='black' stroke-width='2' stroke-linejoin='round'%3E%3Cpath d='M12 20.5S3.5 15.4 3.5 9.2A4.7 4.7 0 0 1 12 6.4a4.7 4.7 0 0 1 8.5 2.8c0 6.2-8.5 11.3-8.5 11.3z'/%3E%3C/svg%3E")}
.mini button.like:not(.rm){width:auto;min-width:34px;padding:0 8px;border-radius:17px;font-size:.95rem;font-weight:700;line-height:1}
.mini .like span:empty{display:none}
.mini button.like.liked:not(.rm),.acts .like.liked,.end .like.liked{color:#b71c3c;background:#fdecef;border-color:#f3b8c3}
.end .like{padding:12px 20px;border:1px solid #b71c3c;border-radius:8px;background:#fff;color:#b71c3c;font:inherit;font-weight:700}
.end .like:focus-visible{outline:3px solid #1273c4;outline-offset:3px}
@media(prefers-reduced-motion:no-preference){.liked::before{animation:like .35s ease-out}@keyframes like{40%{transform:scale(1.35)}}}
</style>`);
  // בכתבות המקוריות שלנו הכפתור נוסף לשורת הכפתורים שבסוף הכתבה
  const end = document.querySelector("article .end, main .end"), url = document.querySelector('link[rel="canonical"]')?.href;
  if (end && url) {
    let h = 5381;
    for (const c of url) h = (h * 33 ^ c.charCodeAt(0)) >>> 0;
    end.prepend(likeButton(h.toString(36), document.querySelector("h1").textContent, true));
  }
  fetch(API + "/counts/likes" + KEY).then(async r => {
    if (!r.ok && r.status !== 404) return;
    const n = r.ok ? (await r.json()).fields?.n?.mapValue?.fields || {} : {};
    for (const k in n) count[k] = +n[k].integerValue || 0;
    on = true;
    all().forEach(paint);
  }).catch(() => {});
})();
