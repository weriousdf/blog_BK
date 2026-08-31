#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""오늘 날짜의 TIL 포스트 뼈대를 _posts/ 에 만들어 준다.

사용법:
    python tools/new_til.py "오늘 배운 것"
    python tools/new_til.py "넘파이 브로드캐스팅" numpy-broadcasting
    python tools/new_til.py "회고" --date 2026-08-30

슬러그를 생략하면 제목에서 만들어 보고, 한글뿐이라 만들 수 없으면 'til'을 쓴다.
파일 이름의 날짜가 곧 발행일이므로 --date 로 과거 글도 만들 수 있다.
"""

import argparse
import io
import os
import re
import sys
from datetime import datetime

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
POSTS = os.path.join(ROOT, "_posts")

TEMPLATE = u"""---
title: "{title}"
date: {stamp}
categories: [TIL, {month}]
tags: []
---

## 오늘 한 것

-

## 배운 것

-

## 막혔던 것

-

## 다음에 할 것

- [ ]
"""


def slugify(text):
    """ASCII 슬러그를 만든다. 만들 수 없으면 빈 문자열."""
    s = text.lower()
    s = re.sub(r"[^a-z0-9]+", "-", s).strip("-")
    return s


def main():
    ap = argparse.ArgumentParser(description="TIL 포스트 뼈대 생성")
    ap.add_argument("title", help="글 제목 (한글 가능)")
    ap.add_argument("slug", nargs="?", default=None,
                    help="파일 이름에 쓸 영문 슬러그 (생략 가능)")
    ap.add_argument("--date", default=None,
                    help="발행일 YYYY-MM-DD (기본값: 오늘)")
    args = ap.parse_args()

    if args.date:
        try:
            day = datetime.strptime(args.date, "%Y-%m-%d")
        except ValueError:
            sys.exit("날짜 형식이 잘못됐습니다. YYYY-MM-DD 로 적어 주세요.")
        # 미래 시각이면 Jekyll이 글을 발행하지 않으므로 현재 시각으로 당긴다
        now = datetime.now()
        if day.date() >= now.date():
            day = now
            stamp = now.strftime("%Y-%m-%d %H:%M:%S +0900")
        else:
            stamp = day.strftime("%Y-%m-%d 09:00:00 +0900")
    else:
        day = datetime.now()
        stamp = day.strftime("%Y-%m-%d %H:%M:%S +0900")

    slug = args.slug or slugify(args.title) or "til"

    if not os.path.isdir(POSTS):
        os.makedirs(POSTS)

    base = day.strftime("%Y-%m-%d") + "-" + slug
    path = os.path.join(POSTS, base + ".md")
    n = 2
    while os.path.exists(path):
        path = os.path.join(POSTS, "%s-%d.md" % (base, n))
        n += 1

    body = TEMPLATE.format(
        title=args.title.replace('"', "'"),
        stamp=stamp,
        month=day.strftime("%Y-%m"),
    )
    with io.open(path, "w", encoding="utf-8", newline="\n") as f:
        f.write(body)

    print(os.path.relpath(path, ROOT).replace("\\", "/") + " 를 만들었습니다.")


if __name__ == "__main__":
    main()
