# BK's TIL

AIFFEL 학습 기록을 날짜별 TIL로 남기는 블로그.

- 주소: https://weriousdf.github.io/blog_BK/
- 엔진: [Jekyll](https://jekyllrb.com/) + [Chirpy](https://github.com/cotes2020/jekyll-theme-chirpy) 테마
- 빌드: GitHub Actions (`.github/workflows/pages-deploy.yml`) — 로컬에 Ruby를 설치할 필요가 없다.

## 글 하나 올리기

### 1. 파일 만들기

```bash
python tools/new_til.py "넘파이 브로드캐스팅" numpy-broadcasting
```

`_posts/2026-08-31-numpy-broadcasting.md` 가 생기고 앞머리(front matter)가 채워져 있다.
직접 만들어도 되는데, **파일 이름은 반드시** `_posts/YYYY-MM-DD-영문슬러그.md` 형식이어야 한다.
날짜가 틀리거나 형식이 어긋나면 글이 아예 표시되지 않는다.

### 2. 내용 쓰기

```markdown
---
title: "넘파이 브로드캐스팅"
date: 2026-08-31 20:00:00 +0900
categories: [TIL, 2026-08]
tags: [python, numpy]
---

## 오늘 한 것
...
```

| 항목 | 설명 |
| --- | --- |
| `title` | 화면에 보이는 제목. 한글 그대로 쓴다 |
| `date` | 발행 시각. `+0900`(한국 시간)을 꼭 붙인다. **미래 시각이면 글이 안 보인다** |
| `categories` | `[TIL, 연-월]` 로 통일. Chirpy는 2단계까지만 지원 |
| `tags` | 주제별 태그. 소문자·영문 권장 |

> 글을 올렸는데 목록에 안 뜬다면 `date`가 현재 시각보다 미래인지부터 확인하세요.
> Jekyll은 미래 날짜 글을 발행하지 않습니다.
{: .prompt-warning }

### 3. 올리기

```bash
git add . && git commit -m "TIL: 넘파이 브로드캐스팅" && git push
```

push하면 GitHub Actions가 자동으로 빌드·배포한다. 보통 1~2분 걸린다.
진행 상황은 저장소의 **Actions** 탭에서 볼 수 있다.

## 폴더 구조

```
_posts/     발행할 글 (파일명에 날짜 필수)
_drafts/    쓰는 중인 글 (배포되지 않음)
_tabs/      사이드바 메뉴 페이지 (about, archives, categories, tags)
assets/img/ 글에 넣을 이미지
_config.yml 사이트 설정 (제목, 주소, 프로필 등)
tools/      글 생성 스크립트 (사이트에는 포함되지 않음)
```

## 자주 쓰는 마크다운

이미지는 `assets/img/` 에 넣고 이렇게 부른다:

```markdown
![설명](/blog_BK/assets/img/파일이름.png)
```

Chirpy 전용 강조 상자:

```markdown
> 기억해 둘 것
{: .prompt-tip }
```

`.prompt-tip` 외에 `.prompt-info`, `.prompt-warning`, `.prompt-danger` 를 쓸 수 있다.

## 처음 한 번만 하는 설정

GitHub 저장소 → **Settings → Pages → Build and deployment → Source** 를
**GitHub Actions** 로 바꿔야 배포가 시작된다.

## 설정 바꾸기

블로그 제목·소개글·프로필 사진은 `_config.yml` 에서 고친다.

```yaml
title: BK's TIL
tagline: 배운 것을 그날그날 기록합니다
avatar: /blog_BK/assets/img/profile.png   # 사진을 넣으려면 주석 해제
```

댓글을 달고 싶으면 [giscus](https://giscus.app) 를 설정한 뒤 `_config.yml` 의
`comments.provider` 를 `giscus` 로 바꾸면 된다.
