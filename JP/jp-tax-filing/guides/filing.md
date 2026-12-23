# Prepare consumption-tax calculation figures

**English** | [日本語](filing.ja.md)

These recipes produce calculation aids. Read the coverage below and reconcile
all included classified postings against evidence before relying on the figures;
the recipes cannot verify eligibility. Statutory return preparation, submission
and financial-view approval are separate work.

## Choose the calculation

The same Book can be calculated in several permitted ways, and they give
different amounts. The recipes never choose the most advantageous one. Confirm
with the owner or their tax accountant which applies:

| How the business files | Recipe | Setting |
|---|---|---|
| General taxation, purchase tax from the period's total (割戻し計算) | `shouhizei-general` | none; this is the default |
| General taxation, purchase tax added up per purchase (帳簿積上げ計算) | `shouhizei-general` | `purchase_method=accumulated`, and `line_rounding=half-up` if the business rounds that way |
| General taxation without full deduction, proportional method (一括比例配分方式) | `shouhizei-general` | `partial_deduction=proportional` |
| Simplified taxation, ordinary formula | `shouhizei-simplified` | `deemed_pct` |
| Simplified taxation, 75% rule | `shouhizei-simplified` | `deemed_pct`, `deemed_rule=share_75` |
| 20% or 30% special (2割特例・3割特例) | `shouhizei-special` | none |

- **Purchase method.** A business that adds up purchase tax can't mix that with
  the period-total method. Sales tax always uses the period's total here; adding
  up the tax on issued invoices (売上税額の積上げ計算) is unsupported.
- **Proportional method.** Once chosen, it must be used for at least two years
  before changing to the itemized method. The recipe uses it only when full
  deduction isn't allowed.
- **75% rule.** The result shows both deductions, `deduction_standard` and
  `deduction_share_75`, so you can compare before choosing.
- **Specials.** They are for a business that became taxable by registering as an
  invoice issuer, with base-period taxable sales of at most JPY 10 million. The
  20% special covers a tax period with a day from 2023-10-01 through 2026-09-30.
  The 30% special is for individuals only, for 2027 and 2028. Either is chosen
  on the return without prior notice, from general or simplified taxation. The
  recipe checks the period, not the business.

## Read the result

`return` holds the amounts the return asks for, before interim payments:

| Figure | Meaning |
|---|---|
| `taxable_base_10`, `taxable_base_8`, `taxable_base_1`, `taxable_base` | Sales without tax, below JPY 1,000 dropped at each rate |
| `sales_tax` | National tax on that base: 7.8%, 6.24% at the reduced rate, 0.78% for food at 1% |
| `deductible_10`, `deductible_8`, `deductible_1`, `deductible_tax` | National tax deducted |
| `national_tax` | Below JPY 100 dropped; a refund is negative and keeps every yen |
| `local_tax` | 22/78 of `national_tax`, rounded the same way |
| `total` | National and local tax together |

`shouhizei-general` also returns `deduction`. `full` means taxable sales without
tax are at most JPY 500 million (annualized for a shorter period) and at least 95%
of all sales. `proportional` means the proportional method was applied.
**`not_allowed` means full deduction isn't permitted and `return` deducts too
much**: use `partial_deduction=proportional`, or the itemized method
(個別対応方式) outside these recipes.

The figures from `sales_tax` through `payable` at the top level combine national
and local tax and always assume full deduction. They are an estimate and differ
slightly from the return.

## Check coverage before calculation

The recipes use posted lines at 10%, reduced 8% (`8r`), food at 1% (`1`) and old 8% (`8o`). A period
with a taxable line at another rate is refused. `rate_split: old_8_present` means
old 8% lines are included: their national share is 6.3%, not 6.24%, so `return`
isn't usable and the return needs its old-rate schedules. `from` and `to` must
match the confirmed tax period.

**Food at 1%.** From 2027-04-01 through 2029-03-31 food that was taxed at 8% is
taxed at 1%. Review the `8r` lines dated in that period first: the recipes take
the recorded rate, and some 8% lines are correct. The
[classification guide](../../jp-tax-classification/guides/classification.md#food-at-1)
lists them. Then:

- **General taxation.** 1% purchases are deducted like the others. A food seller
  often pays more tax on purchases than it collects, which gives a refund.
- **Simplified taxation and the specials.** All the tax on 1% sales is deducted,
  whatever the business class, so those sales add nothing to the amount due. The
  other sales use their usual percentage, and the 75% rule leaves 1% sales out.
- **Choosing a method.** Only general taxation can give that refund. For the tax
  period that includes 2027-04-01, special rules let a food seller leave
  simplified taxation, or become taxable, by a notice filed during the period.
  Ask the tax accountant before choosing. Interim payments also have a special
  calculation, which these recipes don't include.

Record these so that the figures are right:

- **Amounts.** Tax-inclusive Books record gross amounts, tax-exclusive Books net.
- **Purchases without a qualifying invoice on a tax-exclusive Book.** Record the
  price without its full 10%, 8% or 1%: 10,000 for a payment of 11,000, even when
  only part of the tax is posted to 仮払消費税. If the line includes the
  non-deductible part, the deduction comes out too high.
- **Purchases deductible without an invoice.** Record `invoice: true` where the law
  allows full deduction from the books alone, such as public transport under JPY
  30,000 or, for a small business through 2029-09-30, a purchase under JPY
  10,000 (少額特例).
- **Returns and discounts.** Record them on the opposite side with the original
  category and rate. The recipes net them from sales or purchases.

Not included, so adjust the return for them yourself: tax paid on imports, bad
debts, stock held when a business becomes taxable or exempt, adjustments for
fixed assets and rental housing, reverse-charge services and interim payments.
The recipe doesn't group non-invoice purchases by supplier; confirm that none
passes the yearly cap (JPY 100 million for periods beginning from 2026-10-01,
JPY 1 billion before).

Non-invoice purchase deduction uses the purchase date:

| Purchase date | Deduction percentage |
|---|---|
| 2023-10-01 through 2026-09-30 | 80% |
| 2026-10-01 through 2028-09-30 | 70% |
| 2028-10-01 through 2030-09-30 | 50% |
| 2030-10-01 through 2031-09-30 | 30% |
| From 2031-10-01 | 0% |

The simplified recipe requires a valid election and a business class from 1 to 6
on every taxable sale except food at 1%, or a confirmed Book default. Give `deemed_pct` a percentage
for each class used; a class without one is refused.

## Preview, then save a reviewed result

Inspect `iris status --task jp-tax-classification.classify` for Book tax settings,
then `iris status --task jp-tax-filing.filing` for recipe inputs. Both packages
must be selected; `jp-tax-amount` is optional. When purchase tax is added up per
purchase, a recorded `tax.amount` is used as that purchase's tax.

From the Book folder, this previews the general calculation for a confirmed
calendar-year 2026 tax period:

```sh
iris overlay recipe jp-tax-filing.shouhizei-general --set from=2026-01-01 --set to=2026-12-31
```

For simplified taxation, use `jp-tax-filing.shouhizei-simplified` with the same
period, plus `--set deemed_pct='{"1":90,"2":80,"3":70,"4":60,"5":50,"6":40}'`
after confirming that map applies. For the specials, use
`jp-tax-filing.shouhizei-special` with the period alone. Substitute your actual period and inputs.
Each calculation runs only when invoked.

Preview does not create a file. To save reviewed figures, repeat the command with
`--apply --out filings/consumption-tax-2026.md`, choosing the desired Book-relative
path. The file records a calculation aid and its package version, recipe and
inputs. Run `iris validate` to replay it.

Both local MCP modes use `list_recipes` to discover canonical CLI recipe IDs
and parameter schemas, then `run_recipe(recipe=ID_FROM_LIST, params={...})`
to preview. The IDs are `jp-tax-filing.shouhizei-general`,
`jp-tax-filing.shouhizei-simplified` and `jp-tax-filing.shouhizei-special`. To record reviewed figures, add
`apply=true, out="filings/consumption-tax-2026.md"` outside `params`.
`out` alone still previews. Parent mode also requires `book` on both calls.
See the [return examples](../tests/returns.yaml), which reproduce the NTA guides'
worked examples, the [calculation examples](../tests/filings.yaml) and the
[transition cases](../tests/transitions.yaml).

## Primary references

[NTA reform and transition guidance](https://www.nta.go.jp/taxes/shiraberu/zeimokubetsu/shohi/keigenzeiritsu/invoice-review/),
[NTA full input deduction](https://www.nta.go.jp/taxes/shiraberu/taxanswer/shohi/6401.htm),
[NTA taxable sales ratio](https://www.nta.go.jp/taxes/shiraberu/taxanswer/shohi/6405.htm),
[NTA simplified taxation](https://www.nta.go.jp/taxes/shiraberu/taxanswer/shohi/6505.htm),
[NTA simplified business classes](https://www.nta.go.jp/taxes/shiraberu/taxanswer/shohi/6509.htm),
[NTA return guides](https://www.nta.go.jp/publication/pamph/01.htm),
[NTA invoice Q&A 126 (purchase tax methods)](https://www.nta.go.jp/taxes/shiraberu/zeimokubetsu/shohi/keigenzeiritsu/pdf/qa/126.pdf) and
[130 (purchases without an invoice)](https://www.nta.go.jp/taxes/shiraberu/zeimokubetsu/shohi/keigenzeiritsu/pdf/qa/130.pdf),
[NTA food rate change](https://www.nta.go.jp/taxes/shiraberu/zeimokubetsu/shohi/keigenzeiritsu/zeiritsuhikisage.htm) and
[its Q&A](https://www.nta.go.jp/taxes/shiraberu/zeimokubetsu/shohi/keigenzeiritsu/pdf/0026011-135-03.pdf).
