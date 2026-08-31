---
title: "GitHub Pages + Chirpy로 TIL 블로그 만들기"
date: 2026-08-31 10:00:00 +0900
categories: [TIL, 2026-08]
tags: [github-pages, jekyll, chirpy, blog]
---

## 오늘 한 것

학습 기록을 남길 블로그를 GitHub Pages 위에 만들었다.
정적 사이트 생성기는 **Jekyll**, 테마는 **Chirpy**를 골랐다.

## 왜 이 조합인가

| 항목 | 선택 | 이유 |
| --- | --- | --- |
| 호스팅 | GitHub Pages | 저장소에 push하면 끝, 무료 |
| 생성기 | Jekyll | GitHub Pages가 1급으로 지원 |
| 테마 | Chirpy | 사이드바 · 태그 · 아카이브 · 다크모드가 기본 제공 |
| 빌드 | GitHub Actions | 로컬에 Ruby를 설치하지 않아도 됨 |

로컬에 Ruby가 없어서, `bundle exec jekyll build`를 내 PC가 아니라
GitHub Actions 러너가 대신 돌리도록 구성했다.
`.github/workflows/pages-deploy.yml`이 그 역할을 한다.

## 프로젝트 페이지와 baseurl

사용자 페이지(`username.github.io`)가 아니라 프로젝트 페이지
(`username.github.io/저장소이름`)로 만들면 사이트가 하위 경로에 놓인다.
그래서 `_config.yml`에 두 값을 나눠서 적어야 한다.

```yaml
url: "https://weriousdf.github.io"   # 프로토콜 + 호스트, 끝에 / 없음
baseurl: "/blog_BK"                  # 저장소 이름, 앞에만 /
```

`baseurl`을 비워 두면 CSS와 이미지 경로가 전부 루트를 가리켜서
스타일이 통째로 깨진다. 처음에 흔히 밟는 지뢰라고 한다.

## 글 하나 = 파일 하나

포스트는 `_posts/` 아래에 `YYYY-MM-DD-슬러그.md` 형식으로 둔다.
파일 이름의 날짜가 곧 발행일이라, 이름을 틀리면 글이 아예 안 뜬다.

```markdown
---
title: "글 제목"
date: 2026-08-31 10:00:00 +0900
categories: [TIL, 2026-08]
tags: [python, numpy]
---
```

`categories`는 Chirpy에서 최대 2단계까지만 쓸 수 있어서,
`[TIL, 연-월]`로 잡아 월별로 묶이게 했다.

## 배운 것

- Jekyll에서 **파일 이름은 메타데이터다**. 날짜와 슬러그가 URL과 발행 여부를 결정한다.
- 프로젝트 페이지에서는 `url`과 `baseurl`이 서로 다른 역할을 한다. 합쳐서 적으면 안 된다.
- 빌드 환경을 CI로 밀어 두면, 로컬 개발 환경이 비어 있어도 블로그는 굴러간다.

## 다음에 할 것

- [ ] 댓글 기능(giscus) 붙이기
- [ ] 사이드바 프로필 이미지 넣기
- [ ] 지난 과제 회고를 옮겨 오기
