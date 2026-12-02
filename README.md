# 한국어 스킬 작성 양식 규정집
`Claude Code`에서 `skill-creator`로 스킬을 만들거나 개정할 때 한국어 규정·업무 매뉴얼 형식으로 작성하도록 기준을 제공하는 보조 스킬입니다.

- 목적: 에이전트가 규정을 읽고 동일한 기준으로 업무를 수행할 수 있도록 합니다.
- 적용 대상: `SKILL.md`, `description`, `references/` 문서.
- 적용 범위: 문서 양식과 문장에 적용하며 스킬의 업무 내용과 산출물 형식은 변경하지 않습니다.

## 1. 주요 기능
| 항목 | 제공하는 기준 |
|---|---|
| 문서 구조 | 머리말·역할 정의·서문·필수 및 선택 섹션 |
| 문체 | 개조식(Terse form) 종결·호칭·금지 사항·마침표 |
| 영어 병기 | 핵심 개념어와 약어의 최초 1회 병기·식별자 원문 유지 |
| 제목과 줄바꿈 | 제목 계층·섹션 번호·빈 줄·하위 항목 배치 |
| 서식 | 불릿·번호 목록·표·인용·코드 블록의 사용 기준 |
| 문장과 단어 | 한 문장에 한 지시·조건 우선 배치·용어 통일·모호어 제한 |
| 참고 문서 | 본문과 `references/`의 분리 기준 |
| 검증 | 점검 스크립트와 점검표를 통한 규정 준수 확인 |

- 세부 규정: [스킬 작성 양식 규정집](skill-creator-format/SKILL.md)을 따릅니다.

## 2. 적용 대상과 호출
- 스킬을 새로 만들거나 기존 스킬을 개정할 때 `skill-creator`와 함께 사용합니다.
- `SKILL.md`, 스킬 본문, `description`, 스킬 템플릿의 작성·수정·점검 요청을 호출 대상으로 삼습니다.
- `skill-creator`는 의도 파악·시험·평가·반복·패키징 절차를 맡습니다.
- `skill-creator-format`은 문서 구조·양식·문장 기준과 형식 점검을 맡습니다.
- 규칙 우선순위: 사용자 직접 지시 → 프로젝트 `CLAUDE.md` → 이 스킬 순으로 적용합니다.

## 3. 설치와 사용
### 설치
1. 저장소를 내려받습니다.

```bash
git clone https://github.com/AdmiralGond/skill-creator-format-korean-manual.git
```

2. `skill-creator-format/` 폴더 전체를 사용 환경의 스킬 설치 위치에 배치합니다.
3. 사용 환경에서 `skill-creator`와 `skill-creator-format`을 사용할 수 있는지 확인합니다.

- 설치 위치와 등록 방법은 사용하는 에이전트의 스킬 지원 방식에 따릅니다.

### 사용 예시
> `skill-creator`와 `skill-creator-format`을 함께 사용해 새 스킬을 작성해 주세요.

### 작업 절차
1. `skill-creator`의 의도 파악 단계에서 스킬이 할 일, 호출 상황, 출력 형식을 받습니다.
2. 작성 전 메모에 독자, 목적, 뺄 것, 쓸 용어를 한 줄씩 적습니다.
3. 스킬 이름과 `description`을 정합니다.
4. 스킬 본문 템플릿으로 역할 정의와 본문을 작성합니다.
5. 템플릿과 일부 상황에서만 읽는 세부 내용을 `references/`로 분리합니다.
6. 점검 스크립트의 오류가 0건이 될 때까지 고칩니다.
7. 규정집의 점검표와 본문을 대조합니다.
8. `skill-creator`의 시험·평가 단계로 넘깁니다.

## 4. 작성 기준
| 구분 | 기준 |
|---|---|
| 기본 종결 | `-함`·`-임`·`-않음`으로 통일 |
| 역할 정의 첫 문장 | "너는 …다"로 작성 |
| 제목 | H1 1개·연속 번호가 붙은 H2·번호 없는 H3 |
| 표 | 비교 대상 3개 이상·속성 2개 이상·7열 이내 |
| 문장 | 한 문장에 한 지시·조건은 명령 앞에 배치 |
| 문장 길이 | 절차 20어절·설명 25어절 이내를 시험 기준으로 사용 |
| 용어 | 한 개념에 한 용어 사용·모호어를 확인 가능한 기준으로 대체 |
| 본문 길이 | 500줄 이내 권고·초과 전에 참고 문서 분리 검토 |

- 어절 수 기준은 한국어에서 검증하지 않은 시험 값이며 독자 시험을 우선합니다.
- 세부 규정과 예외는 [SKILL.md](skill-creator-format/SKILL.md)에서 확인합니다.

## 5. 폴더 구조
```text
skill-creator-format-korean-manual/
├── README.md
└── skill-creator-format/
    ├── SKILL.md
    ├── references/
    │   ├── skill-template.md
    │   └── reference-file-template.md
    └── scripts/
        └── check_format.py
```

| 파일 | 용도 |
|---|---|
| [SKILL.md](skill-creator-format/SKILL.md) | 스킬 문서 작성 규정 |
| [skill-template.md](skill-creator-format/references/skill-template.md) | 스킬 본문 작성 템플릿 |
| [reference-file-template.md](skill-creator-format/references/reference-file-template.md) | 참고 문서 작성 템플릿 |
| [check_format.py](skill-creator-format/scripts/check_format.py) | 기계로 확인할 수 있는 형식 규정 점검 |

## 6. 형식 점검
- 실행 환경: Python.
- 저장소 최상위 폴더에서 다음 명령으로 이 스킬의 형식을 점검합니다.

```bash
python -I skill-creator-format/scripts/check_format.py skill-creator-format
```

- 다른 스킬을 점검하려면 마지막 인자를 대상 스킬 폴더 경로로 바꿉니다.
- 점검 결과는 오류(E)와 경고(W)로 구분합니다.
- 오류가 1건 이상이면 종료 코드 `1`을 반환합니다.
- 오류가 0건이면 규정집의 점검표로 자동 점검이 다루지 못하는 항목을 확인합니다.
- 문장 분리와 모호어 탐지는 규칙 기반이므로 오탐이 발생할 수 있습니다.

## 7. 문의와 유지관리
- 저장소 관리자: [AdmiralGond](https://github.com/AdmiralGond).
- 규정 오류나 개선 제안은 [Issues](https://github.com/AdmiralGond/skill-creator-format-korean-manual/issues)에 남겨 주세요.
