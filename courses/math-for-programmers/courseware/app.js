"use strict";
const courseId = document.body.dataset.course || "math-for-programmers";
const courseCount = Number(document.body.dataset.courseCount || "18");
const storageKey = courseId === "math-for-programmers" ? "sre-math-studio-completed-v1" : "sre-learning-"+courseId+"-completed-v1";
const readProgress = () => {
  try {
    const parsed = JSON.parse(localStorage.getItem(storageKey) || "[]");
    return new Set(Array.isArray(parsed) ? parsed.filter(n => Number.isInteger(n) && n >= 1 && n <= courseCount) : []);
  } catch { return new Set(); }
};
const progress = readProgress();
const fill = document.querySelector("#progress-fill");
if (fill) {
  fill.style.width = (progress.size / courseCount * 100) + "%";
  document.querySelector(".progress-track").setAttribute("aria-valuenow", String(progress.size));
  document.querySelector("#progress-text").textContent = progress.size + " / " + courseCount + " 已完成";
  document.querySelectorAll("[data-progress]").forEach(el => {
    if (progress.has(Number(el.dataset.progress))) {
      el.textContent = "已完成";
      el.classList.add("done");
    }
  });
}
const lesson = Number(document.body.dataset.lesson);
const complete = document.querySelector("#complete");
if (complete) {
  function updateComplete() {
    const done = progress.has(lesson);
    complete.setAttribute("aria-pressed", String(done));
    complete.textContent = done ? "✓ 已完成（点击取消）" : "标记本课完成";
  }
  updateComplete();
  complete.addEventListener("click", () => {
    if (progress.has(lesson)) progress.delete(lesson); else progress.add(lesson);
    try { localStorage.setItem(storageKey, JSON.stringify([...progress])); }
    catch { /* Session-only when storage is disabled. */ }
    updateComplete();
  });
}
const slides = [...document.querySelectorAll("[data-slide]")];
const toggle = document.querySelector("#presentation");
if (toggle && slides.length) {
  const controls = document.querySelector("#slide-controls");
  const count = document.querySelector("#slide-count");
  const prev = document.querySelector("#prev-slide");
  const next = document.querySelector("#next-slide");
  let presenting = false;
  let index = 0;
  const hashIndex = () => {
    const match = location.hash.match(/^#section-(\d+)$/);
    return match ? Math.min(slides.length - 1, Math.max(0, Number(match[1]) - 1)) : 0;
  };
  function show(n, moveFocus = false) {
    index = Math.max(0, Math.min(slides.length - 1, n));
    slides.forEach((slide, i) => { slide.hidden = presenting && i !== index; });
    count.textContent = (index + 1) + " / " + slides.length;
    prev.disabled = index === 0;
    next.disabled = index === slides.length - 1;
    document.querySelectorAll("[data-slide-link]").forEach((link, i) => {
      if (i === index && presenting) link.setAttribute("aria-current", "true");
      else link.removeAttribute("aria-current");
    });
    if (presenting) {
      history.replaceState(null, "", "#section-" + (index + 1));
      if (moveFocus) slides[index].querySelector("h2").focus({preventScroll: true});
      slides[index].scrollIntoView({block: "start"});
    }
  }
  function setMode(on) {
    presenting = on;
    document.body.classList.toggle("presenting", on);
    toggle.setAttribute("aria-pressed", String(on));
    toggle.textContent = on ? "退出讲课模式" : "进入讲课模式";
    controls.hidden = !on;
    show(on ? hashIndex() : index, on);
    if (!on) {
      toggle.focus({preventScroll: true});
      slides[index].scrollIntoView({block: "start"});
    }
  }
  toggle.addEventListener("click", () => setMode(!presenting));
  prev.addEventListener("click", () => show(index - 1, true));
  next.addEventListener("click", () => show(index + 1, true));
  document.addEventListener("keydown", event => {
    if (!presenting || event.altKey || event.ctrlKey || event.metaKey || ["INPUT","TEXTAREA","SELECT"].includes(event.target.tagName)) return;
    if (event.key === "Escape") { event.preventDefault(); setMode(false); }
    if (event.key === "ArrowRight") { event.preventDefault(); show(index + 1, true); }
    if (event.key === "ArrowLeft") { event.preventDefault(); show(index - 1, true); }
  });
  window.addEventListener("hashchange", () => { if (presenting) show(hashIndex()); });
  show(hashIndex());
}
document.querySelectorAll("[data-copy]").forEach(button => {
  const original = button.textContent;
  button.addEventListener("click", async () => {
    const code = button.closest(".code-cell").querySelector("pre code").textContent;
    try {
      if (!navigator.clipboard) throw new Error("Clipboard unavailable");
      await navigator.clipboard.writeText(code);
      button.textContent = "已复制";
    } catch {
      const range = document.createRange();
      range.selectNodeContents(button.closest(".code-cell").querySelector("pre code"));
      const selected = window.getSelection();
      if (selected) { selected.removeAllRanges(); selected.addRange(range); }
      button.textContent = "已选中，请手动复制";
    }
    setTimeout(() => { button.textContent = original; }, 2000);
  });
});
