# insta2 — 1인 기업 7개 부서 운영 세팅

인스타그램 AI 카드뉴스 사업을 **CLAUDE.md 총괄 지침 1장 + 7개 부서 42개 스킬**로 운영하는 설정.

## 구조

```
CLAUDE.md                 CEO 총괄 라우터 — 요청을 부서로 배정
.claude/skills/<42개>/SKILL.md
docs/brand.md             색·폰트·말투 원본 (먼저 채운다)
docs/decisions.md         확정 결정 누적
data/                     민감 자료 (커밋 차단)
assets/                   템플릿·폰트·로고
```

## 7개 부서

| # | 부서 | 접두어 | 스킬 |
|---|------|--------|------|
| 1 | 개발팀 | `dev-` | superpowers · context7 · mcp-builder · skill-creator · webapp-testing · claude-mem |
| 2 | 디자인팀 | `design-` | ui-ux-pro-max · taste · frontend · transitions · web-artifacts · brand-guidelines |
| 3 | 마케팅팀 | `mkt-` | copywriting · ai-seo · cro · ad-creative · customer-research · lead-magnets |
| 4 | 소셜SNS팀 | `sns-` | post-writer · profile-optimizer · reels-scripting · hook-generator · voice-builder · youtube-thumbnail |
| 5 | 재무팀 | `fin-` | financial-statements · journal-entry · reconciliation · variance-analysis · audit-support · close-management |
| 6 | 영업팀 | `biz-` | cash-flow-snapshot · invoice-chase · plan-payroll · margin-analyzer · tax-prep · run-campaign |
| 7 | 법무팀 | `legal-` | review-contract · triage-nda · compliance-check · risk-assessment · vendor-check · signature-request |

## 쓰는 법

스킬은 **이름을 부르지 않아도 평소 말로 발동한다.**

```
"카드뉴스 주제 못 정할 때 쓰는 글 하나 써줘"   → sns-post-writer
"이 협업 3백만원인데 실제로 얼마 남아?"        → biz-margin-analyzer
"이 계약서 사인해도 돼?"                       → legal-review-contract
"9월 손익 정리해줘"                            → fin-financial-statements
```

직접 부르려면 `/sns-post-writer` 처럼 입력한다.

## 첫 세팅 순서

1. `CLAUDE.md` 3절 **회사 기본 정보**를 채운다 (사업 형태, 과세 유형, 금지 표현).
2. `sns-voice-builder` 에 본인이 쓴 글 5개를 넣어 `docs/brand.md` 말투 절을 채운다.
   → **이걸 안 하면 어떤 부서가 글을 써도 내 말투가 아니다.**
3. 첫 주는 부서 2곳만 쓴다 (카드뉴스 사업이면 소셜SNS + 마케팅).
4. 2주차 영업팀 → 월말 재무팀 → 계약 직전 법무팀 순으로 넓힌다.

## 주의

- `data/` 와 통장·영수증·계약서는 `.gitignore` 로 커밋이 차단돼 있다.
- 재무·법무 부서 결과물은 **전문가 확인 전 초안**이다. 각 스킬이 그 문구를 결과에 붙인다.
- 외부 도구(Context7 MCP, Superpowers 플러그인)가 없어도 전 스킬이 파일 기반 대체 절차로 동작한다.
