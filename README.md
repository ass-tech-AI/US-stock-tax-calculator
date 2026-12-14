# 미국주식 양도소득세 계산기 (Taxstudy)

**배포 주소:** https://ass-tech-ai.github.io/US-stock-tax-calculator/  
**저장소:** https://github.com/ass-tech-AI/US-stock-tax-calculator

단일 HTML 파일로 만든 해외주식 양도소득세 계산기입니다. 외부 CDN·폰트·라이브러리 의존성이 없어
파일 하나만 올리면 바로 동작합니다.

```
us-stock-tax-calculator/
├── index.html     ← 계산기 페이지 (CSS/JS/구조화 데이터 모두 내장)
├── about.html     ← 서비스 소개
├── privacy.html   ← 개인정보처리방침
├── legal.css      ← about/privacy 공용 스타일
├── og.png         ← 공유 미리보기 이미지 (1200×630)
├── robots.txt     ← 검색 로봇 안내
├── sitemap.xml    ← 검색엔진 제출용 사이트맵 (3개 URL)
├── test-calc.py   ← 계산 로직 자동 검증 (quickjs)
└── README.md      ← 이 문서
```

애드센스 심사용 페이지 구성: 계산기 본문 아래에 **세금 가이드·연말 손익통산 마감·5월 신고 절차·FAQ·면책 고지**를 두었고,
푸터에서 `about.html`(서비스 소개)·`privacy.html`(개인정보처리방침)·`#disclaimer`(이용안내·면책고지)로 연결됩니다.
세 페이지 모두 상단에 같은 Google 태그(`GTM-K5DT6KV8`)가 들어 있습니다.

## 1. 미리보기

- 파일을 더블클릭해 브라우저로 열면 그대로 동작합니다.
- 로컬 서버로 볼 때: `python3 -m http.server 8000` → http://localhost:8000
- 광고 자리 미리보기: 주소 뒤에 `?ads=1` (예: `index.html?ads=1`)
- 다크 모드: 우측 상단 🌙 버튼 또는 OS 설정을 따릅니다(선택은 브라우저에 저장).

## 2. 배포 (무료 호스팅)

**Netlify Drop (가장 빠름)**
1. https://app.netlify.com/drop 접속
2. `us-stock-tax-calculator` 폴더를 통째로 끌어다 놓기
3. 발급된 `https://xxx.netlify.app` 주소로 바로 서비스

**GitHub Pages (현재 사용 중)**
1. 저장소에 이 폴더를 올리기
2. Settings → Pages → Branch: `main`, 폴더: `/root` (또는 `/docs`) 선택
3. `https://아이디.github.io/저장소명/` 으로 공개

`main` 브랜치에 푸시하면 1~2분 안에 자동 반영됩니다.

**Cloudflare Pages / Vercel** 도 같은 방식(정적 사이트)으로 올릴 수 있습니다.

## 3. 주소가 바뀌었을 때 고칠 곳

현재 주소(`https://ass-tech-ai.github.io/US-stock-tax-calculator/`)가 이미 들어가 있습니다.
커스텀 도메인을 연결하면 `index.html` 과 `sitemap.xml`, `robots.txt` 에서 아래를 바꿔 주세요.

| 위치 | 내용 |
|---|---|
| `<head>` canonical | 현재 주소 |
| `og:url`, `og:image`, `twitter:image` | 현재 주소 / 1200×630 이미지(`og.png`) |
| JSON-LD `WebApplication.url` | 현재 주소 |
| `sitemap.xml` 의 `<loc>`, `robots.txt` 의 `Sitemap:` | 현재 주소 |

검색 등록: Google Search Console·네이버 서치어드바이저에 사이트를 등록하고,
`https://도메인/sitemap.xml` 을 제출하면 노출이 빨라집니다.

## 4. 광고(수익화) 붙이는 곳

`index.html` 안에 광고 자리 3곳이 주석과 `<div class="ad-slot">` 로 표시되어 있습니다.

- 슬롯 A: 히어로 아래 (`hero-bottom`)
- 슬롯 B: 계산 결과 아래 (`result-bottom`) — 클릭·체류가 가장 많은 위치
- 슬롯 C: 본문 하단·푸터 위 (`footer-top`)

**구글 애드센스**
1. 애드센스에서 사이트 승인 받기 (사이트가 공개되어 있어야 함)
2. `</head>` 앞에 로더 스크립트 삽입
   ```html
   <script async src="https://pagead2.googlesyndication.com/pagead/js/adsbygoogle.js?client=ca-pub-발급번호" crossorigin="anonymous"></script>
   ```
3. 슬롯 `<div class="ad-slot" …>AD</div>` 를 아래로 교체
   ```html
   <ins class="adsbygoogle" style="display:block"
        data-ad-client="ca-pub-발급번호" data-ad-slot="광고단위번호"
        data-ad-format="auto" data-full-width-responsive="true"></ins>
   <script>(adsbygoogle = window.adsbygoogle || []).push({});</script>
   ```
4. 배포 후 애드센스 화면에서 광고가 실제로 나오는지 확인

**카카오 애드핏** 은 같은 자리에 `<div id="kakao_ad_area" data-ad-unit="DAN-발급번호">` 를 넣고
애드핏 스크립트를 추가하면 됩니다.

광고를 붙이지 않을 때는 `ad-slot` div는 화면에 보이지 않으니 그대로 두어도 됩니다.
(슬롯 C처럼 주석과 div 한 줄만 지우면 완전히 제거됩니다.)

## 5. 계산 기준 (2026년 12월 확인)

- 대상: 한국 거주자의 해외 상장주식 양도차익 (대주주 요건 없음)
- 손익통산: 같은 해(1/1~12/31 결제분) 종목 간 통산, 이월 불가
- 기본공제: 연 250만 원 (개인 1회, 국내 대주주·비상장주식과 합산)
- 세율: 양도소득세 20% + 개인지방소득세 2% = 22%
- 신고: 다음 해 5월 1~31일 홈택스 / 지방소득세는 2개월 뒤
- 환율: 매수·매도 각각의 결제일 환율 (종목별로 입력, 비우면 기본 환율)
- 수수료: 필요경비로 손익에서 차감 (원/달러 선택 가능)

**반영하지 않는 것**: 외국납부세액공제, 중소기업 주식 10% 특례, 국내주식과의 통산,
배당소득, 분납·가산세. 페이지 하단에 같은 내용의 고지가 들어 있습니다.

## 6. 계산 로직 검증

```bash
pip install quickjs
python3 test-calc.py
```

`index.html` 안의 실제 함수(`calcTax`, `calcRow`, `num`)를 추출해 quickjs로 실행하고
독립적으로 계산한 기대값과 비교합니다. 현재 40건 통과:

- 기본공제 경계(250만 원, 251만 원), 20%+2% 구간(500만~1억)
- 손익통산(A 이익 + B 손실), 손실만 있는 해
- 환율 기본값, 달러 수수료 환산, 미완성 행 제외
- 입력 파싱(콤마·`$`·공백·음수), 원 단위 반올림

계산식을 바꿀 때는 `index.html` 의 `calcTax` / `calcRow` 만 고치고 이 테스트를 다시 돌리면 됩니다.

## 7. 손보기 좋은 부분

- 브랜드명: `<title>`, `.brand`, 푸터의 `Taxstudy` (원하는 이름으로 일괄 변경)
- 색상: `:root` 의 `--accent` 계열 변수 (라이트/다크 각각)
- 예시 데이터: `EXAMPLE` 배열과 `loadExample()` 안의 간편 모드 값
- 첫 화면을 빈 상태로 두려면 `loadExample()` 호출을 `clearAll()` 로 바꾸면 됩니다.
