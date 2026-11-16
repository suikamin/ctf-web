---
title: "ゼロからわかる   Webプログラミング入門"
subtitle: "HTML / CSS / JavaScript の仕組みと動かし方"
format:
  revealjs:
    theme: serif
    slide-number: true
    navigation-mode: linear
    controls: true
    scrollable: false
    center: true
    transition: fade
    code-copy: true
    width: 1280
    height: 720
    embed-resources: true
---

# はじめに {background-color="#1e293b"}

## 普段見ているWebページはどう動いている？ {.smaller}

スマホやパソコンでWebサイトを見るとき、裏側では何が起きているでしょうか？

::: {.columns}
::: {.column width="60%"}

1. あなたがURLを開く（またはクリックする）
2. サーバーから**「文字やコードが書かれたファイル」**が送られてくる
3. あなたの**ブラウザ（ChromeやSafari）**がそれを解釈して、キレイな画面に組み立てて表示する！

:::

::: {.column width="40%"}
::: {.callout-note}

### Webの主役はブラウザ

実は、Webサイトの画面を作って動かしているのは**あなたのパソコンの中のブラウザ**です。
:::
:::
:::

今日学ぶのは、ブラウザに「どう表示して、どう動かすか」を指示する**3つの言葉**です。

## Webを支える3大言語の役割 {.smaller}

Webページは、役割が異なる**3つの言語のチームワーク**で作られています。

| 言語           | 役割           | 人間に例えると | 具体的にすること                             |
| :------------- | :------------- | :------------: | :------------------------------------------- |
| **HTML**       | 骨組み・中身   |    **骨格**    | 「ここにタイトル」「ここにボタン」と配置する |
| **CSS**        | デザイン・装飾 |  **皮膚・服**  | 「赤色にする」「角を丸くする」「右に寄せる」 |
| **JavaScript** | 動き・反応     | **筋肉・神経** | 「押されたら数を増やす」「メッセージを出す」 |

::: {.callout-tip}

### この3つを覚える順番

**HTML（骨組み） ➔ CSS（見た目） ➔ JavaScript（動き）** の順に進めると、パズルのように自然に理解できます！
:::

# 第1歩：HTMLで骨組みを作ろう {background-color="#0f172a"}

## HTMLファイルはメモ帳で作れる！ {.smaller}

HTMLはただの**テキストファイル**です。

パソコンにメモ帳などのテキストエディタがあれば、今すぐ作れます。

```html
<!DOCTYPE html>
<html>
  <head>
    <meta charset="UTF-8" />
    <title>はじめてのWebページ</title>
  </head>
  <body>
    <h1>こんにちは！</h1>
    <p>自分のパソコンでWebページを作れました！</p>
  </body>
</html>
```

::: {.callout-tip}
この内容を `index.html` という名前で保存し、ブラウザで開くだけで、Webページが開きます！
:::

## タグの基本：「挟む」と役割が決まる {.smaller}

HTMLのルールはとてもシンプルです。文字を **`<タグ名>`** と **`</タグ名>`** で挟むだけ！

```html
<h1>大見出しです</h1>
<p>これは普通の文章（段落）です。</p>
<button>送信ボタン</button>
```

::: {.columns}
::: {.column width="50%"}

- **開始タグ**：`<p>` （ここから段落スタート）
- **中身**：文章や画像
- **終了タグ**：`</p>` （ここで段落おしまい）

:::

::: {.column width="50%"}
::: {.callout-note}

### タグの役割（セマンティクス）

ブラウザに対して「この文字は見出しだよ」「ここはボタンだよ」と意味を教えてあげています。
:::
:::
:::

## HTMLの2大エリア：`<head>` と `<body>` {.smaller}

HTMLファイルの中身（`<html>` の中）は、大きく**2つの部屋**に分かれています。

::: {.columns}
::: {.column width="50%"}

### `<head>`（設定）

**画面には直接表示されない**、ページの設定情報を書く場所です。

```html
<head>
  <meta charset="UTF-8" />
  <title>タブに表示される名前</title>
  <!-- CSSの読み込みなどもここ！ -->
</head>
```

- 文字化け防止のおまじない（`charset="UTF-8"`）
- ブラウザのタブや検索結果に出るタイトル（`<title>`）
- CSSファイルなどの読み込み設定

:::

::: {.column width="50%"}

### `<body>`（画面）

**ユーザーの目に触れるすべての要素**を配置する主役の場所です。

```html
<body>
  <h1>画面に出るタイトル</h1>
  <p>ここに書いた文字や画像が表示されます。</p>
  <button>押せるボタン</button>
</body>
```

- 見出し、文章、画像、ボタン、リンクなど
- 普段私たちがWebサイトとして見ている画面は、すべてこの `<body>` の中身です！

:::
:::

## まず覚えるべき！超基本タグ5選 {.smaller}

これだけ知っていれば、簡単なページはもう組めます。

| タグ              | 意味                   | 画面での見え方                         |
| :---------------- | :--------------------- | :------------------------------------- |
| `<h1>` 〜 `<h6>`  | 見出し (Heading)       | 大きく太い文字になる                   |
| `<p>`             | 文章・段落 (Paragraph) | 前後に適度な改行が入る                 |
| `<a href="...">`  | リンク (Anchor)        | 下線がつき、押すと別ページへジャンプ   |
| `<img src="...">` | 画像 (Image)           | 指定した画像を表示する（終了タグなし） |
| `<button>`        | ボタン                 | クリックできる立体的なボタン           |

## タグをパワーアップさせる「属性」 {.smaller}

タグの開始部分に付け足す「オプション設定」を**属性（Attribute）**と呼びます。

```html
<a href="https://google.com" target="_blank">Googleを開く</a>
<input type="text" placeholder="名前を入力してください" />
```

- **書き方**：`属性名="値"`
- **`href`**：リンク先のURLを指定する
- **`target="_blank"`**：新しいタブで開く
- **`placeholder`**：入力欄のうっすらしたヒント文字
- **`style=""`**: CSSを記述

::: {.callout-important}
特に `<input>` タグは、`type="text"` で文字入力欄、`type="checkbox"` でチェックボックス、`type="password"` で伏字入力へと変身します！
:::

# 第2歩：ブラウザをいじって実験しよう！ {background-color="#0f172a"}

## プロの必需品：開発者ツール（DevTools） {.smaller}

CTFでは、まずブラウザの**開発者ツール**を使って裏側を見ていきます。

### 開き方

- **Windows / Linux**: `F12` キー（または `Ctrl + Shift + I`）
- **Mac**: `Cmd + Option + I`
- または、ページ上の好きな場所で **右クリック ➔「検証」**

::: {.callout-tip}

### 恐れずに触ってみよう

ここで何を書き換えても、**ページを再読み込み（F5）すれば一瞬で元に戻ります**。壊れる心配は一切ありません！
:::

# 第3歩：CSSでオシャレに着せ替えよう {background-color="#0f172a"}

## CSSの基本ルール：「誰を」「何を」「どうする」 {.smaller}

HTMLだけだと、白地に黒文字の味気ない画面。ここにデザインをつけるのが**CSS**

```css
p {
  color: blue;
  font-size: 20px;
}
```

\

::: {.columns}
::: {.column width="33%"}

### ① 誰を？

**`p`**  
「すべての段落を…」\
（セレクタ）

:::
::: {.column width="33%"}

### ② 何を？

**`color:`**  
「文字の色を…」\
（プロパティ）
:::
::: {.column width="33%"}

### ③ どうする？

**`blue;`**  
「青色にする！」\
（値）
:::
:::

::: {.callout-tip}
文末のセミコロン（`;`）を忘れずに。
:::

## 狙った場所だけ変える： クラス（class）とID（id） {.smaller}

「特定のボタンだけ赤くしたい！」という時は、HTMLに目印をつける

```html
<!-- HTML -->
<button class="btn-danger">削除</button>
<button class="btn-primary">保存</button>
<header id="main-header">サイトの看板</header>

<style>
  .btn-danger {
    background-color: red;
    color: white;
  } /* クラスは先頭にドット . */
  #main-header {
    font-size: 32px;
  } /* IDは先頭にシャープ # */
</style>
```

::: {.columns}
::: {.column width="50%"}

### クラス ＝「名札」

同じ名前を**何個でも使い回せる**\
（基本はこれを使う）
:::
::: {.column width="50%"}

### ID ＝「マイナンバー」

ページ内で**たった1つだけ**の特別な要素につける
:::
:::

## 余白の超重要ルール：ボックスモデル {.smaller}

「ボタンの文字と枠線の間を広げたい」「ボタン同士の間を離したい」  
CSSでは、すべての要素を**四角い箱**として扱います。

![](Gemini_Generated_Image_sw9fv0sw9fv0sw9f.jpg){}

\

::: {.callout-important}

- **内側の余白（ボタンをふっくらさせたい）** ➔ `padding`
- **外側の余白（隣とぶつからないように離したい）** ➔ `margin`

:::

## これだけで今風レイアウト：Flexbox {.smaller}

昔のWeb制作で最も難しかった「横並び」は、今では**たった1行**でできます。

```html
<div class="card-container">
  <div class="card">カード1</div>
  <div class="card">カード2</div>
  <div class="card">カード3</div>
</div>
```

```css
.card-container {
  display: flex; /* 親にこれをつけるだけで、子が横並びに！ */
  justify-content: center; /* まんなかに寄せる */
  gap: 20px; /* カード同士のすき間を20px空ける */
}
```

::: {.callout-tip}
ナビゲーションメニューやカード一覧など、現代のWebサイトの9割は `display: flex;` でレイアウトされています！
:::

# 第4歩：JavaScriptで動きを吹き込もう {background-color="#0f172a"}

## JavaScriptでできること {.smaller}

HTML（骨）とCSS（服）だけでは、ページは静止画のままです。  
JavaScriptは、**「ユーザーの操作に反応して画面を変化させる」**役割を担います。

::: {.columns}
::: {.column width="50%"}

### よくある使われ方

- ボタンを押すとポップアップが出る
- パスワードが短いと「8文字以上で入力してください」と赤く警告する
- 「もっと見る」を押すと追加の記事が読み込まれる

:::

::: {.column width="50%"}

### どこで動いている？

JavaScriptも、サーバーではなく**あなたのブラウザの中**で直接動いています。  
ブラウザが解釈できる言語は

- HTML
- CSS
- JavaScript
- WebAssembry

の４つだけです。

:::
:::

## 変数：データを入れる「名前付きの箱」 {.smaller}

プログラムでは、数字や文字を箱に入れて名前をつけて管理します。

```javascript
// 1. const（定数）：中身を変えない箱 ★基本はこれ！
const myName = "太郎";
// myName = "次郎"; // エラー！constは書き換え禁止

// 2. let（変数）：後から中身を入れ替えられる箱（カウンターなどに使う）
let count = 0;
count = count + 1; // OK！countは 1 になる
```

::: {.callout-tip}

### 覚えるべきルールは1つだけ

**「普段は全部 `const` を使う。数字を増やしたり中身を変えたい時だけ `let` にする。」**  
※ 昔使われていた `var` はバグの原因になりやすいので現代は使いません。
:::

## 画面のパーツをつかむ＆書き換える {.smaller}

JavaScriptから画面を操作するときは、まず**「いじりたい要素をつかむ」**ことから始まります。

```javascript
// 1. HTMLの中から「#title」というIDの要素をつかまえる
const heading = document.querySelector("#title");

// 2. その要素の文字を書き換える！
heading.textContent = "JavaScriptで書き換えました！";

// 3. その要素の文字色を変える！
heading.style.color = "red";
```

::: {.callout-note}
`document.querySelector()` のカッコの中には、CSSで使ったセレクタ（`#id` や `.class` やタグ名）をそのまま書けます！
:::

## イベント：「クリックされたら動く」見張り番 {.smaller}

「いつ動かすか」をブラウザに教えてあげるのが**イベントリスナー**です。

```javascript
// ボタンをつかむ
const btn = document.querySelector("#myButton");

// ボタンに見張り番をセット：「クリックされたら、この中の処理を実行してね！」
btn.addEventListener("click", () => {
  alert("ボタンが押されました！");
});
```

::: {.callout-important}

### Webの基本サイクル

1. **要素をつかむ**（`querySelector`）
2. **きっかけを待つ**（`addEventListener('click', ...)`）
3. **画面を変える**（`textContent` や `style` を変更）

:::

# 3つが合体！ミニ作品を作ってみよう {background-color="#0f172a"}

## HTMLにCSSとJSを組み込む2つの方法 {.smaller}

HTML・CSS・JavaScriptを合体させるには、**「直接書き込む方法」**と**「別ファイルを読み込む方法」**があります。

::: {.columns}
::: {.column width="50%"}

### ① HTMLの中に直接書く（手軽・実験向き）

`<style>` や `<script>` タグで囲んで、1つのHTMLファイルの中にすべて書きます。

```html
<head>
  <style>
    body {
      background: #f0f0f0;
    }
  </style>
</head>
<body>
  <script>
    alert("直接書いて動かす！");
  </script>
</body>
```

:::

::: {.column width="50%"}

### ② 別ファイルに分けて読み込む（実践・本格開発）

ファイルを分け、`href` や `src` 属性で繋ぎます。コードが長くなってもスッキリ整理できます！

```html
<head>
  <!-- CSSは <link href="..."> で読み込む -->
  <link rel="stylesheet" href="style.css" />
</head>
<body>
  <!-- JSは <script src="..."> で読み込む -->
  <script src="script.js"></script>
</body>
```

:::
:::

::: {.callout-note}
**なぜCSSだけ `<link href="">` なの？** ➔ CSSは「外部の装飾シートを関連付ける（リンクする）」という扱いなので `<link href="...">` を使い、JSは「プログラムのソース（`src`）を取り込んで実行する」ので `<script src="...">` を使います。
:::

## 実践：「いいね！」カウンターを作ろう {.smaller}

ボタンを押すと、数字が「1, 2, 3...」と増えていく仕組みを作ってみましょう。

::: {.columns}
::: {.column width="50%"}

### ① HTML（骨組み）

```html
<div class="box">
  <button id="likeBtn">❤️ いいね！</button>
  <span id="likeCount">0</span>
</div>
```

### ② CSS（見た目）

```css
.box {
  display: flex;
  align-items: center;
  gap: 12px;
}
#likeBtn {
  background-color: #ff4757;
  color: white;
  border: none;
  padding: 10px 16px;
  border-radius: 20px;
  cursor: pointer;
}
```

:::

::: {.column width="50%"}

### ③ JavaScript（命を吹き込む）

```javascript
let count = 0; // いいねの数

const btn = document.querySelector("#likeBtn");
const countDisplay = document.querySelector("#likeCount");

btn.addEventListener("click", () => {
  count = count + 1; // 1増やす
  countDisplay.textContent = count; // 画面を更新！
});
```

::: {.callout-tip}
たったこれだけのコードで、SNSのようなインタラクティブな動きが完成します！
:::
:::
:::

# もう一歩先へ：知っておくと役立つ知識 {background-color="#0f172a"}

## 画面を白くせずにデータを取る（非同期通信 fetch） {.smaller}

SNSのタイムラインやGoogleマップは、ページ全体を再読み込みせずにスルスル新しいデータが出ますよね。これを**非同期通信**と呼びます。

```javascript
// サーバーからデータをそっと取り寄せる（裏側で通信）
fetch("https://jsonplaceholder.typicode.com/todos/1")
  .then((response) => response.json()) // 届いたデータを解読
  .then((data) => {
    console.log("届いたデータ:", data.title);
  });
```

::: {.columns}
::: {.column width="50%"}

### 昔のWeb（同期）

ボタンを押すたびに画面全体が真っ白になってリロード。待っている間はフリーズ。
:::
::: {.column width="50%"}

### 現代のWeb（非同期）

裏側でデータだけ取り寄せるので、画面のスクロールや操作はサクサク動いたまま！
:::
:::

## セキュリティの視点：なぜ仕組みを知るべきか？ {.smaller}

F12で見たように、**ブラウザ側のコードは誰でも中身を見たり改変したりできます**。

::: {.columns}
::: {.column width="50%"}

### XSS（クロスサイトスクリプティング）

掲示板などの投稿欄に悪意あるJavaScript（`<script>盗む処理</script>`）を書き込まれ、他のユーザーの情報を盗まれてしまう攻撃。
➔ **対策**：ユーザーの入力した文字をそのままタグとして解釈させない！
:::

::: {.column width="50%"}

### クライアント検証の限界

「パスワード欄の文字数チェック」をJavaScriptだけで行っても、悪意ある人はF12で書き換えて送信できます。
➔ **教訓**：安全に関わる大事なチェックは、必ずサーバー側でも行う！
:::
:::

# まとめ & 次のステップ {background-color="#1e293b"}

## 本日のまとめ {.smaller}

| パート           | 覚えるキーワード                                            | 心得                                     |
| :--------------- | :---------------------------------------------------------- | :--------------------------------------- |
| **HTML**         | タグ（`<h1>`, `<p>`, `<button>`）、属性（`type`, `href`）   | 画面の「骨組みと意味」を作る             |
| **CSS**          | セレクタ、クラス（`.`）、ボックスモデル（margin / padding） | 「誰を・何を・どうするか」で着せ替える   |
| **JavaScript**   | `const` / `let`、`querySelector`、`addEventListener`        | 「つかんで ➔ きっかけを待って ➔ 変える」 |
| **開発者ツール** | F12（Elements / Console）                                   | 恐れずにいつでも裏側を覗いて実験する！   |
