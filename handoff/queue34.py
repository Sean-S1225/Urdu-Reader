"""A local, single-Claude queue. Codex can review while Claude works."""
from pathlib import Path
import datetime, fcntl, json, os, re, secrets, subprocess, sys

ROOT = Path(__file__).resolve().parents[1]
LIVE = ROOT / "coordination"
BRANCH = "claude/lafz-34"


def require(condition, message):
    if not condition:
        raise ValueError(message)


def act(root, jobs, command, args):
    now = datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds")
    if command == "add":
        name, *deps = args
        require(
            re.fullmatch(r"[a-z0-9-]+", name) and name not in jobs,
            "Invalid or duplicate ID",
        )
        require(all(dep in jobs for dep in deps), "Add dependencies first")
        require((root / "assignments" / (name + ".md")).is_file(), "Missing assignment")
        jobs[name] = dict(state="queued", needs=deps, history=[])
        return name

    def ready(job):
        return job["state"] == "queued" and all(
            jobs[d]["state"] == "accepted" for d in job["needs"]
        )

    if command == "status":
        lines = []
        for name, job in jobs.items():
            state = "ready" if ready(job) else job["state"]
            lines.append(
                " ".join(
                    [
                        name,
                        state,
                        job.get("run", ""),
                        job.get("updated", ""),
                        *job["needs"],
                    ]
                )
            )
        return "\n".join(lines) or "EMPTY"
    if command == "claim":
        require(not args, "claim takes no arguments")
        if any(j["state"] == "active" for j in jobs.values()):
            return "BUSY"
        for name, job in jobs.items():
            if ready(job):
                run = name + "-" + secrets.token_hex(6)
                (root / "reports" / run).mkdir()
                job.update(state="active", run=run, updated=now)
                job["history"].append([now, run, "claim"])
                return f"{run}\nRead coordination/assignments/{name}.md\nWrite coordination/reports/{run}/REPORT.md"
        return "EMPTY"
    require(command in ("submit", "block", "accept", "retry"), "Unknown action")
    run, *notes = args
    job = next((j for j in jobs.values() if j.get("run") == run), None)
    require(job is not None, "Unknown or superseded run")
    previous = job["state"]
    if command in ("submit", "block"):
        require(previous == "active", "No active claim for this run")
        report = root / "reports" / run / "REPORT.md"
        require(
            report.is_file() and report.read_text().strip(), "Write REPORT.md first"
        )
        state = "review" if command == "submit" else "blocked"
    else:
        require(" ".join(notes).strip(), "Include a review or recovery note")
        if command == "accept":
            require(previous == "review", "Only submitted work can be accepted")
            state = "accepted"
        else:
            require(
                previous in ("active", "blocked", "review"), "Cannot retry this state"
            )
            state = "queued"
    job.update(state=state, updated=now)
    job["history"].append([now, run, command, *notes])
    return state


def process(root, command, args):
    with (root / "lock").open("a") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX)
        path = root / "tasks.json"
        jobs = json.loads(path.read_text())
        response = act(root, jobs, command, args)
        if command != "status":
            temp = path.with_suffix(".tmp")
            temp.write_text(json.dumps(jobs, ensure_ascii=False, indent=2) + "\n")
            os.replace(temp, path)
        return response


if __name__ == "__main__":
    try:
        branch = subprocess.check_output(
            ["git", "branch", "--show-current"], cwd=ROOT, text=True
        ).strip()
        require(branch == BRANCH, "Use the designated Claude worktree")
        print(
            process(LIVE, sys.argv[1] if len(sys.argv) > 1 else "status", sys.argv[2:])
        )
    except (OSError, ValueError, subprocess.CalledProcessError) as error:
        sys.exit(str(error))
