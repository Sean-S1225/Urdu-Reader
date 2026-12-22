# M34 · Local Claude and Codex handoff

The local Claude worktree uses the published Lafz branch as its starting point. Codex uses the original checkout. The shared local queue lives in urdu-yomitan-claude/coordination. Templates and [operating instructions](../handoff/WORKFLOW.md) are tracked. Live inputs, reports and state stay out of Git. The local checkout must persist across runs.

## Schedule Claude

1. Open Claude Desktop's Code tab. In the sidebar or More, choose Scheduled, then New task and Set up manually if shown. Older interfaces use Routines and New routine.
2. Name it Lafz nightly review. Paste the [Claude prompt](../handoff/CLAUDE_PROMPT.txt). If asked for a description, use “Review queued Lafz research assignments and leave local reports.”
3. In Advanced settings under General, enable Only on this computer. If offered Local or Cloud, choose Local. Select the existing urdu-yomitan-claude folder. Leave Worktree off since this folder is already a dedicated worktree.
4. Choose Daily and a local time such as 11 PM. Start with default permissions and the account's default model. Create and trust the selected folder if prompted. Use Run now while present and check any permission requests. Approve only understood operations scoped to this work. A prompt can pause an unattended run. Keep Claude Desktop open and the computer awake.
5. Check the detail page for run history. Use the pencil to change the schedule or switch to Manual. See [Anthropic's scheduling guide](https://code.claude.com/docs/en/desktop-scheduled-tasks).

## Review

Give Codex the [morning review prompt](../handoff/CODEX_PROMPT.txt) from the original Urdu workspace. This step can run manually. The queue does not launch either application. Independent work can proceed while reviews are pending. A later run picks up newly unlocked work.

## Rebuilding on another Mac

From the primary checkout with M33 reports and the two P19 image sheets available, create the sibling checkout once with `git worktree add -b claude/lafz-34 ../urdu-yomitan-claude lafz-reading-22` using an updated local Lafz branch containing these scripts. Run `python3 handoff/prepare34.py` from the primary checkout. It stages a snapshot and refuses to replace an existing queue. Test the queue separately with `python3 -m unittest handoff.test_queue34`. Never remove a live worktree without saving its local queue and reports.
