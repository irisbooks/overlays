"""Merging a version bump tags it; nothing else is tagged or moved."""
import os
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest

HERE = Path(__file__).resolve().parent
IDENTITY = {"GIT_AUTHOR_NAME": "t", "GIT_AUTHOR_EMAIL": "t@example.com",
            "GIT_COMMITTER_NAME": "t", "GIT_COMMITTER_EMAIL": "t@example.com"}


class TagNewVersions(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        temp = Path(directory.name)
        self.remote, self.repo = temp / "remote.git", temp / "repo"
        subprocess.run(["git", "init", "-q", "--bare", str(self.remote)], check=True)
        subprocess.run(["git", "init", "-q", "-b", "main", str(self.repo)], check=True)
        self.git("remote", "add", "origin", str(self.remote))
        scripts = self.repo / ".github/scripts"
        scripts.mkdir(parents=True)
        for name in ("check-versions.sh", "tag-new-versions.sh"):
            shutil.copy2(HERE / name, scripts / name)
        self.write("JP/example/overlay.yaml", "id: example\nversion: 2026.11.1\n")
        self.commit("first")

    def git(self, *args):
        return subprocess.run(["git", *args], cwd=self.repo, check=True, capture_output=True, text=True,
                              env={**os.environ, **IDENTITY}).stdout.strip()

    def write(self, name, text):
        (self.repo / name).parent.mkdir(parents=True, exist_ok=True)
        (self.repo / name).write_text(text)

    def commit(self, message):
        self.git("add", "-A")
        self.git("commit", "-qm", message)
        self.git("push", "-q", "origin", "main")

    def tag(self):
        return subprocess.run([".github/scripts/tag-new-versions.sh"], cwd=self.repo, capture_output=True, text=True,
                              env={**os.environ, "GIT_CONFIG_GLOBAL": os.devnull})

    def remote_tags(self):
        out = subprocess.run(["git", "ls-remote", "--tags", str(self.remote)], capture_output=True, text=True, check=True).stdout
        return {line.split("refs/tags/")[1]: line.split()[0] for line in out.splitlines() if not line.endswith("^{}")}

    def test_a_new_package_and_each_bump_are_tagged_once(self):
        result = self.tag()
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("tagged example@2026.11.1", result.stdout)
        first = self.git("rev-parse", "HEAD")
        self.assertEqual(set(self.remote_tags()), {"example@2026.11.1"})
        self.assertEqual(self.git("rev-list", "-n1", "example@2026.11.1"), first)
        self.assertEqual(self.git("for-each-ref", "--format=%(objecttype) %(taggername)", "refs/tags/example@2026.11.1"),
                         "tag github-actions[bot]")

        again = self.tag()
        self.assertIn("No new package version", again.stdout)
        self.write("JP/example/tests/case.yaml", "cases: []\n")
        self.commit("tests only")
        self.assertIn("No new package version", self.tag().stdout)

        self.write("JP/example/overlay.yaml", "id: example\nversion: 2026.11.2\n")
        self.commit("bump")
        self.assertIn("tagged example@2026.11.2", self.tag().stdout)
        self.assertEqual(set(self.remote_tags()), {"example@2026.11.1", "example@2026.11.2"})

    def test_a_change_without_a_bump_tags_nothing(self):
        self.assertEqual(self.tag().returncode, 0)
        self.write("JP/example/rules.yaml", "rules: []\n")
        self.commit("change without a bump")
        result = self.tag()
        self.assertNotEqual(result.returncode, 0)
        self.assertEqual(set(self.remote_tags()), {"example@2026.11.1"})


if __name__ == "__main__":
    unittest.main()
