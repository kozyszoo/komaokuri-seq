# komaokuri-seq（コマ送り手順書）

シーケンス図の矢印を順に再生しながら、手順ごとの処理内容・画面の文言・決定事項を確認できる HTML テンプレートです。

![会議室予約のシーケンス図を順に再生し、手順の説明と決定事項を表示して、手順へのリンクを共有する様子](docs/images/overview.gif)

HTML ファイル 1 つで動作し、ビルドや外部ライブラリは必要ありません。外部との通信も行いません。データは手で書くほか、仕様書や Mermaid のシーケンス図から AI に生成させることもできます。

## 特徴

- シーケンス図の再生に合わせて、各手順の説明を吹き出しで表示
- 画面の文言、記録する内容、仕様の決定事項、開発の進み具合を手順ごとに記述
- 仕様の決定事項をクリックすると、その決定が関係するすべての手順を一覧表示
- `komaokuri-seq.html#reserve/hold` のような URL で、特定の手順を直接表示
- 手順のデータに書き間違いがあると、画面上部に警告を表示
- スマートフォンでの閲覧と、手順書形式での印刷に対応

## 動作環境

シーケンス図の表示と編集には、Web ブラウザとテキストエディタを使用します。動作は Google Chrome で確認しています。AI で HTML を生成する場合は、[Claude Code](https://code.claude.com/docs/) などの AI エージェントも必要です。

## クイックスタート

### AI エージェントに導入を任せる

仕様書や Mermaid のシーケンス図から HTML を生成する[スキル](skills/komaokuri-seq/SKILL.md)があります。Claude Code などの AI エージェントに次の文を貼り付けると、スキルのインストールからサンプルの表示までを依頼できます。

```text
https://github.com/kozyszoo/komaokuri-seq の README を読んで、コマ送り手順書のスキルを導入してください。

1. パッケージ管理ツールの APM が無い場合は、公式サイト（https://microsoft.github.io/apm/）の手順でインストールする。実行するコマンドを先に見せて、了承を得る
2. README の apm install のコマンドから、今使っている AI エージェントに対応するものを選び、-g を付けたまま実行する。対応するコマンドが無い場合や、実行に失敗した場合は、別の方法に変えずに知らせる
3. インストール先に SKILL.md と komaokuri-seq.html があることを確認する
4. インストールした komaokuri-seq.html をブラウザで開き、サンプルを表示する。開けない場合は、ファイルの場所を知らせる

終わったら、インストール先と、仕様書からコマ送り手順書を作るときの頼み方を教えてください。
```

スキルは、どのプロジェクトでも使えるようにインストールされます。コマンドの実行やファイルの書き込みの許可を求められたら、内容を確認し、問題がない場合だけ許可してください。Claude Code では、APM がインストール済みの環境で、サンプルの表示まで進むことを確認しています。

### コマンドでスキルを入れる

AI エージェントに任せず、自分でコマンドを実行する場合の手順です。スキルには HTML テンプレートも含まれるため、リポジトリのクローンは不要です。[APM](https://github.com/microsoft/apm) をインストールし、使用する AI エージェントに合わせてコマンドを実行します。

```sh
apm install -g kozyszoo/komaokuri-seq --target claude       # Claude Code
apm install -g kozyszoo/komaokuri-seq --target codex        # Codex
apm install -g kozyszoo/komaokuri-seq --target antigravity  # Antigravity（一部検証）
apm install -g kozyszoo/komaokuri-seq --target copilot      # GitHub Copilot（未検証）
```

`-g` を付けると、どのプロジェクトでも使えます。付けない場合は、実行したプロジェクトだけで使えます。

> [!NOTE]
> スキルを使った HTML の生成は、Claude Code と Codex で確認しています。Antigravity では、テンプレートを手動でコピーした状態での生成だけを確認しています。GitHub Copilot では検証していません。

リポジトリをクローンした場合は、APM を使わずにスキルをコピーすることもできます。

```sh
mkdir -p ~/.claude/skills
cp -R skills/komaokuri-seq ~/.claude/skills/  # Claude Code の場合
```

### サンプルを開く

HTML を生成する前に、完成した手順書を操作して試すための手順です。スキルや AI エージェントは必要ありません。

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

## 使い方

### 1. 手順のデータを作る

次のいずれかの方法で、サンプルのデータを自分の仕様に置き換えます。AI で生成する場合は、次の点に注意してください。

> [!IMPORTANT]
> - 業務の仕様を渡す場合は、所属組織で許可された AI を使用し、機密情報や個人情報を除いてください。
> - 生成された HTML は、開く前にソースを確認し、意図しない処理や外部との通信が含まれていないことを確かめてください。テンプレートを使った場合は、元のファイルとの差分で、データの範囲外が変更されていないことも確認できます。

#### 手動入力における記述例

`komaokuri-seq.html` をコピーし、「ここから書き換える」から「ここまで書き換える」までのデータを編集します。`META` の `id` は、図ごとに別の値にしてください。1 つの手順は次のように記述します。

```js
{ id: 'hold', from: 'server', kind: 'self', label: '重なりを確かめて確保する',
  does: '同じ部屋・同じ時間にほかの予約が無いかを確かめ、無ければ確保する。',
  record: '予約（部屋・時間・予約した人・確保した時刻）',
  decisions: ['D2'], status: 'done' },
```

すべての項目と最小構成の例は、[データの書き方](docs/data-format.md)を参照してください。

#### スキルで生成する

スキルを入れた AI エージェントに仕様書や Mermaid のシーケンス図を渡し、「この仕様をコマ送り手順書にして」のように依頼します。

#### Claude Code などの AI エージェントを利用する

[`prompts/fill-template.txt`](prompts/fill-template.txt) を使うと、スキルを入れずに生成できます。クローンしたフォルダに仕様書または Mermaid のファイルを置き、そのフォルダで AI エージェントを起動して、次のように依頼します。

```text
prompts/fill-template.txt の指示に従って、コマ送り手順書を作ってください。
仕様は my-spec.md、出力先は my-steps.html です。
komaokuri-seq.html は変更しないでください。
```

テンプレートを使わず、Mermaid の図を簡単なアニメーションにするだけの場合は、[`prompts/simple.txt`](prompts/simple.txt) の末尾に図を貼り付けて AI に渡します。

### 2. ブラウザで確認する

作成した HTML をブラウザで開き、手順を最後まで再生します。登場人物の指定の誤りや `id` の重複などがあると、画面上部に警告が表示されます。

```text
場面「reserve」の手順「search」の from「usr」が ACTORS にありません
```

引用符やカンマなど、書式の誤りの箇所は、ブラウザの開発者ツールのコンソールで確認できます。

### 3. 共有して修正する

HTML を社内の Web サーバーや GitHub Pages などに配置すると、手順ごとの URL を共有できます。共有したい手順を表示し、ブラウザのアドレス欄の URL をコピーしてください。

閲覧中に気づいた質問や修正案は、手順ごとのメモに残せます。保存先は使用中のブラウザだけです。AI に修正を依頼するときは、「質問・修正案をまとめてコピー」→「文をコピー」の順に押します。コピーした文を AI に貼り付け、HTML ファイルも一緒に渡してください。

## 設定

`komaokuri-seq.html` のデータにある `META` で、画面の表示を変更できます。

| 項目 | 説明 |
|---|---|
| `id` | メモと表示の設定をブラウザに保存するときの名前。図ごとに別の英数字を指定 |
| `title` / `subtitle` | 画面左上のタイトルとサブタイトル。`title` はブラウザのタブにも表示 |
| `roles` | 登場人物やシステムの役割の名前。色分けに使う `u`・`bot`・`staff`・`sys` の 4 つ |
| `fields` | 説明欄の見出し。省略時は「何が起きるか」「画面に表示するもの」など |

`META` のほかの項目は、[データの書き方](docs/data-format.md#meta画面の題と言葉)を参照してください。

## セキュリティ

手順のデータに含まれる文字列は、HTML として解釈せずに表示します。

脆弱性を見つけた場合は、[SECURITY.md](SECURITY.md) の手順で報告してください。

## コントリビューション

Issue と Pull Request を受け付けています。変更時の確認方法は [CONTRIBUTING.md](CONTRIBUTING.md) を参照してください。

## ライセンス

HTML テンプレートは [MIT License](LICENSE)、ドキュメント・画像・プロンプトは [CC BY 4.0](LICENSE-docs) です。

作成した仕様の内容に、これらのライセンスは適用されません。画面右上のクレジットは削除できます。テンプレートを再配布する場合は、HTML 冒頭のライセンス表示を残してください。
