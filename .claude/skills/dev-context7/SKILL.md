---
name: dev-context7
description: 라이브러리·프레임워크 최신 공식 문서를 확인한다. API 시그니처, 설치 방법, 버전 변경점, deprecated 경고를 다룰 때 사용. "이 함수 맞아?", "최신 버전", "deprecated", "설치법" 요청에서 사용.
---

# 최신 공식 문서 참조 (Context7)

## 언제 쓰나
- 라이브러리 API를 쓰기 직전
- "예전 코드라 안 된다"는 오류가 났을 때
- 설치·설정 명령이 기억과 다를 때

학습 시점 이후 바뀐 API가 오류의 큰 몫이다. **기억으로 쓰지 말고 확인한다.**

## 절차

1. **버전을 먼저 확정한다.** `package.json` / `requirements.txt` / lock 파일을 읽어 실제 설치 버전을 적는다.
2. **Context7 MCP가 연결돼 있으면** 해당 라이브러리 문서를 조회한다.
3. **미연결이면 대체 절차:**
   - `node_modules/<pkg>/README.md`, `.d.ts` 타입 정의를 직접 읽는다 (가장 정확하다)
   - `npm view <pkg> versions --json` 로 최신 버전 확인
   - 공식 문서 URL을 웹에서 확인한다
4. **확인한 사실만 쓴다.** 확인 못 한 API는 "문서 확인 필요"로 표시하고 추측으로 코드에 넣지 않는다.

## 출력 형식

```
라이브러리: vite 5.4.11 (package.json 기준)
확인 대상: publicDir 옵션
확인 결과: 문자열 경로 또는 false. 기본값 "public"
출처: node_modules/vite/dist/node/index.d.ts
변경점: v5에서 build.copyPublicDir 분리됨
```

## 체크리스트
- [ ] 실제 설치 버전을 파일에서 읽었는가
- [ ] 출처를 적었는가
- [ ] 추측한 API를 사실처럼 쓰지 않았는가
