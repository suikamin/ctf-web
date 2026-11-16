---
title: "WebCTF入門：サーバー概論"
subtitle: "HTTP通信の裏側とバックエンドの構造"
author: "suikamin@github"
lang: ja
format:
  revealjs:
    theme: dark
    transition: slide
    embed-resource: true
    navigation-mode: linear
    slide-level: 2
    slide-number: true
    preview-links: auto
    highlight-style: monokai
    code-line-numbers: true
    width: 1280
    height: 720
    include-in-header:
      text: |
        <script src="https://cdn.jsdelivr.net/npm/mermaid@10/dist/mermaid.min.js"></script>
        <script src="modern_web_architecture_slides_files/libs/quarto-diagram/mermaid.min.js"></script>
        <script>
        window.addEventListener("load", async function () {
          if (typeof mermaid === "undefined") return;
          mermaid.initialize({
            startOnLoad: false,
            theme: "dark"
          });
          const els = document.querySelectorAll("pre.mermaid-diagram");
          let i = 0;
          for (const el of els) {
            const text = el.textContent.trim();
            try {
              const res = await mermaid.render("mmd-" + (++i), text);
              const div = document.createElement("div");
              div.style.textAlign = "center";
              div.style.margin = "0.6em 0";
              div.innerHTML = res.svg || res;
              const svg = div.querySelector("svg");
              if (svg) {
                svg.style.maxWidth = "100%";
                svg.style.maxHeight = "260px";
                svg.style.height = "auto";
              }
              el.replaceWith(div);
            } catch (e) {
              console.error(e);
            }
          }
        });
        </script>
        <style>
        .reveal {
          font-family: "Hiragino Kaku Gothic ProN", "Noto Sans JP", "Meiryo", sans-serif;
          font-size: 28px;
        }
        .reveal h2 {
          border-bottom: 2px solid #38bdf8;
          padding-bottom: 0.2em;
          margin-bottom: 0.6em;
        }
        .reveal ul {
          line-height: 1.6;
        }
        .reveal li {
          margin-bottom: 0.35em;
        }
        .reveal pre code {
          font-size: 0.75em;
          line-height: 1.4;
          max-height: 460px;
        }
        /* リッチなテーブル装飾（単色・シンプル） */
        .reveal table {
          width: 100%;
          font-size: 0.78em;
          border-collapse: collapse;
          margin-top: 0.5em;
          border: 2px solid #475569;
        }
        .reveal table thead th {
          background-color: #1e3a8a;
          color: #ffffff;
          font-weight: bold;
          padding: 0.6em 0.8em;
          border-bottom: 2px solid #38bdf8;
          text-align: left;
        }
        .reveal table tbody td {
          padding: 0.55em 0.8em;
          border-bottom: 1px solid #334155;
          background-color: #181825;
          color: #f1f5f9;
        }
        .reveal table tbody tr:nth-child(even) td {
          background-color: #232538;
        }
        </style>
---

![](スライド1.JPG)

# 1. サーバーの本質 {background-color="#1e1e2e"}

## サーバーの正体とは？

* **ハードウェアの側面**
  * 連続稼働に耐え、大量のリクエストを捌く性能を持ったコンピュータ。
  * 私たちが普段使っているPCと、基本的な構造は何ら変わりがない。
* **ソフトウェアの側面**
  * 特定のポート（例: `80`, `443`, `8080`）を開いて通信を待ち受けているプロセス（常駐プログラム）。
* **ハードとソフトの両方で意味を持つ多義語**である。

## 「これください」→「はいどうぞ」の関係

* クライアントのブラウザはサーバーに向かって、**HTTP** という共通で理解できる書式に従って「これをください」と**リクエスト**を送る。
* サーバーは受け取ったリクエストをもとに、**HTTP** の書式に従って**レスポンス**を返す。
* 普段意識していないかもしれないが、ブラウザの検索バー（アドレスバー）は **`GET` メソッド（＝これください）** でリクエストを送っている。つまり、私たちはいつの間にかサーバーに向かって「これください」と言いまくっていた。
* この時、この2者間にできたコネクション（通信路）を **TCP** と呼ぶ。

<pre class="mermaid-diagram">
flowchart LR
    Client["クライアント (ブラウザ)"]
    Server["サーバー (Port 80 / 443)"]

    Client -->|"① HTTPリクエスト (GET : これください)"| Server
    Server -->|"② HTTPレスポンス (200 OK : はいどうぞ)"| Client
</pre>

## HTTPはヘッダーとボディに分かれる

実際に `curl` コマンドで通信の中身を見てみよう。

```bash
$ curl -i example.com
HTTP/1.1 200 OK
Date: Wed, 21 Oct 2026 21:09:24 GMT
Content-Type: text/html; charset=utf-8
Transfer-Encoding: chunked
Connection: keep-alive
Server: cloudflare
Last-Modified: Wed, 21 Oct 2026 19:26:44 GMT
Allow: GET, HEAD
Accept-Ranges: bytes
Age: 6
cf-cache-status: HIT
CF-RAY: a4e33e3a9ae1f5dd-NRT
alt-svc: h3=":443"; ma=86400

<!doctype html><html lang=en><head><meta charset=utf-8><title>Example Domain</title></head>
<body><p>This domain is for use in documentation examples without needing permission.</p></body></html>
```

`HTTP/1.1` から始まる前半が **ヘッダー**、空行を挟んだ後半のHTMLが **ボディ**。

# 2. 現代Webシステムの階層と役割 {background-color="#1e1e2e"}

## 「サーバー」は様々な機能が連携しあっている

* Webシステムは1つのソフトで完結するのではなく、役割ごとに分かれた複数のサーバーがバケツリレーで処理している。

<pre class="mermaid-diagram">
flowchart TB
    Browser["ブラウザ"]
    Proxy["① リバースプロキシ / Webサーバー (Nginx, Apache)"]
    App["② アプリケーションサーバー (Python/Flask, Node.js, PHP)"]
    Data["③ データストア / OS (MySQL, Redis, Linuxシェル)"]

    Browser -->|"HTTPリクエスト"| Proxy
    Proxy -->|"転送 (リバースプロキシ)"| App
    App -->|"クエリ・コマンド発行"| Data
</pre>

## 3つの主要レイヤーと役割

| 階層 | 主な役割・代表例 | 攻撃手法 |
| :--- | :--- | :--- |
| **① リバースプロキシ** | 通信受付、静的配信、ルーティング *(Nginx, Apache, Envoy)* | パストラバーサル、リクエスト解釈差（Smuggling） |
| **② アプリサーバー** | ビジネスロジック、認証、動的生成 *(Flask, Express, Rails, PHP)* | パラメータ改ざん、認証回避、IDOR、SSTI |
| **③ データストア / OS** | データ保存、システム呼び出し *(PostgreSQL, SQLite, OS Shell)* | SQL Injection、OSコマンドインジェクション |

# 3. サーバーを作ってみる {background-color="#1e1e2e"}

## 自分のPCでサーバーを作り、自分自身にアクセスする

* TCP/IPプロトコルスタックによるパケットの組み立てや送受信は、アプリケーションではなく **OSのカーネル** が担う中核機能である。
* ブラウザが `localhost`（`127.0.0.1`）へ接続する際も、OSは通常のインターネット通信と全く同様にHTTPテキストをTCPセグメントやIPパケットへと厳密にカプセル化し、ポート番号に基づくルーティング処理を実行する。
* 物理的なLANケーブルやWi-Fiアンテナへ信号を送り出す直前に、OS内部の **ループバックインターフェース** でパケットがUターンして自分自身のPCの別ポートに行くだけで、OSが行っているプロトコル処理や送受信される生データの構造は、地球の裏側のサーバーと通信する場合と何ら変わらない。

<pre class="mermaid-diagram">
flowchart LR
    Browser["自分のブラウザ (localhost:3000)"]
    Kernel["OSカーネル (TCP/IPカプセル化)"]
    Loop["ループバック (127.0.0.1) でUターン"]
    Server["自分のサーバー (Port 3000)"]

    Browser -->|"① リクエスト"| Kernel
    Kernel -->|"② 内部ルーティング"| Loop
    Loop -->|"③ 別ポートへ到着"| Server
</pre>

## Node.js + Express で index.html を返す最小コード

同じフォルダに `server.js` と `index.html` を用意し、`express()` で配信する最小構成。

```javascript
const express = require('express');
const path = require('path');

const app = express();

// "/" に GET リクエストが来たら index.html を返す
app.get('/', (req, res) => {
  res.sendFile(path.join(__dirname, 'index.html'));
});

// 3000番ポートを開いて待ち受け開始
app.listen(3000, () => {
  console.log('Server running at http://localhost:3000');
});
```

```bash
$ npm init -y && npm install express
$ node server.js
```

# 4. Node.js 概論 {background-color="#1e1e2e"}

## Node.js とは何か？

* 本来、JavaScript は**ブラウザの中でWebページの画面（HTML）を動かすためだけの言語**だった。
* Google Chrome に搭載されている高速なJavaScriptエンジン **「V8」** をブラウザから取り出し、**サーバー（OS上）で直接動かせるようにした実行環境**が **Node.js** である。

| 比較項目 | ブラウザの JavaScript | Node.js（サーバー側） |
| :--- | :--- | :--- |
| **動く場所** | ユーザーのブラウザの中 | **サーバーのOS上** |
| **主な役割** | 画面のアニメーション・UI操作 | **HTTP通信の待ち受け・DB接続・認証処理** |
| **触れる対象** | 画面要素（`document`, `window`） | **ファイル操作 (`fs`)・ネットワーク (`http`)・OS (`process`)** |
| **コードの公開範囲** | 誰でもブラウザで閲覧できる | **サーバー内部にあり外部からは見えない** |

## Node.js の特徴：なぜサーバーとして人気なのか？

* **フロントエンドとバックエンドの言語を統一できる**
  * ブラウザ側もサーバー側も同じ JavaScript で書けるため、現代のWeb開発やCTFの問題サーバーで非常に広く使われている。
* **イベント駆動・非同期I/O（大量の同時接続に強い）**
  * ファイル読込やDB検索などの「待ち時間」に処理を止めず、1つのスレッド（イベントループ）で次々と別のリクエストを捌くことができる。

<pre class="mermaid-diagram">
flowchart LR
    Req["多数のリクエスト"]
    Loop["Node.js イベントループ (待ち時間で止まらない)"]
    IO["OS / DB (ファイル読込・SQL検索)"]

    Req -->|"① 次々と受付"| Loop
    Loop -->|"② 重い処理を裏へ依頼"| IO
    IO -->|"③ 完了したら通知"| Loop
</pre>

## Node.js と Express の役割分担

* **Node.js** はJavaScriptをOS上で動かすための土台（ランタイム）、**Express** はその上でWebサーバーを短いコードで書くためのフレームワーク。

| コードの記述 | 役割と意味 | Web CTF での注目ポイント |
| :--- | :--- | :--- |
| `const app = express()` | Webサーバーの本体を作成する | どんな設定や認証チェックが入っているか確認する |
| `app.get('/', ...)` | **ルーティング**：URLとHTTPメソッドの窓口を定義する | `/admin` や `/flag` など隠れたURLがないか探す |
| `req` (Request) | クライアントから届いたリクエスト情報 | **ユーザーの入力口**（`req.query`, `req.body`, `req.cookies`） |
| `res` (Response) | クライアントへ返すレスポンスの操作 | `res.sendFile()` でファイルを返す際、パストラバーサルがないか見る |
| `app.listen(3000)` | 3000番ポートを開いて待ち受けを開始する | どのポートでサーバーが動いているか把握する |

## エンドポイントとは？

* **エンドポイント（Endpoint）** とは、クライアントがアクセスできる**「URLパス」と「HTTPメソッド」の組み合わせ（窓口）**のこと。
* サーバーはエンドポイントごとに異なる処理を割り当てて待ち受ける。

```text
GET  /              -> トップページ (index.html) を返す
GET  /api/users     -> ユーザー一覧 (JSON) を返す
POST /api/login     -> ログイン認証を行い結果を返す
```

## GET と POST の本質的な違い

Web通信で最も頻繁に使われる2大メソッド。

| 項目 | GET メソッド | POST メソッド |
| :--- | :--- | :--- |
| **主な目的** | データの**取得**（これください） | データの**送信・作成・変更**（これを受け取って処理して） |
| **パラメータの送信場所** | **URLの末尾（クエリ文字列）**<br>`/search?keyword=ctf` | **HTTPリクエストのボディ（本文）**<br>URLには直接現れない |
| **ブラウザ履歴 / キャッシュ** | 履歴に残り、キャッシュされる | 原則キャッシュされず、再送信時に確認が出る |
| **Node.js (Express) での取得** | `req.query.keyword` | `req.body.username`（※要body-parser/jsonミドルウェア） |

* **使い分けの基準**
  * 検索やページ閲覧のように「サーバーの状態を変えない取得」は **GET**。
  * ログインやパスワード送信、データ更新のように「ボディで秘匿・大量データを送り状態を変える」処理は **POST**。

## Web API とは？

* **API (Application Programming Interface)** とは、プログラム同士がデータを受け渡すための規約。
* WebにおけるAPI（Web API）は、HTMLの画面ではなく**「JSONなどの構造化データ」**を返すエンドポイントを指すことが多い。

<pre class="mermaid-diagram">
flowchart LR
    Client["フロントエンド (ブラウザ/JS)"]
    Server["バックエンド (Node.js API)"]

    Client -->|"① HTTPリクエスト (GET /api/user)"| Server
    Server -->|"② JSONレスポンス { name: 'admin', id: 1 }"| Client
</pre>

* サーバー側でHTML全体を組み立てて返すのではなく、データ（JSON）だけを返すことで、画面の一部分だけをスムーズに書き換える現代的なWebアプリが作られる。

## JavaScript の Fetch API とは？

* **`fetch()`** とは、ブラウザ上のJavaScriptからページを再読み込みすることなく、**裏側で非同期にHTTPリクエストを送信できる標準関数**。
* これにより、画面をリロードせずにAPIから最新データを取得したり、フォームの送信を行ったりできる。

<pre class="mermaid-diagram">
flowchart LR
    JS["ブラウザ内 JS (fetch実行)"]
    API["APIサーバー (Express)"]

    JS -->|"① 非同期でバックグラウンド送信"| API
    API -->|"② レスポンス (JSON)"| JS
    JS -->|"③ DOMを書き換えて画面を部分更新"| JS
</pre>

## `fetch()` の基本コード例

**1. GETリクエスト（データの取得）**

```javascript
// /api/data に GET リクエストを送り、JSONを受け取る
fetch('/api/data')
  .then(res => res.json())
  .then(data => {
    console.log(data); // 届いたデータを処理
  })
  .catch(err => console.error(err));
```

**2. POSTリクエスト（JSONデータの送信）**

```javascript
// /api/login に POST でデータを送信
fetch('/api/login', {
  method: 'POST',
  headers: {
    'Content-Type': 'application/json'
  },
  body: JSON.stringify({ username: 'guest', pass: '1234' })
})
  .then(res => res.json())
  .then(data => console.log('送信成功:', data));
```
