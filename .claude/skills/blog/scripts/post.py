#!/usr/bin/env python3
"""下書きの作成と、公開用の _posts への移動。リポジトリの直下で実行する。

  python3 post.py new <slug> --title "タイトル" [--category n1] [--tags "n=1,英語学習"] [--description "…"]
  python3 post.py promote <slug> [--date YYYY-MM-DD] [--time HH:MM]

new     : _drafts/<slug>.md を front matter つきで作る（既にあれば何もしない）
promote : _drafts/<slug>.md を _posts/<日付>-<slug>.md へ移し、front matter に date を入れる。
          日付の既定は今日（日本時間）。未来の日付にすると、その日まで GitHub Pages に出ない。
"""
import argparse
import datetime as dt
import re
import sys
from pathlib import Path

JST = dt.timezone(dt.timedelta(hours=9))
TEMPLATE_NOTE = '<!-- 構成案が決まってから本文を書く。推測で足した箇所には「TODO 確認:」のコメントを残す。 -->'
SLUG = re.compile(r'^[a-z0-9]+(-[a-z0-9]+)*$')


def q(s):
    return '"' + s.replace('\\', '\\\\').replace('"', '\\"') + '"'


def cmd_new(a):
    path = Path('_drafts') / f'{a.slug}.md'
    if path.exists():
        print(f'既にあります: {path}')
        return
    tags = ', '.join(t.strip() for t in a.tags.split(',') if t.strip()) if a.tags else ''
    fm = [
        '---',
        'layout: post',
        f'title: {q(a.title)}',
        f'categories: {a.category}',
        f'description: {q(a.description or "")}',
        f'tags: [{tags}]',
        '---',
        '',
        TEMPLATE_NOTE,
        '',
    ]
    path.parent.mkdir(exist_ok=True)
    path.write_text('\n'.join(fm), encoding='utf-8')
    print(path)


def cmd_promote(a):
    src = Path('_drafts') / f'{a.slug}.md'
    if not src.exists():
        sys.exit(f'下書きがありません: {src}')
    text = src.read_text(encoding='utf-8')
    m = re.match(r'\A---\n(.*?)\n---\n', text, re.S)
    if not m:
        sys.exit('front matter が見つかりません。')
    fm = m.group(1)
    for key in ('title', 'description'):
        v = re.search(rf'^{key}:[ \t]*(.*)$', fm, re.M)
        if not v or v.group(1).strip() in ('', '""', "''"):
            sys.exit(f'front matter の {key} が空です。埋めてから promote してください。')
    text = text.replace(TEMPLATE_NOTE + '\n', '')
    if 'TODO 確認:' in text:
        sys.exit('本文に「TODO 確認」が残っています。著者に確かめて消してから promote してください。')
    now = dt.datetime.now(JST)
    day = dt.date.fromisoformat(a.date) if a.date else now.date()
    hhmm = a.time or now.strftime('%H:%M')
    stamp = f'{day.isoformat()} {hhmm}:00 +0900'
    if re.search(r'^date:', fm, re.M):
        fm = re.sub(r'^date:.*$', f'date: {stamp}', fm, flags=re.M)
    else:
        fm = re.sub(r'^(title:.*)$', rf'\1\ndate: {stamp}', fm, count=1, flags=re.M)
    dst = Path('_posts') / f'{day.isoformat()}-{a.slug}.md'
    if dst.exists():
        sys.exit(f'既にあります: {dst}')
    dst.write_text(f'---\n{fm}\n---\n' + text[m.end():], encoding='utf-8')
    src.unlink()
    print(dst)
    if day > now.date():
        print(f'注意: {day} より前は GitHub Pages に出ません。')


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = p.add_subparsers(dest='cmd', required=True)
    n = sub.add_parser('new')
    n.add_argument('slug')
    n.add_argument('--title', required=True)
    n.add_argument('--category', default='n1')
    n.add_argument('--tags')
    n.add_argument('--description')
    r = sub.add_parser('promote')
    r.add_argument('slug')
    r.add_argument('--date')
    r.add_argument('--time')
    a = p.parse_args()
    if not SLUG.match(a.slug):
        sys.exit('slug は英小文字・数字・ハイフンで書いてください（例: voice-to-blog）。')
    if not Path('_config.yml').exists():
        sys.exit('リポジトリの直下で実行してください。')
    {'new': cmd_new, 'promote': cmd_promote}[a.cmd](a)


if __name__ == '__main__':
    main()
