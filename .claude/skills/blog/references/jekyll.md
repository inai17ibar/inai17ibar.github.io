# このサイト（Jekyll / GitHub Pages）に載せるとき

元のスキルの `qiita.md` の代わりに、このリポジトリの決まりをまとめたものです。

## 置き場所

| もの | 場所 |
|---|---|
| 書きかけの記事 | `_drafts/<slug>.md`（日付なし。`--drafts` を付けたプレビューにだけ出る） |
| 公開する記事 | `_posts/YYYY-MM-DD-<slug>.md` |
| 画像 | `assets/images/<連載>-<内容>.png`（例: `n1-cambly-review-app.png`） |
| 素材（音声の文字起こし・メモ） | `.blog-inbox/`（Git に入れない） |

`permalink: /:categories/:title/` なので、URL は `/<カテゴリ>/<slug>/` になる。slug は英小文字とハイフンで、内容が分かる2〜4語にする（例: `english-feedback-half-year`）。

## front matter

```yaml
---
layout: post
title: "30回以上、同じことを指摘されていた"
date: 2026-08-12 21:00:00 +0900
categories: n1
description: "1〜2文の要約。記事一覧とOGPに出る。"
tags: [n=1, 英語学習, LLM]
---
```

- `date` は日本時間で `+0900` を付ける。`_config.yml` の `timezone: Asia/Tokyo` と合わせて、公開日が1日ずれるのを防いでいる。
- `categories` は連載名。n=1 実験ノートは `n1` で、`/n1/` の一覧ページに並ぶ。別の連載を始めるなら、カテゴリ名と一覧ページを著者と決める。
- `description` は必ず書く。一覧ページはこれを表示し、無いと本文の先頭140字になる。
- 未来の日付の記事は、GitHub Pages では公開されない（Jekyll の既定）。公開日を指定したいときに使える。

## 画像

```html
<figure class="shot">
  <img src="/assets/images/n1-xxx.png" alt="画面に何が写っているかを文で説明する">
  <figcaption>この画像で読者に見てほしいことを1〜2文で。</figcaption>
</figure>
```

- `alt` は画像が見えない人向けに、写っている内容と数字を書く。
- スマホで撮った画面写真は、個人情報（メールアドレス、他人の名前、通知）が写っていないかを公開前に確かめる。

## プレビュー

```bash
bundle install   # 初回だけ
LANG=en_US.UTF-8 LC_ALL=en_US.UTF-8 bundle exec jekyll serve --drafts --livereload
```

- http://127.0.0.1:4000/ で開く。下書きは `/<カテゴリ>/<slug>/` に今日の日付で出る。
- スマホの幅は、ブラウザの開発者ツールで 390px 前後にして確かめる。
- Mac mini で動かしてスマホから見たいときは `--host 0.0.0.0` を足し、Tailscale の名前かアドレスの `:4000` で開く。この指定は同じネットワークの他の機器からも見えるので、確かめ終えたら止める。

## 公開の準備

```bash
python3 .claude/skills/blog/scripts/post.py promote <slug>   # _drafts → _posts（今日の日付）
git add _posts/ assets/images/
git commit -m "post: <タイトル>"
git push -u origin post/<slug>
gh pr create --base master --title "post: <タイトル>" --body "プレビューで確認済み。マージで公開されます。"
```

- 公開日を指定するときは `promote <slug> --date 2026-12-10 --time 21:00`。
- PR を作ったら止まる。マージ（＝公開）は著者がする。
- マージ後、数分で https://inai17ibar.github.io/<カテゴリ>/<slug>/ に出る。出ないときは GitHub の Actions タブで Pages のビルドを見る。
