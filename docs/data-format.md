# データの書き方

`komaokuri-spec.html` のデータの区画（「ここから書き換える」から「ここまで書き換える」まで）を書き換えると、自分の仕様の図になります。画面はこのデータだけで決まります。仕組みのコードは別の場所にあるので、ふつうは触りません。

この文書では、図の1つの矢印（または補足）を「手」と呼びます。

書き換えるのは `META`・`STATUS`・`ACTORS`・`DECISIONS`・`SCENES` の5つです。

## いちばん小さい例

データの区画をまるごと次に置き換えると、2人・1場面・2手の図になります。

```js
const META = {
  id: 'hello', title: 'あいさつ', subtitle: '動く流れの図', badge: '', lead: '',
  roles: { u: '人', bot: 'サーバー', staff: '担当', sys: 'システム' },
  notifyLabel: '通知',
};
const STATUS = { done: '作り終えた', partial: '仮で動く', todo: '未着手' };
const ACTORS = [
  { id: 'user', name: 'あなた', role: 'u' },
  { id: 'server', name: 'サーバー', role: 'bot' },
];
const DECISIONS = [];
const SCENES = [
  { key: 'hello', title: 'あいさつする', desc: '',
    steps: [
      { id: 'say', from: 'user', to: 'server', kind: 'msg', label: 'こんにちは' },
      { id: 'reply', from: 'server', to: 'user', kind: 'reply', label: 'こんにちは', status: 'todo' },
    ] },
];
```

## META（画面の題と言葉）

| 項目 | 意味 |
|---|---|
| `id` | ブラウザに設定を覚えるときの名前。図ごとに別の英数字にする |
| `title` / `subtitle` | 左上の題と小題。`title` はタブの名前にもなる |
| `badge` | 題の横の小さな札（「社内向け」「見本」など）。空にすると出さない |
| `lead` | 題の下の1行の説明 |
| `roles` | 役割の名前。キーは `u`・`bot`・`staff`・`sys` の4つだけ。色は役割ごとに決まっている |
| `notifyLabel` | `kind:'notify'`（緑の破線）の意味。例「通知」 |

役割は4つで固定です。人やシステムがもっと多いときは、どれかの役割をまとめて使います（例 アプリとカレンダーを両方 `sys`）。「強調」のボタンは、送る側の役割で手を選び、ほかの手を薄くします。

## STATUS（作り終えたかの言葉）

```js
const STATUS = { done: '作り終えた', partial: '仮で動く', todo: '未着手' };
```

キーは `done`・`partial`・`todo` の3つで固定です。右側の言葉だけ変えられます（`todo` の言葉はボタンの名前にも使われます）。手に `status:'todo'` を付けると、一覧に「未着手」の印が付き、「未着手の手の一覧」にも出ます。

## ACTORS（登場する人とシステム）

```js
const ACTORS = [
  { id: 'user',   name: '利用者',      role: 'u' },
  { id: 'app',    name: '予約\nアプリ', role: 'sys' },
  { id: 'server', name: '予約\nサーバー', role: 'bot' },
];
```

- `id` は手の `from`・`to` で指すための名前。半角の英数字と `-`・`_` で、ほかと重ならないようにする
- `name` は図の上の箱に出る名前。`\n` で2行にできる
- 左から順に並ぶ

## DECISIONS（決まり）

```js
const DECISIONS = [
  { id: 'D1', title: '予約は30分単位', state: 'decided', note: '理由や出どころ' },
  { id: 'P1', title: '15分来なければ自動で取り消す', state: 'proposal', note: '未定：取り消す前に知らせるか' },
];
```

- `id` は半角の英数字と `-`・`_` で、ほかと重ならないようにする
- `state` は `decided`（決定）か `proposal`（案）
- 決まりが1つも無いときは `const DECISIONS = [];` にする
- 手の `decisions` から id で指す。説明の欄で決まりを押すと、題・状態・メモと、その決まりを使っている手の一覧が出る
- 「決まりの一覧」で全部を見られる

## SCENES（場面と手）

```js
const SCENES = [
  { key: 'reserve', title: '空きを探して予約する',
    desc: '利用者が条件で空いている部屋を探し、予約を確保するまで。',
    steps: [
      { id: 'search', from: 'user', to: 'app', kind: 'msg', label: '空いている部屋を探す',
        does: '利用者が日時・人数を入れて検索する。',
        screen: '「日時と人数を入れてください」と検索ボタン',
        record: 'なし',
        decisions: ['D1'], status: 'done' },
      { id: 'hold', from: 'server', kind: 'self', label: '重なりを確かめて確保する' },
      { id: 'wait-order', kind: 'note', from: 'app', to: 'server', label: '未定：キャンセル待ちの順番の決め方' },
    ] },
];
```

- `key` は場面の名前。半角の英小文字・数字・`-` だけで、ほかの場面と重ならないようにする
- `title` と `desc` は場面の名前と説明

手（`steps` の1つ）の項目:

| 項目 | 意味 |
|---|---|
| `id` | 手の名前。半角の英小文字・数字・`-` だけで、同じ場面の中で重ならないようにする。リンクはこの名前で手を指すので、手を足したり並べ替えたりしてもリンクは変わらない |
| `from` / `to` | 送る側と受ける側の ACTORS の `id`。`self` は `from` だけ。`note` は帯を `from` から `to` まで引く |
| `kind` | `msg` 依頼（実線）、`reply` 返事（破線）、`notify` 通知（緑の破線）、`self` 自分の中の処理（折り返し）、`note` 補足の帯 |
| `label` | 矢印の上の短い名前 |
| `does` | 説明の欄の「起きること」 |
| `screen` | 説明の欄の「画面に出るもの」 |
| `record` | 説明の欄の「記録されるもの」 |
| `decisions` | 関係する決まりの id の配列 |
| `status` | 作り終えたか。STATUS のキー（`done`・`partial`・`todo`） |

`id`・`from`・`label` はどの手にも必ず書きます。`to` は `self` 以外で必ず書きます。`kind` を省くと `msg` になります。`from` と `to` が同じ手は、`kind` が `note` 以外なら `self`（折り返し）として描きます。`does`・`screen`・`record`・`decisions`・`status` は省略できます。

## データの検査

開いたときにデータを検査し、問題があれば画面の上に赤い帯で出します。描ける所は描きます。

- ACTORS・DECISIONS・STATUS に無いものを指している
- id や key が重なっている、使えない文字がある

## 開き方と操作

- ファイルをブラウザで開くだけで動きます。外部のライブラリも通信も使いません
- URL の `#場面のkey/手のid`（例 `#reserve/search`）で、その手を開きます。`#reserve` だけなら場面の最初です。`/` が2つ以上あるリンクは誤りとして警告します。手を進めると URL も変わります
- 見つからない場面や手のリンクは、別の手を黙って開かず、上に警告を出します
- 「この手のリンクをコピー」で、今の手を指すリンクを写せます。URL の `?` 以降は写しません。ファイルを直接開いているときは `#場面のkey/手のid` の部分だけを写します
- キーは ← → で1手ずつ、Space で再生と一時停止、Home で最初へ。ボタンを選んでいるときの Space は、そのボタンを押す操作になります
- 印刷すると、全場面の手を文章で並べた手順書になります。最後に決まりの一覧が付きます
- データの文字は、画面では文字として出ます（HTML として解釈しません）

## 書くときの注意

- データは JavaScript として書きます。引用符・カンマ・括弧を間違えると、データ全体が読めなくなり、画面の上に「データの書き方に誤りがあります」と出ます。どこが違うかは、ブラウザの開発者ツールのコンソールで確かめてください
- 文字の中に `</script>` を書くと HTML が壊れます。`<` を書きたいときは `\u003c` と書きます
