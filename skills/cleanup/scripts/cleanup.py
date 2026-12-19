#!/usr/bin/env python3
"""Find branches and worktrees whose work already landed, and remove them when asked.

  cleanup.py [--repo PATH]             survey only: nothing is deleted
  cleanup.py --apply                   delete everything in the "stale" group
  cleanup.py --apply --also NAME ...   also delete these from the "decide" group
  --keep NAME ...                      leave these alone
  --no-remote                          leave remote branches alone
  --json                               print the survey as JSON

NAME is a branch name, or the path of a worktree. The survey fetches and prunes
remote-tracking refs. Every deletion is checked again immediately before it runs,
and is logged with its commit in cleanup.log, next to the repo's git data.
"""
import argparse
import json
import re
import shutil
import subprocess
import sys
import time
from collections import defaultdict
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

PROTECTED = re.compile(r"^(main|master|trunk|develop|dev|staging|production|gh-pages|release/.*|releases/.*)$")
# Ignored files that a build or an install recreates. Any other ignored file may be the only copy.
REBUILT = {
    "node_modules", "dist", "build", "out", "bin", "target", "coverage", "__pycache__", "venv", ".venv",
    ".next", ".nuxt", ".output", ".svelte-kit", ".turbo", ".vite", ".cache", ".parcel-cache", ".pnpm-store",
    ".pytest_cache", ".ruff_cache", ".mypy_cache", ".DS_Store", "playwright-report", "test-results",
}
RECENT = 24 * 3600
PR_LIMIT = 1000


def run(*cmd, cwd=None):
    return subprocess.run(cmd, cwd=cwd, capture_output=True, text=True, errors="replace")


class Repo:
    def __init__(self, path):
        top = run("git", "rev-parse", "--path-format=absolute", "--git-common-dir", cwd=path)
        if top.returncode:
            sys.exit(f"not a git repository: {path}")
        self.common = Path(top.stdout.strip())
        self.cwd = str(self.common)
        self.notes = []

    def git(self, *args, cwd=None):
        return run("git", *args, cwd=cwd or self.cwd)

    def out(self, *args, cwd=None):
        result = self.git(*args, cwd=cwd)
        if result.returncode:
            sys.exit(f"git {' '.join(args)} failed: {result.stderr.strip()}")
        return result.stdout

    def ancestor(self, old, new):
        return self.git("merge-base", "--is-ancestor", old, new).returncode == 0

    # --- facts -----------------------------------------------------------

    def load(self):
        self.remotes = self.out("remote").split()
        self.fetched = set()
        for remote in self.remotes:
            result = self.git("fetch", "--prune", "--quiet", remote)
            if result.returncode:
                self.notes.append(f"could not fetch {remote}, so its branches are left alone: {result.stderr.strip()[:200]}")
            else:
                self.fetched.add(remote)
        self.base_remote = next((r for r in ("upstream", "origin", *self.remotes) if r in self.remotes), None)
        self.defaults = {r: self.default_branch(r) for r in self.remotes}
        if self.base_remote:
            name = self.defaults[self.base_remote]
            self.base = f"refs/remotes/{self.base_remote}/{name}"
        else:
            name = next((n for n in ("main", "master") if self.exists(f"refs/heads/{n}")), None)
            self.base = f"refs/heads/{name}"
        if not name or not self.exists(self.base):
            sys.exit("cannot tell which branch is the default one")
        self.default = name
        self.local = self.refs("refs/heads/", 2)
        self.tracking = {r: self.refs(f"refs/remotes/{r}/", 2 + r.count("/") + 1) for r in self.remotes}
        self.worktrees = self.read_worktrees()
        self.load_github()

    def exists(self, ref):
        return self.git("rev-parse", "--verify", "--quiet", ref + "^{commit}").returncode == 0

    def default_branch(self, remote):
        if remote in self.fetched:
            listing = self.git("ls-remote", "--symref", remote, "HEAD").stdout
            match = re.search(r"^ref: refs/heads/(\S+)\s+HEAD", listing, re.M)
            if match:
                return match[1]
        head = self.git("symbolic-ref", "--quiet", f"refs/remotes/{remote}/HEAD").stdout.strip()
        return head.removeprefix(f"refs/remotes/{remote}/") or None

    def refs(self, prefix, strip):
        found = {}
        for line in self.out("for-each-ref", prefix, f"--format=%(refname:lstrip={strip})%09%(objectname)%09%(symref)").splitlines():
            name, sha, symref = line.split("\t")
            if not symref:
                found[name] = sha
        return found

    def read_worktrees(self):
        trees = []
        for block in self.out("worktree", "list", "--porcelain", "-z").split("\0\0"):
            fields = dict((line.split(" ", 1) + [""])[:2] for line in block.strip("\0").split("\0") if line)
            if "worktree" not in fields:
                continue
            trees.append({
                "path": fields["worktree"],
                "sha": fields.get("HEAD"),
                "branch": fields.get("branch", "").removeprefix("refs/heads/") or None,
                "main": not trees,
                "bare": "bare" in fields,
                "locked": fields.get("locked") if "locked" in fields else None,
                "missing": not Path(fields["worktree"]).is_dir(),
            })
        cwds = process_folders()
        if cwds is None:
            self.notes.append("could not list running processes, so recently used worktrees need a closer look")
        with ThreadPoolExecutor(8) as pool:
            list(pool.map(lambda t: self.inspect(t, cwds or {}), trees))
        return trees

    def inspect(self, tree, cwds):
        tree["dirty"], tree["only_copy"], tree["users"], tree["idle"], tree["busy"] = 0, [], [], None, None
        if tree["missing"] or tree["bare"]:
            return
        path = tree["path"]
        status = self.git("status", "--porcelain", "-z", "--no-renames", "--ignored=traditional", cwd=path)
        if status.returncode:
            tree["dirty"] = -1
            return
        for entry in filter(None, status.stdout.split("\0")):
            name = entry[3:]
            if entry[:2] != "!!":
                tree["dirty"] += 1
            elif not (REBUILT & set(Path(name).parts) or name.endswith((".pyc", ".log", ".tsbuildinfo"))
                      or (Path(path) / name.rstrip("/")).is_symlink()):
                tree["only_copy"].append(name)
        real = str(Path(path).resolve())
        tree["users"] = sorted({who for cwd, names in cwds.items() if cwd == real or cwd.startswith(real + "/") for who in names})
        gitdir = Path(self.out("rev-parse", "--absolute-git-dir", cwd=path).strip())
        for state in ("rebase-merge", "rebase-apply", "MERGE_HEAD", "CHERRY_PICK_HEAD", "REVERT_HEAD", "BISECT_LOG"):
            if (gitdir / state).exists():
                tree["busy"] = state
        # `git status` can rewrite the index, so read the last checkout or commit from the log instead.
        log = gitdir / "logs" / "HEAD"
        if log.exists():
            tree["idle"] = time.time() - log.stat().st_mtime

    def load_github(self):
        """Pull requests and push rights. Without them no remote branch is deleted."""
        self.open, self.closed, self.access, self.owner = defaultdict(list), [], {}, {}
        self.viewer = None
        if not self.remotes:
            return
        if not shutil.which("gh"):
            self.notes.append("gh is not installed, so remote branches are left alone")
            return
        self.viewer = run("gh", "api", "user", "-q", ".login").stdout.strip() or None
        repos = {}
        for remote in self.remotes:
            url = self.out("remote", "get-url", remote).strip()
            match = re.search(r"github\.com[:/]([^/]+/[^/]+?)(?:\.git)?/?$", url)
            if not match:
                self.notes.append(f"{remote} is not on GitHub, so its branches are left alone")
                continue
            self.owner[remote] = match[1].split("/")[0].lower()
            info = run("gh", "repo", "view", match[1], "--json", "nameWithOwner,viewerPermission,parent")
            if info.returncode:
                self.notes.append(f"could not read {match[1]} on GitHub, so its branches are left alone")
                continue
            info = json.loads(info.stdout)
            self.access[remote] = info["viewerPermission"]
            repos[remote] = [info["nameWithOwner"]]
            if info.get("parent"):
                repos[remote].append(f"{info['parent']['owner']['login']}/{info['parent']['name']}")
        fields = "number,state,headRefName,headRefOid,baseRefName,mergeCommit,headRepositoryOwner,author"
        jobs = sorted({(name, state) for names in repos.values() for name in names for state in ("open", "merged", "closed")})
        with ThreadPoolExecutor(6) as pool:
            results = list(pool.map(lambda job: run(
                "gh", "pr", "list", "-R", job[0], "--state", job[1], "--limit", str(PR_LIMIT), "--json", fields), jobs))
        for (name, state), result in zip(jobs, results):
            prs = json.loads(result.stdout) if result.returncode == 0 else None
            if prs is None or (state == "open" and len(prs) >= PR_LIMIT):
                # An unseen open PR could lose its branch, so treat the repo as unreadable.
                self.notes.append(f"could not read every {state} pull request of {name}, so its remote branches are left alone")
                for remote in [r for r, names in repos.items() if name in names]:
                    self.access.pop(remote, None)
                continue
            if len(prs) >= PR_LIMIT:
                self.notes.append(f"read only the newest {PR_LIMIT} {state} pull requests of {name}")
            for pr in prs:
                pr["owner"] = ((pr.get("headRepositoryOwner") or {}).get("login") or "").lower()
                pr["repo"] = name
                if state == "open":
                    self.open[(pr["owner"], pr["headRefName"])].append(pr)
                    self.open[(name.split("/")[0].lower(), pr["baseRefName"])].append(pr)
                else:
                    self.closed.append(pr)

    # --- judgment --------------------------------------------------------

    def landed(self, name, sha):
        """Return (proof that the work is on the default branch, PR) or (None, what is known instead)."""
        pr = None
        for candidate in self.closed:
            if candidate["headRefOid"] == sha or (
                candidate["headRefName"] == name and candidate["owner"] in self.owner.values()
                and self.exists(candidate["headRefOid"]) and self.ancestor(sha, candidate["headRefOid"])):
                if pr is None or candidate["state"] == "MERGED":
                    pr = candidate
        merged = pr if pr and pr["state"] == "MERGED" else None
        if merged and self.ancestor((merged.get("mergeCommit") or {}).get("oid") or "0" * 40, self.base):
            return f"PR #{merged['number']} merged", merged
        if self.ancestor(sha, self.base):
            return f"every commit is on {self.default}", merged
        # Squash merge without a PR record: merging the branch again would change nothing.
        tree = self.git("merge-tree", "--write-tree", self.base, sha)
        if tree.returncode == 0 and tree.stdout.split()[0] == self.out("rev-parse", self.base + "^{tree}").strip():
            return f"its content is already on {self.default}", merged
        ahead = self.out("rev-list", "--count", f"{self.base}..{sha}").strip()
        age = self.out("log", "-1", "--format=%cr", sha).strip()
        known = f"{ahead} commit(s) not on {self.default}, last {age}"
        if merged:
            known += f"; PR #{merged['number']} merged into {merged['baseRefName']}, which is not on {self.default}"
        elif pr:
            known += f"; PR #{pr['number']} was closed without merging"
        else:
            later = [c for c in self.closed if c["headRefName"] == name and c["state"] == "MERGED" and c["owner"] in self.owner.values()]
            known += f"; PR #{later[0]['number']} merged, but this has different commits" if later else "; no pull request"
        return None, known

    def judge(self, keep):
        items = []

        def add(kind, name, sha, group, why, **extra):
            items.append(dict(kind=kind, name=name, sha=sha, group=group, why=why, **extra))

        held = {}  # branch name -> why its local copy stays
        by_branch = {t["branch"]: t for t in self.worktrees if t["branch"]}
        owners = set(self.owner.values())
        verdicts = {}

        def proof(name, sha):
            if (name, sha) not in verdicts:
                verdicts[name, sha] = self.landed(name, sha)
            return verdicts[name, sha]

        def open_pr(name, owner_names):
            return next((pr for o in owner_names for pr in self.open.get((o, name), [])), None)

        def rule(name):
            if name in keep:
                return "you asked to keep it"
            if name == self.default or name in self.defaults.values() or PROTECTED.match(name):
                return "protected name"
            pr = open_pr(name, owners)
            return f"PR #{pr['number']} is open" if pr else None

        for tree in self.worktrees:
            branch, sha = tree["branch"], tree["sha"]
            if tree["bare"]:
                continue
            evidence, known = proof(branch or "", sha)
            block = None
            if tree["main"]:
                block = "main checkout" + (f" with {tree['dirty']} uncommitted file(s)" if tree["dirty"] else "")
            elif tree["locked"] is not None:
                block = f"locked {tree['locked']}".strip()
            elif tree["path"] in keep:
                block = "you asked to keep it"
            elif tree["missing"]:
                block = None
            elif tree["dirty"]:
                block = "its status cannot be read" if tree["dirty"] < 0 else f"{tree['dirty']} uncommitted file(s)"
            elif tree["busy"]:
                block = f"unfinished git operation ({tree['busy']})"
            elif tree["users"]:
                block = f"in use by {', '.join(tree['users'])}"
            block = block or (rule(branch) if branch else None)
            extra = dict(branch=branch, tree=tree)
            if block:
                if tree["main"] and branch and branch != self.default and evidence:
                    block += f", parked on a landed branch ({evidence})"
                add("worktree", tree["path"], sha, "keep", f"{block}", **extra)
            elif not evidence:
                add("worktree", tree["path"], sha, "decide", f"{known}", **extra)
            elif tree["only_copy"]:
                names = ", ".join(tree["only_copy"][:4]) + (" ..." if len(tree["only_copy"]) > 4 else "")
                add("worktree", tree["path"], sha, "decide", f"{evidence}, but it has ignored files: {names}", **extra)
            elif known is None and not tree["missing"] and (tree["idle"] is None or tree["idle"] < RECENT):
                add("worktree", tree["path"], sha, "decide", f"no merged PR, and it was used in the last day", **extra)
            else:
                why = f"{evidence}" + (", and its folder is gone" if tree["missing"] else "")
                add("worktree", tree["path"], sha, "stale", why, **extra)
            if branch and items[-1]["group"] != "stale":
                held[branch] = (items[-1]["group"], "its worktree stays")

        for name, sha in self.local.items():
            evidence, known = proof(name, sha)
            block = rule(name)
            if block:
                held.setdefault(name, ("keep", block))
                add("local", name, sha, "keep", block)
            elif name in held:
                add("local", name, sha, held[name][0], held[name][1] if evidence else known)
            elif evidence:
                add("local", name, sha, "stale", evidence)
            else:
                held[name] = ("decide", "its local branch is not settled")
                add("local", name, sha, "decide", known)

        for remote, branches in self.tracking.items():
            if remote not in self.fetched or self.access.get(remote) not in ("WRITE", "MAINTAIN", "ADMIN"):
                if remote in self.access:
                    self.notes.append(f"{remote}: you have no push access, so its {len(branches)} branch(es) are left alone")
                continue
            for name, sha in branches.items():
                block = rule(name)
                evidence, known = proof(name, sha)
                author = ((known or {}).get("author") or {}).get("login") if evidence else None
                shared = self.owner[remote] != (self.viewer or "").lower()
                if block:
                    group, why = "keep", block
                elif name in held:
                    group, why = held[name][0], held[name][1] if evidence else known
                elif not evidence:
                    group, why = "decide", known
                elif shared and author != self.viewer:
                    group, why = "keep", f"{evidence}, but it is not from your own pull request"
                else:
                    group, why = "stale", evidence
                add("remote", name, sha, group, why, remote=remote)
        return items

    # --- deletion --------------------------------------------------------

    def delete(self, item):
        kind, name, sha = item["kind"], item["name"], item["sha"]
        if kind == "worktree":
            if not Path(name).is_dir():
                # Only this record: `git worktree prune` would also drop others, such as ones on an unmounted disk.
                result = self.git("worktree", "remove", "--force", name)
            else:
                # Earlier deletions can take minutes, so look at this one again.
                now = {"path": name, "missing": False, "bare": False}
                self.inspect(now, process_folders() or {})
                if self.out("rev-parse", "HEAD", cwd=name).strip() != sha or any(
                        now[k] != item["tree"][k] for k in ("dirty", "only_copy", "users", "busy")):
                    return "it changed since the survey"
                result = self.git("worktree", "remove", name)  # without --force, git refuses uncommitted files
        elif kind == "local":
            if self.out("rev-parse", f"refs/heads/{name}").strip() != sha:
                return "it changed since the survey"
            result = self.git("branch", "-D", "--", name)  # git refuses a branch that a worktree uses
        else:
            # The lease makes the remote refuse if someone pushed after the fetch.
            ref = f"refs/heads/{name}"
            result = self.git("push", "--quiet", f"--force-with-lease={ref}:{sha}", item["remote"], f":{ref}")
        return (result.stderr.strip() or f"exit {result.returncode}") if result.returncode else None


def process_folders():
    """Map each folder that a process runs in to the names of those processes."""
    found = defaultdict(set)
    if Path("/proc/self/cwd").exists():
        for entry in Path("/proc").glob("[0-9]*"):
            try:
                found[str((entry / "cwd").readlink())].add((entry / "comm").read_text().strip())
            except OSError:
                pass
        return found
    if not shutil.which("lsof"):
        return None
    command = ""
    for line in run("lsof", "-w", "-a", "-d", "cwd", "-Fcn").stdout.splitlines():
        if line[0] == "c":
            command = line[1:]
        elif line[0] == "n":
            found[line[1:]].add(command)
    return found or None


def show(items, notes):
    """Print one line per branch, with the places where it exists."""
    titles = {
        "stale": "STALE: the work landed and nothing uses it",
        "decide": "DECIDE: deleting this could lose something",
        "keep": "KEEP",
    }
    for group, title in titles.items():
        rows = defaultdict(list)
        for item in items:
            if item["group"] == group:
                rows[item.get("branch") or item["name"]].append(item)
        counts = [(sum(i["kind"] == kind for r in rows.values() for i in r), label) for kind, label in
                  (("worktree", "worktrees"), ("local", "local branches"), ("remote", "remote branches"))]
        print(f"\n{title} ({', '.join(f'{count} {label}' for count, label in counts)})")
        for name, row in rows.items():
            places = "+".join(i.get("remote") or i["kind"] for i in row)
            print(f"  {name}  [{places}]  {row[0]['why']}")
            if row[0]["kind"] == "worktree" and row[0]["name"] != name and group != "stale":
                print(f"      {row[0]['name']}")
    for note in notes:
        print(f"\nnote: {note}")


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--repo", default=".")
    parser.add_argument("--apply", action="store_true")
    parser.add_argument("--also", nargs="+", default=[], metavar="NAME")
    parser.add_argument("--keep", nargs="+", default=[], metavar="NAME")
    parser.add_argument("--no-remote", action="store_true")
    parser.add_argument("--json", action="store_true")
    args = parser.parse_args()

    repo = Repo(args.repo)
    repo.load()
    items = [i for i in repo.judge(set(args.keep)) if not (args.no_remote and i["kind"] == "remote")]
    if args.json and not args.apply:
        print(json.dumps({"items": items, "notes": repo.notes}, indent=2))
        return 0
    if not args.apply:
        show(items, repo.notes)
        return 0

    also = set(args.also)
    unknown = also - {i["name"] for i in items if i["group"] == "decide"}
    if unknown:
        sys.exit(f"not in the decide group, so nothing was deleted: {', '.join(sorted(unknown))}")
    chosen = [i for i in items if i["group"] == "stale" or (i["group"] == "decide" and (i["name"] in also or i.get("branch") in also))]
    failed = set()
    with open(repo.common / "cleanup.log", "a") as log:
        for item in chosen:  # worktrees come first, then local branches, then remote ones
            where = f"{item['remote']}/" if item["kind"] == "remote" else ""
            label = f"{item['kind']:8} {where}{item['name']}  {item['sha']}"
            if item["kind"] != "worktree" and item["name"] in failed:
                error = "its worktree or local branch could not be removed"
            else:
                error = repo.delete(item)
            if error:
                failed.add(item.get("branch") or item["name"])
                print(f"FAILED   {label}  {error}")
            else:
                log.write(f"{time.strftime('%Y-%m-%d %H:%M:%S')}  {label}  {item['why']}\n")
                log.flush()
                print(f"deleted  {label}")
    print(f"\n{len(chosen)} tried. Log: {repo.common / 'cleanup.log'}")
    for note in repo.notes:
        print(f"note: {note}")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
