"""K-apt 공동주택 단지 면적 정보(xlsx) → kapt.js

사용법 (저장소 루트에서):
    python tools/build_kapt.py

data/ 안의 K-apt 엑셀(국토교통부_공동주택 단지 면적 정보, K-apt 자료실)을 읽어
지도에 나오는 단지의 실제 세대 수·동 수·관리비부과면적을 뽑습니다.
index.html은 이 값으로 '세대당 면적'을 보정해 추정 세대 수를 계산합니다.
"""
import glob, json, os, warnings
warnings.filterwarnings("ignore")
from openpyxl import load_workbook

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "kapt.js")
# 지도(index.html RECEIVERS)의 단지 이름 ← K-apt 단지코드
TARGETS = {
    "올림픽파크포레온": "A10021122",
    "올림픽선수기자촌": "A13805002",
    "잠실 파크리오": "A13824006",
}
REF = "잠실 파크리오"  # 지도 안에 단지 전체(66동)가 들어 있어 보정 기준으로 씀


def find_file():
    for p in sorted(glob.glob(os.path.join(ROOT, "data", "*.xlsx"))):
        ws = load_workbook(p, read_only=True).active
        ws.reset_dimensions()   # 이 엑셀은 시트 크기 정보가 비어 있어 다시 계산
        for row in ws.iter_rows(min_row=1, max_row=3, values_only=True):
            if row and "단지코드" in row and "세대수" in row:
                return p
    raise SystemExit("data/ 에서 K-apt 엑셀(단지코드·세대수 열)을 찾지 못했습니다.")


def main():
    path = find_file()
    ws = load_workbook(path, read_only=True).active
    ws.reset_dimensions()
    rows = ws.iter_rows(values_only=True)
    header = None
    for r in rows:
        if r and "단지코드" in r:
            header = list(r); break
    ix = {k: header.index(k) for k in ("단지코드", "단지명", "동수", "관리비부과면적", "세대수")}
    agg = {}
    for r in rows:
        code = r[ix["단지코드"]]
        if code not in TARGETS.values():
            continue
        a = agg.setdefault(code, {"name": r[ix["단지명"]], "dong": int(r[ix["동수"]] or 0),
                                  "area": float(r[ix["관리비부과면적"]] or 0), "hh": 0})
        a["hh"] += int(r[ix["세대수"]] or 0)   # 면적 유형별 행을 합침
    out = {"src": os.path.basename(path), "ref": REF, "complexes": {}}
    for name, code in TARGETS.items():
        a = agg.get(code)
        if not a:
            print(f"없음: {name} ({code})"); continue
        out["complexes"][name] = {"code": code, "kaptName": a["name"], "hh": a["hh"], "dong": a["dong"],
                                  "supply": round(a["area"] / a["hh"], 1)}   # 세대당 관리비부과면적(≈공급면적)
        print(f"{name}: {a['hh']:,}세대 · {a['dong']}동 · 세대당 {a['area']/a['hh']:.1f}㎡")
    with open(OUT, "w", encoding="utf-8") as f:
        f.write("// tools/build_kapt.py로 만든 파일입니다. 직접 고치지 마세요.\n")
        f.write("// 출처: 국토교통부 공동주택 단지 면적 정보(K-apt 공동주택관리정보시스템)\n")
        f.write("window.KAPT = " + json.dumps(out, ensure_ascii=False, separators=(",", ":")) + ";\n")
    print("저장:", OUT)


if __name__ == "__main__":
    main()
