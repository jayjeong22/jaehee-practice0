import streamlit as st
import json
from pathlib import Path

DATA_DIR = Path(__file__).parents[1] / "data"
INCOMES_FILE = DATA_DIR / "incomes.json"

def ensure_data_file():
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    if not INCOMES_FILE.exists():
        INCOMES_FILE.write_text(json.dumps({}, ensure_ascii=False, indent=2), encoding="utf-8")

def load_incomes():
    ensure_data_file()
    try:
        return json.loads(INCOMES_FILE.read_text(encoding="utf-8"))
    except Exception:
        return {}

def save_incomes(data):
    ensure_data_file()
    INCOMES_FILE.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")

st.title("수입 관리")
st.write("화폐단위: 젤리")

col1, col2, col3 = st.columns([2, 3, 1])
with col1:
    month = st.number_input("몇 월인가요? (1-12)", min_value=1, max_value=12, value=1, step=1, format="%d")
with col2:
    income = st.selectbox("수입 (젤리, 10 단위)", options=list(range(10, 251, 10)), index=0)
with col3:
    add = st.button("반영하기")

if add:
    incomes = load_incomes()
    key = str(int(month))
    incomes.setdefault(key, [])
    incomes[key].append(int(income))
    save_incomes(incomes)
    st.success(f"{int(month)}월에 {int(income)} 젤리를 추가했습니다.")

# 현재 저장된 수입 불러오기 및 표시
incomes = load_incomes()

if not incomes:
    st.info("아직 등록된 수입이 없습니다.")
else:
    # 각 항목을 행으로 표시 (같은 달에 여러 항목 있으면 각 항목 별로 표시)
    rows = []
    for m in sorted(incomes.keys(), key=lambda x: int(x)):
        for idx, amt in enumerate(incomes[m], start=1):
            rows.append({"월": f"{int(m)}월", "항목": f"항목 {idx}", "수입(젤리)": amt})
    st.table(rows)

    # 달별 합계로 바 차트 표시
    try:
        import pandas as pd
        df = pd.DataFrame(rows)
        df_sum = df.groupby("월", as_index=True)["수입(젤리)"].sum().reset_index()
        df_sum["월_num"] = df_sum["월"].str.replace("월", "").astype(int)
        df_sum = df_sum.set_index("월_num").sort_index()
        df_sum.index.name = "월"
        st.bar_chart(df_sum["수입(젤리)"])
    except Exception:
        # pandas가 없으면 간단한 텍스트 요약 표시
        sums = {int(m): sum(incomes[m]) for m in incomes}
        sorted_sums = dict(sorted(sums.items()))
        st.write("달별 합계:", sorted_sums)