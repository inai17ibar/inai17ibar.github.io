# 素材の取り込み（superwhisper の音声メモほか）

記事の素材は `.blog-inbox/` に集めます。このフォルダは `.gitignore` に入っていて、コミットされません。Jekyll もドットで始まるフォルダを読まないので、サイトにも出ません。

## superwhisper の音声メモ

superwhisper は、録音ごとに音声・文字起こし・モードで整えた結果を、録音フォルダの下に1件ずつフォルダとして保存します。

- 既定の場所: `~/superwhisper/recordings`（古いインストールでは `~/Documents/superwhisper/recordings`）
- 場所を変えている場合: superwhisper の設定 → Configuration → Advanced settings の「App folder location」で確かめ、`--dir` で渡す
- 各録音フォルダの `meta.json` に、文字起こしの本文が入っている

取り込みは `import_voice.py` で行います。

```bash
# 直近の録音を一覧する（日時・長さ・先頭の文字）
python3 .claude/skills/blog/scripts/import_voice.py list

# 直近1件を取り込む
python3 .claude/skills/blog/scripts/import_voice.py import --slug <slug>

# 直近3件をまとめて1つの素材にする
python3 .claude/skills/blog/scripts/import_voice.py import --slug <slug> --last 3

# 今日の録音をすべて
python3 .claude/skills/blog/scripts/import_voice.py import --slug <slug> --since today

# クリップボードの内容（superwhisper の結果など）を取り込む
python3 .claude/skills/blog/scripts/import_voice.py import --slug <slug> --clipboard
```

結果は `.blog-inbox/<slug>/voice-<日時>.md` に、録音ごとの見出しつきで書き出されます。

### どの文を使うか

`meta.json` には、話したそのままの文字起こしと、モード（AI の整形）を通した結果の両方が入っていることがあります。`import_voice.py` は既定で両方を書き出します。

- 記事の素材としては、話したそのままの文を優先する。モードの整形は要約や言い換えが入り、著者が実際に言ったことと区別が付かなくなる。
- キーの名前は superwhisper の版で変わりうる。うまく取れないときは `python3 .claude/skills/blog/scripts/import_voice.py keys` で最新の録音の `meta.json` にあるキーを確かめ、`--key <名前>` で指定する。

## 音声メモから記事にするときの読み方

- 話し言葉なので、言い淀み・言い直し・同音の別字（変換ミス）が入っている。文をそのまま本文へ貼らず、言いたいことを汲んで記事の文として書き直す。
- 固有名詞・数字・日付は聞き間違いが多い。記録（リポジトリ、ログ、メール）で裏を取り、取れないものは確認点として著者へ挙げる。
- タイトルだけは著者の言葉を一字一句使う。文として欠けていたら1行で復唱して確かめる。
- 「膨らませる」のは、話の筋・つなぎ・実物（コード、画面、数字）を足すこと。著者が話していない感想や主張は足さない。足したくなったら質問にする。
- 1回の録音に複数の話題が混ざっていたら、記事の軸に関係するものだけを使い、残りは「別の記事の種」として著者に挙げる。

## 素材ノートの形

取り込んだあと、Claude は `.blog-inbox/<slug>/brief.md` に次をまとめてから構成案を作る。

- 話の軸の候補（1〜2行）
- 素材から拾った事実（数字・日付・固有名詞）と、その裏付けの有無
- 素材に無く、著者に聞く必要があること
- 使わない話題（別の記事の種）

## そのほかの素材

- 手書きのメモや Obsidian のノートは、`.blog-inbox/<slug>/` にコピーするか、パスを伝えて読ませる。
- 作業の記録は、関係するリポジトリのコミットや PR、Claude Code のセッションを読む。
