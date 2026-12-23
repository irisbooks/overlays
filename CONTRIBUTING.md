# Contributing

**English** | [日本語](CONTRIBUTING.ja.md)

Contributions can improve checks, completion, calculations and documentation.
Explain which inputs or figures change and why, so a reviewer can reproduce the
result. For questions or proposed engine changes, open a
[GitHub issue](https://github.com/irisbooks/overlays/issues).

To change a rule, a test or documentation, reading [Find the file to change](#find-the-file-to-change), [Use a compatible engine](#use-a-compatible-engine) and [Before opening a pull request](#before-opening-a-pull-request) in that order is enough. Read the dependency policy and the Overlay-or-core section only when a change needs a new engine capability.

## Use a compatible engine

The seven published `2026.10.1` packages declare `requires_bindings: 5`.
The RSU, securities-basis and USD-cash `2026.11.1` packages require 6.
Packages whose settings name accounts or units (field types `account`,
`accounts`, `unit`, `units`) require 7.
Bindings are the functions and values the Iris engine makes available to package
expressions written in CEL. The engine is distributed separately; start with the
[CLI installation guide](https://irisbooks.io/docs/en/getting-started/) and
[signed engine releases](https://github.com/irisbooks/iris/releases).

From this repository's root, test a package with:

```sh
iris overlay test --dir journal-balance
iris overlay test --dir JP/jp-tax-classification
```

Repeat for each changed package. No Book folder or engine source checkout is
needed for `--dir` tests.

[Iris v0.3.60](https://github.com/irisbooks/iris/releases/tag/v0.3.60) is the
published signed baseline for this source checkout (bindings 7). All 173 catalog
goldens and 162 independent RSU rational comparisons pass locally with that
binary; CI repeats the full checks with its signed Linux build. CI uses
[`.github/engine.txt`](.github/engine.txt), so another engine release does not
change an unchanged commit's result. Raise the pin in the PR that needs a newer
engine, after publication. Unsupported bindings and tests fail rather than skip.
The unchanged `2026.10.1` bundles retain their earlier v0.2.18 / bindings-5
qualification. Signed bundles are linked from the [catalog](README.md#choose-a-package).

## Published-engine dependency policy

Every package must work with the already published, signed, stable engine pinned
in `.github/engine.txt`. An engine source tag, PR build, staging candidate, draft
release or prerelease does not satisfy this dependency. There is no candidate
engine or `--bindings` override for the merge gate.

CI checks the pin and every package's `requires_bindings`, confirms the GitHub
release is published and stable, verifies its signature and checksums, and runs
all package golden tests with that exact binary. Lowering `requires_bindings`
without adapting the implementation is not a compatibility fix; package loading
and real execution must pass too.

If a package needs a new core primitive, release that engine capability first
with the existing compatible catalog. After publication, update the engine pin
and add the package change. The core release must not wait for the dependent
unpublished package. Merge and tag package source only after this published-engine
gate passes; the application releases the tag afterwards. The final application
candidate may repeat tests with its new engine as an additional compatibility
check, but cannot replace the published-engine baseline.

Run the same checks locally:

```sh
python3 .github/scripts/check-engine.py
# In CI, fetch-iris.sh downloads/verifies the pin and puts it on GITHUB_PATH.
# Locally, install that exact signed version and put it on PATH first.
.github/scripts/run-goldens.sh
```

## Decide what belongs in an Overlay or core

These are ordinary code-review criteria and do not add another release approval.

- **Put policy and supported calculations in Overlays.** Regional eligibility,
  dated legal values, classifications, rounding choices and recipes belong here.
  Try clear, exact, bounded CEL functions on the published engine before asking
  for a native primitive. Complexity or reuse alone does not make a function core.
- **Keep core guarantees universal.** Book structure, double-entry integrity,
  exact native types, execution budgets and guarded host operations must hold
  with every optional package disabled. Universal ledger aggregates and host
  workflow state remain core/host responsibilities. Core may expose a typed fact snapshot,
  general arithmetic/recurrence primitive or checked posting proposal; the layer
  chooses the regional method and treatment.
- **Separate policy from facts and local adaptations.** Observed prices/rates,
  source evidence and owner settings are Book data. A business-specific override
  belongs in a trusted Book-local layer with exact parents and retained source.
  Select independent functions and declare necessary exact dependencies; a
  dependency does not expose another package's private CEL helpers.
- **Separate calculation from apply.** A recipe computes figures/proposals. An
  authorized host operation applies changes with scope, revision and lock guards.
  CEL cannot fetch facts, access credentials or perform arbitrary I/O. Package
  instructions alone do not authorize actions.
- **Require evidence for an engine addition.** Show the smallest attempted case
  on the published engine, the missing data/numeric/apply/state capability, and
  the minimal jurisdiction-independent interface. Specify bounds, refusal and
  replay/compatibility tests. Avoid both premature native code and an opaque CEL
  workaround. Report missing behavior explicitly rather than silently narrowing
  the feature or skipping tests.
- **Publish the core prerequisite first.** Follow the dependency policy above;
  the core capability release must work with existing compatible packages and
  must not wait for its unpublished consumer.

For example, the [RSU valuation functions](JP/jp-rsu/functions.yaml) initially qualified
on published v0.2.18 / bindings 5, with [goldens](JP/jp-rsu/tests/valuation.yaml)
and an [independent rational oracle](.github/scripts/check-rsu-valuation.py).
The [restored workflow](JP/jp-rsu/guides/vesting.md) uses general bindings-6 host
capabilities for coordinated posting proposals and complete local facts/state.
The arithmetic and regional treatment remain in the Overlays.

## Keep each package focused

An overlay provides one independently useful accounting function. Keep its
fields, checks, calculations, guide and examples together. Shared helper code
alone does not justify enabling unrelated behavior.

- **Declare the lowest dependency version.** Declare the lowest version of each
  necessary dependency in `requires_overlays`. Engines that apply the
  [release rule below](#releases-add-never-change) accept any later release of
  it; older engines accept only a listed version. Users must select those
  dependencies explicitly.
- **Date and cite statutory figures.** Put rates or thresholds in named
  `functions.yaml` functions when appropriate. Use the date specified by the law,
  cite the provision or NTA page in `doc`, and encode what applies after expiry.
  Keep earlier dates' figures when adding a reform in a new version. Values that
  depend on the taxpayer or municipality remain recipe parameters. See
  [shoutoku_max](JP/jp-small-asset-deduction/functions.yaml) and
  [non_invoice_periods](JP/jp-tax-filing/functions.yaml).
- **Use recorded inputs.** Expressions read the Book's own data (`book`,
  `journal`, `line`, `asset`, `assets`); they cannot fetch external facts.
- **Keep both reading paths usable.** Provide `en` and `ja` messages and recipe
  or completion descriptions. Update the English and Japanese README and guide
  together when behavior, inputs or coverage change.

## Keep guides and messages on the current commands

The guides require the current command surface: journal completion is
`iris journal complete`, applying derived fields uses `iris validate --apply`,
and recipe writes use `--apply --out PATH`. Verify examples with that engine's
`--help` and update English/Japanese guides plus user-visible YAML descriptions
and messages together. Keep MCP names and examples aligned too: use `complete_journal`, and the shared
`list_recipes` / `run_recipe` interface in both modes. Recipe IDs match the CLI;
`params` contains only recipe inputs. Preview is the default; `apply=true` plus
`out` records a result. Golden-test field names such as `autocomplete` stay unchanged.

## Show a recipe's figures as a report

A figures recipe that takes `from` and `to` (string dates) is a report: `iris view`
lists it under the Book's reports, runs it for the period a person picks and records
it to `filings/`. Name and group its figures with an optional `report:` block in the
recipe file, in English and Japanese:

```yaml
report:
  title: {en: Consumption tax figures (general taxation), ja: 消費税の計算（本則課税）}
  sections:
    - title: {en: Sales, ja: 売上}
      figures:
        - {key: sales_10, label: {en: Taxable sales at 10% (recorded), ja: 課税売上 10%（記帳額）}, kind: amount}
        - key: basis.disposals           # a dotted path into a figure that is a map
          label: {en: Each disposal, ja: 売却ごとの取得費}
          kind: rows
          columns:
            - {key: source, label: {en: Entry, ja: 仕訳}, kind: journal}
            - {key: basis, label: {en: Acquisition cost, ja: 取得費}, kind: amount}
  inputs:
    income_account: {setting: book.jp_rsu.income_account}   # filled from the Book's settings
```

Kinds are `amount` (minor units of the Book currency), `basis_points`, `number`,
`date`, `text`, `journal` (a Book-relative journal path, linked to the entry) and
`rows` (a list of maps, shown with `columns`). A `text` figure or column can name its
values, so a code reads as words: `values: {tax_included: {en: Tax included, ja: 税込経理}}`
(quote `'true'` and `'false'`). Leave out a quantity whose unit has
decimal places: `number` shows the stored integer. A figure the block doesn't name
is still shown, by name. The block only presents: it never changes what the
recipe calculates or records, so adding it needs no `fixes`. The golden tests
fail when the block names a figure, path or column the result doesn't have, which
needs an engine that reads `report:`: pin one in `.github/engine.txt` before
merging a package that adds the block.

## Find the file to change

Common packages live at `<id>/`; regional packages live at `<region>/<id>/`.
Region folder names must use uppercase [ISO 3166-1 alpha-2](https://www.iso.org/iso-3166-country-codes.html)
country or territory codes, such as `JP`, `US` and `GB`.

Regional overlay IDs must start with the corresponding lowercase region code
and a hyphen: `jp-` for `JP`, for example `JP/jp-tax-amount/`.

The paths below are relative to a package directory. Use that directory with
`--dir`. The manifest ID and release tag do not include the region folder path.

| File | Purpose |
|---|---|
| `overlay.yaml` | Package ID, version, required bindings, minimum dependency versions and declared fixes |
| `fields.yaml` | Input types, requiredness, choices and descriptions |
| `functions.yaml` | Named CEL helpers and source citations |
| `rules/*.yaml` | Validation conditions, assertions and localized messages |
| `derive/*.yaml` | Missing-field proposals |
| `completions/*.yaml` | Journal completion definitions |
| `recipes/*.yaml` | Calculation parameters, steps, result shape and optional report layout |
| `inventory/*.yaml` | Explicit method, pool and retained facts for general inventory replay |
| `tasks.yaml` | Task IDs, inputs, operations, guide and executable example selectors |
| `guides/*.md` | Workflow, coverage and remaining human judgment |
| `tests/*.yaml` | Inputs with expected results or errors (golden tests) |

Only include files the function needs. Start with the matching package in the
[catalog](README.md#choose-a-package). For Book-local definitions and configuration,
see the [format reference](https://irisbooks.io/docs/en/book-format-reference/).
English guide names remain the task's canonical reference; a sibling `*.ja.md`
guide is discoverable with a `.ja` suffix, such as `journal-balance.journal.ja`.

## Releases add, never change

Books carry results across releases. Next year's Book continues a position that
an earlier release calculated, and saved filings and schedules keep the release
that produced them. A new release may therefore add behavior (new cases, wider
support, figures for new dates, documentation), but it must not change a result
an earlier release produced. An exact version identifies a release for replaying
a saved result; Iris continues carried state and checks dependencies by
package ID.

- **A reform adds dates.** Keep earlier dates' figures and add the new ones from
  the date the law specifies.
- **CI holds each new release to the last one.**
  [`check-continuity.py`](.github/scripts/check-continuity.py) runs the last
  release's `tests/` against your candidate, with the package's own
  `<id>@<version>` in recorded labels updated, and every earlier case must still
  pass. Add cases for new behavior; never edit an earlier release's expected
  results to make a change pass.
- **A correction is declared.** If a change corrects a wrong earlier result,
  declare it in `overlay.yaml`. Books holding results from the listed releases
  are told to review them, and CI accepts changes only in the named cases.
  Explain the correction in the PR and the release notes too.
- **An input can be removed.** When a release stops reading a recipe param or a
  Book setting, CI drops it from the last release's cases before running them,
  and their results must still hold without it. A case that tested the removed
  input itself (it expected a refusal without it) is retired by naming it under
  the release's pin in [`.github/continuity-retired.yaml`](.github/continuity-retired.yaml);
  say why in the PR. A name the last release doesn't have, or a case that still
  passes, fails the check.
- **A message can be reworded.** A finding's wording isn't a result: no Book
  records it. CI checks the last release's expected findings by rule only, so
  each rule must still fire exactly where it did, but its `en`/`ja` text may
  change. Update the expected wording in your own release's cases.

```yaml
fixes:
  - versions: ['2026.10.1']   # earlier releases whose results this one corrects
    cases: ['rounds the carried unit cost']   # their cases whose expected results change
    message:
      en: Corrects the rounding of the carried unit cost.
      ja: 引き継ぐ単価の端数処理を訂正します。
```

Run the check locally with the pinned engine and the release tags fetched
(PyYAML required):

```sh
python3 .github/scripts/check-continuity.py
```

## Before opening a pull request

1. **Run golden tests.** Add cases for each changed rule, recipe, derivation or
   completion (an earlier release's expected results stay as released), then run `iris overlay test --dir <package-dir>` with the
   compatible engine described above. For documentation changes, check links and
   run the suite too: guides and task references are loaded as package data.
   Quote text that contains a comma inside `{...}`, as in
   `{name: scale, doc: 'Decimal digits, 0..8.'}`: without quotes YAML ends the
   text at the comma and the golden tests still pass. CI runs
   [`check-yaml-keys.py`](.github/scripts/check-yaml-keys.py) to catch it.
2. **Check the version.** If files outside `<package-dir>/tests/` changed since the last
   `<id>@…` release tag, increase `version` in `overlay.yaml` (`YYYY.MM.N`). Merging
   releases it: once the checks pass on `main`, CI tags each new version, so a later
   change needs another version. Keep related work in one PR. Released versions never
   change. Run `.github/scripts/check-versions.sh` with release tags available.
3. **Add a DCO sign-off.** Each commit needs a
   [Developer Certificate of Origin](https://developercertificate.org/) sign-off
   matching its author (`git commit -s`). This certifies your right to contribute
   under Apache License 2.0.

Completion cases use an `autocomplete` block with `chart`, `journal` and optional
`history`. Expect complete journal `lines` or an `error` substring. See
[balancing examples](journal-balance/tests/autocomplete.yaml) and
[disposal examples](inventory-disposal/tests/autocomplete.yaml).

## Contribute a Book-local definition

A Book-local layer in `config/overlays/` declares `extends` with its parent pin or
complete list of parent pins. Copy the relevant additions or overrides into the
matching package here, remove the local `extends` declaration and retain the
package's own manifest. A rule with the same ID replaces that package's rule.
Bring the tests, update both language guides and check the version.

## Review and release

A maintainer reviews every PR; see [CODEOWNERS](.github/CODEOWNERS). Merging releases
each new version. Once every check passes on `main`, CI tags it `<id>@<version>`
([`tag-new-versions.sh`](.github/scripts/tag-new-versions.sh)). The maintainer's
release pipeline then builds the signed bundle from the tag and publishes it with the
package index once the maintainer approves signing. A
package that works with the published engine it was qualified on needs no engine
release: Iris already installed can download it. Keep a PR whose behavior needs an
unreleased engine unmerged until that engine is published and pinned. An Iris release
includes a curated catalog for offline installation. Books keep exact installed
definitions for execution and historical replay.
