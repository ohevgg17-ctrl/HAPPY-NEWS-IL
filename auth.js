// התחברות עם Google דרך Firebase. ההגדרות כאן ציבוריות ונועדו להופיע באתר.
import { initializeApp } from "https://www.gstatic.com/firebasejs/13.5.1/firebase-app.js";
import { getAuth, GoogleAuthProvider, onAuthStateChanged, signInWithPopup, signOut }
  from "https://www.gstatic.com/firebasejs/13.5.1/firebase-auth.js";

import { getFirestore, doc, getDoc, setDoc, arrayUnion, arrayRemove }
  from "https://www.gstatic.com/firebasejs/13.5.1/firebase-firestore-lite.js";

const app = initializeApp({
  apiKey: "AIzaSyA-mJR0C3pj1ZPGEVb0bT-1sW4EP3GTP3E",
  authDomain: "happy-news-il.firebaseapp.com",
  projectId: "happy-news-il",
  storageBucket: "happy-news-il.firebasestorage.app",
  messagingSenderId: "342841937469",
  appId: "1:342841937469:web:eb9148f12d6ee90bd6e454"
});

const auth = getAuth(app);
auth.languageCode = "he";
const button = document.getElementById("login");
const who = document.getElementById("who");

const db = getFirestore(app);

// לכל משתמש יש מסמך אחד עם רשימת הכתבות ששמר. mine ו-refreshMine מוגדרים ב-index.html
const myDoc = () => doc(db, "users", auth.currentUser.uid);
let ready = Promise.resolve();

onAuthStateChanged(auth, user => {
  who.textContent = user ? "שלום, " + (user.displayName || "").split(" ")[0] : "";
  button.textContent = user ? "התנתקות" : "כניסה / הרשמה";
  button.hidden = false;
  mine.user = !!user;
  mine.ids = new Set();
  refreshMine();
  if (user) ready = getDoc(myDoc()).then(d => {
    if (auth.currentUser?.uid !== user.uid) return;
    mine.ids = new Set(d.data()?.saved || []);
    refreshMine();
  }).catch(e => console.warn("רשימת השמורות לא נטענה", e));
});

async function login(){
  try {
    await signInWithPopup(auth, new GoogleAuthProvider());
    return true;
  } catch (e) {
    if (["auth/popup-closed-by-user", "auth/cancelled-popup-request"].includes(e.code)) return false;
    const why = {
      "auth/popup-blocked": "הדפדפן חסם את חלון ההתחברות. אשרו חלונות קופצים ונסו שוב.",
      "auth/unauthorized-domain": "כתובת האתר עדיין לא אושרה ב-Firebase.",
      "auth/operation-not-allowed": "הכניסה עם Google עדיין לא הופעלה ב-Firebase.",
      "auth/configuration-not-found": "הכניסה עם Google עדיין לא הופעלה ב-Firebase."
    }[e.code] || "ההתחברות לא הצליחה. נסו שוב.";
    alert(why + "\n(" + e.code + ")");
    return false;
  }
}

button.addEventListener("click", () => auth.currentUser ? signOut(auth) : login());

// שמירה או הסרה של כתבה. מי שלא מחובר מתחבר קודם
mine.toggle = async id => {
  const wasOut = !auth.currentUser;
  if (wasOut && !(await login())) return;
  await ready;
  const add = wasOut || !mine.ids.has(id);
  const mark = on => { on ? mine.ids.add(id) : mine.ids.delete(id); refreshMine(); };
  mark(add);
  try {
    await setDoc(myDoc(), {saved: add ? arrayUnion(id) : arrayRemove(id)}, {merge: true});
  } catch (e) {
    mark(!add);
    alert("השינוי לא נשמר. נסו שוב מאוחר יותר.\n(" + e.code + ")");
  }
};
