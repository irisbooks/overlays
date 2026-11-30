# 12か月分の定率法による償却表を計算する

[English](schedule.md) | **日本語**

定率法の適用可否、耐用年数、取得日に対応する償却率表を確認します。所定の償却率、保証率、改定償却率、初回の決算月、備忘価額を指定してください。このレシピを使えるのは、各年の供用期間が12か月ある場合に限ります。取得初年度の月割計算には対応していません。

帳簿フォルダーで `iris context --task jp-declining-balance.schedule` を実行し、タスクの内容を確認します。次は、[実行できるテスト例](../tests/recipes.yaml)にある耐用年数8年の例について、計算結果を表示するコマンドです。

```sh
iris overlay recipe jp-declining-balance.teiritsu --set cost=1000000 --set life=8 --set rate=0.250 --set guarantee=0.07909 --set revised=0.334 --set start=2027-03
```

実際には、対象資産について確認した値を指定してください。結果を表示するだけなら、資産ファイルは変更されません。確認した償却表を保存する場合は、同じコマンドに `--apply --out assets/2026/equipment.md` を追加します。パスは、既存の資産ファイルのものに置き換えてください。保存すると、`schedule` と `schedule_source` に、償却表、パッケージのバージョン、レシピ、入力値が記録されます。保存したら、`iris validate` で記録した計算を再実行して確かめてください。

ローカル MCP では、単一帳簿・親フォルダーのどちらのモードでも、`list_recipes` で入力形式を確認し、`run_recipe(recipe="jp-declining-balance.teiritsu", params={...})` に確認済みの同じ値を渡して結果を表示します。保存時は `params` の外に `apply=true, out="assets/2026/equipment.md"` を追加します。`out` だけでは保存しません。親フォルダーのモードでは、両方の呼び出しに `book` も指定します。

保存しても、減価償却の仕訳は作成されず、会計ビューが承認されることもありません。パッケージを有効にするだけでは、資産の税務上の償却方法は決まりません。
