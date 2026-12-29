// התחברות עם Google דרך Firebase. ההגדרות כאן ציבוריות ונועדו להופיע באתר.
import { initializeApp } from "https://www.gstatic.com/firebasejs/13.5.1/firebase-app.js";
import { getAuth, GoogleAuthProvider, onAuthStateChanged, signInWithPopup, signOut }
  from "https://www.gstatic.com/firebasejs/13.5.1/firebase-auth.js";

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

onAuthStateChanged(auth, user => {
  who.textContent = user ? "שלום, " + (user.displayName || "").split(" ")[0] : "";
  button.textContent = user ? "התנתקות" : "כניסה / הרשמה";
  button.hidden = false;
});

button.addEventListener("click", async () => {
  try {
    if (auth.currentUser) await signOut(auth);
    else await signInWithPopup(auth, new GoogleAuthProvider());
  } catch (e) {
    if (["auth/popup-closed-by-user", "auth/cancelled-popup-request"].includes(e.code)) return;
    const why = {
      "auth/popup-blocked": "הדפדפן חסם את חלון ההתחברות. אשרו חלונות קופצים ונסו שוב.",
      "auth/unauthorized-domain": "כתובת האתר עדיין לא אושרה ב-Firebase.",
      "auth/operation-not-allowed": "הכניסה עם Google עדיין לא הופעלה ב-Firebase.",
      "auth/configuration-not-found": "הכניסה עם Google עדיין לא הופעלה ב-Firebase."
    }[e.code] || "ההתחברות לא הצליחה. נסו שוב.";
    alert(why + "\n(" + e.code + ")");
  }
});
