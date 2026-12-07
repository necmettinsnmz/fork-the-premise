from http.client import IncompleteRead
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
from urllib.error import HTTPError
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
SKILL = ROOT / "skills/fork-the-premise"
SCRIPTS = SKILL / "scripts"
sys.path.insert(0, str(SCRIPTS))
import local
import probe_external as probe


class EvaluationTests(unittest.TestCase):
    def test_ideate_uses_only_the_selected_pack(self):
        from eval.run import instructions

        for depth in ("quick", "deep"):
            for selected, other in (("engineering", "consumer"), ("consumer", "engineering")):
                with self.subTest(depth=depth, selected=selected):
                    prompt = instructions(depth, "ideate", selected)
                    packs = SKILL / "assets/domains"
                    self.assertIn((packs / f"{selected}.json").read_text(encoding="utf-8"), prompt)
                    self.assertNotIn((packs / f"{other}.json").read_text(encoding="utf-8"), prompt)


class SearchTests(unittest.TestCase):
    def test_interrupted_response_preserves_other_provider_results(self):
        def fetch(url, params, accept):
            if "arxiv.org" in url:
                raise IncompleteRead(b"partial feed")
            return b'{"hits":[{"objectID":"123","title":"Related work"}]}'

        with patch.object(probe, "fetch", side_effect=fetch):
            results = probe.search(("arxiv", "hn"), 1, public_query="example")
        self.assertEqual(results["arxiv"], {"status": "unavailable", "items": []})
        self.assertEqual(results["hn"]["status"], "ok")
        self.assertEqual(results["hn"]["items"][0]["title"], "Related work")

    def test_offline_and_pending_skip_all_requests_and_processes(self):
        with patch.object(probe, "fetch") as fetch, patch.object(probe.shutil, "which") as which, \
                patch.object(probe.subprocess, "run") as run:
            blocked = probe.search(probe.SOURCES, 2, offline=True, approved_query="approved")
            pending = probe.search(probe.SOURCES, 2, pending_query="private")
        self.assertEqual({row["status"] for row in blocked.values()}, {"offline"})
        self.assertEqual({row["status"] for row in pending.values()}, {"approval_required"})
        for call in (fetch, which, run):
            call.assert_not_called()

    def test_approved_query_uses_only_approved_sources(self):
        with patch.object(probe, "probe", return_value={"status": "ok"}) as provider:
            result = probe.search(("hn",), 3, approved_query="two workers")
        self.assertEqual(list(result), ["hn"])
        provider.assert_called_once_with("hn", "two workers", 3)

    def test_missing_or_unauthenticated_gh_falls_back_to_public_rest(self):
        response = {"items": [
            {"private": False, "full_name": "dev/example", "html_url": "https://github.com/dev/example"},
            {"private": True, "full_name": "dev/private", "html_url": "https://github.com/dev/private"},
        ]}
        for executable in (None, "gh.exe"):
            with self.subTest(executable=executable), patch.object(probe.shutil, "which", return_value=executable), \
                    patch.object(probe.subprocess, "run", side_effect=subprocess.CalledProcessError(1, "gh")), \
                    patch.object(probe, "fetch", return_value=json.dumps(response).encode()) as fetch:
                result = probe.probe("github", "queue retry", 2)
                self.assertEqual(result["status"], "ok")
                self.assertEqual([entry["title"] for entry in result["items"]], ["dev/example"])
                self.assertEqual(fetch.call_args.args[1]["q"], "queue retry is:public")

    def test_authenticated_public_result_uses_gh(self):
        response = b'{"items": [], "incomplete_results": true}'
        with patch.object(probe.shutil, "which", return_value="gh.exe"), \
                patch.object(probe.subprocess, "run", return_value=subprocess.CompletedProcess([], 0, response)), \
                patch.object(probe, "fetch") as fetch:
            self.assertEqual(probe.probe("github", "retry", 1)["status"], "partial")
            fetch.assert_not_called()

    def test_provider_failure_is_distinct_from_empty(self):
        with patch.object(probe, "fetch", return_value=b'{"hits": []}'):
            self.assertEqual(probe.probe("hn", "retry", 1)["status"], "no_results")
        with patch.object(probe, "fetch", side_effect=HTTPError("", 429, "", {}, None)):
            self.assertEqual(probe.probe("hn", "retry", 1)["status"], "rate_limited")
        with patch.object(probe, "fetch", return_value=b"<html/>"):
            self.assertEqual(probe.probe("arxiv", "retry", 1)["status"], "unavailable")

    def test_arxiv_atom_keeps_canonical_link(self):
        feed = b'<feed xmlns="http://www.w3.org/2005/Atom"><entry><title>Paper</title>' \
               b'<id>http://arxiv.org/abs/1234.56789</id><summary>Abstract</summary></entry></feed>'
        with patch.object(probe, "fetch", return_value=feed):
            result = probe.probe("arxiv", "retry", 1)
        self.assertEqual(result["items"][0]["url"], "https://arxiv.org/abs/1234.56789")

    def test_redirect_handler_refuses_followup(self):
        self.assertIsNone(probe.NoRedirect().redirect_request(None, None, 302, None, {}, "https://other.example"))


class LocalTests(unittest.TestCase):
    def test_samples_and_contributed_domain(self):
        domain = local.load_pack("consumer", local.ASSETS / "domains")
        with tempfile.TemporaryDirectory() as directory:
            directory = Path(directory)
            custom = {**domain, "id": "indie-games"}
            (directory / "indie-games.json").write_text(json.dumps(custom), encoding="utf-8")
            loaded = local.load_pack("indie-games", directory)
            self.assertEqual(local.draw(loaded, ["Shared card"], 7), local.draw(loaded, ["Shared card"], 7))
            with self.assertRaises(ValueError):
                local.load_pack("../outside", directory)
            (directory / "indie-games.json").write_text('{"id": "indie-games"}', encoding="utf-8")
            with self.assertRaises(ValueError):
                local.load_pack("indie-games", directory)

    def test_expiry_scope_and_deduplication(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            database = root / "elsewhere" / "cache.sqlite3"
            args = (database, root / "project", "consumer", "ideate", "Routines")
            self.assertEqual(local.banlist(*args, now=0), [])
            self.assertFalse(database.exists())
            self.assertEqual(local.banlist(*args, (" GENERIC WRAPPER ", "generic wrapper"), now=0),
                             ["generic wrapper"])
            self.assertEqual(local.banlist(*args[:-1], "other", now=1), [])
            self.assertEqual(local.banlist(database, root / "other", *args[2:], now=1), [])
            self.assertEqual(local.banlist(*args, now=30 * local.DAY - 1), ["generic wrapper"])
            self.assertEqual(local.banlist(*args, now=30 * local.DAY), [])

    def test_pareto_allows_single_result_and_preserves_ties(self):
        def candidate(name, utility, originality, verifiability):
            return dict(id=name, utility=utility, originality=originality, verifiability=verifiability)

        first = candidate("best", 4, 3, 5)
        dominated = candidate("dominated", 3, 3, 5)
        tied = dict(first, id="tied")
        different = candidate("unusual", 3, 5, 5)
        self.assertEqual(local.frontier([first, dominated]), [first])
        self.assertEqual(local.frontier([first, dominated, tied, different]), [first, tied, different])
        with self.assertRaises(ValueError):
            local.frontier([dict(first, utility=True)])

    def test_report_export_uses_explicit_paths_and_preserves_existing_file(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "report.md"
            self.assertEqual(local.export(None, "A decision.", True), "# Research handoff\n\nA decision.")
            self.assertFalse(path.exists())
            local.export(path, "Existing report.", False)
            with self.assertRaises(FileExistsError):
                local.export(path, "New text.", True)
            self.assertEqual(path.read_text(encoding="utf-8"), "Existing report.")

    def test_cache_paths(self):
        with patch.object(local.sys, "platform", "win32"), patch.dict(os.environ, {"LOCALAPPDATA": "test-local"}):
            self.assertEqual(local.cache_path(), Path("test-local/fork-the-premise/banlist.sqlite3"))
        with patch.object(local.sys, "platform", "linux"), patch.dict(os.environ, {"XDG_CACHE_HOME": "relative"}):
            self.assertEqual(local.cache_path(), Path.home() / ".cache/fork-the-premise/banlist.sqlite3")


class PackagingTests(unittest.TestCase):
    def test_skill_metadata_and_local_links(self):
        content = (SKILL / "SKILL.md").read_text(encoding="utf-8")
        frontmatter = content.split("---", 2)[1]
        self.assertIn(f"name: {SKILL.name}", frontmatter)
        description = re.search(r"^description: (.+)$", frontmatter, re.M).group(1)
        self.assertLessEqual(len(description), 1024)
        self.assertLess(len(content.splitlines()), 500)
        for ref in re.findall(r"\]\((references/[^)]+)\)", content):
            self.assertTrue((SKILL / ref).is_file(), ref)
        for domain in ("engineering", "consumer"):
            local.load_pack(domain, local.ASSETS / "domains")

    @unittest.skipUnless(shutil.which("git"), "Git is needed for the clean-worktree check")
    def test_installed_skill_does_not_dirty_project_on_default_runs(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            copied = root / "installed"
            project = root / "project"
            project.mkdir()
            shutil.copytree(SKILL, copied, ignore=shutil.ignore_patterns("__pycache__"))
            environment = dict(os.environ, XDG_CACHE_HOME=str(root / "cache"), LOCALAPPDATA=str(root / "cache"))
            git_env = dict(os.environ, GIT_CONFIG_COUNT="0")
            subprocess.run(["git", "init", "-q"], cwd=project, env=git_env, check=True)
            for command in (
                ["local.py", "draw", "--domain", "consumer", "--seed", "42"],
                ["probe_external.py", "--offline", "--approved-query", "example"],
                ["probe_external.py", "--pending-query", "example"],
            ):
                output = subprocess.check_output([sys.executable, str(copied / "scripts" / command[0]),
                                                  *command[1:]], cwd=project, env=environment)
                self.assertTrue(json.loads(output))
            status = subprocess.check_output(["git", "status", "--porcelain"], cwd=project, env=git_env)
            self.assertEqual(status, b"")
            self.assertFalse(list(copied.rglob("__pycache__")))


if __name__ == "__main__":
    unittest.main()
