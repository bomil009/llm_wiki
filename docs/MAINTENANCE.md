# LLM Wiki 유지보수 가이드

이 문서는 raw 데이터 변경, 8D 프로세스 수정, 기타 스키마 변경 시 어떤 파일들을 수정해야 하는지 정리합니다.

---

## 1. 마스터 리스트(xlsx) 컬럼 변경

**변경 대상이 되는 경우:**
- 새로운 컬럼 추가 (예: 심각도, 우선순위, 담당자 연락처)
- 기존 컬럼 삭제
- 컬럼 순서 변경
- 컬럼명 변경

**수정해야 할 파일:**

1. **raw/CLAUDE.md**
   - §"마스터 리스트(xlsx) 컬럼" — 컬럼 목록 업데이트
   - 예시/설명이 있다면 함께 갱신

2. **wiki/CLAUDE.md**
   - §5 (Ingest 절차) "1단계 — 마스터 리스트에서 행 확인" — 마스터 리스트 컬럼 설명 업데이트
   - §4 (Few-shot 예시) — 입력 1의 마스터 리스트 행이 실제로는 쓰이지 않으니 필요시만 갱신

3. **.claude/skills/ingest-quality-issue/SKILL.md**
   - "1단계 — 마스터 리스트에서 행 확인" — 컬럼 설명 업데이트

4. **tools/lint_issue_page.py**
   - xlsx 컬럼을 읽는 코드가 없으므로 수정 불필요

---

## 2. 제품(Product) 매핑 변경

**변경 대상이 되는 경우:**
- 신규 제품 추가
- 제품명 변경
- 제품 slug 변경 (예: `af-200` → `airfryer-200`)
- 제품 분류 체계 변경

**수정해야 할 파일:**

1. **wiki/CLAUDE.md**
   - §2-1 "제품 매핑" 표 — 신규/변경 제품 행 추가 또는 수정
   - 예: 새 제품 추가 시 테이블에 행 추가
   
   ```markdown
   | 제품명(리스트 원문) | product slug | 페이지 |
   |---|---|---|
   | 새제품 | `new-product` | wiki/products/new-product.md |
   ```

2. **.claude/skills/ingest-quality-issue/SKILL.md**
   - 예시에서 제품 매핑을 설명하는 부분 (필요시만)

3. **기존 이슈 페이지들 (wiki/issues/*.md)**
   - slug이 변경된 경우만: frontmatter `related`와 본문의 링크 수정
   - 예: `[af-200]` → `[airfryer-200]`

---

## 3. 결함유형(Defect) 매핑 변경

**변경 대상이 되는 경우:**
- 신규 결함유형 카테고리 추가
- 기존 카테고리의 키워드 변경
- 매핑 규칙 조정

**수정해야 할 파일:**

1. **wiki/CLAUDE.md**
   - §2-2 "결함유형 → defect 매핑" 표 — 신규/변경 행 추가
   - **매우 중요:** 여기의 키워드는 원인 규명 시 ingest 절차에서 직접 참조됨
   
   ```markdown
   | 불만유형에 포함된 키워드 | defect slug | 페이지 |
   |---|---|---|
   | 새로운키워드 | `new-defect-type` | wiki/defects/new-defect-type.md |
   ```

2. **기존 이슈 페이지들 (wiki/issues/*.md)**
   - slug이 변경된 경우만: frontmatter `related`와 본문의 "패턴 메모" 링크 수정

---

## 4. 고객사(Customer) 매핑 변경

**변경 대상이 되는 경우:**
- 신규 고객사 추가
- 고객사명 변경
- 고객사 slug 변경

**수정해야 할 파일:**

1. **wiki/CLAUDE.md**
   - §2-3 "고객사 매핑" 표 — 신규/변경 고객사 행 추가
   
   ```markdown
   | 고객사(리스트 원문) | customer slug | 페이지 |
   |---|---|---|
   | 새고객사 | `new-customer` | wiki/customers/new-customer.md |
   ```

2. **.claude/skills/ingest-quality-issue/SKILL.md**
   - 9단계 설명에서 고객사 처리 부분 (필요시만)

3. **기존 이슈 페이지들 (wiki/issues/*.md)**
   - slug이 변경된 경우만: frontmatter `related`와 본문의 고객사 링크 수정

---

## 5. 8D 프로세스 단계명 변경

**변경 대상이 되는 경우:**
- 단계명 변경 (예: "팀 구성" → "팀 조직")
- 단계 추가/삭제 (예: 9D로 확장)
- 단계 순서 변경
- 단계별 판별 기준 변경

**수정해야 할 파일:**

1. **raw/CLAUDE.md**
   - "8D 프로세스 — 8단계 정의" 표 — 모든 단계 정의 업데이트
   - 예: 단계명 변경 시 "단계명" 컬럼 수정
   - 예: 판별 기준 변경 시 "판별 기준" 컬럼 수정

2. **wiki/CLAUDE.md**
   - §1-1 "issue 페이지 템플릿" — 8단계 섹션 목록 업데이트
   - §4 "Few-shot 예시" — issue 페이지 예시의 모든 섹션 헤딩 갱신
   - **중요:** 이곳의 템플릿은 모델이 직접 참고하는 규범

3. **.claude/skills/ingest-quality-issue/SKILL.md**
   - "4단계 — 포맷 판별" — 단계명 라벨 설명 업데이트
   - "5단계 — 발행단계 병합" — 단계 정의 참조 업데이트

4. **tools/lint_issue_page.py**
   - 현재는 단계 섹션 존재 여부를 lint하지 않으므로 수정 불필요
   - (향후 lint 강화 시: 모든 필수 섹션 존재 여부 확인 로직 추가 필요)

5. **모든 기존 이슈 페이지 (wiki/issues/*.md)**
   - 각 이슈 페이지의 모든 섹션 헤딩 수정
   - 예: `## 팀 구성` → `## 팀 조직`
   - **주의:** 모든 이슈 페이지를 일괄 갱신해야 함 (부분 수정은 불일치 야기)

6. **모든 제품/결함유형/고객사 페이지**
   - 이슈 페이지 링크 기술적 변경은 없음 (내용 참조만 하므로)
   - 다만 원인/패턴 설명이 변경된 단계 기준으로 갱신되어야 할 수 있음

---

## 6. 이슈 상태(Status) 값 추가/변경

**변경 대상이 되는 경우:**
- 새로운 상태값 추가 (예: "보류", "취소")
- 기존 상태값 삭제
- 상태값의 한국어→영어 매핑 변경

**수정해야 할 파일:**

1. **wiki/CLAUDE.md**
   - §2-4 "상태(status) 매핑" 표 — 신규/변경 매핑 행 추가
   - 예: 새 한국어 상태 추가 시
   
   ```markdown
   | 마스터 리스트 `상태` 원문 | wiki `status` |
   |---|---|
   | 새상태 | `new-status` |
   ```
   - §3 "프런트매터 필드 규칙" — status enum 값 업데이트

2. **.claude/skills/ingest-quality-issue/SKILL.md**
   - "6단계 — issue 페이지 작성" — status 매핑표 참조 명시 (이미 있음)

3. **기존 이슈 페이지들 (wiki/issues/*.md)**
   - 마스터 리스트의 상태값이 변경되었을 경우, 각 이슈 페이지 frontmatter의 `status` 값 갱신

---

## 7. 첨부파일 경로 구조 변경

**변경 대상이 되는 경우:**
- 사업부/문서종류 폴더명 변경
- 공장명 표기 변경
- 제품명 표기 변경
- N=1~8D 폴더 명명 규칙 변경

**수정해야 할 파일:**

1. **raw/CLAUDE.md**
   - "디렉토리 구조" — 전체 경로 구조 업데이트
   
   ```
   raw/
     <사업부>_<문서종류>/              예: 새사업부_새문서종류
       list/
       attachments/
         <공장>/
           <제품>/
   ```

2. **.claude/skills/ingest-quality-issue/SKILL.md**
   - "1단계 — 마스터 리스트에서 행 확인" — 파일 경로 예시 갱신
   - "2단계 — 첨부파일 존재 확인" — 경로 예시 갱신
   - "3단계 — 첨부파일 텍스트 추출" — 명령어 예시 갱신

3. **tools/extract_attachment.py**
   - `.pdf`, `.pptx` 이외의 포맷 추가 시: 함수 추가
   - 예: `.docx` 추가 시 `extract_docx()` 함수 추가 및 `main()`에서 처리

---

## 8. 새로운 사업부/문서종류 추가

**변경 대상이 되는 경우:**
- 새로운 사업부에서 품질 이슈 들어옴 (예: "반도체사업부_품질이슈리포트")
- 같은 사업부에서 다른 종류의 문서 추가 (예: "안전사건리포트")

**수정해야 할 파일:**

1. **raw/CLAUDE.md**
   - "디렉토리 구조" — 새 사업부 폴더명 문서화
   - 필요시 "Ingest 시 반드시 지킬 것" 섹션 갱신

2. **.claude/skills/ingest-quality-issue/SKILL.md**
   - "1단계 — 마스터 리스트에서 행 확인" — 파일 경로 예시 추가
   - 스킬 이름이 여전히 "ingest-quality-issue"라면, 설명에 명시 추가 ("현재 가전사업부만 지원")

3. **wiki/CLAUDE.md**
   - 필요시 새 사업부의 고객사/제품/결함유형이 다르면 §2-1/2-2/2-3 표 갱신

---

## 9. 기존 이슈 내용 갱신 (8D 진행 후)

**변경 대상이 되는 경우:**
- 진행중이던 이슈가 8D를 완료 (예: 260528-0001, 260622-0001)
- 새로운 첨부파일 발행 (예: 3D → 5D → 8D 단계적 발행)
- 상태 변경

**수정해야 할 파일:**

1. **해당 이슈 페이지 (wiki/issues/<이슈ID>.md)**
   - frontmatter `status` 갱신 (진행중 → 종료)
   - `updated` 날짜 갱신
   - `source` 배열에 새 첨부파일 경로 추가
   - 각 8단계 섹션 내용 업데이트 (새 첨부파일 기준으로 병합)

2. **관련 제품 페이지 (wiki/products/<slug>.md)**
   - 이슈의 상태가 변경되었으면 표의 "상태" 컬럼 갱신
   - 필요시 "관찰" 섹션 갱신

3. **관련 결함유형 페이지 (wiki/defects/<slug>.md)**
   - 이슈의 상태가 변경되었으면 표의 "상태" 컬럼 갱신
   - 필요시 "패턴 서술" 갱신

4. **관련 고객사 페이지 (wiki/customers/<slug>.md)**
   - 모든 고객사 이슈가 완료되면 "관계 리스크 평가"를 "현재 추가 리스크 없음"으로 갱신 가능
   - 해당 이슈의 상태 업데이트

5. **wiki/index.md**
   - Issues 표의 상태 컬럼 갱신
   - 필요시 설명 갱신

6. **wiki/log.md**
   - 갱신 기록 추가
   - 예: `## [YYYY-MM-DD] update | <이슈ID> <변경사항>`

---

## 10. Hook/Lint 로직 변경

**변경 대상이 되는 경우:**
- 새로운 검증 규칙 추가
- 기존 검증 규칙 변경/삭제
- Hook 동작 변경

**수정해야 할 파일:**

1. **.claude/hooks/post_write_lint_issue.sh**
   - lint 명령어 자체 변경 (거의 없음)
   - Hook 조건 변경 (파일 경로 패턴 변경 시)

2. **tools/lint_issue_page.py**
   - REQUIRED_FRONTMATTER_KEYS 배열 — 필수 필드 추가/제거
   - parse_frontmatter() — YAML 파싱 로직 (필요시)
   - main()의 검증 로직 — 새 검증 규칙 추가
   - 예: "8단계 섹션 모두 존재하는가" 검증 추가

3. **.claude/settings.json**
   - Hook 매칭 조건 변경 (거의 없음)
   - Hook 타임아웃 조정

---

## 11. 의존성(Dependencies) 변경

**변경 대상이 되는 경우:**
- 새로운 파일 포맷 지원 (예: `.docx`, `.xlsx` 직접 읽기)
- 기존 라이브러리 버전 업그레이드

**수정해야 할 파일:**

1. **pyproject.toml**
   - `dependencies` 배열에 새 라이브러리 추가
   - 예: `.docx` 지원 시 `python-docx` 추가

2. **tools/extract_attachment.py**
   - 새 포맷용 `extract_format()` 함수 추가
   - `main()`에서 조건문 추가

3. **uv.lock**
   - `uv lock` 명령어로 자동 재생성 (수동 수정 금지)

---

## 12. 체크리스트 (각 변경마다 확인)

- [ ] 변경 사항을 명확히 정의했는가?
- [ ] 영향받는 모든 파일을 확인했는가? (위 목록 참고)
- [ ] raw/CLAUDE.md 또는 wiki/CLAUDE.md 수정 시, 여러 곳의 설명이 일관성 있게 변경되었는가?
- [ ] ingest 스킬의 절차 설명도 함께 갱신했는가?
- [ ] 기존 이슈 페이지들을 모두 갱신했는가? (부분 갱신은 불일치 야기)
- [ ] Hook/lint 로직이 새 규칙을 적용하는가?
- [ ] git status로 실수로 deleted 파일이 없는지 확인했는가?
- [ ] 크로스 링크(wiki/index.md, product→defect 등)가 깨지지 않았는가?

---

## 13. 빠른 참고: 파일별 수정 체크리스트

| 파일 | 언제 수정하는가 | 우선순위 |
|---|---|---|
| raw/CLAUDE.md | xlsx 컬럼 변경, 경로 구조 변경, 8D 정의 변경 | 🔴 높음 |
| wiki/CLAUDE.md | 제품/결함/고객사 매핑, 8D 정의, 상태 매핑 | 🔴 높음 |
| .claude/skills/ingest-quality-issue/SKILL.md | 스키마/절차 변경 | 🟠 중간 |
| wiki/issues/*.md | 이슈 내용 갱신, 8D 완료 | 🟠 중간 |
| wiki/products/*.md | 제품 정보/이슈 상태 갱신 | 🟡 낮음 |
| wiki/defects/*.md | 결함유형 패턴 갱신 | 🟡 낮음 |
| wiki/customers/*.md | 고객사 리스크 평가 갱신 | 🟡 낮음 |
| wiki/index.md | 카탈로그 동기화 | 🔴 높음 |
| tools/lint_issue_page.py | 검증 규칙 추가 | 🟠 중간 |
| pyproject.toml | 새 포맷/라이브러리 | 🟡 낮음 |

---

**마지막 팁:** 변경 후 git diff로 전체 변경사항을 한 번에 검토하면 실수를 줄일 수 있습니다.
