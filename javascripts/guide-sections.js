(() => {
  if (!/\/(light|two-over-one)\//.test(location.pathname)) return;
  const article = document.querySelector(".md-content__inner");
  const groups = Array.from(article.querySelectorAll("details.note"));
  if (!groups.length) return;

  const controls = document.createElement("div");
  controls.className = "guide-sections";
  for (const [label, open] of [["Expand all", true], ["Collapse all", false]]) {
    const button = document.createElement("button");
    button.type = "button";
    button.textContent = label;
    button.addEventListener("click", () => {
      for (const group of groups) group.open = open;
    });
    controls.append(button);
  }
  article.querySelector("h1").after(controls);

  function revealSection() {
    if (!location.hash) return;
    let id;
    try {
      id = decodeURIComponent(location.hash.slice(1));
    } catch {
      return;
    }
    const target = document.getElementById(id);
    if (!article.contains(target)) return;
    const parent = target.closest("details.note");
    if (parent) parent.open = true;
    if (!target.matches("h2, h3, h4")) return;
    for (let el = target.nextElementSibling; el; el = el.nextElementSibling) {
      if (el.matches("h2, h3, h4") && el.tagName <= target.tagName) break;
      if (el.matches("details.note")) el.open = true;
    }
  }
  window.addEventListener("hashchange", revealSection);
  revealSection();

  let closed;
  window.addEventListener("beforeprint", () => {
    closed = groups.filter(group => !group.open);
    for (const group of closed) group.open = true;
  });
  window.addEventListener("afterprint", () => {
    for (const group of closed || []) group.open = false;
  });
})();
