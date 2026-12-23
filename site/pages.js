// A network build has a small HTML shell and content-addressed resources.
// Offline exports keep working with only a fragment and the embedded payload.
const packs = /*MANIFEST*/ null;
const online = !!packs;
async function loadPack(name) {
  const response = await fetch("/data/" + packs[name]);
  if (!response.ok) throw Error("Missing data for " + name);
  // Plain static hosts may serve .gz bytes without an encoding header.
  if (
    !response.headers.get("Content-Encoding") &&
    packs[name].endsWith(".gz")
  ) {
    const data = await response.blob();
    const magic = new Uint8Array(await data.slice(0, 2).arrayBuffer());
    if (magic[0] === 31 && magic[1] === 139)
      return new Response(
        data.stream().pipeThrough(new DecompressionStream("gzip")),
      ).json();
    return new Response(data).json();
  }
  return response.json();
}
async function examplesReady(key) {
  if (!packs?.[key] || db[key].length) return true;
  try {
    db[key] = await loadPack(key);
    corpusCache = null;
    return true;
  } catch {
    alert("Could not load this example collection. Please retry.");
    return false;
  }
}
function destination(view, t = "", l = direction.value) {
  if (view === "home") return online ? "/" : "#home";
  const part = encodeURIComponent(t);
  const options = new URLSearchParams();
  if (l && view !== "saved") options.set("lang", l);
  if (view === "sent" && matchMode !== "forms") options.set("match", matchMode);
  const suffix = options.size ? "?" + options : "";
  if (!online) return "#" + view + "/" + part + suffix;
  const base = "/" + { word: "word", saved: "saved", sent: "sentences" }[view];
  if (part === "." || part === "..") {
    options.set("q", t);
    return base + "?" + options;
  }
  return base + (part ? "/" + part : "") + suffix;
}
function currentPage() {
  const fragment = !online || location.hash;
  const [path, search] = fragment
    ? location.hash.slice(1).split("?")
    : [location.pathname.slice(1), location.search];
  const params = new URLSearchParams(search);
  const [view, ...parts] = path.split("/");
  if (view !== "saved")
    setDirection(
      params.get("lang") ||
        (!view || view === "home" ? settings.direction || "" : ""),
    );
  if (view === "sent" || view === "sentences")
    matchMode = ["partial", "exact"].includes(params.get("match"))
      ? params.get("match")
      : "forms";
  return [
    view === "sentences" ? "sent" : view || "home",
    parts.join("/") || encodeURIComponent(params.get("q") || ""),
  ];
}
function home() {
  const themes = [
    [
      "Reading",
      "کتاب",
      "किताब",
      "book",
      "M3 5Q8 3 12 6Q16 3 21 5V20Q16 18 12 21Q8 18 3 20ZM12 6V21",
    ],
    [
      "Nature",
      "پھول",
      "फूल",
      "flower",
      "M12 12Q1 1 12 2Q23 1 12 12Q23 1 22 12Q23 23 12 12Q23 23 12 22Q1 23 12 12Q1 23 2 12Q1 1 12 12Z",
    ],
    [
      "Time",
      "رات",
      "रात",
      "night",
      "M19 17A9 9 0 0 1 8 3A9.6 9.6 0 1 0 19 17ZM17 3V9M14 6H20",
    ],
  ];
  const link = (w, l) =>
    '<a dir="auto" lang="' +
    l +
    '" href="' +
    destination("word", w, "") +
    '">' +
    esc(w) +
    "</a>";
  return (
    '<div class="intro"><span>Try a search</span>' +
    link("خیال", "ur") +
    link("आम", "hi") +
    link("water", "en") +
    '<a href="' +
    destination("word", "phool", "ur-en") +
    '" title="Roman Urdu">phool</a>' +
    "</div>" +
    historyList() +
    '<div class="homeTitle"><h2>Explore by word</h2><span></span></div><section class="themes">' +
    themes
      .map(
        ([label, u, h, en, d]) =>
          '<article><div><svg viewBox="0 0 24 24" width="22" height="22" stroke="currentColor" stroke-width="1.5" fill="none"><path d="' +
          d +
          '"/></svg>' +
          label +
          "</div><section>" +
          link(u, "ur") +
          link(h, "hi") +
          "</section>" +
          link(en, "en") +
          "</article>",
      )
      .join("") +
    "</section>" +
    (find("خیال").length
      ? '<div class="homeTitle"><h2>From the dictionary</h2><span></span>' +
        link("خیال", "ur") +
        "</div>" +
        entry(find("خیال")[0])
      : "")
  );
}
function sharePage() {
  const bar = $("permalink");
  bar.hidden = (mode !== "word" && mode !== "sent") || !query;
  if (bar.hidden) return;
  bar.querySelector("bdi").textContent = query;
  const b = $("copy");
  b.textContent = "Copy link";
  b.onclick = async () => {
    const href = new URL(destination(mode, query), location.href).href;
    try {
      await navigator.clipboard.writeText(href);
      b.textContent = "Copied ✓";
    } catch {
      prompt("Copy this page link", href);
    }
  };
}
