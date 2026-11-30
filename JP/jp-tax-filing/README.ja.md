# 消費税の計算資料を作る

[English](README.md) | **日本語**

記帳済の仕訳の税情報から、本則課税または簡易課税の計算資料を作ります。まず計算結果を表示して確認します。確認した結果は、保存を明示的に指定したときだけ、計算条件とともに `filings/` に記録されます。

## 利用前に確認すること

[jp-tax-classification@2026.10.1](../jp-tax-classification/README.ja.md) も有効にしてください。`jp-tax-amount` は不要です。対応範囲はガイドで確かめてください。対象はガイドに記載した10%・8%の計算に限られ、出力は計算補助資料です。申告書の作成と提出は別に行います。

[公開状況とエンジンの要件](../../README.ja.md#使いたいパッケージを選ぶ)、[導入と有効化の手順](../../README.ja.md#帳簿で使う)も確認してください。

## タスクに沿って進める

タスク ID は `jp-tax-filing.filing` です。帳簿フォルダーで次を実行します。

```sh
iris context --task jp-tax-filing.filing
iris overlay guide jp-tax-filing.filing.ja
```

[操作ガイド](guides/filing.ja.md)に入力、コマンド、対応範囲を記載しています。[タスク定義](tasks.yaml)から、次のテスト例も参照できます。

- [計算例](tests/filings.yaml)
- [経過措置の期間別の例](tests/transitions.yaml)
