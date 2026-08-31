---
title: "빌드는 초록불인데 글이 안 보인다 — 원인 세 가지"
date: 2026-08-31 15:58:57 +0900
categories: [TIL, 2026-08]
tags: [jekyll, chirpy, github-pages, pwa, service-worker, debugging]
---

블로그를 만든 첫날, 글을 올렸는데 화면에 안 뜨는 일을 세 번 겪었다.
세 번 다 증상은 똑같았다. **"push했고 Actions는 성공인데 브라우저에는 그대로"**.
그런데 원인은 매번 다른 층에 있었다.

## 증상이 같아도 층이 다르다

글이 화면에 뜨기까지는 세 단계를 지난다.

1. **배포** — Actions가 빌드해서 GitHub Pages에 올린다
2. **생성** — Jekyll이 `_posts/`의 마크다운을 HTML로 만든다
3. **전달** — 브라우저가 그 HTML을 받아서 그린다

어느 단계에서 끊겨도 결과는 "글이 안 보인다"로 똑같이 보인다.
그래서 아래에서 위로 하나씩 잘라 봐야 한다.

## 1층. 배포 — Pages가 켜져 있지 않았다

첫 push의 Actions는 8초 만에 빨간불이 됐다.

```
Get Pages site failed. Please verify that the repository has Pages
enabled and configured to build using GitHub Actions.
Error: Not Found
```

저장소에 Pages 사이트가 아직 없어서 `configure-pages` 액션이 배포 경로를
못 찾은 것이었다. Settings에서 손으로 켜도 되지만, 워크플로가 직접 켜게 했다.

```yaml
- name: Setup Pages
  id: pages
  uses: actions/configure-pages@v6
  with:
    enablement: true
```

이건 그나마 친절한 실패다. **빨간불이 떠 있으니까.**
진짜 헷갈리는 건 다음 둘이다.

## 2층. 생성 — 미래 날짜 글은 발행되지 않는다

Actions는 초록불인데 홈이 텅 비어 있었다. 앞머리를 다시 봤다.

```yaml
date: 2026-08-31 20:00:00 +0900
```

그리고 빌드가 돌아간 시각은 **14:35**였다.

Jekyll은 `future` 옵션이 꺼져 있으면(기본값) **발행 시각이 미래인 글을 결과물에서 제외한다.**
글을 빼먹은 게 아니라 "아직 때가 아니다"라고 판단한 것이다.
에러도 경고도 없이 조용히 빠지기 때문에 눈치채기 어렵다.

> 목록에 글이 없으면 `date`가 지금보다 미래인지부터 확인하자.
> 오늘 글을 쓰면서 시각을 넉넉하게 적어두는 습관이 함정이 된다.
{: .prompt-warning }

## 3층. 전달 — 서비스워커가 옛 페이지를 붙잡고 있었다

날짜를 고쳐서 다시 올렸다. 빌드 성공. 그런데 **화면이 여전히 그대로**였다.

여기서 판단이 갈린다. 빌드 문제인가, 브라우저 문제인가?
브라우저를 빼고 서버가 뭘 주는지 직접 확인했다.

```python
import urllib.request
req = urllib.request.Request(
    "https://weriousdf.github.io/blog_BK/",
    headers={"User-Agent": "x", "Cache-Control": "no-cache"},
)
html = urllib.request.urlopen(req).read().decode("utf-8")
print("github-blog-setup" in html)   # -> True
```

**서버는 새 글을 주고 있었다.** 그러면 범인은 브라우저 쪽이다.
Chirpy가 배포한 서비스워커를 열어 봤다.

```js
self.addEventListener('fetch', (e) => {
  e.respondWith(
    caches.match(e.request).then((cached) =>
      cached || fetch(e.request).then(/* ...캐시에 저장... */)
    )
  );
});
```

`cached || fetch(...)` — **캐시에 있으면 네트워크는 아예 보지 않는다.**
유효기간도, 재검증도 없다. 한 번 캐시된 페이지는 계속 그 상태로 나온다.

- 일반 새로고침(`F5`)은 서비스워커를 거친다 → 캐시된 옛 페이지
- 강력 새로고침(`Ctrl+Shift+R`)은 서비스워커를 우회한다 → 새 페이지

내가 `Ctrl+Shift+R`을 눌러야만 갱신됐던 이유가 이거였다.

### 캐시 이름은 바뀌는데 왜 안 지워졌나

```js
const swconf = { cacheName: 'chirpy-1788154600', /* ... */ };
```

뒤의 숫자는 빌드 시각이다. 배포할 때마다 이름이 바뀌므로,
새 서비스워커가 활성화되면 옛 캐시를 지우도록 되어 있긴 하다.
문제는 그 교체가 **다음 방문 때** 일어난다는 것이다.
글 올리고 바로 확인하는 상황에서는 언제나 한 박자 늦는다.

### 해결

`_config.yml`에서 오프라인 캐시만 껐다.

```yaml
pwa:
  enabled: true    # 설치 기능은 유지
  cache:
    enabled: false # 오프라인 캐시만 끔
```

이 값이 `false`가 되면 Chirpy는 `purge: true`로 서비스워커를 내보낸다.
단순히 "앞으로 캐시 안 함"이 아니라 **이미 쌓인 캐시까지 지운다**는 게 중요하다.

```js
const swconf = { /* ... */ purge: true };  // 배포 후 확인
```

PWA를 통째로 끄는 것(`pwa.enabled: false`)도 생각했지만 그만뒀다.
`sw.min.js`가 404가 되면 이미 등록된 서비스워커가 정리되지 못하고
좀비로 남을 수 있기 때문이다. **끄는 것보다 지우게 만드는 쪽이 안전하다.**

## 배운 것

- **"안 보인다"는 증상이지 원인이 아니다.** 배포 / 생성 / 전달 중 어느 층인지부터 가른다.
- **브라우저를 빼고 서버 응답을 직접 받아 보면 절반이 갈린다.**
  서버 HTML에 글이 있으면 빌드는 무죄고, 남은 건 클라이언트 문제다.
- **조용한 실패가 제일 비싸다.** 미래 날짜 글은 에러 없이 사라진다.
  빨간불은 오히려 친절한 편이다.
- **캐시를 끌 때는 이미 쌓인 캐시를 어떻게 할지까지 봐야 한다.**
  "이제부터 안 함"과 "지금까지 것도 지움"은 다르다.

## 다음에 할 것

- [ ] 글 올리고 반영됐는지 자동으로 확인하는 스크립트 만들기
- [ ] `future: false` 때문에 빠진 글이 있는지 점검하는 방법 찾아보기
