# お昼のひとこと法話集

短い法話を毎日ひとつ残し、読み返したり、人に渡したりするための静的サイトです。Cloudflare Pages が `main` ブランチのルートにある生成済みの HTML を、ビルドなしで配信します。

法話の文章・出典・挿絵の説明は、すべて `data/episodes.json` に書いたものがページにそのまま出ます。スクリプトが文を足したり、引用を作ったりすることはありません。

## ローカルで見る

初回だけ、サムネイル作成に使う Pillow を入れます。

```bash
pip install -r requirements.txt
python3 scripts/build.py
python3 -m http.server 8000
```

ブラウザで <http://localhost:8000/> を開きます。ファイルをダブルクリックして開くのではなく、このサーバー経由で見てください。

## 新しい法話を追加する

毎日、次の順で 1 回分を足します。

### 1. 挿絵を `images/` に置く

ファイル名は半角の英数字とハイフンだけにし、拡張子は `.jpg` にします。例: `images/05-example.jpg`

幅はおよそ 1200px にしてください。それより大きい写真は、次で縮小・圧縮します。

```bash
python3 scripts/optimize_image.py 元の画像.jpg images/05-example.jpg
```

幅がすでに 1200px 前後なら、その JPEG を `images/` に置くだけで構いません。1300px を超えていると、次の生成でエラーになります。

### 2. 読み上げ音声があれば `audio/` に置く

任意です。読み上げがある回だけ、`audio/NNN.mp3` を置きます。`NNN` は回番号の 3 桁です。第5回なら `audio/005.mp3` です。

ファイルはそのまま置いてください。変換や再エンコードはしません。読み上げがない回は、この手順を飛ばします。

### 3. `data/episodes.json` の末尾に 1 件足す

`episodes` 配列の**最後**に、次の形のオブジェクトを追加します。配列の順番は表示に使いません。`number` が大きい回が新しい回で、一覧の先頭に出ます。

```json
{
  "number": 5,
  "title": "題名",
  "date": "2026年11月13日",
  "image": "05-example.jpg",
  "imageAlt": "挿絵が何を描いているかの説明",
  "audio": "005.mp3",
  "source": "その回全体の出典",
  "blocks": [
    {
      "type": "paragraph",
      "text": "本文の段落です。段落が続くときは、この形を必要な数だけ並べます。"
    },
    {
      "type": "quote",
      "text": "「引用文」",
      "source": "その引用の出典"
    }
  ],
  "daily": "暮らしのひとことの文章です。"
}
```

上の文面は見本です。この README に書いてあるだけではページには出ません。`episodes.json` に書いたものだけが掲載されます。

項目の意味:

| 項目 | 書き方 |
| --- | --- |
| `number` | 回番号。既存の最大値に 1 を足す。ページは `episodes/005.html` のように 3 桁になる。 |
| `title` | 題名。「第5回」は書かない。ページ側で番号を付ける。 |
| `date` | `2026年11月13日` の形。見出しの「配信日」にそのまま出る。 |
| `image` | `images/` に置いたファイル名だけ。フォルダ名は書かない。 |
| `imageAlt` | 挿絵の説明。画像の代替テキストになる。 |
| `image_credit` | 任意。その回の挿絵の断りがサイト共通と違うときだけ、注記の一文を書く。空のときは項目ごと省く。その回のページだけ、フッターの「挿絵は」で始まる共通の注記が、この文に差し替わる。 |
| `audio` | 任意。`audio/005.mp3` を置いたとき、ファイル名だけを書く（`005.mp3`）。空のときは項目ごと省く。ページでは題名と配信日の下に再生プレーヤーが出る。 |
| `source` | その回の出典。題名の下の「出典」欄に、全文がそのまま出る。 |
| `blocks` | 本文。上からこの順に表示する。 |
| `blocks[].type` | 地の文は `paragraph`、引用は `quote`。 |
| `blocks[].text` | 段落、または引用文。引用符「」も、出したい場合はここに含める。スクリプトは引用符を足さない。 |
| `blocks[].source` | 引用のとき必須。引用のすぐ横に「出典」として出る。空だと生成が止まる。 |
| `daily` | 「暮らしのひとこと」の本文。 |

引用がない回は、`paragraph` だけを並べます。引用がある回は、読ませたい位置に `quote` を挟みます。

挿絵の作り方がサイト共通（Grok Imagine）と違う回だけ、同じオブジェクトに `image_credit` を 1 つ足します。

```json
"image_credit": "挿絵は Canva で作成したイメージ図"
```

書いた回のページだけ、フッターの挿絵の一文がこの文になります。一覧とほかの回は変わりません。第18回は Canva で作ったため、この項目が入っています。

### 4. ページを生成する

```bash
python3 scripts/build.py
```

これで次がまとめて更新されます。

- `index.html`（新しい回が先頭。いちばん新しい回だけ挿絵を大きくし、暮らしのひとことも載せる。それ以外はサムネイルと題名）
- `episodes/005.html`（その回のページ。前後の回へのリンク付き）
- 前後の回のページのリンク
- `images/thumbs/`（一覧用の縮小画像）

`index.html` と `episodes/*.html` は手で編集しないでください。直したい文章は `data/episodes.json` を編集して、もう一度 `python3 scripts/build.py` を実行します。

### 5. ブラウザで確認する

`python3 -m http.server 8000` で開き、少なくとも次を見ます。

- 一覧の先頭が、いま足した回である
- その回のページに、挿絵・題名・配信日・「出典」・本文・暮らしのひとことがある
- `audio` を書いた回は、題名と配信日の下に「🔊 読み上げで聴く」と再生ボタンがあり、音声が再生できる。一覧には「音声あり」と出る
- 引用を書いた場合、引用のすぐ横に、その `source` が「出典」として出ている
- フッターの注記が 5 つある（挿絵は Grok Imagine、読み上げは Gemini TTS の合成音声。`image_credit` を書いた回は、挿絵の一文だけその文になる）
- 一つ前の回・一つ後の回へのリンクが、あるべき側だけにある
- 携帯電話の幅でも、横にスクロールしない

### 6. `main` に載せる

生成したファイルも一緒にコミットします。Pages はリポジトリに入っている HTML をそのまま出します。

```bash
git add data/episodes.json images/05-example.jpg images/thumbs/05-example.jpg audio/005.mp3 index.html episodes
git commit -m "第5回を追加"
git push origin main
```

読み上げを置かなかった回は、`audio/005.mp3` を add しなくて構いません。`git diff` に `404.html` や前後の回の HTML も出ていれば、それも加えてください。force push は不要です。

push すると GitHub Actions が、HTML が `data/episodes.json` から作り直したものと一致するかを確認します。JSON だけ直して生成を忘れると、そこで失敗します。

## フッターの注記

全ページの末尾に出る 5 項目は、`site.notes` です。法華経の訳、日蓮聖人の御文の出典の扱い、個人の学びであることの断り、挿絵が Grok Imagine で作成したイメージ図であることの断り（Created with Grok）、読み上げ音声が Gemini TTS で作成した合成音声であることの断りが書いてあります。文言を変えるときも、ここを編集してから `python3 scripts/build.py` を実行します。新しい回を足すと、生成されたページにも同じ 5 項目が出ます。

ある回だけ挿絵の作り方が違うときは、その回の `image_credit` に注記の一文を書きます。その回のページだけ、「挿絵は」で始まる共通の注記が、書いた文に替わります。一覧・見つからないページ・ほかの回は `site.notes` のままです。

## ファイル

| ファイル | 役割 |
| --- | --- |
| `data/episodes.json` | 法話の原本。普段編集するのはここだけ。 |
| `scripts/build.py` | JSON から HTML とサムネイルを作る。 |
| `scripts/optimize_image.py` | 大きい挿絵を幅およそ 1200px の JPEG にする。 |
| `index.html` | 一覧。生成物。 |
| `episodes/001.html` など | 各回のページ。生成物。 |
| `images/` | 各回の挿絵（およそ 1200px）。 |
| `audio/` | 各回の読み上げ（`001.mp3` のように回番号）。任意。 |
| `images/thumbs/` | 一覧用の縮小画像。生成物。 |
| `css/style.css` | 見た目。 |
| `404.html` | 見つからないページ。生成物。 |
| `.nojekyll` | GitHub Pages に Jekyll を通させないための空ファイル。 |

## Cloudflare Pages

GitHub リポジトリを Pages に接続します。本番ブランチを `main`、フレームワークを「なし」、ビルドコマンドを空欄、ビルド出力ディレクトリを `.` にします。ルートディレクトリは既定のリポジトリルートを使います。プロジェクトの「カスタムドメイン」に `ohiru-howa.mlabcraft.com` を追加します。

公開先は <https://ohiru-howa.mlabcraft.com/> です。別の URL にするときは、`data/episodes.json` の `site.url` も同じアドレスに直し、`python3 scripts/build.py` を実行してから push します。`site.url` は共有したときの URL と、各ページの canonical に使います。
