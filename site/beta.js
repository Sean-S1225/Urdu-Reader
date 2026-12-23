// A correction is a draft on the reader's device. Never post diagnostics here.
const drafts = new Map();
let draftKey;
function showInfo(page) {
  const dialog = $("info");
  const report = page === "report";
  $("infoTitle").textContent = {
    about: "About Lafz",
    privacy: "Privacy",
    report: "Suggest a correction",
  }[page];
  for (const section of dialog.querySelectorAll("[data-page]"))
    section.hidden = section.dataset.page !== page;
  if (report) {
    draftKey = JSON.stringify([query, direction.value]);
    const savedDraft = drafts.get(draftKey);
    $("reportWord").value = savedDraft?.word ?? query;
    $("correction").value = savedDraft?.message ?? "";
    $("reportDirection").textContent = direction.selectedOptions[0].textContent;
    $("draftStatus").textContent = "";
  }
  dialog.showModal();
  dialog.scrollTop = 0;
}
$("info").addEventListener("close", () => {
  if (!$("correction").closest("section").hidden) {
    if ($("correction").value.trim())
      drafts.set(draftKey, {
        word: $("reportWord").value,
        message: $("correction").value,
      });
    else drafts.delete(draftKey);
  }
});
for (const b of document.querySelectorAll("[data-info]"))
  b.onclick = () => showInfo(b.dataset.info);
$("closeInfo").onclick = () => $("info").close();
$("copyDraft").onclick = async () => {
  const msg = $("correction").value.trim();
  if (!msg) {
    $("correction").focus();
    $("draftStatus").textContent = "Describe the issue first.";
    return;
  }
  const draft = [
    "Lafz correction",
    $("reportDirection").textContent,
    $("reportWord").value.trim(),
    msg,
  ]
    .filter(Boolean)
    .join("\n");
  try {
    await navigator.clipboard.writeText(draft);
    $("draftStatus").textContent =
      "Copied. Share the text with the beta organizer. Nothing was sent.";
  } catch {
    prompt("Copy this draft to share with the beta organizer", draft);
  }
};
function savedList() {
  const cards = saved
    .map((w) => {
      const item = [...(keys.get(norm(w)) || [])].find(
        (e) => enabled(e) && e.w === w,
      );
      return (
        '<div class="savedRow">' +
        (item ? result(item) : jump(w, scriptOf(w), "Open")) +
        '<button class="unsave" data-mark="' +
        esc(w) +
        '" aria-label="Remove ' +
        esc(w) +
        ' from saved words">Remove</button></div>'
      );
    })
    .join("");
  return (
    '<section class="card"><h2>Saved words' +
    (cards ? " · " + saved.length : "") +
    "</h2>" +
    (cards || "<p>Use the bookmark beside a word to save it here.</p>") +
    '<p class="note">Saved in this browser when storage is available.</p></section>' +
    historyList()
  );
}
