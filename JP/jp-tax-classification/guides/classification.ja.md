# 消費税の設定と税区分を検証する

[English](classification.md) | **日本語**

課税事業者か免税事業者かを確認し、`config/book.yaml` の `consumption_tax.status` に `taxable` または `exempt` を記録します。設定がなければ未確認として扱い、免税とはみなしません。課税事業者の帳簿では、課税方式と経理方式も確認してください。そのうえで、次の項目を実際に確認した値に置き換え、既存の設定に追加します。

```yaml
region: JP
currency: JPY
scale: 0
consumption_tax:
  status: taxable
  method: general        # general: 本則課税、simplified: 簡易課税
  accounting: tax_included  # tax_included: 税込、tax_excluded: 税抜
```

仕訳明細の `tax` には、税区分の `category`、税率の `rate`、必要に応じてインボイスの有無を示す真偽値の `invoice` を記録します。簡易課税の課税売上には、1〜6の `business_class` も必要です。確認済みの `consumption_tax.business_class` を帳簿の既定値として使うこともできます。

| 項目 | 指定できる値 |
|---|---|
| `category` | `taxable_sale`、`taxable_purchase`、`exempt_sale`、`exempt_purchase`、`export_sale`、`out_of_scope`、`securities_sale` |
| `rate` | `10`（標準）、`8r`（軽減）、`1`（飲食料品。2027年4月1日から2029年3月31日まで）、`8o`・`5`・`3`（旧税率）。輸出売上は `0` または省略 |
| `invoice` | 記録する場合は YAML の `true` または `false` |

税込経理では仕訳の金額を税込、税抜経理では税抜で記録します。証憑、税区分、取引日に適用する税率、金額の税込・税抜の扱いは、利用者が確認してください。指定した税率の値が有効でも、その取引に適用できるとは限りません。

## 飲食料品の税率1%

2027年4月1日から2029年3月31日まで、軽減税率8%の対象だった飲食料品は税率が1%になります。売上も仕入れも `rate: 1` で記録します。酒類と外食は10%のままです。2027年4月1日より前の日付で税率1を指定するとエラーになります。簡易課税でも、1%の売上に `business_class` は必要ありません。

次の取引は、この期間でも `8r` で正しい記録です。そのため、本来は1%の明細を `8r` で記録しても、`iris validate` では見つかりません。`8r` の明細は1件ずつ確かめてください。

- 新聞の定期購読
- 2027年1月1日より前に結んだ定期供給契約による飲食料品のうち、2027年4月1日より前に代金を支払った分
- 2027年1月1日より前に販売条件が示され、2027年4月1日より前に申し込んだ通信販売の飲食料品
- 8%で販売した飲食料品の返品、値引き、販売奨励金

定期供給契約と通信販売の8%は、選んで適用するものではありません。ただし、契約や販売条件が1%を前提にしている場合は1%です。仕入れには、売り手のインボイスに記載された税率を使います。売り手が3月30日に8%で出荷した商品は、4月に届いても8%です。2029年4月1日以降に引き渡す飲食料品は、契約日にかかわらず `8r` に戻ります。1%で販売した飲食料品の返品は、その後も税率1で記録します。

帳簿フォルダーで次を実行し、記録した入力を確認します。仕訳のパスは実際のものに置き換えてください。

```sh
iris context --task jp-tax-classification.classify --record journals/2026-10/purchase.md
iris validate
```

ローカル MCP では `get_book_context` で入力を確認し、`validate` で検証します。

## 科目ごとの既定の税区分

たいていの科目は、ほぼいつも同じ税区分になります。たとえば消耗品費は課税仕入、給料賃金は不課税です。会計ソフトで科目ごとに既定の税区分を設定するように、そうした科目と通常の税区分を `config/book.yaml` に書きます。

```yaml
overlay_settings:
  jp-tax-classification:
    derivations:
      tax.category-default:
        params:
          accounts:
            '費用:消耗品費': taxable_purchase
            '費用:給料賃金': out_of_scope
            '収益:売上高': taxable_sale
```

キーは勘定科目表にある科目のパスそのもの、値は上の表の税区分です。地代家賃（事業用か居住用か）や雑費のように、取引によって税区分が変わる科目は書かないでください。

書いた科目の明細にまだ税区分がなければ、既定の税区分を候補として示します。候補は `iris validate` で表示され、`iris validate --apply` で記録されます。記録済みの税区分は置き換えません。既定値が決めるのは税区分だけです。税率は品目と取引日によって変わるので、課税取引には税率も付けてください。この設定がなければ候補は出ず、税情報のない明細は未分類のままです。このパッケージは金額を補完しません。未入力の税額を提案させるには [jp-tax-amount](../../jp-tax-amount/README.ja.md)、計算資料を作るには [jp-tax-filing](../../jp-tax-filing/README.ja.md) を選択します。

[設定と税区分の例](../tests/classification.yaml)、[税区分と税率のテスト](../tests/tax-lines.yaml)、[既定の税区分のテスト](../tests/category-default.yaml)も参照できます。

## 根拠資料

国税庁の[令和8年度税制改正特集](https://www.nta.go.jp/taxes/shiraberu/zeimokubetsu/shohi/keigenzeiritsu/invoice-review/)と[飲食料品に係る消費税率引下げの資料・Q&A](https://www.nta.go.jp/taxes/shiraberu/zeimokubetsu/shohi/keigenzeiritsu/zeiritsuhikisage.htm)を参照してください。
