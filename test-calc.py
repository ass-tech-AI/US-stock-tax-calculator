#!/usr/bin/env python3
"""
미국주식 양도소득세 계산기 — 계산 로직 검증 스크립트
index.html 안의 실제 JS 함수(calcTax, calcRow, num, group)를 추출해
quickjs 로 실행하고, 독립적으로 계산한 기대값과 비교한다.

실행:  python3 test-calc.py
필요:  pip install quickjs
"""
import re
import sys
import pathlib

try:
    import quickjs
except ImportError:
    sys.exit("quickjs 가 필요합니다:  pip install quickjs")

HTML = pathlib.Path(__file__).with_name("index.html").read_text(encoding="utf-8")


# ---------- index.html 에서 JS 추출 ----------
scripts = re.findall(r"<script>(.*?)</script>", HTML, re.S)
if not scripts:
    sys.exit("인라인 <script> 를 찾지 못했습니다")
SRC = max(scripts, key=len)          # 계산기가 든 본문 스크립트


def grab_function(src: str, name: str) -> str:
    """중괄호 균형을 맞춰 function 선언 하나를 통째로 잘라낸다."""
    m = re.search(r"(?:function\s+%s\s*\()" % re.escape(name), src)
    if not m:
        sys.exit("함수를 찾지 못했습니다: " + name)
    start = m.start()
    i = src.index("{", m.end() - 1)
    depth = 0
    while i < len(src):
        c = src[i]
        if c == "{":
            depth += 1
        elif c == "}":
            depth -= 1
            if depth == 0:
                return src[start:i + 1]
        i += 1
    sys.exit("중괄호 균형 실패: " + name)


CORE = "\n\n".join(
    grab_function(SRC, n) for n in ("num", "calcTax", "calcRow")
)
CONST = "var EXEMPT = 2500000, TAX_RATE = 0.20, LOCAL_RATE = 0.10;"

ctx = quickjs.Context()
ctx.eval(CONST + "\n" + CORE + """
var __out = {
  calcTax: calcTax,
  calcRow: calcRow,
  num: num
};
""")


# ---------- JS 문법 전체 검사 (실행 없이 컴파일) ----------
try:
    ctx.eval("new Function(%s);" % repr(SRC).replace("'", '"', 0))
    print("✓ 전체 스크립트 문법 검사 통과 (%d bytes)" % len(SRC))
except Exception as e:                                    # pragma: no cover
    print("✗ 문법 오류:", e)
    sys.exit(1)


# ---------- 테스트 ----------
fails = []
checks = 0


def check(label, got, want):
    global checks
    checks += 1
    ok = got == want
    if not ok:
        fails.append((label, got, want))
    print(("  ✓ " if ok else "  ✗ ") + label + f"  →  {got}" + ("" if ok else f"  (기대 {want})"))


def tax(net):
    r = ctx.eval(f"JSON.stringify(calcTax({net}))")
    import json
    return json.loads(r)


print("\n[1] 기본공제 경계")
check("순이익 100만원 → 세금 0", tax(1_000_000)["total"], 0)
check("순이익 200만원 → 세금 0", tax(2_000_000)["total"], 0)
check("순이익 250만원 → 과세표준 0", tax(2_500_000)["taxable"], 0)
check("순이익 250만원 → 세금 0", tax(2_500_000)["total"], 0)
check("순이익 251만원 → 과세표준 1만원", tax(2_510_000)["taxable"], 10_000)
check("순이익 251만원 → 2,200원", tax(2_510_000)["total"], 2_200)

print("\n[2] 일반 구간 (20% + 2%)")
check("순이익 500만 → 550,000원", tax(5_000_000)["total"], 550_000)
check("순이익 1,000만 → 1,650,000원", tax(10_000_000)["total"], 1_650_000)
check("순이익 3,000만 → 6,050,000원", tax(30_000_000)["total"], 6_050_000)
check("순이익 5,000만 → 10,450,000원", tax(50_000_000)["total"], 10_450_000)
check("순이익 1억 → 21,450,000원", tax(100_000_000)["total"], 21_450_000)
check("1억: 양도소득세 19,500,000", tax(100_000_000)["incomeTax"], 19_500_000)
check("1억: 지방소득세 1,950,000", tax(100_000_000)["localTax"], 1_950_000)

print("\n[3] 손실 / 0원")
check("순손실 500만 → 세금 0", tax(-5_000_000)["total"], 0)
check("순손실 500만 → 과세표준 0", tax(-5_000_000)["taxable"], 0)
check("0원 → 세금 0", tax(0)["total"], 0)

print("\n[4] 종목별 계산 (환율·수수료 반영)")


def row(**kw):
    import json
    body = {
        "buyPrice": "0", "sellPrice": "0", "qty": "0",
        "buyFx": "", "sellFx": "", "fee": "0", "feeCur": "KRW",
    }
    body.update(kw)
    return json.loads(ctx.eval(f"JSON.stringify(calcRow({json.dumps(body)}, 1400))"))


a = row(buyPrice="100", sellPrice="150", qty="100", buyFx="1300", sellFx="1350", fee="50000")
check("A: 매수원화 13,000,000", a["buyKrw"], 13_000_000)
check("A: 매도원화 20,250,000", a["sellKrw"], 20_250_000)
check("A: 손익 7,200,000", a["pnl"], 7_200_000)

b = row(buyPrice="200", sellPrice="150", qty="50", buyFx="1320", sellFx="1380", fee="30000")
check("B: 매수원화 13,200,000", b["buyKrw"], 13_200_000)
check("B: 매도원화 10,350,000", b["sellKrw"], 10_350_000)
check("B: 손익 -2,880,000", b["pnl"], -2_880_000)

combined = a["pnl"] + b["pnl"]
check("손익통산 합계 4,320,000", combined, 4_320_000)
check("통산 후 세금 400,400", tax(combined)["total"], 400_400)

print("\n[5] 환율 기본값 · 달러 수수료")
c = row(buyPrice="180", sellPrice="230", qty="10", buyFx="", sellFx="")   # 기본환율 1400
check("환율 생략 시 기본 1400 적용", c["buyKrw"], 180 * 10 * 1400)
d = row(buyPrice="10", sellPrice="20", qty="1", buyFx="1300", sellFx="1400",
        fee="10", feeCur="USD")
check("$ 수수료 10 → 매도환율로 14,000원", d["feeKrw"], 14_000)
check("$ 수수료 반영 손익", d["pnl"], (20 * 1400) - (10 * 1300) - 14_000)

print("\n[5-1] 미완성 행은 합계에서 제외")
check("매도단가 미입력 → 무효", row(buyPrice="100", sellPrice="", qty="10")["valid"], False)
check("매수단가 미입력 → 무효", row(buyPrice="", sellPrice="120", qty="10")["valid"], False)
check("수량 미입력 → 무효", row(buyPrice="100", sellPrice="120", qty="")["valid"], False)
check("모두 입력 → 유효", row(buyPrice="100", sellPrice="120", qty="1")["valid"], True)
z = row(buyPrice="50", sellPrice="0.01", qty="100", buyFx="1300", sellFx="1300")
check("상장폐지(0.01$) 손실 처리", z["pnl"], 1300 - 5000 * 1300)

print("\n[6] 입력 파싱 (콤마·기호·공백)")
for raw, want in [("1,400", 1400), (" 2,500,000 ", 2500000), ("1,350.5", 1350.5),
                  ("", 0), ("abc", 0), ("-3,000,000", -3000000), ("$1,200", 1200)]:
    got = ctx.eval(f"num({raw!r})".replace("'", '"'))
    check(f'num({raw!r})', got, want)

print("\n[7] 소수점 반올림 (원 단위)")
e = row(buyPrice="10.5", sellPrice="11.25", qty="3", buyFx="1333.5", sellFx="1333.5")
check("소수 금액 반올림 처리", (e["buyKrw"], e["sellKrw"]),
      (round(10.5 * 3 * 1333.5), round(11.25 * 3 * 1333.5)))

print("\n" + "=" * 56)
if fails:
    print(f"실패 {len(fails)} / 총 {checks}건")
    for label, got, want in fails:
        print(f" - {label}: got {got}, want {want}")
    sys.exit(1)
print(f"전체 {checks}건 통과 — 계산 로직 이상 없음")
