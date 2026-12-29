(() => {
  "use strict";
  const input = document.getElementById("local-search-input");
  const form = document.getElementById("local-search-form");
  const results = document.getElementById("local-search-results");
  const status = document.getElementById("local-search-status");
  if (!input || !form || !results || !status) return;
  const script = document.currentScript;
  const indexUrl = (script && script.dataset.index) || "search_assets/search-index.json";
  const rootPrefix = (script && script.dataset.root) || "";

  const normalize = value => (value || "").normalize("NFKC").toLocaleLowerCase();
  const escape = value => String(value).replace(/[&<>"']/g, ch => ({"&":"&amp;", "<":"&lt;", ">":"&gt;", "\"":"&quot;", "'":"&#39;"}[ch]));
  const params = new URLSearchParams(location.search);
  let docs = [];
  let selected = -1;

  function snippet(text, query) {
    const source = text || "";
    const at = normalize(source).indexOf(normalize(query));
    const center = at < 0 ? 0 : at;
    const start = Math.max(0, center - 90);
    const end = Math.min(source.length, start + 240);
    return (start ? "…" : "") + source.slice(start, end) + (end < source.length ? "…" : "");
  }

  function search(query) {
    query = query.trim();
    input.value = query;
    selected = -1;
    results.replaceChildren();
    if (!query) {
      status.textContent = `已载入 ${docs.length.toLocaleString()} 个页面。`;
      return;
    }
    const terms = normalize(query).split(/\s+/).filter(Boolean);
    const found = [];
    for (const doc of docs) {
      const title = normalize(doc.t);
      const headings = normalize((doc.h || []).join(" "));
      const path = normalize(doc.p);
      const searchable = doc._n || (doc._n = `${path}\n${title}\n${headings}\n${normalize(doc.x)}`);
      if (!terms.every(term => searchable.includes(term))) continue;
      let score = (title.includes(normalize(query)) ? 120 : 0) + (headings.includes(normalize(query)) ? 55 : 0) + (path.includes(normalize(query)) ? 30 : 0);
      for (const term of terms) score += (title.includes(term) ? 20 : 0) + (headings.includes(term) ? 8 : 0) + Math.min(12, (searchable.split(term).length - 1));
      found.push({ doc, score });
    }
    found.sort((a, b) => b.score - a.score || a.doc.t.localeCompare(b.doc.t, "zh-Hans"));
    const shown = found.slice(0, 50);
    status.textContent = `${found.length.toLocaleString()} 个结果${found.length > shown.length ? "（显示前 50 个）" : ""}`;
    for (const item of shown) {
      const doc = item.doc;
      const link = document.createElement("a");
      link.className = "local-search-result";
      link.href = encodeURI(rootPrefix + (doc.u || doc.p));
      link.innerHTML = `<strong>${escape(doc.t || doc.p)}</strong><span class="local-search-path">${escape(doc.p)}</span><span>${escape(snippet(doc.x, query))}</span>`;
      results.append(link);
    }
    if (!shown.length) results.innerHTML = '<p class="local-search-empty">没有找到匹配页面。</p>';
  }

  form.addEventListener("submit", event => {
    event.preventDefault();
    const query = input.value.trim();
    const next = query ? `?q=${encodeURIComponent(query)}` : "search.html";
    history.replaceState(null, "", next);
    search(query);
  });
  document.addEventListener("keydown", event => {
    if ((event.ctrlKey || event.metaKey) && event.key.toLowerCase() === "k") { event.preventDefault(); input.focus(); input.select(); return; }
    if (event.key === "Escape" && document.activeElement === input) { input.value = ""; search(""); return; }
    if ((event.key === "/" || event.key === "s") && document.activeElement !== input && !event.altKey && !event.ctrlKey && !event.metaKey) { event.preventDefault(); input.focus(); }
    const links = [...results.querySelectorAll("a.local-search-result")];
    if ((event.key === "ArrowDown" || event.key === "ArrowUp") && links.length) {
      event.preventDefault();
      if (selected < 0) selected = event.key === "ArrowDown" ? 0 : links.length - 1;
      else selected = (selected + (event.key === "ArrowDown" ? 1 : links.length - 1)) % links.length;
      links[selected].focus();
    }
  });
  fetch(indexUrl).then(response => { if (!response.ok) throw new Error("index"); return response.json(); }).then(data => { docs = data; search(params.get("q") || ""); }).catch(() => { status.textContent = "搜索暂时不可用。请刷新页面，或通过顶部导航浏览文档。"; });
})();
