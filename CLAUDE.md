# LLM Wiki — 품질 이슈 대응 지식 기반

Andrej Karpathy의 "LLM Wiki" 패턴(https://gist.github.com/karpathy/442a6bf555914893e9891c11519de94f)을 적용한
품질 이슈 대응(Quality Issue Response) 지식 기반입니다. 현재는 실제 데이터가 없어 **임시(더미) 데이터**로 구조를 검증하는 단계입니다.

이 리포지토리는 **약한 모델(예: Qwen 계열)이 실행자여도 결과가 일관되도록** 설계되어 있습니다.
CLAUDE.md에 판단을 맡기는 대신, Skill(정해진 절차)·Hook(자동 검증)·Tool(첨부파일 텍스트 추출)로
가능한 만큼 판단을 대체합니다. 아래 "하네스" 절 참고.

## 3계층 구조

| 계층 | 경로 | 역할 |
|---|---|---|
| Raw sources | [raw/](raw/) | 불변 원본. 마스터 리스트(xlsx) + 발행단계별 첨부파일. LLM은 읽기만 함 |
| Wiki | [wiki/](wiki/) | LLM이 전적으로 소유·관리하는 마크다운 지식베이스 (이슈/제품/결함유형/고객사 페이지, index, log) |
| Output | [output/](output/) | 질의(Query)에 대한 답변 중 재사용 가치가 있는 산출물을 파일로 보관 (표, 요약 리포트 등) |

각 계층에는 세부 컨벤션을 담은 자체 `CLAUDE.md`가 있습니다: [raw/CLAUDE.md](raw/CLAUDE.md), [wiki/CLAUDE.md](wiki/CLAUDE.md), [output/CLAUDE.md](output/CLAUDE.md).

## 도메인

가상 가전 제조사 "노바텍(NovaTech)"의 품질 이슈를 다룹니다. 제품군: 에어프라이어(AF-200), 무선이어폰(WE-100), 로봇청소기(RC-300).
모든 회사명·제품명·인물명·수치는 **더미 데이터**입니다.

## 워크플로우

### Ingest (신규 리포트 반영)

raw에 들어오는 건 **list(마스터 시트 한 행)** 과 **attachments(공장/제품/이슈ID/발행단계별 보고서 원본)** 뿐이다.
이미 서술된 이슈 리포트를 raw에 두지 않는다 — 종합·컴파일은 LLM이 wiki에서 수행한다.

**약한 모델은 이 절차를 직접 해석하지 말고 `/ingest-quality-issue <이슈ID>` 스킬을 실행할 것.**
상세 규칙(발행단계 병합, 8D 단계 판별)은 [raw/CLAUDE.md](raw/CLAUDE.md), 페이지 템플릿과 매핑 표는
[wiki/CLAUDE.md](wiki/CLAUDE.md)에 있다. 요약하면:

1. `raw/<사업부>_<문서종류>/list/quality_issues_master.xlsx`에서 신규 행 확인
2. 해당 이슈ID의 첨부파일을 (가능하면 `tools/extract_attachment.py`로 텍스트 추출 후) 읽음
3. 여러 발행단계를 병합해 `wiki/issues/<이슈ID>.md`로 컴파일 (없는 단계는 지어내지 않고 "미착수" 명시)
4. `wiki/CLAUDE.md`의 매핑 표로 관련 `products/`, `defects/`, `customers/` 페이지 갱신/생성
5. `wiki/index.md`, `wiki/log.md` 갱신
6. `wiki/CLAUDE.md` §6 체크리스트로 자체 검증 — 저장 시 Hook이 자동으로도 검사한다

### Query (질의 응답)
1. `wiki/index.md`를 먼저 읽어 관련 페이지 파악
2. 관련 이슈/제품/결함유형/고객사 페이지를 종합해 답변 (인용 포함)
3. 재사용 가치가 있는 답변(트렌드 분석, 비교표 등)은 `output/`에 파일로 저장하고 `wiki/log.md`에 기록

### Lint (정합성 점검)
- 이슈 페이지 간 모순(같은 이슈에 대해 다른 원인 규명 서술 등)
- inbound 링크 없는 고아 페이지
- 원인이 밝혀졌는데 관련 결함유형 페이지에 반영 안 된 경우
- 동일 고객사·동일 결함유형이 반복되는데 별도 페이지/리스크 격상이 없는 경우

## 하네스 (약한 모델 실행 지원)

| 구성요소 | 위치 | 역할 |
|---|---|---|
| Skill | `.claude/skills/ingest-quality-issue/SKILL.md` | `/ingest-quality-issue <이슈ID>` — ingest 절차를 기계적 단계로 강제 |
| Tool | `tools/extract_attachment.py` | PDF/PPTX 첨부파일을 텍스트로 미리 추출 (바이너리 직접 파싱 부담 제거) |
| Hook | `.claude/settings.json` (PostToolUse) | `wiki/issues/*.md` 저장 직후 체크리스트 자동 검증, 누락 시 모델에게 피드백 |

## 파일 명명 규칙

- 이슈 ID: `YYMMDD-NNNN` (접수일 + 그날 안에서의 일련번호 4자리, 날짜별로 0001부터 리셋). 예: `260512-0001`
- 원본 첨부 경로: `raw/<사업부>_<문서종류>/attachments/<공장>/<제품>/<이슈ID>/<N>D/` (N=1~8, 실제로 발행된 단계만 폴더 존재)
- 위키 이슈 페이지: `wiki/issues/<이슈ID>.md`
