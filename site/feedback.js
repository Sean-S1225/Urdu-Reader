(() => {
  if (window !== top || location.origin !== "__ORIGIN__") return;
  document.addEventListener("DOMContentLoaded", () => {
    const node = document.createElement("div");
    node.innerHTML = `<style>
 #reportBtn{position:fixed;bottom:16px;right:16px;border:1px solid #ffffff50;box-shadow:0 3px 18px #092f3030;color:#fff;background:#153e3b;border-radius:30px;padding:10px 14px;z-index:8;font:500 14px system-ui}
 #bug{width:min(530px,94vw);max-height:92vh;overflow:auto;padding:22px;color:#153f3c}
 #bug img{width:100%;max-height:30vh;object-fit:contain;background:#f6f5ee}
 #bug textarea{width:100%;display:block;font:16px system-ui;margin:8px 0;padding:10px;border:1px solid #b5bfb9;border-radius:8px;resize:vertical}
 #bug pre,#bug p{font:14px/1.45 system-ui;overflow-wrap:anywhere;white-space:pre-wrap;margin:10px 0}
 #bug .buttons{display:flex;gap:15px;flex-wrap:wrap}
 #bug .send{background:#153e3b;color:#fff;padding:9px 15px;border-radius:8px}
 #bug button:disabled{opacity:.55}
 @media(max-width:620px){#reportBtn span{display:none}#reportBtn{padding:10px}}
 </style>
 <button id="reportBtn" aria-label="Report a problem"><svg width="19" height="19" viewBox="0 0 24 24" stroke="currentColor" stroke-width="1.7" fill="none"><path d="M3 4h18v13H9l-6 5zM12 7v5m0 1v1.5"/></svg><span>Feedback</span></button>
 <dialog id="bug" aria-labelledby="bugTitle"><h2 id="bugTitle">Report a problem</h2>
 <section><img alt="Captured Lafz viewport"><details><summary>Included diagnostics</summary><pre></pre></details>
 <label>What went wrong?<textarea maxlength="4000" rows="3" placeholder="What did you expect to see?"></textarea></label>
 <p>Send the screenshot, diagnostics and message to a separate read-only Codex review using your account. Both options save a copy in this project. This won’t post to your open chat.</p></section>
 <p role="status"></p><div class="buttons"><button class="send">Send to Codex</button><button class="save">Save locally</button><button class="cancel">Cancel</button></div></dialog>`;
    document.body.append(node);
    const el = (s) => node.querySelector(s),
      btn = el("#reportBtn"),
      box = el("#bug"),
      msg = el("textarea"),
      status = el("[role=status]");
    const actions = [el(".send"), el(".save")];
    const panel = document.getElementById("panel");
    const place = () => (panel.open ? panel : document.body).append(btn);
    new MutationObserver(place).observe(panel, {
      attributes: true,
      attributeFilter: ["open"],
    });
    place();
    let busy = false;
    box.oncancel = (e) => {
      if (busy) e.preventDefault();
    };
    box.onclose = () => {
      msg.value = "";
      el("img").removeAttribute("src");
      el("pre").textContent = "";
      status.textContent = "";
      window.lafzReport("discard").catch(() => {});
      btn.hidden = false;
    };
    el(".cancel").onclick = () => box.close();
    btn.onpointerdown = (e) => e.preventDefault();
    btn.onclick = async (e) => {
      e.stopPropagation();
      if (!e.isTrusted || busy) return;
      btn.hidden = true;
      busy = true;
      try {
        const data = await window.lafzReport("capture", {
          viewport: [innerWidth, innerHeight, devicePixelRatio],
          scroll: [scrollX, scrollY],
          browser: navigator.userAgent,
          language: document.getElementById("language").value,
          query: document.getElementById("q").value,
          sources: typeof settings === "undefined" ? null : settings,
          expanded: [...document.querySelectorAll("details[open] summary")]
            .slice(0, 10)
            .map((x) => x.textContent.slice(0, 80)),
          sourcePanel: panel.open,
          panelScroll: panel.scrollTop,
          matching: document.getElementById("match-mode")?.value,
        });
        el("img").src = data.image;
        el("pre").textContent = JSON.stringify(data.info, null, 2);
        el("section").hidden = false;
        el(".cancel").textContent = "Cancel";
        for (const b of actions) b.hidden = false;
        box.showModal();
        msg.focus();
      } catch {
        btn.hidden = false;
        alert("Could not capture this page. Try again after loading.");
      } finally {
        busy = false;
      }
    };
    for (const action of actions)
      action.onclick = async (e) => {
        if (!e.isTrusted || busy) return;
        if (!msg.value.trim()) {
          msg.focus();
          status.textContent = "Please describe the issue.";
          return;
        }
        busy = true;
        for (const b of box.querySelectorAll("button")) b.disabled = true;
        const send = action === actions[0];
        status.textContent = send
          ? "Saving and requesting a Codex review…"
          : "Saving…";
        try {
          const result = await window.lafzReport(
            send ? "send" : "save",
            msg.value,
          );
          el("section").hidden = true;
          for (const b of actions) b.hidden = true;
          el(".cancel").textContent = "Done";
          status.textContent =
            (result.failed
              ? "Codex review failed. Your report is saved locally."
              : result.review || "Saved locally.") +
            "\n\nreports/feedback/" +
            result.id;
        } catch {
          status.textContent = "Could not save the report. Try again.";
        } finally {
          busy = false;
          for (const b of box.querySelectorAll("button")) b.disabled = false;
        }
      };
  });
})();
