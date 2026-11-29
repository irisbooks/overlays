"""The engine lookup uses the workflow token, and only a missing release reads as unpublished."""
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

HERE = Path(__file__).resolve().parent
VERSION = subprocess.run([sys.executable, str(HERE / "check-engine.py"), "--version"],
                         capture_output=True, text=True, check=True).stdout.strip()
# Answers the release lookup with MOCK_STATUS and logs whether it carried a
# token; every download fails, which ends the script after the lookup.
CURL = r'''
import json, os, sys
from pathlib import Path
args = sys.argv[1:]
url = args[-1]
with Path(os.environ["MOCK_LOG"]).open("a") as file:
    file.write(json.dumps({"url": url, "token": any(a.startswith("Authorization: Bearer ") for a in args)}) + "\n")
if "api.github.com" not in url:
    sys.exit(22)
status = os.environ["MOCK_STATUS"]
release = {"tag_name": os.environ["MOCK_VERSION"], "draft": False, "prerelease": False, "published_at": "2026-11-29T00:00:00Z"}
Path(args[args.index("-o") + 1]).write_text(json.dumps(release) if status == "200" else "{}")
print(status, end="")
'''


class FetchIris(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.temp = Path(directory.name)
        tools = self.temp / "bin"
        tools.mkdir()
        (tools / "curl").write_text(f"#!{sys.executable}\n" + CURL)
        (tools / "curl").chmod(0o755)
        self.log = self.temp / "calls.jsonl"
        self.env = {**{k: v for k, v in os.environ.items() if k != "GITHUB_TOKEN"},
                    "PATH": f"{tools}{os.pathsep}{os.environ['PATH']}", "RUNNER_TEMP": str(self.temp),
                    "GITHUB_PATH": str(self.temp / "path"), "MOCK_LOG": str(self.log), "MOCK_VERSION": VERSION}

    def fetch(self, status, **settings):
        self.log.unlink(missing_ok=True)
        result = subprocess.run(["bash", str(HERE / "fetch-iris.sh")], capture_output=True, text=True,
                                env={**self.env, "MOCK_STATUS": status, **settings})
        calls = [json.loads(line) for line in self.log.read_text().splitlines()] if self.log.exists() else []
        return result, calls

    def test_a_published_release_is_looked_up_with_the_workflow_token(self):
        result, calls = self.fetch("200", GITHUB_TOKEN="fixture-token")
        self.assertTrue(calls[0]["token"], calls)
        self.assertIn(f"Published engine policy passed: {VERSION}", result.stdout)
        self.assertNotIn("publish stable engine", result.stdout + result.stderr)
        _, calls = self.fetch("200")
        self.assertFalse(calls[0]["token"], "no token, no Authorization header")

    def test_only_a_missing_release_reads_as_unpublished(self):
        result, _ = self.fetch("404", GITHUB_TOKEN="fixture-token")
        self.assertNotEqual(result.returncode, 0)
        self.assertIn(f"publish stable engine {VERSION}", result.stdout)
        result, _ = self.fetch("403", GITHUB_TOKEN="fixture-token")
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("answered HTTP 403", result.stdout)
        self.assertNotIn("publish stable engine", result.stdout)


if __name__ == "__main__":
    unittest.main()
