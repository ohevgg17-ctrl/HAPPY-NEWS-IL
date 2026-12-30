// כתובת המייל לפניות. משנים אותה רק כאן, והיא מתעדכנת בכל האתר
const CONTACT = "happynewsilsupport@gmail.com";
document.querySelectorAll("[data-mail]").forEach(a => {
  if (!CONTACT) return;
  a.href = "mailto:" + CONTACT + "?subject=" + encodeURIComponent(a.dataset.mail);
});
document.querySelectorAll("[data-address]").forEach(e => e.textContent = CONTACT);
