# コマ送り手順書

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

## クイックスタート

[`komaokuri-seq.html`](komaokuri-seq.html) をダウンロードするか、リポジトリをクローンしてブラウザで開きます。

```sh
git clone https://github.com/kozyszoo/komaokuri-seq.git
cd komaokuri-seq
open komaokuri-seq.html  # macOS の場合
```

架空の会議室予約システムを題材にしたサンプルが表示されます。

| キー | 操作 |
|---|---|
| `→` / `←` | 次の手順 / 前の手順 |
| `Space` | 再生 / 一時停止 |
| `Home` | 最初の手順に戻る |

## 使い方

### データを編集する

`komaokuri-seq.html` をコピーし、「ここから書き換える」から「ここまで書き換える」までのデータを編集します。1 つの手順は次のように記述します。

```js
{ id: 'hold', from: 'server', kind: 'self', label: '重なりを確かめて確保する',
  does: '同じ部屋・同じ時間にほかの予約が無いかを確かめ、無ければ確保する。',
  record: '予約（部屋・時間・予約した人・確保した時刻）',
  decisions: ['D2'], status: 'done' },
```

すべての項目と最小構成の例は、[データの書き方](docs/data-format.md)を参照してください。

### AI に生成させる

1. [`prompts/fill-template.txt`](prompts/fill-template.txt) の末尾に、仕様または Mermaid のシーケンス図を貼り付ける
2. `komaokuri-seq.html` と `docs/data-format.md` を添えて AI に渡す

テンプレートを使わず、Mermaid の図を簡単なアニメーションにするだけの場合は、[`prompts/simple.txt`](prompts/simple.txt) を利用できます。

> [!IMPORTANT]
> - 業務の仕様を渡す場合は、所属組織で許可された AI を使用し、機密情報や個人情報を除いてください。
> - 生成された HTML は、開く前にソースを確認し、意図しない処理や外部との通信が含まれていないことを確かめてください。テンプレートを使った場合は、元のファイルとの差分で、データの範囲外が変更されていないことも確認できます。

### Claude Code のスキルとして使う

[APM](https://github.com/microsoft/apm)（Agent Package Manager）でインストールします。

```sh
apm install -g kozyszoo/komaokuri-seq --target claude
```

`-g` を付けると `~/.claude/skills/` に入り、どのプロジェクトでも使えます。付けない場合は、実行したプロジェクトの `.claude/skills/` に入ります。

APM を使わない場合は、クローンしたリポジトリからスキルをコピーします。

```sh
mkdir -p ~/.claude/skills
cp -R skills/komaokuri-seq ~/.claude/skills/
```

Claude Code で「この仕様をコマ送り手順書にして」のように依頼すると、HTML が生成されます。

### 共有する

生成した HTML を社内の Web サーバーや GitHub Pages などに配置すると、手順ごとの URL を共有できます。

閲覧中に気づいた質問や修正案は、手順ごとのメモに残せます。保存先は使用中のブラウザだけです。「質問・修正案をまとめてコピー」から、対象の手順とメモをまとめた文をコピーし、Claude Code に貼り付けて修正を依頼できます。

### Claude Code のセッションに指示を送る

[herdr](https://herdr.dev) 上で Claude Code を実行している場合は、付属の [`session_send.py`](skills/komaokuri-seq/session_send.py) を使って、図の画面からセッションに指示を送信できます。設定方法と公開範囲の注意点は、[Claude Code のセッションへ送る欄](docs/data-format.md#claude-code-のセッションへ送る欄)を参照してください。

## ライセンス

- HTML テンプレートと `session_send.py` は [MIT License](LICENSE)
- ドキュメント、画像、プロンプトは [CC BY 4.0](LICENSE-docs)

このテンプレートで作成した仕様の内容に、これらのライセンスは適用されません。画面右上のクレジットは削除してもかまいませんが、テンプレートを再配布する場合は、HTML 冒頭のライセンス表示を残してください。

## 作者

kozzy（[GitHub](https://github.com/kozyszoo) / [X](https://x.com/kozzy0919) / [note](https://note.com/kozzy0919)）
