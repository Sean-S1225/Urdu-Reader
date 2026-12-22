# Claude research backlog · Platts

The existing scheduled prompt claims up to three assignments per run. With 04-forms already ready, the next run can take that task and two controls. The new tasks have no dependencies. Start with the controls and check early results before committing large amounts of time. The live briefs are under the Claude worktree in coordination/assignments. Reports stay in coordination/reports/RUN_ID. No change to the schedule is required.

|Prefix|Jobs|Review|
|---|---:|---|
|p36-control|8|16 old bands, two per job. Compare against M19 provisional readings A and B separately by marker position within 32 pixels. Count missed and extra starts. Use recovered instead of blank v4. Prior head exposure is possible.|
|p36-full|48|One complete column apiece across six four-page sequences from the two volumes. Check overlap lines, joins between columns, braces, omissions, accents and changes to English meaning. Keep unmatched continuations open.|
|p36-heads|24|Repeat head readings on alternating columns, focused on Roman marks. Compare exact NFC before diagnostic folding. Same-model agreement cannot validate accuracy.|
|p36-design|4|Plain-text proposals for alignment, Unicode diagnostics, cross-references and review prioritization. Inspect source and synthetic cases manually. No automatic execution.|
|m36-forms|6|Remaining 181 shuffled disputes outside the 30-case pilot and 60 cases reserved for 04. Verify evidence independently.|

In the primary checkout run `python3 handoff/check36.py` before review. It checks the original worker revision, tracked worktree status, packet hashes and submitted file structure. It never approves a result. It cannot detect all modifications, certify readings or sandbox another process under the same user. Review the contents as untrusted data. Keep transcriptions and code out of website builds. Only integrate individually reviewed work. For stalled sessions use the [recovery process](../handoff/WORKFLOW.md).

To reconstruct with the pinned local M19 materials, run `python3 handoff/scans36.py` then `python3 handoff/backlog36.py` from the primary checkout. The local plan and coordinates live in reports/m36. The generator refuses changed inputs and preserves existing task state. Do not rerender over a live experiment. No raw scans or worker results belong in Git.
