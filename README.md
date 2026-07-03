# LLM Wiki — 품질 이슈 대응 지식 기반

Andrej Karpathy의 "LLM Wiki" 패턴을 적용한 품질 이슈 대응 지식 기반입니다. 약한 모델(예: Qwen 계열)이 실행해도 결과가 일관되도록 **스킬·훅·도구로 판단을 최대한 자동화**합니다.

**현재 상태:** 5개 이슈 ingest 완료, 구조 검증 완료 (더미 데이터 기반)

---

## 🏗️ 3계층 구조

| 계층 | 경로 | 역할 |
|---|---|---|
| **Raw sources** | [raw/](raw/) | 불변 원본. 마스터 리스트(xlsx) + 발행단계별 첨부파일. LLM은 읽기만 함 |
| **Wiki** | [wiki/](wiki/) | LLM이 전적으로 소유·관리하는 마크다운 지식베이스 (이슈/제품/결함/고객사) |
| **Output** | [output/](output/) | 질의(Query) 답변 중 재사용 가치 있는 산출물 보관 |

---

## 📂 파일 구조

```
.
├── README.md                          ← 여기
├── CLAUDE.md                          ← 프로젝트 설명 (전체)
├── docs/
│   ├── llm-wiki-pattern.html          ← Karpathy 패턴 참고 자료
│   └── MAINTENANCE.md                 ← 유지보수 가이드 ⭐ (읽기 필수)
├── raw/                               ← 원본 데이터 (불변)
│   ├── CLAUDE.md                      ← raw 레이어 스키마
│   ├── 가전사업부_품질이슈리포트/
│   │   ├── list/quality_issues_master.xlsx
│   │   └── attachments/<공장>/<제품>/<이슈ID>/<N>D/
│   └── (향후: 다른 사업부 폴더들)
├── wiki/                              ← 지식베이스 (LLM 관리)
│   ├── CLAUDE.md                      ← wiki 스키마 + 템플릿
│   ├── index.md                       ← 카탈로그 (질의 시 먼저 보기)
│   ├── log.md                         ← append-only 기록
│   ├── overview.md                    ← 누적 패턴 종합
│   ├── issues/260*.md                 ← 이슈 페이지 (5개)
│   ├── products/                      ← 제품 페이지 (3개)
│   ├── defects/                       ← 결함유형 페이지 (4개)
│   └── customers/                     ← 고객사 페이지 (3개)
├── output/                            ← Query 산출물
│   ├── CLAUDE.md                      ← output 레이어 스키마
│   └── (질의별 산출물)
├── tools/
│   ├── extract_attachment.py          ← PDF/PPTX 텍스트 추출
│   └── lint_issue_page.py             ← wiki/issues/*.md 검증
├── .claude/
│   ├── settings.json                  ← Hook 설정
│   ├── hooks/post_write_lint_issue.sh ← 저장 후 자동 검증
│   └── skills/ingest-quality-issue/   ← 이슈 ingest 스킬
└── pyproject.toml                     ← Python 의존성

```

---

## 🚀 빠른 시작

### 새 이슈 Ingest하기

```bash
/ingest-quality-issue 260701-0001
```

스킬이 11단계 절차를 자동으로 진행합니다:
1. 마스터 리스트 확인
2. 첨부파일 확인
3. 텍스트 추출
4. 포맷 판별
5. 발행단계 병합
6. issue 페이지 작성
7. product 페이지 갱신
8. defect 페이지 갱신
9. customer 페이지 갱신
10. index/log 갱신
11. 자체 검증

**주의:** 단계를 건너뛰거나 판단하지 말 것. 스킬이 모든 규칙을 따릅니다.

### 지식 질의하기

1. `wiki/index.md`를 먼저 읽어 관련 페이지 파악
2. 이슈/제품/결함/고객사 페이지 종합해 답변
3. 재사용 가치 있는 답변은 `output/` 폴더에 저장

---

## 📋 주요 컨벤션

### 이슈 ID 형식
- `YYMMDD-NNNN` (접수일 + 그날 일련번호 4자리)
- 예: `260512-0001` = 2026-05-12 첫 번째 이슈

### Status 값 (진행 상태)
- `진행중` — 아직 완료 안 됨
- `종료` — 모든 8D 단계 완료

### 8D 단계 (품질 문제해결 프로세스)
1. **팀 구성** — 담당자 이름·부서
2. **원인 규명** — 원인 특정 (미확정이면 "(진행중 — 확정 아님)" 명시)
3. **임시 조치** — 회수, 격리 등 (없으면 "(미착수)")
4. **대책 수립** — 재발 방지책
5. **시정 조치** — 대책 실행
6. **효과성 파악** — 검증
7. **재발방지** — 제도화
8. **유효성 검증** — 승인·종결

모든 섹션은 헤딩에 **번호를 붙이지 않습니다** (`## 팀 구성`, `## 1) 팀 구성` 아님).

---

## 🔄 Hook & Lint

**저장 시 자동 검증:**
- `wiki/issues/*.md` 저장 → `.claude/hooks/post_write_lint_issue.sh` 실행
- `tools/lint_issue_page.py` 검증
- frontmatter 필드 확인, 이슈ID 형식 확인
- 실패 시 모델에게 피드백 (수정 후 다시 저장)

---

## 📚 참고 문서

| 문서 | 대상 | 내용 |
|---|---|---|
| [CLAUDE.md](CLAUDE.md) | 사용자 | 프로젝트 전체 개요 |
| [raw/CLAUDE.md](raw/CLAUDE.md) | 개발자 | 원본 데이터 구조, 8D 단계 정의, 병합 규칙 |
| [wiki/CLAUDE.md](wiki/CLAUDE.md) | 모델 | 페이지 템플릿, 매핑 표, Few-shot 예시, 체크리스트 |
| [output/CLAUDE.md](output/CLAUDE.md) | 개발자 | 산출물 저장 규칙 |
| [docs/MAINTENANCE.md](docs/MAINTENANCE.md) | 개발자 | **⭐ 데이터 변경 시 수정해야 할 파일 정리** |
| [docs/llm-wiki-pattern.html](docs/llm-wiki-pattern.html) | 사용자 | Karpathy 원문 패턴 (참고 자료) |

---

## 🎯 현재 상태 (더미 데이터)

**이슈 5건:**
- AF-200 에어프라이어 — 2건 (히팅소자 과열, 조립불량)
- WE-100 무선이어폰 — 2건 (배터리 팽창/발열 + 재발)
- RC-300 로봇청소기 — 1건 (펌웨어 오류)

**고객사 리스크:**
- ⚠️ **한빛리빙** — 2개 이슈 (계정 관리 주의)
- ⚠️ **사운드마루** — 2개 이슈 (계정 관리 주의)
- **그린홈텍** — 1개 이슈 (정상)

**완료 이슈:** 3건 | **진행중 이슈:** 2건

---

## 🔧 명령어

```bash
# 이슈 ingest
/ingest-quality-issue <이슈ID>

# 코드 검증 (유지보수 시)
uv run python tools/extract_attachment.py <파일경로>
uv run python tools/lint_issue_page.py <페이지경로>

# 의존성 갱신
uv lock
```

---

## ⚠️ 주의사항

1. **raw/ 폴더는 읽기 전용** — LLM이 여기 내용을 수정하면 안 됨
2. **판단 대체 철학** — "알아서 판단"하지 말고 스킬/표/체크리스트 따를 것
3. **8D 단계명 변경** → `docs/MAINTENANCE.md` §5 참고 (모든 이슈 페이지 갱신 필요)
4. **데이터 변경 시** → `docs/MAINTENANCE.md`의 체크리스트 따를 것

---

## 📖 다음 단계

1. 실제 품질 이슈 데이터로 raw/가전사업부_품질이슈리포트 채우기
2. 더 많은 이슈 ingest → 패턴 발견
3. `wiki/overview.md` 작성 (누적 트렌드 분석)
4. 필요시 새로운 사업부/문서종류 추가

---

**마지막:** 이 위키가 약한 모델도 일관되게 운영할 수 있도록 설계되었습니다. 스킬, 훅, 도구를 믿고 따르세요!
