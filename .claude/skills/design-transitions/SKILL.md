---
name: design-transitions
description: CSS 모션·전환 효과를 설계한다. "애니메이션", "부드럽게", "호버 효과", "스크롤 등장", "전환 효과" 요청에서 사용.
---

# 모션 설계 (Transitions)

## 언제 쓰나
화면에 움직임을 넣을 때. 넣기 전에 **"이 움직임이 정보를 전달하는가"**를 먼저 묻는다. 아니면 넣지 않는다.

## 기본값

| 용도 | 시간 | 이징 |
|------|------|------|
| 호버·버튼 누름 | 120–160ms | `ease-out` |
| 요소 등장/퇴장 | 200–300ms | `cubic-bezier(.2,.8,.2,1)` |
| 페이지 전환 | 300–400ms | `ease-in-out` |
| 로딩 반복 | 1000ms+ | `linear` |

500ms를 넘으면 느리게 느껴진다. 100ms 아래는 안 보인다.

## 원칙

1. **움직이는 속성은 `transform`과 `opacity`만.** `width`, `top`, `margin` 애니메이션은 화면이 버벅인다.
2. **등장은 8–16px 이동 + 페이드.** 크게 날아오는 모션은 싼티의 주원인.
3. **동시에 움직이는 요소는 3개 이하.** 리스트는 60–80ms 간격으로 시차를 준다.
4. **접근성 필수 처리**
   ```css
   @media (prefers-reduced-motion: reduce) {
     *, *::before, *::after { animation-duration:.01ms !important; transition-duration:.01ms !important; }
   }
   ```
   멀미를 겪는 사용자가 있다. 이 블록은 선택이 아니다.
5. **무한 반복 애니메이션 금지.** 시선을 계속 빼앗아 본문을 못 읽게 한다. 로딩 표시만 예외.

## 출력 형식

```
대상: 가격 카드 3개 스크롤 등장
모션: translateY(12px) + opacity 0→1
시간: 240ms, cubic-bezier(.2,.8,.2,1)
시차: 카드당 70ms
reduced-motion: 처리됨
```

## 체크리스트
- [ ] transform/opacity만 쓰는가
- [ ] 300ms 이하인가 (페이지 전환 제외)
- [ ] prefers-reduced-motion을 처리했는가
- [ ] 무한 반복이 없는가
