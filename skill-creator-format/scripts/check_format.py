"""스킬 폴더의 형식을 점검함.

사용: python -I scripts/check_format.py <스킬 폴더 | 마크다운 파일>
출력: E(오류)와 W(경고). 오류가 하나라도 있으면 종료 코드 1.
범위: SKILL.md 규정집이 정한 형식 중 기계로 확인할 수 있는 것.
한계: 문장 분리와 모호어 탐지는 규칙 기반이라 오탐이 있을 수 있음.
"""
import pathlib
import re
import sys

LABELS = ("응답 언어", "규칙 우선순위", "적용 대상")
REQUIRED = ("역할 정의", "원칙", "절차", "검증", "보고 형식")
OPTIONAL = ("전제와 환경", "세부 규칙", "판단과 소통", "금지 사항", "산출물 형식")
LOW_ROLE = ("보조자", "도우미", "어시스턴트", "돕는")
RULE_SECTIONS = ("원칙", "금지 사항")
NON_EXEC = re.compile(r"출처|참고 문헌|개정 이력|미확정|https?://|사내|당사|자사|우리 회사")
NON_EXEC_OK = re.compile(r"넣지 않|쓰지 않|이 없음")
VAGUE = re.compile(r"(?<![가-힣])(등|기타|필요시|적절히)(?![가-힣])")
LATIN = re.compile(r"[A-Za-z]{2,}")
BULLET = re.compile(r"^(\s*)(?:- \[[ x]\] |- |\d+\. )(.*)$")
SEPARATOR = re.compile(r"^\|?\s*:?-+:?\s*(\|\s*:?-+:?\s*)*\|?\s*$")


def strip_code(s):
    return re.sub(r"`[^`]*`", "X", s)


def strip_quotes(s):
    return re.sub(r"\"[^\"]*\"", "Q", s)


def sentences(s):
    s = strip_quotes(strip_code(s)).strip()
    return [x for x in re.split(r"(?<=[.])\s+", s) if x]


def cells(row):
    return [c.strip() for c in row.strip().strip("|").split("|")]


def classify(lines, start):
    kinds = {}
    fence = None
    for i in range(start, len(lines)):
        m = re.match(r"^(`{3,})", lines[i])
        if fence is None:
            if m:
                fence = len(m.group(1))
                kinds[i] = "open"
            else:
                kinds[i] = "text"
        elif m and len(m.group(1)) >= fence and lines[i].strip("`") == "":
            fence = None
            kinds[i] = "close"
        else:
            kinds[i] = "code"
    return kinds


def check_file(path, mode, folder, out):
    rel = path.name if mode == "skill" else f"references/{path.name}"

    def err(n, m):
        out.append(("E", rel, n, m))

    def warn(n, m):
        out.append(("W", rel, n, m))

    text = path.read_bytes().decode("utf-8")
    if "\r" in text:
        err(0, "줄바꿈이 CRLF임(LF만 허용)")
    if not text.endswith("\n") or text.endswith("\n\n"):
        err(0, "파일 끝에는 빈 줄 1줄만 둠")
    lines = text.replace("\r\n", "\n").split("\n")
    if lines and lines[-1] == "":
        lines = lines[:-1]

    start = 0
    fm = None
    if lines and lines[0] == "---" and "---" in lines[1:]:
        end = lines.index("---", 1)
        fm = lines[1:end]
        start = end + 1
    kinds = classify(lines, start)

    for i in range(start + 1, len(lines)):
        if lines[i] == "" and lines[i - 1] == "" and kinds[i] == "text" and kinds[i - 1] == "text":
            err(i + 1, "빈 줄이 2줄 이상 이어짐")
    if mode == "template":
        return

    def is_head(i):
        return kinds.get(i) == "text" and lines[i].startswith("#")

    sec_of = {}
    sections = []
    cur = ""
    h1 = 0
    expect = 1
    for i in range(start, len(lines)):
        if is_head(i):
            m = re.match(r"^(#+) (.*)$", lines[i])
            if not m:
                err(i + 1, "제목 형식 오류")
                continue
            lvl, title = len(m.group(1)), m.group(2).strip()
            if lvl == 1:
                h1 += 1
            elif lvl == 2:
                mm = re.match(r"^(\d+)\. (.+)$", title)
                if not mm or int(mm.group(1)) != expect:
                    err(i + 1, f"H2 번호가 이어지지 않음(기대 {expect})")
                if mm:
                    sections.append(mm.group(2).strip())
                    cur = mm.group(2).strip()
                expect += 1
            elif lvl == 3 and re.match(r"^\d+\.", title):
                err(i + 1, "H3에는 번호를 붙이지 않음")
            elif lvl >= 4:
                err(i + 1, "H4 이하는 쓰지 않음")
            if LATIN.search(strip_code(title)):
                err(i + 1, "소제목에 영어가 있음")
            if i > start and lines[i - 1] != "" and not lines[i - 1].startswith("#"):
                err(i + 1, "제목 앞에 빈 줄이 없음")
            if i + 1 < len(lines) and lines[i + 1] == "":
                j = i + 1
                while j < len(lines) and lines[j] == "":
                    j += 1
                if j < len(lines) and not lines[j].startswith("#"):
                    err(i + 1, "제목 바로 아래에 빈 줄이 있음")
        sec_of[i] = cur
    if h1 != 1:
        err(0, f"문서 제목(H1)은 1개여야 함(현재 {h1}개)")

    role_prose = set()
    if mode == "skill":
        if fm is None:
            err(0, "머리말(frontmatter)이 없음")
        else:
            for line in fm:
                if not re.match(r"^[a-z-]+: \S", line):
                    err(0, f"머리말 줄 형식 오류(여러 줄 값 금지): {line[:40]}")
            name = re.search(r"^name: (.+)$", "\n".join(fm), re.M)
            desc = re.search(r"^description: (.+)$", "\n".join(fm), re.M)
            if not name:
                err(0, "머리말에 name이 없음")
            elif name.group(1).strip() != folder:
                err(0, f"name({name.group(1).strip()})이 폴더 이름({folder})과 다름")
            if not desc:
                err(0, "머리말에 description이 없음")
            elif name and name.group(1).strip().startswith("skill-creator-") and "skill-creator" not in desc.group(1):
                err(0, "보조 스킬의 description에 skill-creator가 직접 적혀 있지 않음")

        p = start
        while p < len(lines) and lines[p] == "":
            p += 1
        lead = p
        para = []
        q = p
        while q < len(lines) and kinds[q] == "text" and lines[q] != "" and not BULLET.match(lines[q]) and not lines[q].startswith(("#", ">")):
            para.append(lines[q])
            role_prose.add(q)
            q += 1
        sents = sentences(" ".join(para))
        if not sents:
            err(lead + 1, "본문 첫 줄이 역할 정의의 첫 문단이 아님(역할 정의가 맨 위)")
        else:
            if not sents[0].startswith("너는") or not sents[0].endswith("다."):
                err(lead + 1, '역할 정의 첫 문장은 "너는 …다."로 써야 함')
            if "시니어" not in sents[0]:
                warn(lead + 1, "역할 정의 첫 문장에 시니어 직무 표현이 없음")
            if len(sents) > 3:
                err(lead + 1, "역할 정의 첫 문단은 3문장 이내")
            for s2 in sents[1:]:
                if s2.endswith("다."):
                    err(lead + 1, "첫 문장 이후에는 -다 종결을 쓰지 않음")
        first_head = next((i for i in range(start, len(lines)) if is_head(i)), len(lines))
        qs = next((i for i in range(q, len(lines)) if kinds[i] == "text" and lines[i].startswith(">")), None)
        quote = []
        if qs is not None:
            p = qs
            while p < len(lines) and lines[p].startswith(">"):
                quote.append(lines[p])
                p += 1
            if qs > first_head:
                err(qs + 1, "서문이 역할 첫 문단 뒤, 제목 앞에 없음")
        joined = "\n".join(quote)
        pos = [joined.find(f"**{lb}**") for lb in LABELS]
        if not quote or -1 in pos or pos != sorted(pos):
            err(start + 1, "서문에 라벨 3개(응답 언어, 규칙 우선순위, 적용 대상)가 이 순서로 없음")
        for t in REQUIRED:
            if t not in sections:
                err(0, f"필수 섹션이 없음: {t}")
        target = next((q for q in quote if "**적용 대상**" in q), "")
        for t in OPTIONAL:
            if t not in sections and t not in target:
                err(0, f"생략한 선택 섹션이 서문의 적용 대상에 없음: {t}")

        rs = next((i for i in range(start, len(lines)) if is_head(i) and "역할 정의" in lines[i]), None)
        if sections and sections[0] != "역할 정의":
            err(0, "첫 섹션이 역할 정의가 아님")
        block = "\n".join(para)
        if rs is not None:
            end_r = next((i for i in range(rs + 1, len(lines)) if lines[i].startswith("## ")), len(lines))
            block += "\n" + "\n".join(lines[rs:end_r])
        for w in LOW_ROLE:
            if w in block:
                err(lead + 1, f"역할 정의에 역할을 낮추는 표현이 있음: {w}")
    else:
        if not any("사용 시점" in ln for ln in lines[start:start + 8]):
            err(start + 1, "참고 문서 앞부분에 사용 시점 한 줄이 없음")

    for i in range(start, len(lines)):
        k = kinds[i]
        line = lines[i]
        n = i + 1
        if k == "open" and i > start and lines[i - 1] != "" and not lines[i - 1].startswith("#"):
            err(n, "코드 블록 앞에 빈 줄이 없음")
        if k == "close" and i + 1 < len(lines) and lines[i + 1] != "":
            err(n + 1, "코드 블록 뒤에 빈 줄이 없음")
        if k != "text":
            continue
        plain = strip_quotes(strip_code(line))
        if line and not line.startswith("#") or line.startswith("#"):
            for found in dict.fromkeys(VAGUE.findall(plain)):
                err(n, f"모호어: {found}")
        if NON_EXEC.search(line) and not NON_EXEC_OK.search(line):
            warn(n, "출처·참고 문헌·개정 이력·미확정·URL·소속 표현이 본문에 있음")
        if re.search(r"\[[가-힣][^\]]*\]", strip_code(line)) and not line.startswith(">"):
            warn(n, "남은 빈칸 표시가 있음")
        if line == "" or line.startswith("#") or line.startswith(">") or line.strip() == "---":
            continue
        if line.lstrip().startswith("|"):
            continue
        mm = BULLET.match(line)
        s = sec_of.get(i, "")
        if mm:
            body = mm.group(2).strip()
            ok_end = bool(re.search(r"https?://\S+$", body)) or body.endswith(".")
            if not ok_end:
                err(n, "항목 끝에 마침표가 없음")
            sents = sentences(body)
            limit = 2 if any(r in s for r in RULE_SECTIONS) else 1
            if len(sents) > limit:
                err(n, f"항목이 {len(sents)}문장임(허용 {limit})")
            for st in sents:
                if st.endswith("다."):
                    err(n, "항목이 -다로 끝남(-함 계열로 통일)")
                words = len(st.split())
                if re.match(r"^\s*\d+\. ", line) and words > 20:
                    warn(n, f"절차 문장이 {words}어절임(기준 20)")
                elif words > 25:
                    warn(n, f"문장이 {words}어절임(기준 25)")
        elif i not in role_prose:
            err(n, "줄글은 역할 정의의 첫 문단에만 씀")

    i = start
    while i < len(lines):
        if kinds[i] == "text" and lines[i].lstrip().startswith("|"):
            j = i
            while j < len(lines) and kinds[j] == "text" and lines[j].lstrip().startswith("|"):
                j += 1
            block = lines[i:j]
            if i > start and lines[i - 1] != "" and not lines[i - 1].startswith("#"):
                err(i + 1, "표 앞에 빈 줄이 없음")
            if j < len(lines) and lines[j] != "":
                err(j + 1, "표 뒤에 빈 줄이 없음")
            header = cells(block[0])
            if len(header) > 7:
                err(i + 1, f"표의 열이 {len(header)}개임(7개 이내)")
            for h in header:
                if LATIN.search(strip_code(h)):
                    err(i + 1, f"표 머리글에 영어가 있음: {h}")
            for k2, row in enumerate(block):
                if SEPARATOR.match(row):
                    continue
                cs = cells(row)
                if len(cs) != len(header):
                    err(i + 1 + k2, "열 수가 머리글과 다름")
                for c in cs:
                    if c == "":
                        err(i + 1 + k2, "빈 셀(해당 없음으로 적음)")
                    c2 = strip_quotes(strip_code(c))
                    if re.search(r"\.\s+\S", c2) or c2.endswith("."):
                        err(i + 1 + k2, f"셀에 마침표 또는 2문장: {c[:30]}")
            i = j
        else:
            i += 1

    if len(lines) > 500:
        warn(0, f"{len(lines)}줄임(500줄 이내 권고)")
    elif len(lines) > 450:
        warn(0, f"{len(lines)}줄임(500줄에 가까움)")


def main():
    if len(sys.argv) != 2:
        print(__doc__)
        return 2
    sys.stdout.reconfigure(encoding="utf-8")
    target = pathlib.Path(sys.argv[1])
    out = []
    if target.is_dir():
        check_file(target / "SKILL.md", "skill", target.name, out)
        for f in sorted((target / "references").glob("*.md")):
            mode = "template" if f.name.endswith("-template.md") else "reference"
            check_file(f, mode, target.name, out)
    else:
        mode = "skill" if target.name == "SKILL.md" else ("template" if target.name.endswith("-template.md") else "reference")
        check_file(target, mode, target.parent.name, out)
    for lvl, rel, n, msg in out:
        print(f"{lvl} {rel}{':' + str(n) if n else ''} {msg}")
    errors = sum(1 for o in out if o[0] == "E")
    warns = sum(1 for o in out if o[0] == "W")
    print(f"오류 {errors}건, 경고 {warns}건")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
