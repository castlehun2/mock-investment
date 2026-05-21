import streamlit as st
import pandas as pd
from data_manager import load_data, get_current_round, get_team_holdings, get_team_investments, get_round

st.set_page_config(page_title="포트폴리오", page_icon="📊", layout="wide")

st.title("📊 포트폴리오")
st.caption("보유 종목(미실현 손익)과 매도 완료(실현 손익)를 확인하세요.")

data = load_data()
current = get_current_round(data)

team_names = {t["name"]: t["id"] for t in data["teams"]}
selected = st.selectbox("📌 팀 선택", list(team_names.keys()))
team_id = team_names[selected]
team = next(t for t in data["teams"] if t["id"] == team_id)

# ── Budget summary ────────────────────────────────────────────────────────────
holdings = get_team_holdings(data, team_id)
held_value = sum(i["amount"] for i in holdings)
unrealized = sum(
    (i.get("current_price", i["buy_price"]) - i["buy_price"]) * i["quantity"]
    for i in holdings
)

c1, c2, c3, c4 = st.columns(4)
c1.metric("💰 가용 예산", f"{team['budget']:,}원")
c2.metric("📦 보유 평가금액", f"{held_value:,}원")
c3.metric("📊 미실현 손익", f"{unrealized:+,}원",
          delta_color="normal" if unrealized >= 0 else "inverse")
c4.metric("✅ 누적 실현 수익", f"{team.get('total_profit',0):+,}원")

st.markdown(f"**멤버:** {' · '.join(team['members'])}")
st.markdown("---")

# ══════════════════════════════════════════════════════════════════════════════
# 현재 보유 종목
# ══════════════════════════════════════════════════════════════════════════════
st.subheader("📦 현재 보유 종목")

if not holdings:
    st.info("현재 보유 중인 종목이 없습니다.")
else:
    rows = []
    for i in holdings:
        cur_price = i.get("current_price", i["buy_price"])
        unreal = (cur_price - i["buy_price"]) * i["quantity"]
        unreal_rate = (cur_price - i["buy_price"]) / i["buy_price"] * 100
        status_label = "📤 이번 주 매도" if i["status"] == "sell_this_round" else "🤝 계속 보유"
        rows.append({
            "종목": i["stock_name"],
            "시장": i["market"],
            "매수가": f"{i['buy_price']:,}원",
            "현재가": f"{cur_price:,}원",
            "수량": f"{i['quantity']}주",
            "투자금액": f"{i['amount']:,}원",
            "미실현 손익": f"{unreal:+,}원",
            "수익률": f"{unreal_rate:+.1f}%",
            "이번 주 전략": status_label,
        })
    st.dataframe(pd.DataFrame(rows), hide_index=True, use_container_width=True)

    c_a, c_b, c_c = st.columns(3)
    c_a.metric("총 투자원금", f"{held_value:,}원")
    c_b.metric("미실현 손익", f"{unrealized:+,}원")
    c_c.metric("평가 수익률",
               f"{unrealized/held_value*100:+.1f}%" if held_value > 0 else "-")

st.markdown("---")

# ══════════════════════════════════════════════════════════════════════════════
# 매도 완료 내역
# ══════════════════════════════════════════════════════════════════════════════
st.subheader("✅ 매도 완료 내역 (실현 손익)")

sold_invs = [
    i for i in data["investments"]
    if i["team_id"] == team_id and i["status"] == "sold"
]

if not sold_invs:
    st.info("아직 매도한 종목이 없습니다.")
else:
    # 라운드별 그룹핑
    by_round = {}
    for inv in sold_invs:
        rid = inv.get("sell_round_id") or inv["round_id"]
        by_round.setdefault(rid, []).append(inv)

    for rid in sorted(by_round.keys(), reverse=True):
        r_obj = get_round(data, rid)
        r_name = r_obj["name"] if r_obj else f"{rid}주차"
        r_invs = by_round[rid]
        r_profit = sum(i.get("profit") or 0 for i in r_invs)
        r_invested = sum(i["amount"] for i in r_invs)

        with st.expander(
            f"📅 {r_name} — 실현 손익 {r_profit:+,}원",
            expanded=(rid == max(by_round.keys()))
        ):
            rows = [
                {
                    "종목": i["stock_name"],
                    "시장": i["market"],
                    "매수가": f"{i['buy_price']:,}원",
                    "매도가": f"{i['sell_price']:,}원" if i.get("sell_price") else "-",
                    "수량": f"{i['quantity']}주",
                    "투자금액": f"{i['amount']:,}원",
                    "실현 손익": f"{i.get('profit',0):+,}원",
                    "수익률": f"{i.get('profit_rate',0):+.1f}%",
                }
                for i in r_invs
            ]
            st.dataframe(pd.DataFrame(rows), hide_index=True, use_container_width=True)
            ca, cb = st.columns(2)
            ca.metric("총 투자금액", f"{r_invested:,}원")
            cb.metric("실현 손익", f"{r_profit:+,}원",
                      delta=f"{r_profit/r_invested*100:+.1f}%" if r_invested > 0 else None)
