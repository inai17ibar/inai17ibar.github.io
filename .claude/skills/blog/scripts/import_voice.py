#!/usr/bin/env python3
"""superwhisper の録音（または クリップボード）を、記事の素材として .blog-inbox/ に取り込む。

  python3 import_voice.py list   [--dir DIR] [--last 10]
  python3 import_voice.py keys   [--dir DIR]
  python3 import_voice.py import --slug SLUG [--dir DIR] [--last N | --since today|YYYY-MM-DD]
                                 [--key KEY] [--clipboard] [--out .blog-inbox]

録音フォルダは --dir、環境変数 SUPERWHISPER_DIR、~/superwhisper/recordings、
~/Documents/superwhisper/recordings の順に探す。各録音フォルダの meta.json を読む。
meta.json のキー名は superwhisper の版で変わりうるので、候補を順に試し、
取れないときは keys で中身のキーを確かめて --key で指定する。
書き出し先は .blog-inbox/<slug>/voice-<日時>.md（Git には入れない）。
"""
import argparse
import datetime as dt
import json
import os
import subprocess
import sys
from pathlib import Path

DEFAULT_DIRS = ['~/superwhisper/recordings', '~/Documents/superwhisper/recordings']
# 話したそのままに近い文字起こし（優先）
RAW_KEYS = ['rawResult', 'result', 'transcript', 'text']
# モード（AI の整形）を通した結果
PROCESSED_KEYS = ['llmResult', 'processedResult', 'finalResult']
TIME_KEYS = ['datetime', 'date', 'createdAt', 'timestamp']
DURATION_KEYS = ['duration', 'durationSeconds']


def find_dir(arg):
    cands = [arg] if arg else []
    if os.environ.get('SUPERWHISPER_DIR'):
        cands.append(os.environ['SUPERWHISPER_DIR'])
    cands += DEFAULT_DIRS
    for c in cands:
        p = Path(c).expanduser()
        if p.is_dir():
            return p
    sys.exit('superwhisper の録音フォルダが見つかりません。--dir で場所を渡してください'
             '（superwhisper の設定 → Advanced settings → App folder location の下の recordings）。')


def load(folder):
    meta = folder / 'meta.json'
    if not meta.is_file():
        return None
    try:
        data = json.loads(meta.read_text(encoding='utf-8'))
    except (OSError, json.JSONDecodeError):
        return None
    return data if isinstance(data, dict) else None


def pick(data, keys):
    for k in keys:
        v = data.get(k)
        if isinstance(v, str) and v.strip():
            return k, v.strip()
    return None, ''


def when(folder, data):
    for k in TIME_KEYS:
        v = data.get(k)
        if isinstance(v, (int, float)):
            # 秒かミリ秒
            return dt.datetime.fromtimestamp(v / 1000 if v > 1e11 else v)
        if isinstance(v, str):
            try:
                t = dt.datetime.fromisoformat(v.replace('Z', '+00:00'))
                return t.astimezone().replace(tzinfo=None) if t.tzinfo else t
            except ValueError:
                pass
    return dt.datetime.fromtimestamp((folder / 'meta.json').stat().st_mtime)


def recordings(root):
    items = []
    for f in root.iterdir():
        if not f.is_dir():
            continue
        data = load(f)
        if data is None:
            continue
        items.append((when(f, data), f, data))
    items.sort(key=lambda x: x[0], reverse=True)
    return items


def texts(data, key):
    if key:
        v = data.get(key)
        return [(key, v.strip())] if isinstance(v, str) and v.strip() else []
    out = []
    rk, raw = pick(data, RAW_KEYS)
    pk, proc = pick(data, PROCESSED_KEYS)
    if raw:
        out.append((rk, raw))
    if proc and proc != raw:
        out.append((pk, proc))
    return out


def cmd_list(a):
    root = find_dir(a.dir)
    items = recordings(root)
    if not items:
        print(f'{root} に meta.json のある録音がありません。')
        return
    for t, f, data in items[:a.last]:
        dur = next((data[k] for k in DURATION_KEYS if isinstance(data.get(k), (int, float))), None)
        ts = texts(data, a.key)
        head = ts[0][1].replace('\n', ' ')[:40] if ts else '（本文が取れません。keys で確かめてください）'
        dur_s = f' {dur:.0f}s' if isinstance(dur, (int, float)) and dur < 1e5 else ''
        print(f'{t:%Y-%m-%d %H:%M}{dur_s}  {f.name}  {head}')


def cmd_keys(a):
    root = find_dir(a.dir)
    items = recordings(root)
    if not items:
        sys.exit(f'{root} に meta.json のある録音がありません。')
    t, f, data = items[0]
    print(f'最新の録音: {f.name}（{t:%Y-%m-%d %H:%M}）')
    for k, v in data.items():
        kind = type(v).__name__
        sample = v.replace('\n', ' ')[:30] if isinstance(v, str) else ''
        print(f'  {k} ({kind}) {sample}')


def clipboard():
    for cmd in (['pbpaste'], ['wl-paste'], ['xclip', '-o', '-selection', 'clipboard']):
        try:
            return subprocess.run(cmd, capture_output=True, text=True, check=True).stdout
        except (OSError, subprocess.CalledProcessError):
            continue
    sys.exit('クリップボードを読めませんでした。')


def cmd_import(a):
    out_dir = Path(a.out) / a.slug
    out_dir.mkdir(parents=True, exist_ok=True)
    now = dt.datetime.now()
    sections = []
    if a.clipboard:
        body = clipboard().strip()
        if not body:
            sys.exit('クリップボードが空です。')
        sections.append(f'## クリップボード（{now:%Y-%m-%d %H:%M} に取り込み）\n\n{body}\n')
    else:
        root = find_dir(a.dir)
        items = recordings(root)
        if a.since:
            day = now.date() if a.since == 'today' else dt.date.fromisoformat(a.since)
            items = [x for x in items if x[0].date() >= day]
        else:
            items = items[:a.last]
        if not items:
            sys.exit('取り込む録音がありません。list で確かめてください。')
        for t, f, data in sorted(items, key=lambda x: x[0]):
            ts = texts(data, a.key)
            if not ts:
                print(f'本文が取れなかった録音: {f.name}（keys で確かめ、--key で指定）', file=sys.stderr)
                continue
            parts = [f'## {t:%Y-%m-%d %H:%M} の録音（{f.name}）\n']
            for k, v in ts:
                label = '話したそのまま' if k in RAW_KEYS else 'モードで整えた結果'
                parts.append(f'### {label}（{k}）\n\n{v}\n')
            sections.append('\n'.join(parts))
    if not sections:
        sys.exit('取り込めた本文がありません。')
    path = out_dir / f'voice-{now:%Y%m%d-%H%M%S}.md'
    header = (f'# 音声メモ: {a.slug}\n\n'
              '話し言葉の文字起こし。言い淀み・同音の別字・聞き間違いを含む。'
              '本文へそのまま貼らず、言いたいことを汲んで書き直す。\n\n')
    path.write_text(header + '\n'.join(sections), encoding='utf-8')
    print(path)


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = p.add_subparsers(dest='cmd', required=True)
    for name in ('list', 'keys', 'import'):
        s = sub.add_parser(name)
        s.add_argument('--dir')
        s.add_argument('--key')
        s.add_argument('--last', type=int, default=10 if name == 'list' else 1)
        if name == 'import':
            s.add_argument('--slug', required=True)
            s.add_argument('--since')
            s.add_argument('--clipboard', action='store_true')
            s.add_argument('--out', default='.blog-inbox')
    a = p.parse_args()
    {'list': cmd_list, 'keys': cmd_keys, 'import': cmd_import}[a.cmd](a)


if __name__ == '__main__':
    main()
