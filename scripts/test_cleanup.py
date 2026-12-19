#!/usr/bin/env python3
"""Run cleanup.py against a throwaway repo, a local "GitHub" remote, and a fake gh."""
import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPTS = Path(__file__).resolve().parent.parent / "skills/cleanup/scripts"
sys.dont_write_bytecode = True
sys.path.insert(0, str(SCRIPTS))
import cleanup  # noqa: E402

FAKE_GH = f"""#!{sys.executable}
import json, os, sys
data = json.load(open(os.environ["FAKE_GH"]))
args = sys.argv[1:]
if args[:2] == ["api", "user"]:
    print(data["viewer"])
elif args[:2] == ["repo", "view"]:
    print(json.dumps({{"nameWithOwner": args[2], "viewerPermission": data["access"], "parent": None}}))
elif args[:2] == ["pr", "list"]:
    if data.get("broken"): sys.exit("HTTP 502")
    state = args[args.index("--state") + 1].upper()
    print(json.dumps([p for p in data["prs"] if p["state"] == state]))
"""


class CleanupTest(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root = Path(folder.name).resolve()
        (self.root / "bin").mkdir()
        (self.root / "bin/gh").write_text(FAKE_GH)
        (self.root / "bin/gh").chmod(0o755)
        self.env = {
            **os.environ, "PATH": f"{self.root}/bin:{os.environ['PATH']}", "FAKE_GH": str(self.root / "gh.json"),
            "GIT_CONFIG_GLOBAL": "/dev/null", "GIT_CONFIG_SYSTEM": "/dev/null",
            **{f"GIT_{who}_{what}": value for who in ("AUTHOR", "COMMITTER") for what, value in (("NAME", "t"), ("EMAIL", "t@example.com"))},
        }
        self.github = {"viewer": "me", "access": "ADMIN", "prs": []}
        self.remote = self.root / "github.com/me/app.git"
        self.repo = self.root / "app"
        self.git("init", "-q", "--bare", "-b", "main", str(self.remote), cwd=self.root)
        self.git("init", "-q", "-b", "main", str(self.repo), cwd=self.root)
        self.git("remote", "add", "origin", str(self.remote))
        self.commit("base", {"shared.txt": "one\n", ".gitignore": "results/\nnode_modules/\n"})
        self.git("push", "-q", "origin", "main")

    def git(self, *args, cwd=None):
        return subprocess.run(["git", *args], cwd=cwd or self.repo, env=self.env, check=True, capture_output=True, text=True).stdout.strip()

    def commit(self, message, files, cwd=None):
        for name, text in files.items():
            (Path(cwd or self.repo) / name).write_text(text)
        self.git("add", "-A", cwd=cwd)
        self.git("commit", "-q", "-m", message, cwd=cwd)
        return self.git("rev-parse", "HEAD", cwd=cwd)

    def branch(self, name, push=True):
        self.git("switch", "-q", "-c", name, "main")
        sha = self.commit(name, {name.replace("/", "-") + ".txt": name})
        if push:
            self.git("push", "-q", "-u", "origin", name)
        self.git("switch", "-q", "main")
        return sha

    def pr(self, name, sha, state="MERGED", merge=None, base="main", author="me"):
        self.github["prs"].append({
            "number": len(self.github["prs"]) + 1, "state": state, "headRefName": name, "headRefOid": sha, "baseRefName": base,
            "mergeCommit": {"oid": merge} if merge else None, "headRepositoryOwner": {"login": "me"}, "author": {"login": author}})

    def merge(self, name, squash=False, record=True, **pr):
        sha = self.git("rev-parse", name)
        self.git("merge", "-q", *(["--squash"] if squash else ["--no-ff", "-m", f"merge {name}"]), name)
        if squash:
            self.git("commit", "-q", "-m", f"squash {name}")
        self.git("push", "-q", "origin", "main")
        if record:
            self.pr(name, sha, merge=self.git("rev-parse", "HEAD"), **pr)

    def landed(self, name, **options):
        self.branch(name)
        self.merge(name, **options)

    def worktree(self, name):
        path = self.root / "trees with space" / name.replace("/", "-")
        self.git("worktree", "add", "-q", str(path), name)
        return path

    def cleanup(self, *args, code=0):
        (self.root / "gh.json").write_text(json.dumps(self.github))
        result = subprocess.run([sys.executable, "-B", str(SCRIPTS / "cleanup.py"), "--repo", str(self.repo), *args],
                                env=self.env, capture_output=True, text=True)
        self.assertEqual(result.returncode, code, result.stdout + result.stderr)
        return result.stdout + result.stderr

    def groups(self, *args):
        """Map (kind, short name) to its group in the survey."""
        return {
            (i["kind"], (i["remote"] + "/" if i["kind"] == "remote" else "") + i["name"].replace(f"{self.root}/trees with space/", "")): i["group"]
            for i in json.loads(self.cleanup("--json", *args))["items"]}

    def local(self):
        return set(self.git("for-each-ref", "refs/heads", "--format=%(refname:short)").split())

    def remote_branches(self):
        return set(self.git("for-each-ref", "refs/heads", "--format=%(refname:short)", cwd=self.remote).split())

    def test_removes_landed_work_and_nothing_else(self):
        self.landed("feat/merged")
        merged = self.worktree("feat/merged")
        (merged / "node_modules").mkdir()
        (merged / "node_modules/x").write_text("x")
        self.landed("feat/squashed", squash=True)
        self.commit("later change to the same file", {"feat-squashed.txt": "changed"})
        self.git("push", "-q", "origin", "main")
        self.landed("feat/squashed-no-pr", squash=True, record=False)
        self.branch("feat/unmerged")
        self.landed("release/1.0")
        before = self.cleanup()
        self.assertEqual(self.local(), {"main", "feat/merged", "feat/squashed", "feat/squashed-no-pr", "feat/unmerged", "release/1.0"}, before)
        self.cleanup("--apply")
        left = {"main", "feat/unmerged", "release/1.0"}
        self.assertEqual(self.local(), left)
        self.assertEqual(self.remote_branches(), left)
        self.assertFalse(merged.exists())
        self.assertEqual((self.repo / ".git/cleanup.log").read_text().count("\n"), 7)
        self.assertIn("nothing uses it (0 worktrees, 0 local branches, 0 remote branches)", self.cleanup())
        self.cleanup("--apply", "--also", "feat/unmerged")
        self.assertEqual(self.local() | self.remote_branches(), {"main", "release/1.0"})

    def test_commits_after_the_merge_are_kept_everywhere(self):
        self.landed("feat/more")
        self.git("switch", "-q", "feat/more")
        self.commit("extra", {"extra.txt": "x"})
        self.git("switch", "-q", "main")
        groups = self.groups()
        self.assertEqual((groups["local", "feat/more"], groups["remote", "origin/feat/more"]), ("decide", "decide"))

    def test_unlanded_pull_requests(self):
        self.pr("feat/closed", self.branch("feat/closed"), state="CLOSED")
        self.landed("feat/parent")
        self.pr("feat/child", self.branch("feat/child"), state="OPEN", base="feat/parent")
        self.pr("feat/stacked", self.branch("feat/stacked"), merge=self.git("rev-parse", "feat/child"), base="feat/child")
        groups = self.groups()
        self.assertEqual(groups["local", "feat/closed"], "decide")
        self.assertEqual(groups["remote", "origin/feat/child"], "keep")
        self.assertEqual(groups["remote", "origin/feat/parent"], "keep", "deleting the base would close the open PR")
        self.assertEqual(groups["remote", "origin/feat/stacked"], "decide")

    def test_worktrees_that_must_stay(self):
        trees = {}
        for name in ("dirty", "results", "used", "locked", "detached", "gone"):
            self.landed(name)
            trees[name] = self.worktree(name)
        (trees["dirty"] / "new.txt").write_text("x")
        (trees["results"] / "results").mkdir()
        (trees["results"] / "results/run.json").write_text("x")
        self.git("worktree", "lock", "--reason", "agent", str(trees["locked"]))
        self.git("switch", "-q", "--detach", cwd=trees["detached"])
        self.commit("only here", {"only.txt": "x"}, cwd=trees["detached"])
        subprocess.run(["rm", "-rf", str(trees["gone"])], check=True)
        self.git("worktree", "add", "-q", "-b", "fresh", str(self.root / "trees with space/fresh"), "main")
        process = subprocess.Popen(["sleep", "60"], cwd=trees["used"])
        self.addCleanup(process.wait)
        self.addCleanup(process.kill)
        groups = self.groups()
        self.assertEqual({k[1]: v for k, v in groups.items() if k[0] == "worktree" and k[1] in (*trees, "fresh")}, {
            "dirty": "keep", "results": "decide", "used": "keep", "locked": "keep", "detached": "decide", "gone": "stale", "fresh": "decide"})
        self.assertIn("not in the decide group", self.cleanup("--apply", "--also", "dirty", code=1))
        self.assertIn("gone", self.local())
        self.cleanup("--apply", "--also", "results")
        self.assertFalse(trees["results"].exists())
        self.assertTrue(all(trees[n].exists() for n in ("dirty", "used", "locked", "detached")))
        self.assertEqual(self.local(), {"main", "dirty", "used", "locked", "fresh"})
        self.assertEqual(self.remote_branches(), {"main", "dirty", "used", "locked"})

    def test_keep_and_no_remote(self):
        self.landed("feat/a")
        self.landed("feat/b")
        self.cleanup("--apply", "--keep", "feat/a", "--no-remote")
        self.assertEqual(self.local(), {"main", "feat/a"})
        self.assertEqual(self.remote_branches(), {"main", "feat/a", "feat/b"})

    def test_remote_branches_need_a_readable_github_and_push_access(self):
        self.landed("feat/a")
        for change in ({"broken": True}, {"broken": False, "access": "READ"}):
            self.github.update(change)
            self.assertNotIn(("remote", "origin/feat/a"), self.groups())

    def test_shared_repo_deletes_only_your_own_branches(self):
        self.landed("feat/mine", author="colleague-of-owner")
        self.landed("feat/theirs", author="someone")
        self.github["viewer"] = "colleague-of-owner"
        groups = self.groups()
        self.assertEqual((groups["remote", "origin/feat/mine"], groups["remote", "origin/feat/theirs"]), ("stale", "keep"))

    def test_changes_between_the_survey_and_the_deletion(self):
        self.landed("feat/a")
        self.landed("feat/b")
        tree = self.worktree("feat/b")
        (self.root / "gh.json").write_text(json.dumps(self.github))
        old = dict(os.environ)
        os.environ.update(self.env)
        self.addCleanup(lambda: (os.environ.clear(), os.environ.update(old)))
        repo = cleanup.Repo(self.repo)
        repo.load()
        items = {(i["kind"], i["name"]): i for i in repo.judge(set())}
        other = self.root / "other"
        self.git("clone", "-q", "-b", "feat/a", str(self.remote), str(other), cwd=self.root)
        self.commit("pushed meanwhile", {"z.txt": "z"}, cwd=other)
        self.git("push", "-q", "origin", "feat/a", cwd=other)
        (tree / "results").mkdir()
        (tree / "results/new").write_text("x")
        self.assertEqual(items["remote", "feat/a"]["group"], "stale")
        self.assertTrue(repo.delete(items["remote", "feat/a"]))
        self.assertIn("feat/a", self.remote_branches())
        self.assertEqual(items["worktree", str(tree)]["group"], "stale")
        self.assertTrue(repo.delete(items["worktree", str(tree)]))
        self.assertTrue(tree.exists())


if __name__ == "__main__":
    unittest.main()
