# komaokuri-seq（コマ送り手順書）

シーケンス図の矢印を順に再生しながら、手順ごとの処理内容・画面の文言・決定事項を確認できる HTML テンプレートです。

![会議室予約のシーケンス図を順に再生し、手順の説明と決定事項を表示して、手順へのリンクを共有する様子](docs/images/overview.gif)

HTML ファイル 1 つで動作し、ビルドや外部ライブラリは必要ありません。単体で開いた場合、外部との通信も行いません。データは手で書くほか、仕様書や Mermaid のシーケンス図から AI に生成させることもできます。

## 特徴

- 図の再生に合わせて、各手順の説明を吹き出しで表示
- 画面の文言、記録する内容、仕様の決定事項、開発の進み具合を手順ごとに記述
- 仕様の決定事項をクリックすると、その決定が関係するすべての手順を一覧表示
- `komaokuri-seq.html#reserve/hold` のような URL で、特定の手順を直接表示
- 手順のデータに書き間違いがあると、画面上部に警告を表示
- スマートフォンでの閲覧と、手順書形式での印刷に対応

## 動作環境

図の表示と編集には、Web ブラウザとテキストエディタを使用します。動作は Google Chrome で確認しています。次の機能を使う場合は、追加のツールが必要です。

| 機能 | 必要なツール |
|---|---|
| Claude Code のスキル | [Claude Code](https://code.claude.com/docs/)、[APM](https://github.com/microsoft/apm)（コピーして入れる場合は不要） |
| 図の画面から Claude Code に指示を送る | Claude Code、[herdr](https://herdr.dev)、Python 3.9 以上 |

## クイックスタート

リポジトリをクローンし、`komaokuri-seq.html` をブラウザで開きます。Git を使わない場合は、[`komaokuri-seq.html`](komaokuri-seq.html) のページ右上にあるダウンロードボタンから保存してください。

```sh
git clone https://github.com/kozyszoo/komaokuri-seq.git
cd komaokuri-seq
open komaokuri-seq.html  # macOS の場合
```

架空の会議室予約システムを題材にしたサンプルが表示されます。「再生」を押すか、次のキーで操作してください。

| キー | 操作 |
|---|---|
| `→` / `←` | 次の手順 / 前の手順 |
| `Space` | 再生 / 一時停止 |
| `Home` | 最初の手順に戻る |

### Claude Code のスキルを入れる（任意）

仕様書や Mermaid のシーケンス図から HTML を生成するための[スキル](skills/komaokuri-seq/SKILL.md)があります。APM を使う場合は、次のコマンドで追加します。

```sh
apm install -g kozyszoo/komaokuri-seq --target claude
```

`-g` を付けると `~/.claude/skills/` に入り、どのプロジェクトでも使えます。付けない場合は、実行したプロジェクトの `.claude/skills/` に入ります。

APM を使わない場合は、クローンしたリポジトリからコピーします。

```sh
mkdir -p ~/.claude/skills
cp -R skills/komaokuri-seq ~/.claude/skills/
```

## 使い方

### 1. 手順のデータを作る

次のいずれかの方法で、サンプルのデータを自分の仕様に置き換えます。AI で生成する場合は、次の点に注意してください。

> [!IMPORTANT]
> - 業務の仕様を渡す場合は、所属組織で許可された AI を使用し、機密情報や個人情報を除いてください。
> - 生成された HTML は、開く前にソースを確認し、意図しない処理や外部との通信が含まれていないことを確かめてください。テンプレートを使った場合は、元のファイルとの差分で、データの範囲外が変更されていないことも確認できます。

#### 手で書く

`komaokuri-seq.html` をコピーし、「ここから書き換える」から「ここまで書き換える」までのデータを編集します。`META` の `id` は、図ごとに別の値にしてください。1 つの手順は次のように記述します。

```js
{ id: 'hold', from: 'server', kind: 'self', label: '重なりを確かめて確保する',
  does: '同じ部屋・同じ時間にほかの予約が無いかを確かめ、無ければ確保する。',
  record: '予約（部屋・時間・予約した人・確保した時刻）',
  decisions: ['D2'], status: 'done' },
```

すべての項目と最小構成の例は、[データの書き方](docs/data-format.md)を参照してください。

#### Claude Code のスキルで生成する

スキルを入れた Claude Code に仕様書や Mermaid のシーケンス図を渡し、「この仕様をコマ送り手順書にして」のように依頼します。

#### ほかの AI で生成する

[`prompts/fill-template.txt`](prompts/fill-template.txt) の末尾に、仕様または Mermaid のシーケンス図を貼り付け、`komaokuri-seq.html` と `docs/data-format.md` を添えて AI に渡します。出力された HTML は、拡張子 `.html` のファイルとして保存してください。

テンプレートを使わず、Mermaid の図を簡単なアニメーションにするだけの場合は、[`prompts/simple.txt`](prompts/simple.txt) を利用できます。

### 2. ブラウザで確認する

作成した HTML をブラウザで開き、手順を最後まで再生します。登場人物の指定の誤りや `id` の重複などがあると、画面上部に警告が表示されます。

```text
場面「reserve」の手順「search」の from「usr」が ACTORS にありません
```

引用符やカンマなど、書式の誤りの箇所は、ブラウザの開発者ツールのコンソールで確認できます。

### 3. 共有して修正する

HTML を社内の Web サーバーや GitHub Pages などに配置すると、手順ごとの URL を共有できます。共有したい手順を表示し、ブラウザのアドレス欄の URL をコピーしてください。

閲覧中に気づいた質問や修正案は、手順ごとのメモに残せます。保存先は使用中のブラウザだけです。「質問・修正案をまとめてコピー」を押し、Claude Code に貼り付けて修正を依頼できます。

herdr 上で Claude Code を実行している場合は、付属の [`session_send.py`](skills/komaokuri-seq/session_send.py) を使って、図の画面からセッションに指示を送信できます。設定方法は、[Claude Code のセッションへ送る欄](docs/data-format.md#claude-code-のセッションへ送る欄)を参照してください。

## 設定

`komaokuri-seq.html` のデータにある `META` で、画面の表示を変更できます。

| 項目 | 説明 |
|---|---|
| `id` | メモと表示の設定をブラウザに保存するときの名前。図ごとに別の英数字を指定 |
| `title` / `subtitle` | 画面左上のタイトルとサブタイトル。`title` はブラウザのタブにも表示 |
| `roles` | 登場人物やシステムの役割の名前。色分けに使う `u`・`bot`・`staff`・`sys` の 4 つ |
| `fields` | 説明欄の見出し。省略時は「何が起きるか」「画面に表示するもの」など |
| `sendUrl` | `session_send.py` で配信している画面の URL。省略可 |

`META` のほかの項目は、[データの書き方](docs/data-format.md#meta画面の題と言葉)を参照してください。

## セキュリティ

手順のデータに含まれる文字列は、HTML として解釈せずに表示します。`session_send.py` のサーバーは `127.0.0.1` でのみ待ち受けます。

別の端末から `session_send.py` を使う場合の注意点は、[Claude Code のセッションへ送る欄](docs/data-format.md#claude-code-のセッションへ送る欄)を参照してください。脆弱性を見つけた場合は、[SECURITY.md](SECURITY.md) の手順で報告してください。

## コントリビューション

Issue と Pull Request を受け付けています。変更時の確認方法は [CONTRIBUTING.md](CONTRIBUTING.md) を参照してください。

## ライセンス

HTML テンプレートと `session_send.py` は [MIT License](LICENSE)、ドキュメント・画像・プロンプトは [CC BY 4.0](LICENSE-docs) です。

作成した仕様の内容に、これらのライセンスは適用されません。画面右上のクレジットは削除できます。テンプレートを再配布する場合は、HTML 冒頭のライセンス表示を残してください。
