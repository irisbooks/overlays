# Calculate consumption-tax supporting figures

**English** | [日本語](README.ja.md)

Calculates supporting figures from posted, classified journal lines under general
taxation, simplified taxation or the 20% / 30% specials, including the national
and local amounts the return asks for. Preview a recipe, then explicitly save the
reviewed result under `filings/` with its calculation provenance.

## Before use

Requires [jp-tax-classification](../jp-tax-classification/README.md) 2026.12.1 or later,
but not `jp-tax-amount`. Read the guide to choose the calculation the business files with
and to see what it covers: 10%, 8% and 1% lines only. The result is a calculation aid. Statutory return preparation and submission are separate work.

See [availability and engine requirements](../../README.md#choose-a-package) and
[package installation and selection](../../README.md#use-packages-in-a-book).

## Follow the task

Task ID: `jp-tax-filing.filing`. From the Book folder:

```sh
iris status --task jp-tax-filing.filing
iris overlay guide jp-tax-filing.filing
```

Read the [workflow guide](guides/filing.md) for inputs, commands and coverage.
The [task definition](tasks.yaml) links these executable examples:

- [Return amounts, with the NTA guides' worked examples](tests/returns.yaml)
- [Calculation examples](tests/filings.yaml)
- [Transition-period examples](tests/transitions.yaml)
