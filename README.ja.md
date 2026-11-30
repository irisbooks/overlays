# IrisBooks overlays

[English](README.md) | **日本語**

オーバーレイは、[IrisBooks](https://irisbooks.io/) の帳簿に検証・金額補完・計算の機能を加えるパッケージです。一つのパッケージに、その機能の入力項目、使い方のガイド、実行できるテスト例をまとめています。使うパッケージは帳簿ごとに選んで有効にします。

## 使いたいパッケージを選ぶ

以下はすべて署名付きで公開している版です。

| 分類 | パッケージ | 用途 | 署名付きリリース |
|---|---|---|---|
| 仕訳補完 | [journal-balance](journal-balance/README.ja.md) | 貸借が一致するよう、未入力の金額を1件補完 | [2026.10.1](https://github.com/irisbooks/overlays/releases/tag/journal-balance%402026.10.1) |
| 仕訳補完 | [inventory-disposal](inventory-disposal/README.ja.md) | 数量・決済額・取得履歴から売却原価と損益を提案 | [2026.10.1](https://github.com/irisbooks/overlays/releases/tag/inventory-disposal%402026.10.1) |
| 日本の消費税 | [jp-tax-classification](JP/jp-tax-classification/README.ja.md) | 帳簿の税設定と仕訳明細の税区分を検証 | [2026.10.1](https://github.com/irisbooks/overlays/releases/tag/jp-tax-classification%402026.10.1) |
| 日本の消費税 | [jp-tax-amount](JP/jp-tax-amount/README.ja.md) | 税抜明細に未入力の税額を提案 | [2026.10.1](https://github.com/irisbooks/overlays/releases/tag/jp-tax-amount%402026.10.1) |
| 日本の消費税 | [jp-tax-filing](JP/jp-tax-filing/README.ja.md) | 本則課税・簡易課税の計算資料を作成 | [2026.10.1](https://github.com/irisbooks/overlays/releases/tag/jp-tax-filing%402026.10.1) |
| 日本の固定資産 | [jp-small-asset-deduction](JP/jp-small-asset-deduction/README.ja.md) | 少額資産特例の取得日別の金額基準と年間限度額を検証 | [2026.10.1](https://github.com/irisbooks/overlays/releases/tag/jp-small-asset-deduction%402026.10.1) |
| 日本の固定資産 | [jp-declining-balance](JP/jp-declining-balance/README.ja.md) | 12か月分の定率法による償却表を計算 | [2026.10.1](https://github.com/irisbooks/overlays/releases/tag/jp-declining-balance%402026.10.1) |
| 日本の株式報酬 | [jp-rsu](JP/jp-rsu/README.ja.md) | RSU の権利確定時の評価額を計算し、仕訳を補完して追加の給与収入を年単位で集計 | [2026.11.1](https://github.com/irisbooks/overlays/releases/tag/jp-rsu%402026.11.1) |
| 日本の有価証券 | [jp-securities-basis](JP/jp-securities-basis/README.ja.md) | 上場株式の端数処理後の取得費を、帳簿価額と分けて計算 | [2026.11.1](https://github.com/irisbooks/overlays/releases/tag/jp-securities-basis%402026.11.1) |
| 日本の外貨 | [jp-foreign-currency](JP/jp-foreign-currency/README.ja.md) | 通常の米ドル現預金の取得費を引き継ぎ、実現した為替差損益を計算 | [2026.11.1](https://github.com/irisbooks/overlays/releases/tag/jp-foreign-currency%402026.11.1) |

日本向けのパッケージは `JP/` に、共通のパッケージはリポジトリのルートに置いています。日本向けにどれを選ぶか、パッケージが受け持たない作業は何かは、[日本向けの概要](JP/README.ja.md)にまとめています。フォルダーはソースを整理するためだけのもので、どこに置いてもパッケージ ID、バージョンの指定、有効にする方法は同じです。

`jp-tax-amount` と `jp-tax-filing` を使うには、`jp-tax-classification@2026.10.1` も有効にする必要があります。この二つは互いには依存しません。依存先は自動では選ばれないので、明示的に選んでください。ほかのパッケージは単独で使えます。表の「分類」は、パッケージを探しやすくするための区分です。

エンジン（`iris` コマンド本体）は、パッケージの式から使える関数と値を提供しています。この仕様をバインディングと呼び、各パッケージは必要なバインディングのバージョンを宣言しています。七つの `2026.10.1` はバインディング5が必要で、[Iris v0.2.18](https://github.com/irisbooks/iris/releases/tag/v0.2.18) で動作を確認しています。三つの `2026.11.1` はバインディング6が必要で、[Iris v0.2.23](https://github.com/irisbooks/iris/releases/tag/v0.2.23) で動作を確認しています。各リリースには、そのバージョンのパッケージ本体と署名を添付しています。ソースのテスト方法は「[対応するエンジンを用意する](CONTRIBUTING.ja.md#対応するエンジンを用意する)」を参照してください。

## 帳簿で使う

初めての方は、[CLI の導入と帳簿の作成](https://irisbooks.io/docs/ja/getting-started/)から始めてください。以下は、既存の帳簿フォルダーで実行する例です。パッケージが必要とするバインディングと、ここに書いた CLI コマンドの両方に対応したエンジンを使ってください。

パッケージを使うまでは2段階です。`install` でパッケージを帳簿の `config/overlay-packages/` にコピーし、`select` で有効にするパッケージを選びます。次は貸借補完だけを有効にする例です。`select` は有効なパッケージの一覧をまるごと置き換えるので、ほかに使い続けるパッケージがあれば、それも並べて指定してください。

```sh
iris overlay install --pin journal-balance@2026.10.1
iris overlay list --json
iris overlay select --pin journal-balance@2026.10.1
iris context
iris context --task journal-balance.journal
iris overlay guide journal-balance.journal.ja
iris overlay example journal-balance.journal 'tests/autocomplete.yaml#money-only balance needs no extra journal fields'
```

依存先も含め、使うパッケージはすべて `--pin` で指定します。変更の前に `list` で今の選択を確かめ、必要なら `select --dry-run --json` で何が変わるかを確認できます。すべて無効にするときは `select --off` を使います。無効にしても、記録済みの項目と結果、過去の計算結果を再現するための定義は帳簿に残ります。Iris 本体による構造と貸借の検証も、そのまま続きます。

日本向けの事業用帳簿を新しく作ると、既定で `2026.10.1` の七つが選ばれます。個人用の帳簿と、日本以外の事業用帳簿では、仕訳補完の二つが選ばれます。既存の帳簿の選択は、利用者が変えるまでそのままです。

## CLI コマンドの使い分け

| 操作 | 現在の CLI コマンド |
|---|---|
| 仕訳補完の候補を確認 | `iris journal complete <journal>` |
| 確認した補完を適用 | `iris journal complete --apply --revision HASH <journal>` |
| 仕訳と証憑の参照関係を確認 | `iris references <path>` |
| 帳簿を検証 / 確認した項目補完を適用 | `iris validate` / `iris validate --apply` |
| 計算結果を確認 / 確認した結果を保存 | `iris overlay recipe <id> --set name=value` / `--apply --out PATH` を追加 |
| 同期で拒否された操作の確認・再試行の準備 | `iris sync issues list --json` / `iris sync issues retry` |

計算と仕訳補完は、既定では結果を表示するだけです。レシピは `--out PATH` を付けただけでは書き込まず、保存するには `--apply` も必要です。反対に、パッケージの選択と更新は既定でそのまま実行され、`--dry-run` を付けたときだけ変更内容の確認で止まります。

記帳（`iris post`。下書きの仕訳を記帳済にする操作）は、これらとは別の操作です。`iris post` は記帳したあと、連携済みの帳簿全体を同期します。このとき、ほかの未同期の変更も一緒に同期されます。同期せずに記帳だけするときは `iris post --local` を使います。

上の例は帳簿フォルダーで実行します。別の場所から実行するときは `--book-path PATH` で帳簿を指定し、サーバーの帳簿を操作するときは `--book-id ID` を使います。CLI のフラグは引数の前後どちらに置いてもかまいません。`--` より後ろはフラグとして解釈しません。

パッケージのバインディングだけでなく、ここに書いた CLI コマンドに対応したエンジンも必要です。パッケージを使う前に、`iris journal complete --help`、`iris validate --help`、`iris overlay recipe --help` で使い方を確認してください。CLI の旧名 `autocomplete`・`show`・`attention` は削除しました。ローカル MCP のツール名は `complete_journal`・`list_sync_issues`・`retry_sync_issues` です。テストの `autocomplete` 項目の名前は変わりません。

## AI アシスタントでタスクを確認する

`iris context`・`iris overlay guide`・`iris overlay example` と同じ情報は、ローカル MCP の `get_book_context`、`read_overlay_guide`、`read_overlay_example` でも読めます。実行する前に、そのタスクの入力項目、対応範囲、テスト例を確認してください。各ガイドには、CLI コマンドとローカル MCP のツール名の両方を書いています。詳しい構文は [CLI リファレンス](https://irisbooks.io/docs/ja/cli-reference/)を参照してください。

CLI の計算レシピは、`--apply --out PATH` を指定するまで結果を表示するだけです。仕訳補完で編集するのは下書きで、記帳するかどうかは別に判断します。パッケージ内の説明は参照資料であり、操作を許可するものではありません。検証に通っても、税制上の適用要件を満たしていることや、申告書が完成していることを保証するものではありません。

## ローカル MCP のレシピ実行

ローカル MCP サーバーには、一つの帳簿を対象にする単一帳簿モードと、複数の帳簿を収めた親フォルダーを対象にするモードがあります。どちらのモードでも、レシピは `list_recipes` と `run_recipe` で扱います。ID は CLI と同じ `jp-declining-balance.teiritsu` などです。レシピごとにあった旧 MCP ツールは削除しました。

計算の入力は `params` に渡します。既定では結果を表示するだけで、`out` を指定しただけでは保存しません。確認したあとで保存するときは、`params` の外に `apply=true` と、帳簿からの相対パスの `out` を指定します。旧 `write` 引数は削除しました。親フォルダーのモードでは、両ツールに `book` も必要です。不明な引数や型の誤りは、実行する前にエラーになります。

## リモート MCP は読み取り専用

リモート（クラウド）MCP は、初回リリースでは帳簿を読むだけで、記帳はできません。帳簿に保存されているパッケージの参照情報は読めます。原資料をアップロードして保存することもできますが、そのときオーバーレイは実行されません。CEL もレシピも実行せず、仕訳も変更しません。この文書にある実行と保存の例は、ローカルの CLI とローカル MCP サーバー向けです。変更はローカルで検証してから同期します。

## 改善を提案する・問題を報告する

パッケージの構成、エンジンの要件、テスト、リリースの方針は [CONTRIBUTING.ja.md](CONTRIBUTING.ja.md) にまとめています。問題は [GitHub の issue](https://github.com/irisbooks/overlays/issues) で報告できます。パッケージのバージョン、入力、期待する結果を添えてください。

## ライセンス

[Apache License 2.0](LICENSE)。エンジンは別の利用条件で配布しています。
