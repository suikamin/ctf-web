---
title: "Docker入門：仕組みから学ぶコンテナ技術と実践演習"
subtitle: "Dockerfile・Compose・Express"
author: "suikamin@github"
date: today
lang: ja
format:
  html:
    toc: true
    toc-depth: 3
    toc-title: "目次"
    number-sections: true
    theme: cosmo
    code-copy: true
    code-overflow: wrap
    highlight-style: github
    embed-resources: true
---

<style>
#title-block-header {
  margin-bottom: 80px !important;
}
</style>

# Dockerとは何か？

## なぜDockerが必要なのか

ソフトウェア開発の現場では、古くから「自分のパソコンでは動いたのに、本番サーバーや他のメンバーの環境では動かない」という問題が頻発していました。\
もちろん、ソフトウェアは実行する環境に強く依存するからです。

たとえば、

- OSのディストリビューションやバージョンの違い
- プログラミング言語のランタイムバージョンの違い
- インストールされているシステムライブラリやミドルウェアのバージョン差異
- 環境変数や設定ファイルのパスの違い

などが特に問題でした。

**Docker**は、アプリケーションとその実行に必要なすべての要素（コード、ランタイム、システムツール、ライブラリ、設定ファイル）を**「コンテナ（Container）」**という単位でパッケージ化し、Dockerの上では、どんな環境でもまったく同じ動作を保証してくれます。

## イメージとコンテナ
ここで、Dockerの理解のために、`イメージ`と`コンテナ`の2つの概念を導入します。

### `イメージ`
Dockerイメージとは、読み取り専用のテンプレートファイルのことです。\
複数のファイルを`.tar.gz`にまとめるように、OSやランタイム、実行ファイルとその関係をひとつのファイルにまとめたようなものです。\
変更することはできず、これ単体では動きません。\
`<イメージ名>:<タグ>`で管理されます。

### `コンテナ`
Dockerコンテナとは、`イメージ`を起動させて作られる実際の実行環境です。\
イメージに「書き込み可能なレイヤー」が1枚追加された状態で、独立したプロセスとして動きます。\
1つのイメージから、いくつでもコンテナを同時に作ることができます。

家に例えるなら、`イメージ`は設計図で、`コンテナ`は設計図をもとに実際に立てられた家という関係です。

## Dockerfileとdocker run

たとえば、Ubuntu24.04の上にNode.js 24 で、express 5.3.0のサーバーを立てたい。

その機能が動作するために必要な最小限のOSと最小限のNode.jsと動作させたいコードだけをコンテナにまとめます。

`Ubuntu 24.04`と`Node.js:24`を入れて、ＰＣ上の`index.js`と`package.json`というファイルをコンテナ内にコピーして、`npm install`を実行、`node index.js`でサーバーを起動。

この一連の動作をDockerに教えたい。\
これを記述するのが、`Dokerfile`です。\
拡張子なしで、頭文字を大文字にします。

Dockerはこの`Dockerfile`がある位置を基準に、`build`することで、`image`を作成します。

```sh
$ ls
Dockerfile
$ docker build -t <imame_name>:<image_tag> .
```

`.` は、`Dockerfile`のあるディレクトリのパスを書きます。

Dockerイメージは、WindowsやMacでDocker Desktopを使っている場合は、バックグラウンドで動いているDocker専用の仮想環境（VM）内のストレージに保存されます。

```sh
$ docker images
```
を実行すると、今、自身のPCに保存されているイメージ名、タグ、ID、作成日時、ファイルサイズなどが一覧表示されます。

ここで保存したイメージは、以下のコマンドによって、コンテナとして起動ができます。

```sh
$ docker run <imame_name>:<image_tag>
```
ただ、この`docker run`コマンドは、ただただイメージを展開して、実行可能な状態にするだけで、サーバーとして使うにはまだ、待ち受けるポートを開けたり(`-p <PORT>`)、コンテナの中に入って、直接コマンドを操作（対話モード）するには明示的に`-it`を入れたり、シェルでこれらを一度に指定して毎回コンテナを立ち上げるのは酷なものです。

そこで、`compose.yml`を作ります。\
`compose.yml`には、どのイメージを使って、どんなコンテナを作るかを`yaml`形式で記述します。

整理すると、`Dockerfile`は`イメージ`を作り、`compose.yml`は`コンテナ`を作ります。

# Dockerfileの書き方

## 例
```dockerfile
FROM node:20-alpine

WORKDIR /app

COPY package.json package-lock.json* ./

RUN npm install --production

COPY . .

ENV NODE_ENV=production
ENV PORT=3000

EXPOSE 3000

CMD ["node", "server.js"]
```

上から、

1. ベースイメージの指定
2. コンテナ内の作業ディレクトリを設定
3. 依存関係定義ファイルを先にコピー（キャッシュ効率化のため）
4. ライブラリをインストール（イメージビルド時に実行）
5. アプリケーションのソースコードをコピー
6. 環境変数の設定
7. コンテナがリッスンするポートのドキュメント明示
8. コンテナ起動時に実行されるデフォルトコマンド

という内容です。

## 主要インストラクション（命令）の解説

### `FROM`：ベースイメージの指定
たいていの`Dockerfile` は `FROM` から始まります。 

- 例：`FROM ubuntu:24.04`, `FROM python:3.12-slim`, `FROM node:20-alpine` 

- **イメージタグの選び方**:
  - `latest`: 最新版だが、時期によって中身が変わりビルドが壊れる原因になるため、必ずバージョン（`20` など）を固定しましょう。
  - `-alpine`: Alpine Linuxベースの超軽量イメージ（数MB〜数十MB）。サイズが小さくセキュリティ面でも有利。
  - `-slim`: Debianベースから不要なパッケージを削ぎ落とした軽量イメージ。Alpine（musl libc）で動かないネイティブモジュールがある場合に適しています。

DockerfileのFROMで指定したイメージは、まずローカル環境（手元のDockerデーモン内）を探しに行き、そこに存在しない場合にデフォルトのレジストリである「Docker Hub」からダウンロード（pull）しに行きます。\
それでも見つからない場合は、エラーが返されます。\
URLで明示的に指定した場合、サードパーティー製のイメージレジストリを探しに行かせることも可能。

### `WORKDIR`：作業ディレクトリの変更
以降の `RUN`, `CMD`, `ENTRYPOINT`, `COPY`, `ADD` 命令が実行されるコンテナ内のディレクトリを指定します。存在しない場合は自動的に作成されます。

- ❌ `RUN cd /app && npm install`（次の `RUN` 行では元の `/` に戻ってしまう）
- ⭕ `WORKDIR /app` を使って明示的に移動する。

### `COPY` と `ADD`：ファイルのコピー
ホスト側のファイルやディレクトリをコンテナイメージ内にコピーします。

- **`COPY <ホスト側パス> <コンテナ内パス>`**（**基本はこちらを使う**）
  - 単純かつ明確にファイル・ディレクトリをコピーします。
- **`ADD <元> <先>`**
  - ローカルの `.tar.gz` などの圧縮アーカイブを自動展開したい場合のみ使用します。それ以外は挙動がわかりやすい `COPY` を使うのがベストプラクティスです。

:::{.callout-tip}
**COPY と ADD の違い**
`COPY`はローカルのファイルやディレクトリをコンテナ内にコピーする、シンプルで明示的な命令。余計な自動処理（勝手にファイルを展開するなど）をしないため、意図しない挙動になりにくく、Docker公式でも基本的に `COPY` の使用が推奨されている。
`ADD`は、`COPY`の機能に加えて、**リモートURLからのファイル取得**と**tarアーカイブの自動展開**
ができる。ただし、「URLから意図しないコードをダウンロードしてしまう」「tarが勝手に展開されてトラブルになる」といったセキュリティや可読性のリスクがあるため、特別な理由（tarの自動展開を行いたい場合など）以外は使わないのがベストプラクティス。
:::

### `RUN`：イメージビルド時のコマンド実行
イメージを作成する途中（ビルド時）にシェルコマンドを実行し、その結果を新しいレイヤーとして保存します。パッケージのインストールやビルド処理に使います。

```dockerfile
# 複数のコマンドは && で繋ぎ、不要なキャッシュを同一RUN内で消すとイメージが軽量になる
RUN apt-get update && apt-get install -y \
    curl \
    git \
    && rm -rf /var/lib/apt/lists/*
```

### `ENV` と `ARG`：変数の定義
| 命令 | 有効なタイミング | 用途 |
| :--- | :--- | :--- |
| **`ARG`** | **イメージのビルド中のみ**有効 | ビルド時のみ必要なバージョン番号やビルドフラグ（`docker build --build-arg` で上書き可能） |
| **`ENV`** | ビルド中 **＋ コンテナ起動後も** 環境変数として残る | アプリケーションが実行時に参照する環境変数（`PORT=3000`, `NODE_ENV=production` など） |

特に、`ENV`は、Linuxイメージの場合はOSの環境変数（/etc/environment）として保存されるため、例えば、Pythonなら、`ENV FLAG=Alpaca{REDACTED}`されたものを、
```python
import os
os.environ.get("FLAG")
```
で取得するなんていうのは、CTFでもよく見かけます。

(compose.ymlの`Environment: FLAG=Alpaca{REDACTED}`のほうがよく見ますが、compose.ymlのほうが後に実行され、DockerfileによるENVを上書きできること以外、同じことです。）

### `EXPOSE`：待受ポートの宣言
コンテナが実行時にどのポートで通信を待ち受けるか（例：`EXPOSE 3000`）を記述します。
- **注意**: `EXPOSE` を書いただけで自動的にホストのポートが開くわけではありません。「このイメージは3000番ポートを使います」という開発者向けのメタデータ（ドキュメント）として機能します。実際にホストへ公開するには `docker run -p` や `compose.yml` の `ports` を使います。

### `USER`：実行ユーザーの切り替え
デフォルトではコンテナ内のプロセスは `root` ユーザーで実行されます。セキュリティ向上のため、本番用イメージでは一般ユーザーに切り替えるのが推奨されます。
```dockerfile
# nodeイメージには最初から非特権の "node" ユーザーが用意されている
USER node
```

### `CMD` と `ENTRYPOINT`：コンテナ起動時のコマンド

  `RUN` はビルド時に実行されます。\
  対して、`CMD` と `ENTRYPOINT` は「作られたイメージからコンテナを起動する時」に実行されます。\
  言い換えると、`docker run`が実行されたときに、デフォルトで実行されるコマンドです。

- `CMD ["実行ファイル", "引数1", "引数2"]`
  - コンテナ起動時のデフォルトコマンドを指定します。
  - `docker run my-image sh` のようにコマンドライン末尾に別コマンドを指定すると、 **`CMD` は簡単に上書きされます**。
- `ENTRYPOINT ["実行ファイル"]`
  - コンテナ自体を1つの実行プログラムのように振る舞わせたい時に使います。`docker run` の末尾に渡した引数は、上書きではなく `ENTRYPOINT` への追加引数として渡されます。

### `CMD`の書き方（Exec形式とShell形式）:
`CMD`は、`CMD ["node", "server.js"]` とJSON配列で記述する、`Exec形式`を使います。プロセスが直接 **PID 1** として起動するため、停止シグナル（`SIGTERM`）を正しく受け取って安全に終了できます。

対して、 `CMD node server.js`とshellに入力するように書くと（`Shell形式`）、`/bin/sh -c` 経由で起動されるため、シグナルがアプリに届かないことがあります。

:::{.callout-note}
  ```sh
  $ man sh
  ~~~
  -c    Read commands from the command_string operand instead of from the standard input. Special parameter 0 will be set from the command_name operand and the positional parameters ($1,  $2,  etc.) set from the remaining argument operands.
  ~~~
  ```
:::

## Dockerfileに関するデファクトスタンダード

1. **レイヤーキャッシュを意識した記述順序**
   - Dockerは上から1行ずつキャッシュ判定を行います。頻繁に書き換わるソースコード（`COPY . .`）よりも前に、めったに変わらない `COPY package.json ./` と `RUN npm install` を書くことで、2回目以降のビルドが数秒で終わるようになります。
2. **`.dockerignore` ファイルの活用**
   - ホスト側の `node_modules` や `.git`、`.env`（機密情報）などが `COPY . .` でコンテナに混入しないよう、`.gitignore` と同じ要領で `.dockerignore` を必ず作成します。

# compose.ymlの書き方

## Docker Composeとは

前述のとおり、`docker run -d -p 8080:3000 -v ... --network ... -e ...` のように長いコマンドを毎回手打ちするのは大変で、複数コンテナになると管理しきれません。

**Docker Compose**は、複数のコンテナの構成（イメージ、ポート、環境変数、ボリューム、ネットワークなど）を **`compose.yml`**（旧称 `docker-compose.yml`）という1つのYAMLファイルに宣言的に記述し、コマンド1つで一括起動・停止できるツールです。

::: {.callout-note}
### ファイル名について
以前は `docker-compose.yml`が使われていましたが、現在のDocker Compose V2仕様では`compose.yml` というファイル名が推奨されています。
また、先頭に `version: '3.8'` と記載していましたが、先頭の `version:` フィールドは現行では**不要**（非推奨）になっています。
:::

## compose.yml の全体構造と詳細解説

以下は、Webアプリケーション（Express）とキャッシュDB（Redis）を連携させる `compose.yml` の例です。

```yaml
services:
  # 1つ目のサービス（コンテナ）：Express Webサーバー
  web:
    build:
      context: .
      dockerfile: Dockerfile
    container_name: express-web
    ports:
      - "8080:3000"
    environment:
      - NODE_ENV=development
      - PORT=3000
      - REDIS_HOST=redis
      - REDIS_PORT=6379
    volumes:
      - ./src:/app/src          # バインドマウント（ホストの./srcをコンテナの/app/srcへ）
      - /app/node_modules       # コンテナ内のnode_modulesを保護する匿名ボリューム
    depends_on:
      redis:
        condition: service_healthy
    networks:
      - app-net
    restart: unless-stopped

  # 2つ目のサービス（コンテナ）：Redis サーバー
  redis:
    image: redis:7-alpine
    container_name: express-redis
    volumes:
      - redis-data:/data        # 名前付きボリュームでデータを永続化
    healthcheck:
      test: ["CMD", "redis-cli", "ping"]
      interval: 5s
      timeout: 3s
      retries: 5
    networks:
      - app-net
    restart: unless-stopped

# ネットワーク定義セクション
networks:
  app-net:
    driver: bridge

# 名前付きボリューム定義セクション
volumes:
  redis-data:
```

## 主要ディレクティブ（設定項目）の解説

### `services`（サービス定義）
起動したい各コンテナを定義する最上位セクションです。ここに書いたキー名（例：`web`, `redis`）がそのまま**ネットワーク内のホスト名（DNS名）**になります。

- **`image`**: Docker Hubなどから取得する既存イメージを指定します（例：`redis:7-alpine`, `postgres:16`）。
- **`build`**: ローカルの `Dockerfile` からイメージをビルドする場合に指定します。単に `build: .`（カレントディレクトリのDockerfileを使う）と簡略表記することも可能です。
- **`ports`**: `"ホスト側ポート:コンテナ側ポート"` の形式でポートフォワーディングを設定します（例：`"8080:3000"`）。
- **`environment` / `env_file`**:
  - `environment`: コンテナに渡す環境変数を直接記述します。
  - `env_file`: `.env` ファイルに書いた環境変数一覧を一括で読み込ませる場合に使います。
- **`volumes`**:
  - `./ホストパス:/コンテナパス`: **バインドマウント**（先頭が `./` や `/` で始まるパス）。開発時のコード同期に便利。
  - `ボリューム名:/コンテナパス`: **名前付きボリューム**（トップレベルの `volumes:` で宣言した名前）。DBの永続化に使用。
- **`depends_on` と `healthcheck`**:
  - コンテナの起動順序を制御します。単なる `depends_on` だけだと「コンテナのプロセスが起動した瞬間（中身のDBがまだ準備完了していなくても）」に次のコンテナが起動してしまいます。
  - `healthcheck` と `condition: service_healthy` を組み合わせることで、「DBが通信を受け付けられる状態になってからWebサーバーを起動する」という確実な制御ができます。
- **`restart`**: コンテナが異常終了した際やDockerデーモン起動時の再起動ポリシーです（`no`, `always`, `on-failure`, `unless-stopped`）。
- **`command`**: `Dockerfile` の `CMD` を上書きしたい場合に使用します（例：開発時のみ `npm run dev` に差し替えるなど）。

## Docker Compose コマンド

作成した`compose.yml`は、`docker compose`コマンドを使って呼び出します。\
以下に、よく使う`docker compose`コマンドを挙げます。

```bash
# コンテナのビルド＆起動（-d でバックグラウンド実行、--build でDockerfileの再ビルドを強制）
docker compose up -d --build

# 起動状態の確認
docker compose ps

# ログの確認（-f でリアルタイム表示、サービス名指定も可能）
docker compose logs -f
docker compose logs -f web

# 起動中のサービスコンテナ内でコマンド実行
docker compose exec web sh

# コンテナとネットワークの停止・削除（-v を付けると名前付きボリュームも完全削除）
docker compose down
docker compose down -v
```

## よく使う基本Dockerコマンド

```bash
# イメージからコンテナをバックグラウンド(-d)でポート8080:3000で起動
docker run -d -p 8080:3000 --name my-app node-app-image

# 起動中のコンテナ一覧を表示（-a を付けると停止中も含めて全表示）
docker ps
docker ps -a

# コンテナの標準出力ログを確認（-f でリアルタイム追跡）
docker logs -f my-app

# 起動中のコンテナの内部でシェル（sh または bash）を起動して入る
docker exec -it my-app sh

# コンテナの停止と削除
docker stop my-app
docker rm my-app

# ローカルにあるDockerイメージの一覧表示と削除
docker images
docker rmi node-app-image
```

# 実践演習：ExpressサーバーをDockerコンテナ上に作ってみよう

ここからは、学んだ知識（Dockerfile、compose.yml、JSON、YAML、ポートマッピング）を総動員して、Node.jsのWebフレームワークである **Express** のAPIサーバーをDockerコンテナ上で動かすハンズオン演習を行います。

## 作成するアプリケーションの構成

演習用のディレクトリを作成し、以下の5つのファイルを作成します。

```
express-docker-handson/
├── package.json       # Node.jsのプロジェクト・依存パッケージ定義 (JSON)
├── server.js          # Expressサーバーのプログラム本体 (JavaScript)
├── .dockerignore      # Dockerイメージにコピーしない除外リスト
├── Dockerfile         # Expressコンテナのイメージ設計図
└── compose.yml        # コンテナの起動・ネットワーク・マウント設定 (YAML)
```

## Step 1: 作業ディレクトリの作成

ターミナルを開き、演習用のディレクトリを作成して移動します。

```bash
mkdir express-docker-handson
cd express-docker-handson
```

## Step 2: `package.json` と `server.js` の作成

まず、Node.jsプロジェクトの設定ファイルである `package.json` を作成します。

```sh
$ npm init -y
$ npm install express
```

`package.json`を開き、
`"type: "commonjs"`を、`"type": "module"`に変更。
```json
"scripts": {
  "dev": "node --watch server.js"
}
```
に変更する。

次に、Expressサーバーのコード `server.js` を作成します。コンテナの隔離環境（ホスト名やプロセスID）がわかるように、OS情報やJSONデータを返すエンドポイントを用意します。

**`server.js`**
```javascript
import express from 'express';
import os from 'node:os'; 

const app = express();
const PORT = process.env.PORT || 3000;

// JSONリクエストボディのパースを有効化
app.use(express.json());

// ルートエンドポイント：コンテナの内部情報をJSONで返す
app.get('/', (req, res) => {
  res.json({
    message: 'Hello from Express running inside a Docker Container!',
    containerInfo: {
      hostname: os.hostname(),       // UTS Namespaceによって隔離されたコンテナ固有ホスト名
      platform: os.platform(),       // コンテナのOSプラットフォーム (linux)
      architecture: os.arch(),
      processId: process.pid,        // PID Namespace内のプロセスID
      uptimeSeconds: process.uptime()
    },
    environment: process.env.NODE_ENV || 'development',
    timestamp: new Date().toISOString()
  });
});

// ヘルスチェック用エンドポイント
app.get('/health', (req, res) => {
  res.status(200).json({ status: 'ok' });
});

// 【注意】コンテナ内では "localhost(127.0.0.1)" ではなく "0.0.0.0" で待ち受ける
app.listen(PORT, '0.0.0.0', () => {
  console.log(`🚀 Express server is running on http://0.0.0.0:${PORT}`);
});
```

::: {.callout-warning}
### コンテナ内でサーバーを起動する際の重要ポイント（`0.0.0.0`）
コンテナ内のサーバーを `127.0.0.1`（`localhost`）にバインドしてしまうと、「コンテナ自身の内部からの通信」しか受け付けなくなり、ホストOS側からのポートフォワーディング通信が繋がらなくなります。
コンテナ内でWebサーバーを動かす際は、すべてのネットワークインターフェースからの接続を受け付ける **`0.0.0.0`** で待ち受けるようにしましょう（Expressでは第2引数を省略するか `'0.0.0.0'` を指定します）。
:::

## Step 3: `.dockerignore` と `Dockerfile` の作成

不要なファイルがイメージに混入するのを防ぐため、`.dockerignore` を作成します。

**`.dockerignore`**
```sh
node_modules
npm-debug.log
.git
.env
```

続いて、Expressアプリを動かすための `Dockerfile` を作成します。

**`Dockerfile`**
```dockerfile
# 軽量なNode.js 20のAlpine Linuxベースイメージを使用
FROM node:20-alpine

# コンテナ内の作業ディレクトリを /app に設定
WORKDIR /app

# レイヤーキャッシュを効かせるため、先に package.json だけをコピー
COPY package.json ./

# 依存パッケージ（express）をコンテナ内にインストール
RUN npm install

# 残りのソースコード（server.jsなど）をコピー
COPY . .

# サーバーが使用するポート番号を明示
EXPOSE 3000

# セキュリティのため非rootユーザー（node）に切り替え
USER node

# コンテナ起動時にExpressサーバーを実行
CMD ["npm", "start"]
```

## Step 4: `compose.yml` の作成

Docker Composeで簡単にビルド・起動できるよう、**YAML形式**で `compose.yml` を作成します。

**`compose.yml`**
```yaml
services:
  express-app:
    build: .
    container_name: handson-express
    ports:
      # ホストの8080番ポートをコンテナの3000番ポートに転送
      - "8080:3000"
    environment:
      - NODE_ENV=development
      - PORT=3000
    volumes:
      - ./server.js:/app/server.js:ro
    command: ["npm", "run", "dev"]
    restart: unless-stopped
```

## Step 5: コンテナのビルド・起動・動作確認

### イメージのビルドとコンテナの起動

以下のコマンドを実行して、イメージのビルドとコンテナのバックグラウンド起動を行います。

```bash
docker compose up -d --build
```

### 起動状態とログの確認

コンテナが正常に動いているか確認しましょう。

```bash
# コンテナのステータス確認
docker compose ps

# Expressサーバーの起動ログを確認
docker compose logs
```

ログに `🚀 Express server is running on http://0.0.0.0:3000` と表示されていれば成功です！

### ブラウザまたは `curl` でアクセスしてみる

Webブラウザで `http://localhost:8080` を開くか、ターミナルで以下の `curl` コマンドを実行します。

```bash
curl http://localhost:8080
```

以下のような JSONが返ってくるはずです。

```json
{
  "message": "Hello from Express running inside a Docker Container!",
  "containerInfo": {
    "hostname": "a1b2c3d4e5f6",
    "platform": "linux",
    "architecture": "x64",
    "processId": 18,
    "uptimeSeconds": 12.345
  },
  "environment": "development",
  "timestamp": "2026-11-12T02:00:00.000Z"
}
```

### コンテナ内部に入る

以下のコマンドで、起動中のコンテナの内部シェルに入ってみましょう。

```bash
docker compose exec express-app sh
```

コンテナ内のシェル（`/app $`）に入ったら、以下のコマンドを順番に試してみてください。

```sh
# 1. コンテナのホスト名を確認（UTS Namespace）
hostname

# 2. コンテナ内のOSディストリビューションを確認（Alpine Linuxになっているはず）
cat /etc/os-release

# 3. コンテナ内から見えるプロセス一覧を確認（PID Namespace：ホストのプロセスは見えない！）
ps aux

# 4. 確認が終わったらコンテナから出る
exit
```

### コンテナの停止と片付け

終わったら、以下のコマンドでコンテナとネットワークを綺麗に停止・削除します。

```bash
docker compose down
```

# 余談・補足

## データ形式の基礎：JSONとYAMLについて

DockerやWeb開発では、設定ファイルやAPI通信のデータ形式として **JSON** と **YAML** が頻繁に登場します。
たとえば、Node.js/Expressのパッケージ管理ファイル `package.json` やWeb APIの通信には **JSON** が使われ、Docker Composeの `compose.yml` やGitHub Actionsの設定には **YAML** が使われます。

両者はどちらも**「構造化されたデータ（オブジェクト／辞書や配列／リスト）」をテキストで表現するフォーマット**であり、互いに変換可能です。

### JSON（JavaScript Object Notation）

**JSON**は、JavaScriptのオブジェクト表記法をベースに作られた軽量なデータ記述言語です。現在、Web API（サーバーとブラウザ間のデータ送受信）における事実上の標準フォーマットです。

### JSONの文法ルールと特徴
1. データは **`{"キー": 値}`（オブジェクト）** と **`[値1, 値2]`（配列）** の組み合わせで表現する。
2. **キー名と文字列は必ずダブルクォーテーション `"` で囲む**（シングルクォート `'` はエラーになる）。
3. **使えるデータ型**:
   - 文字列（`"hello"`）、数値（`3000`, `3.14`）、真偽値（`true`, `false`）、`null`、配列（`[...]`）、オブジェクト（`{...}`）
4. **末尾カンマ（Trailing Comma）は禁止**（最後の要素の後ろに `,` を付けるとパースエラーになる）。
5. **コメント（`//` や `#`）は一切書けない**。

### JSONの記述例
```json
{
  "name": "express-docker-app",
  "version": "1.0.0",
  "private": true,
  "port": 3000,
  "scripts": {
    "start": "node server.js",
    "dev": "node --watch server.js"
  },
  "dependencies": [
    "express",
    "cors"
  ]
}
```

### YAML（YAML Ain't Markup Language）

**YAML**は、「人間が読み書きしやすいこと」を最優先に設計されたデータ形式です。コメントが書けて視覚的にすっきりしているため、`compose.yml` や Kubernetes のマニフェストなど、人間が編集する**設定ファイル（Configuration File）**で広く採用されています。

::: {.callout-tip}
### YAMLはJSONの上位互換（スーパーセット）
実はYAML 1.2の仕様はJSONのスーパーセット（上位互換）になっており、正しいJSONデータはそのままYAMLパーサーでも読み込むことができます。
:::

### YAMLの文法ルールと特徴
1. **波括弧 `{}` の代わりに「インデント（字下げ）」で階層構造を表現する**
   - インデントには必ず**半角スペース（通常2スペース）**を使います（**タブ文字 `Tab` は使用禁止**）。
2. **`#` で自由にコメントが書ける**（設定ファイルとして最大の強み）。
3. **キーと値（マッピング）**: `キー: 値` のように、**コロン `:` の後ろには必ず半角スペースが1つ以上必要**です（`port: 3000` はOK、`port:3000` はNG）。
4. **配列（リスト）**: ハイフンとスペース `- 要素` で表現します。
5. **文字列のクォーテーションは原則省略可能**
   - ただし、`"8080:3000"` のようにコロンを含む文字列や、`true` / `false` / `yes` / `no` / 数字だけの文字列を「文字列型」として明示したい場合は `"` で囲みます。

### YAMLの記述例（上記のJSONと全く同じデータをYAMLで書いた場合）
```yaml
# アプリケーションの基本設定（YAMLではコメントが書ける！）
name: express-docker-app
version: "1.0.0"
private: true
port: 3000

# 実行スクリプト（インデントで階層を表す）
scripts:
  start: node server.js
  dev: node --watch server.js

# 依存ライブラリ一覧（ハイフンで配列を表す）
dependencies:
  - express
  - cors
```

### JSONとYAMLの比較まとめ

| 比較項目 | JSON | YAML |
| :--- | :--- | :--- |
| **主な用途** | Web API通信、`package.json`、プログラム間のデータ交換 | `compose.yml`、CI/CD設定、インフラ構成ファイル |
| **階層の表現方法** | 波括弧 `{}` と角括弧 `[]` | **インデント（半角スペースの字下げ）** |
| **コメント** | ❌ **書けない** | ⭕ **`#` で書ける** |
| **文字列の引用符** | 必須（必ずダブルクォート `"..."`） | 原則不要（特殊文字や型明示時のみ `"..."`） |
| **コンピュータの処理速度** | 非常に高速（パースが単純） | JSONに比べるとパース処理がやや複雑 |
| **よくあるミス** | 末尾カンマの消し忘れ、シングルクォートの使用 | インデントのズレ、`:` の後のスペース忘れ |


## Dockerの仕組み（LinuxのNamespaceとcgroups）

Dockerコンテナはよく「軽量な仮想マシン」と例えられますが、その内部構造は従来の仮想マシン（VM）とは根本的に異なります。

### 仮想マシン（VM）とコンテナの違い

```
【従来の仮想マシン (VM)】          【Dockerコンテナ】
+-----------+ +-----------+      +-----------+ +-----------+
|   App A   | |   App B   |      |   App A   | |   App B   |
+-----------+ +-----------+      +-----------+ +-----------+
| Bins/Libs | | Bins/Libs |      | Bins/Libs | | Bins/Libs |
+-----------+ +-----------+      +-----------+ +-----------+
| Guest OS  | | Guest OS  |      |     Docker Engine       |
+-------------------------+      +-------------------------+
|       Hypervisor        |      |   Host OS (Linuxカーネル) |
+-------------------------+      +-------------------------+
|   Host OS / Hardware    |      |        Hardware         |
+-------------------------+      +-------------------------+
```

| 比較項目 | 仮想マシン（Virtual Machine） | コンテナ（Docker Container） |
| :--- | :--- | :--- |
| **仮想化の対象** | ハードウェア全体をエミュレート | OS（カーネル）を共有し、プロセスを隔離 |
| **ゲストOS** | VMごとに独立したフルOSが必要 | 不要（ホストOSのLinuxカーネルを共有） |
| **起動時間** | 数十秒〜数分 | **ミリ秒〜数秒** |
| **リソース消費** | 高い（メモリ数GB・ディスク数十GB） | **非常に少ない**（プロセス相当のメモリ・数MB〜数百MB） |
| **正体** | ハイパーバイザ上の仮想コンピュータ | **隔離・制限されたホスト上の1プロセス** |

::: {.callout-important}
### コンテナの正体
コンテナとは、特別な仮想マシンではなく、Linuxカーネルの機能を使って**「自分専用のOS環境にいるかのように錯覚させられた、ホストOS上の通常のプロセス」**です。
この「錯覚（隔離）」と「リソース制限」を実現しているLinuxカーネルの2大技術が **Namespaces（名前空間）** と **cgroups（Control Groups）** です。
:::

### Linux Namespaces（名前空間）：視界を隔離する仕組み

**Namespaces（名前空間）**は、プロセスから見えるシステムリソースの「視界」を分離・隔離するLinuxカーネルの機能です。コンテナ内のプロセスは、自分に割り当てられたNamespace内のリソースしか見ることができません。

Dockerでは主に以下のNamespaceを組み合わせてコンテナを隔離しています。

| Namespace種別 | 隔離する対象 | コンテナ内からどう見えるか |
| :--- | :--- | :--- |
| **PID** (Process ID) | プロセスID空間 | コンテナ内で最初に起動したプロセスが **PID 1** になり、ホスト側や他コンテナのプロセスは見えない。 |
| **NET** (Network) | ネットワーク機器・IP・ポート | コンテナ専用の仮想ネットワークインターフェース（`eth0`）、IPアドレス、ルーティングテーブル、ポート空間を持つ。 |
| **MNT** (Mount) | ファイルシステム（マウントポイント） | コンテナ独自のルートディレクトリ（`/`）を持ち、ホストのファイルシステムから隔離される。 |
| **UTS** (UNIX Time-sharing) | ホスト名・ドメイン名 | コンテナごとに固有のホスト名（Hostname）を持てる。 |
| **IPC** (Inter-Process Comm.) | プロセス間通信リソース | 共有メモリやセマフォをコンテナごとに分離し、他コンテナからの干渉を防ぐ。 |
| **USER** (User ID) | ユーザーID・グループID | コンテナ内の `root` (UID 0) をホスト上の一般ユーザー（非特権UID）にマッピングできる。 |
| **CGROUP** | cgroupルートディレクトリ | コンテナ内から見える自身のcgroup階層を隠蔽・隔離する。 |

たとえば、コンテナの中で `ps aux` を実行するとコンテナ内のプロセスしか表示されませんが、ホストOS側から `ps aux` を実行すると、コンテナ内のプロセスもホスト上の1つのプロセス（別のPIDを持つプロセス）として見ることができます。

### Linux cgroups（Control Groups）：リソースを制限する仕組み

Namespaceによって「視界の隔離」はできましたが、それだけでは1つのコンテナが暴走してCPUを100%使い切ったり、メモリを食い潰したりすると、同じカーネルを共有するホスト全体や他のコンテナまで停止してしまいます。

そこで使われるのが **cgroups（Control Groups）** です。cgroupsはプロセスグループに対して**物理リソースの使用量上限（クォータ）や優先度を制限・監視する**Linuxカーネル機能です。

- **CPU制限**: 使用できるCPUコア数やCPU時間の割合を制限（例：`0.5コア分まで`）
- **メモリ制限**: 使用できるRAM容量とSwap容量の上限を設定（上限を超えるとOOM Killerによりそのコンテナのプロセスのみが強制終了される）
- **ブロックI/O制限**: ディスクの読み書き速度（IOPSやスループット）を制限
- **PIDs制限**: コンテナ内で生成できる最大プロセス数を制限（フォーク爆弾攻撃の防止）

### OverlayFS（ユニオンファイルシステム）：レイヤー構造の仕組み

もう1つ、Dockerを支える重要な技術が **OverlayFS** に代表されるユニオンファイルシステムです。

Dockerイメージは、複数の**読み取り専用レイヤー（Read-only Layers）**を重ね合わせた構造になっています。

```
+---------------------------------------------------+
| コンテナレイヤー (Read-Write: 読み書き可能)        | <-- コンテナ起動時に追加（一時的）
+===================================================+
| レイヤー4: COPY . /app                            | \
+---------------------------------------------------+  |
| レイヤー3: RUN npm install                        |  | Dockerイメージ
+---------------------------------------------------+  | (Read-Only: 読み取り専用)
| レイヤー2: Node.js ランタイム                      |  |
+---------------------------------------------------+  |
| レイヤー1: ベースOS (Debian / Alpine rootfs)       | /
+---------------------------------------------------+
```

- **レイヤーの共有**: 複数のコンテナが同じ `node:20-alpine` イメージを使う場合、ベースとなる読み取り専用レイヤーはディスク上で1つだけ保持され、全コンテナで共有されます。
- **Copy-on-Write (CoW)**: コンテナ内で既存ファイルを変更すると、そのファイルだけが最上位の「読み書き可能レイヤー（Container Layer）」にコピーされて書き換えられます。これにより高速な起動とディスク容量の大幅な節約を実現しています。

## データの永続化（VolumeとBind Mount）

コンテナは本来**「使い捨て（Stateless / Ephemeral）」**であり、コンテナを削除（`docker rm`）すると、コンテナレイヤーに書き込まれたデータも一緒に消えてしまいます。

データベースのデータや開発中のソースコードを永続化・共有するためには、以下の2つのマウント方式を使います。

1. **ボリュームマウント（Named Volume）**
   - Dockerが管理するホスト上の専用領域をコンテナ内にマウントします。
   - **用途**: MySQLやPostgreSQLなどのデータベースの永続化データ保存に最適。
2. **バインドマウント（Bind Mount）**
   - ホストOS上の任意のディレクトリやファイルを直接コンテナ内のパスにマウントします。
   - **用途**: 開発中にホスト側で編集したソースコードをリアルタイムにコンテナへ反映させる際に使用。


## コンテナ間の相互ネットワーク（Docker Networking）

Webシステムでは、「フロントエンド」「APIサーバー（Expressなど）」「データベース（PostgreSQLやRedis）」のように複数のコンテナを連携させて動かします。このとき重要になるのが**Dockerのネットワーク機構**です。

### ネットワークドライバの種類

Dockerには標準で以下のネットワークドライバが用意されています。

| ドライバ名 | 特徴と用途 |
| :--- | :--- |
| **`bridge`（ブリッジ）** | **標準のネットワーク**。ホスト内部に仮想ブリッジ（仮想スイッチ）を作成し、コンテナにプライベートIPを割り当てる。単一ホスト上のコンテナ間通信で使用。 |
| **`host`（ホスト）** | コンテナが独自のネットワーク空間を持たず、ホストOSのネットワークを直接共有する。高速だがポート競合が起きやすい。 |
| **`none`（なし）** | ループバック（`lo`）以外のネットワークを一切持たない完全隔離モード。バッチ処理や高セキュリティ用途で使用。 |
| **`overlay`** | 複数のDockerホスト（物理サーバー群）にまたがるコンテナ同士を通信させる（Docker SwarmやKubernetes等で使用）。 |

### ブリッジネットワークの仕組みとコンテナ間通信

Linuxホスト上にDockerをインストールすると、`docker0` という仮想ブリッジ（仮想ルーター／スイッチ）が作られます。各コンテナは `veth`（Virtual Ethernet）ペアという仮想LANケーブルでブリッジに接続されます。

```
+-------------------------------------------------------------------+
| Host OS                                                           |
|                                                                   |
|   +-----------------------+           +-----------------------+   |
|   | Container: web-api    |           | Container: redis-db   |   |
|   | (Express Server)      |           | (Redis)               |   |
|   | IP: 172.18.0.2        |           | IP: 172.18.0.3        |   |
|   | Port: 3000            |           | Port: 6379            |   |
|   +-----------+-----------+           +-----------+-----------+   |
|               | veth                              | veth          |
|   +-----------+-----------------------------------+-----------+   |
|   |        User-defined Bridge Network (app-network)          |   |
|   |        [内蔵DNSサーバー: web-api <-> 172.18.0.2]          |   |
|   +-----------------------------+-----------------------------+   |
|                                 | NAT / Port Forwarding           |
|                          Host Port: 8080                          |
+---------------------------------|---------------------------------+
                                  ^
                                  | http://localhost:8080
                             [ ブラウザ / 外部 ]
```

### ユーザー定義ブリッジネットワークと内蔵DNS（名前解決）

Dockerで複数コンテナを通信させる場合、**ユーザー定義のブリッジネットワーク**（Docker Composeを使うと自動作成されます）を使うのが鉄則です。

最大のメリットは、**Docker内蔵DNSによる「コンテナ名（サービス名）での自動名前解決」**が働くことです。

- コンテナのIPアドレス（`172.18.0.3` など）は再起動のたびに変わる可能性があります。
- しかし、同じユーザー定義ネットワーク内にいるコンテナ同士であれば、IPアドレスではなく **`http://web-api:3000` や `redis://redis-db:6379` のようにサービス名（ホスト名）で直接通信**できます。

### 「ホスト公開ポート」と「コンテナ間通信ポート」の違い

初学者が最も混同しやすいポイントです。

1. **外部（ホストOSのブラウザ等）からコンテナへの通信**
   - `-p 8080:3000` のように**ポートフォワーディング（公開設定）**が必要です。
   - ブラウザからは `http://localhost:8080` でアクセスします。
2. **同じDockerネットワーク内の別コンテナからの通信**
   - ポートフォワーディング（`-p`）されていなくても、同じネットワーク内なら**コンテナ自身の内部ポート（例：`3000` や `6379`）へ直接アクセス可能**です。
   - セキュリティ上、データベースなどはホスト側にポートを公開せず、内部ネットワークのみでAPIコンテナと通信させることが推奨されます。

## Dockerの主な用途（まとめ）

ここまで学んだことから、**Docker**は以下のような用途ができるとまとめられます。

1. **開発環境の統一と即時構築**
   - チーム全員が同じ設定ファイル（`Dockerfile` や `compose.yml`）からコマンド1つ（`docker compose up`）で同一の開発環境を立ち上げられます。
2. **本番環境と開発環境の一致**
   - 開発環境でテストしたコンテナイメージをそのままステージング環境・本番環境へデプロイできるため、「環境差異によるバグ」を防げます。
3. **CI/CD（継続的インテグレーション／継続的デリバリ）の自動化**
   - GitHub ActionsやGitLab CIなどのパイプライン上で、毎回クリーンなコンテナ環境を立ち上げて自動テストやビルドを実行できます。
4. **マイクロサービスアーキテクチャの実現**
   - フロントエンド、バックエンドAPI、データベース、キャッシュサーバー（Redisなど）をそれぞれ独立したコンテナとして分割し、疎結合に開発・スケーリングできます。
5. **クリーンな実験・検証環境の作成**
   - ホストOSを汚さずに新しい言語やミドルウェアを試し、不要になったらコンテナごと即座に破棄できます。

Dockerは、ただ軽い仮想環境であるだけにとどまらず、ほとんどのサーバーがDockerコンテナ上にあるほど、現代の技術を支える重要なインフラとなったのです。
