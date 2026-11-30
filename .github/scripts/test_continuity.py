"""Release continuity check regressions (no engine needed: iris is faked)."""
import importlib.util
from pathlib import Path
import subprocess
import tempfile
import unittest

SCRIPTS = Path(__file__).resolve().parent
SPEC = importlib.util.spec_from_file_location('continuity', SCRIPTS / 'check-continuity.py')
CONTINUITY = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(CONTINUITY)

SUITE = '''cases:
  - name: carries the basis
    expect: {allocation_policy: "jp-example@2026.10.2#jp-example.shares"}
  - name: refuses another policy
    expect: {allocation_policy: "jp-example@2026.10.1#jp-example.shares"}
'''


FINDINGS_SUITE = '''cases:
  - name: a tax block needs a category
    expect:
      - rule: tax.category-required
        en: "lines[0].tax: category is required when a tax block is present"
        ja: "lines[0].tax: tax ブロックがある場合 category は必須です"
  - name: a classified line passes
    expect: []
'''


def fake_iris(failing):
    """Pass every case except the named ones; record what the run saw."""
    seen = {}

    def run(candidate):
        results = []
        for suite in sorted((candidate / 'tests').glob('*.yaml')):
            seen[suite.name] = suite.read_text()
            for line in suite.read_text().splitlines():
                if line.strip().startswith('- name: '):
                    name = line.split('- name: ', 1)[1]
                    results.append({'suite': suite.name, 'name': name, 'passed': name not in failing,
                                    'failures': ['figures differ'] if name in failing else []})
        return results
    return run, seen


class Continuity(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.root = Path(directory.name)
        self.package = self.root / 'JP/jp-example'
        (self.package / 'tests').mkdir(parents=True)
        self.git('init', '-q')
        self.release('2026.10.2', SUITE)

    def git(self, *args):
        subprocess.run(['git', '-c', 'user.name=t', '-c', 'user.email=t@example.com', *args],
                       cwd=self.root, check=True, capture_output=True)

    def release(self, version, suite, tag=True):
        self.manifest(version)
        (self.package / 'tests/lifecycle.yaml').write_text(suite)
        self.git('add', '-A')
        self.git('commit', '-q', '-m', version, '--allow-empty')
        if tag:
            self.git('tag', '-a', f'jp-example@{version}', '-m', version)

    def manifest(self, version, extra=''):
        (self.package / 'overlay.yaml').write_text(f'id: jp-example\nversion: {version}\nrequires_bindings: 6\n{extra}')

    def check(self, failing=()):
        run, seen = fake_iris(set(failing))
        notes, errors = CONTINUITY.check(self.package, run=run, root=self.root)
        return notes, errors, seen

    def test_unreleased_or_unchanged_version_is_not_compared(self):
        notes, errors, seen = self.check()
        self.assertEqual(errors, [])
        self.assertIn('no new release', notes[0])
        self.assertEqual(seen, {})

    def test_earlier_findings_keep_their_rule_but_not_their_wording(self):
        self.release('2026.10.3', FINDINGS_SUITE)
        self.manifest('2026.11.1')
        notes, errors, seen = self.check()
        self.assertEqual(errors, [])
        previous = seen['previous-release.lifecycle.yaml']
        self.assertIn('rule: tax.category-required', previous)
        self.assertNotIn('category is required', previous)
        self.assertNotIn('必須', previous)
        self.assertIn('expect: []', previous, 'a case expecting no finding still expects none')

    def test_new_release_runs_previous_suites_with_its_own_version(self):
        self.manifest('2026.11.1')
        (self.package / 'tests/lifecycle.yaml').write_text(SUITE.replace('2026.10.2#', '2026.11.1#'))
        notes, errors, seen = self.check()
        self.assertEqual(errors, [])
        previous = seen['previous-release.lifecycle.yaml']
        self.assertIn('jp-example@2026.11.1#jp-example.shares', previous)
        # Only the last release's own version is relabelled.
        self.assertIn('jp-example@2026.10.1#jp-example.shares', previous)
        self.assertIn('lifecycle.yaml', seen)
        self.assertIn('2 case(s) of jp-example@2026.10.2 hold', notes[0])

    def test_changed_result_fails_unless_declared(self):
        self.manifest('2026.11.1')
        notes, errors, _ = self.check(failing={'carries the basis'})
        self.assertEqual(len(errors), 1)
        self.assertIn("case 'carries the basis'", errors[0])
        self.assertIn("versions: ['2026.10.2']", errors[0])
        self.manifest('2026.11.1', "fixes:\n  - versions: ['2026.10.2']\n    cases: ['carries the basis']\n"
                                   "    message: {en: corrected, ja: 訂正}\n")
        notes, errors, _ = self.check(failing={'carries the basis'})
        self.assertEqual(errors, [])
        self.assertIn('1 declared fix', notes[0])

    def test_fix_for_another_release_does_not_excuse_a_change(self):
        self.manifest('2026.11.1', "fixes:\n  - versions: ['2026.9.1']\n    cases: ['carries the basis']\n"
                                   "    message: {en: corrected, ja: 訂正}\n")
        _, errors, _ = self.check(failing={'carries the basis'})
        self.assertEqual(len(errors), 1)

    def test_stale_or_unknown_declarations_fail(self):
        self.manifest('2026.11.1', "fixes:\n  - versions: ['2026.10.2']\n    cases: ['carries the basis', 'no such case']\n"
                                   "    message: {en: corrected, ja: 訂正}\n")
        _, errors, _ = self.check()
        self.assertEqual(len(errors), 2)
        self.assertTrue(any("'no such case'" in e and 'does not have' in e for e in errors))
        self.assertTrue(any("'carries the basis'" in e and 'unchanged' in e for e in errors))

    def test_compares_with_the_highest_release(self):
        self.release('2026.10.10', SUITE.replace('2026.10.2#', '2026.10.10#'))
        self.manifest('2026.11.1')
        notes, errors, seen = self.check()
        self.assertEqual(errors, [])
        self.assertIn('of jp-example@2026.10.10 hold', notes[0])
        self.assertIn('jp-example@2026.11.1#', seen['previous-release.lifecycle.yaml'])


if __name__ == '__main__':
    unittest.main()


RECIPE = '''id: sum
output: figures
description: {en: Sum}
params:
  - {name: flag, type: bool, enum: [true]}
  - {name: from, type: string}
result: "{'total': 1}"
'''
FIELDS = '''fields:
  book.jp_example.flag: {type: bool}
  book.jp_example.method: {type: string}
'''
INPUT_SUITE = '''book: {region: JP, jp_example: {flag: true, method: fifo}}
cases:
  - name: sums the year
    recipe: {id: jp-example.sum, params: {flag: true, from: '2026-01-01'}}
    figures: {total: 1}
  - name: refuses without the flag
    recipe: {id: jp-example.sum, params: {from: '2026-01-01'}}
    error: flag is required
'''


class RemovedInputs(unittest.TestCase):
    # The same fixture as Continuity, without re-running its cases.
    git, release, manifest, check = Continuity.git, Continuity.release, Continuity.manifest, Continuity.check

    def setUp(self):
        Continuity.setUp(self)
        (self.package / 'recipes').mkdir()
        (self.package / 'recipes/sum.yaml').write_text(RECIPE)
        (self.package / 'fields.yaml').write_text(FIELDS)
        self.release('2026.10.3', INPUT_SUITE)
        # The candidate reads neither the flag param nor the flag setting.
        (self.package / 'recipes/sum.yaml').write_text(RECIPE.replace("  - {name: flag, type: bool, enum: [true]}\n", ''))
        (self.package / 'fields.yaml').write_text(FIELDS.replace('  book.jp_example.flag: {type: bool}\n', ''))
        self.manifest('2026.11.1')

    def retire(self, *names):
        (self.root / '.github').mkdir(exist_ok=True)
        (self.root / '.github/continuity-retired.yaml').write_text(
            'jp-example@2026.11.1:\n' + ''.join(f'  - {name}\n' for name in names))

    def test_earlier_cases_run_without_the_removed_inputs(self):
        notes, errors, seen = self.check()
        previous = seen['previous-release.lifecycle.yaml']
        self.assertNotIn('flag: true', previous)
        self.assertIn('method: fifo', previous)
        self.assertIn("from: '2026-01-01'", previous)
        self.assertIn('without removed inputs: book.jp_example.flag, jp-example.sum flag', notes[0])
        self.assertEqual(errors, [])

    def test_a_case_about_the_removed_input_is_retired_by_name(self):
        _, errors, _ = self.check(failing={'refuses without the flag'})
        self.assertEqual(len(errors), 1)
        self.assertIn('continuity-retired.yaml', errors[0])
        self.retire('refuses without the flag')
        notes, errors, _ = self.check(failing={'refuses without the flag'})
        self.assertEqual(errors, [])
        self.assertIn('1 retired', notes[0])

    def test_stale_or_unknown_retirements_fail(self):
        self.retire('sums the year', 'no such case')
        _, errors, _ = self.check()
        self.assertEqual(len(errors), 2)
        self.assertTrue(any("'no such case'" in e and 'does not have' in e for e in errors))
        self.assertTrue(any("'sums the year'" in e and 'still passes' in e for e in errors))
