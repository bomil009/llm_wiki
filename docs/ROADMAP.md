# LLM Wiki 개발 로드맵

향후 추가할 기능 및 개선사항을 정리합니다.

---

## Phase 1: 자동화 (우선순위: 🔴 높음)

### 1-1. Ingest 자동화 스킬

**목표:** xlsx 마스터 리스트에서 신규 행을 감지하고 자동 ingest

**작업:**
- [ ] `ingest-all-pending` 스킬 생성
  - raw/가전사업부_품질이슈리포트/list/quality_issues_master.xlsx 읽기
  - 이미 ingest된 이슈ID vs 미ingest된 이슈ID 비교
  - `wiki/log.md`의 ingest 기록 확인해서 완료된 것 제외
  - 미완료 이슈들에 대해 `/ingest-quality-issue <ID>` 순서대로 실행

**구현:**
- `/.claude/skills/ingest-all-pending/SKILL.md` 생성
- Python 헬퍼 스크립트: `tools/detect_pending_issues.py`
  ```python
  def get_pending_issues(xlsx_path, log_path):
      """마스터 리스트의 이슈ID 중 log.md에 ingest 기록 없는 것 반환"""
  ```

**사용:**
```bash
/ingest-all-pending
# 또는
/ingest-all-pending --since 2026-07-01
```

---

### 1-2. 정기 자동화 (Cron)

**목표:** 매일 밤 자동으로 pending 이슈 ingest

**작업:**
- [ ] `.claude/schedule.json` 또는 cron job 설정
  - 매일 00:00 UTC에 `ingest-all-pending` 실행
  - 실패 시 알림

**참고:**
- Claude Code `/schedule` 명령어 또는 GitHub Actions 사용 가능
- 외부 트리거 (webhook) 옵션도 검토

---

## Phase 2: Query 스킬 (우선순위: 🔴 높음)

### 2-1. Wiki Query 스킬

**목표:** 자연어로 wiki에 질문하면 자동으로 관련 페이지 수집 + 답변

**작업:**
- [ ] `query-wiki` 스킬 생성
  - 사용자 질문 입력받기
  - `wiki/index.md` 카탈로그 기반으로 관련 페이지 식별
  - 해당 페이지들 읽어서 종합 + 인용 추가
  - 답변을 `output/<YYYY-MM-DD>_<주제>.md`로 저장

**스킬 로직:**
```
1. 사용자 질문 수집
   예: "배터리 문제가 왜 자꾸 반복돼?"

2. 관련 페이지 검색 (keyword matching)
   - wiki/defects/battery-swelling.md
   - wiki/issues/260528-0001.md, 260622-0001.md
   - wiki/customers/soundmaru.md
   - wiki/products/we-100.md

3. 페이지 내용 종합
   - defects 페이지에서 패턴 서술 읽기
   - issues 페이지에서 근본원인 읽기
   - customer 페이지에서 영향도 읽기

4. 답변 생성
   - 근거: [페이지](링크), [페이지](링크)
   - 권고사항 도출

5. 저장
   - output/2026-07-04_배터리문제분석.md 생성
   - wiki/log.md에 기록
   - wiki/index.md "Output" 섹션에 링크 추가
```

**구현:**
- `.claude/skills/query-wiki/SKILL.md` 생성
- 검색 로직: simple keyword matching 또는 semantic search (향후)

**사용:**
```bash
/query-wiki
# 프롬프트:
# "지금까지 접수된 배터리 문제의 패턴과 원인을 정리해줘"
# 또는
# "그린홈텍에서 발생한 이슈와 리스크를 분석해줘"
```

---

### 2-2. Trend 분석 스킬 (query 확장)

**목표:** 시간 경과에 따른 이슈 추세 자동 분석

**작업:**
- [ ] `analyze-trends` 스킬 생성
  - 모든 이슈 페이지 수집
  - 접수일 순서대로 정렬
  - 제품별/고객사별/결함유형별 분포 분석
  - 시계열 그래프 또는 표 생성
  - `output/` 폴더에 저장

**산출물:**
- 이슈 현황 표 (이슈ID, 제품, 결함, 상태, 접수일, 담당부서)
- 제품별 이슈 수 추이
- 고객사별 리스크 분포
- 결함유형별 발생 빈도
- 권고사항 (예: "에너지코어 배터리 전해액 공정 감사 필요")

---

## Phase 3: 검증 강화 (우선순위: 🟠 중간)

### 3-1. Lint 전역 검증

**목표:** 모든 wiki 페이지를 일괄 검증

**작업:**
- [ ] `lint-all` 스킬 또는 Hook 강화
  - `tools/lint_issue_page.py` → `tools/lint_all.py`로 확장
  - 검증 항목:
    - [ ] 모든 이슈 페이지의 frontmatter 필드 확인
    - [ ] 모든 이슈 페이지의 8단계 섹션 존재 여부 (현재 미검증)
    - [ ] product/defect/customer 페이지의 "관련 이슈" 표 일관성
    - [ ] 모든 링크(wiki 내부 링크)의 유효성
    - [ ] 고아 페이지 감지 (inbound 링크 없는 페이지)
    - [ ] 이슈 상태 변경 시 제품/고객사 페이지 일관성

**구현:**
```python
# tools/lint_all.py
def lint_all():
    errors = []
    
    # 1. 모든 이슈 페이지 검증
    for issue_page in wiki/issues/*.md:
        errors.extend(lint_issue_page(issue_page))
    
    # 2. 크로스 참조 검증
    errors.extend(validate_cross_references())
    
    # 3. 고아 페이지 감지
    orphans = find_orphan_pages()
    if orphans:
        errors.extend([f"고아 페이지: {p}" for p in orphans])
    
    # 4. 상태 일관성
    errors.extend(validate_status_consistency())
    
    if errors:
        print_errors(errors)
        sys.exit(1)
```

---

### 3-2. 자동 수정 (선택적)

**목표:** 검증 오류 중 자동 수정 가능한 것은 자동으로 fix

**작업:**
- [ ] `lint-all --fix` 옵션 추가
  - frontmatter 날짜 업데이트
  - 깨진 링크 감지 후 경고 (수정은 사용자 판단)
  - 고아 페이지 목록화 (삭제는 사용자 판단)

---

## Phase 4: 지식베이스 강화 (우선순위: 🟠 중간)

### 4-1. Overview 자동 갱신

**목표:** `wiki/overview.md`를 자동으로 생성/갱신

**작업:**
- [ ] `generate-overview` 스킬 생성
  - 모든 이슈 페이지 분석
  - 패턴 검출 (keyword clustering)
  - 권고사항 도출
  - 리스크 격상 여부 판단
  - 결과를 `wiki/overview.md`에 저장

**구현 아이디어:**
```markdown
# Overview

## 누적 패턴 (5건 기준)

### 공급업체 리스크
- **에너지코어**: 배터리 셀 전해액 공정 편차 (2건, WE-100)
  - 해결책: 전해액 공급사 변경 협의 중 ⚠️ 진행중
  
### 공정 관리 리스크
- **자사 조립라인**: 토크 센서 캘리브레이션 누락 (1건, AF-200)
  - 해결책: 캘리브레이션 주기 단축 (월 1회 → 격주 1회) ✅ 완료

### 소프트웨어 품질
- **테스트 커버리지**: 실사용 환경 시나리오 부족 (1건, RC-300)
  - 해결책: 테스트 케이스 추가 ✅ 완료

## 리스크 순위

1. 🔴 **에너지코어 배터리 (고급)** — 미해결, 2건 재발
2. 🟠 **공정 변경 관리** — 해결됨, 2개 부서에서 반복 가능성
3. 🟡 **고객사 신뢰도** — 한빛리빙/사운드마루 2건씩 (주시 필요)

## 권고

1. 에너지코어 전해액 공정 감사 (선제적)
2. 공급업체·자사 공정 통합 4M 변경관리 체크리스트 표준화
3. 월 1회 품질 간담회 (고객사별 리스크 모니터링)
```

---

### 4-2. 고객사별 Scorecard

**목표:** 고객사별 품질 지표 및 리스크 대시보드

**작업:**
- [ ] `output/customers_scorecard.md` 생성 (query로)
  - 고객사별 이슈 수, 결함유형, 상태
  - 이슈 응답 시간 (접수~종결)
  - 재발 비율
  - 리스크 등급

---

## Phase 5: 성능 & 확장성 (우선순위: 🟡 낮음)

### 5-1. 대량 데이터 처리

**목표:** 100개 이상의 이슈를 효율적으로 처리

**작업:**
- [ ] Ingest 병렬화 (`ingest-all-pending --parallel`)
- [ ] 캐싱 도입 (반복 읽기 최소화)
- [ ] 증분 lint (변경된 페이지만 검증)

---

### 5-2. 여러 사업부 지원

**목표:** 현재는 "가전사업부_품질이슈리포트"만 지원 → 다른 사업부 추가

**작업:**
- [ ] raw/ 아래 여러 사업부 폴더 지원
  - 예: raw/반도체사업부_품질이슈리포트/
  - 예: raw/화학사업부_품질이슈리포트/
- [ ] 사업부별 고객사/제품/결함 매핑 분리
- [ ] wiki/defects/ 등도 사업부 구분 여부 검토

---

## Phase 6: 통합 (우선순위: 🟡 낮음)

### 6-1. GitHub Actions CI/CD

**목표:** Push 시 자동으로 lint + 리포트 생성

**작업:**
- [ ] `.github/workflows/lint.yml`
  - wiki/issues/*.md 검증
  - 실패 시 PR 댓글로 피드백
  
- [ ] `.github/workflows/generate-reports.yml`
  - 매일 자동으로 overview/scorecard 생성

---

### 6-2. 웹 뷰어 (선택)

**목표:** wiki를 웹에서 보기 좋게 렌더링 (optional)

**작업:**
- [ ] 정적 사이트 생성기 (MkDocs 등)
- [ ] 마크다운 → HTML 변환
- [ ] 검색 기능

**우선순위:** 낮음 (마크다운 자체로 충분할 수 있음)

---

## Phase 7: 고급 기능 (우선순위: 🟡 매우 낮음)

### 7-1. 근본원인 분석 자동화

**목표:** 이슈들을 자동으로 그룹화하고 근본원인 추론

**작업:**
- [ ] LLM 기반 원인 분류
- [ ] 공급업체/공정/SW/기타로 자동 태깅
- [ ] 근본원인이 같은 이슈들 링크

---

### 7-2. 예측 분석

**목표:** 향후 리스크 예측

**작업:**
- [ ] 이슈 발생 패턴 분석
- [ ] 고객사별 다음 이슈 예상
- [ ] 제품별 결함 확률 추정

---

## 구현 순서 (추천)

1. **Phase 1-1** (`ingest-all-pending`) — 가장 실용적, 우선순위 높음
2. **Phase 2-1** (`query-wiki`) — 지식 활용 극대화
3. **Phase 3-1** (`lint-all`) — 품질 보증
4. **Phase 4-1** (`generate-overview`) — 통찰력 제공
5. Phase 5~7 — 필요 시 추가

---

## 체크리스트 (각 Phase별)

### Phase 1-1
- [ ] `ingest-all-pending` 스킬 작성
- [ ] `tools/detect_pending_issues.py` 작성
- [ ] 테스트: 새 이슈 xlsx 행 추가 후 자동 ingest 확인

### Phase 2-1
- [ ] `query-wiki` 스킬 작성
- [ ] 관련 페이지 검색 로직 구현
- [ ] 답변 생성 + output 저장 로직
- [ ] 테스트: 여러 쿼리로 검증

### Phase 3-1
- [ ] `tools/lint_all.py` 작성
- [ ] 크로스 참조 검증 로직
- [ ] 고아 페이지 감지 로직
- [ ] 테스트: 의도적으로 오류 있는 페이지 추가 후 감지 확인

---

## 참고 자료

- [MAINTENANCE.md](MAINTENANCE.md) — 기존 변경 포인트
- [wiki/CLAUDE.md](../wiki/CLAUDE.md) — 스키마 + 템플릿
- `.claude/skills/ingest-quality-issue/SKILL.md` — 스킬 작성 예시

---

**마지막:** 이 로드맵은 사용자 피드백에 따라 언제든 수정 가능합니다!
