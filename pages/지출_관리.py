import streamlit as st
import json
from pathlib import Path

DATA_DIR = Path(__file__).parents[1] / "data"
EXPENSES_FILE = DATA_DIR / "expenses.json"

def ensure_data_file():
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    if not EXPENSES_FILE.exists():
        EXPENSES_FILE.write_text(json.dumps({}, ensure_ascii=False, indent=2), encoding="utf-8")

def load_expenses():
    ensure_data_file()
    try:
        return json.loads(EXPENSES_FILE.read_text(encoding="utf-8"))
    except Exception:
        return {}

def save_expenses(data):
    ensure_data_file()
    EXPENSES_FILE.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")

st.title("지출 관리")
st.write("화폐단위: 젤리")

if "amount_confirmed" not in st.session_state:
    st.session_state.amount_confirmed = False
    st.session_state.pending_amount = None
    st.session_state.pending_month = None

col1, col2, col3 = st.columns([2, 3, 1])
with col1:
    month = st.number_input("몇 월인가요? (1-12)", min_value=1, max_value=12, value=1, step=1, format="%d")
with col2:
    amount = st.selectbox("지출 금액 (젤리, 10 단위)", options=list(range(10, 251, 10)), index=0)
with col3:
    if not st.session_state.amount_confirmed:
        if st.button("금액 입력 완료"):
            st.session_state.amount_confirmed = True
            st.session_state.pending_amount = int(amount)
            st.session_state.pending_month = int(month)
            st.experimental_rerun()
    else:
        if st.button("다시 입력"):
            st.session_state.amount_confirmed = False
            st.session_state.pending_amount = None
            st.session_state.pending_month = None
            st.experimental_rerun()

if st.session_state.amount_confirmed:
    st.markdown(f"**확정된 금액:** {st.session_state.pending_amount} 젤리  •  **확정된 월:** {st.session_state.pending_month}월")
    item = st.radio("항목을 선택하세요", ("권리 구매", "벌금"))
    if st.button("반영하기"):
        expenses = load_expenses()
        key = str(int(st.session_state.pending_month))
        expenses.setdefault(key, [])
        expenses[key].append({"amount": int(st.session_state.pending_amount), "type": item})
        save_expenses(expenses)
        st.session_state.amount_confirmed = False
        st.session_state.pending_amount = None
        st.session_state.pending_month = None
        st.success(f"{key}월에 {amount} 젤리 ({item}) 지출을 추가했습니다.")
        st.experimental_rerun()

# 저장된 지출 표시
expenses = load_expenses()
if not expenses:
    st.info("아직 등록된 지출이 없습니다.")
else:
    rows = []
    for m in sorted(expenses.keys(), key=lambda x: int(x)):
        for idx, entry in enumerate(expenses[m], start=1):
            rows.append({"월": f"{int(m)}월", "항목": entry.get("type", ""), "지출(젤리)": entry.get("amount", 0)})
    st.table(rows)

    try:
        import pandas as pd
        df = pd.DataFrame(rows)
        df_sum = df.groupby("월", as_index=True)["지출(젤리)"].sum().reset_index()
        df_sum["월_num"] = df_sum["월"].str.replace("월", "").astype(int)
        df_sum = df_sum.set_index("월_num").sort_index()
        df_sum.index.name = "월"
        st.bar_chart(df_sum["지출(젤리)"])
    except Exception:
        sums = {int(m): sum(e["amount"] for e in expenses[m]) for m in expenses}
        st.write("달별 합계:", dict(sorted(sums.items())))