import streamlit as st
import pandas as pd
from data_manager import load_data, get_current_round, get_round_summary, get_team_investments

st.set_page_config(page_title="순위표", page_icon="🏆", layout="wide")

st.markdown("""
<style>
  .podium-card {
    border-radius: 14px; padding: 1.2rem; text-align: center;
    margin-bottom: .5rem;
  }
  .gold   { background: linear-gradient(135deg,#3d2f00,#6b4f00); border: 2px solid #FFD700; }
  .silver { background: linear-gradient(135deg,#1e1e1e,#333);    border: 2px solid #C0C0C0; }
  .bronze { background: linear-gradient(135deg,#1e1200,#3d2500); border: 2px solid #CD7F32; }
  .other  { background: #1a1a2e; border: 1px solid #333; }
  .big-rank { font-size: 2.5rem; }
  .team-nm  { font-size: 1.3rem; font-weight: 800; margin: .3rem 0; }
  .stat-row { font-size: .85rem; color: #bbb; }
</style>
""", unsafe_allow_html=True)

st.title("🏆 순위표")
st.caption("누적 수익 기준 팀 순위입니다.")

data = load_data()
current = get_current_round(data)

teams_sorted = sorted(
    data["teams"],
    key=lambda t: (t.get("total_profit", 0), t["budget"]),
    reverse=True,
)

medals_icon  = ["🥇", "🥈", "🥉", "4️⃣", "5️⃣"]
medals_class = ["gold", "silver", "bronze", "other", "other"]

# ── Podium (top 3) ────────────────────────────────────────────────────────────
st.subheader("🎖 누적 수익 TOP 3")
cols = st.columns(3)
for i, (col, team) in enumerate(zip(cols, teams_sorted[:3])):
    profit = team.get("total_profit", 0)
    pcolor = "#2ECC71" if profit > 0 else ("#E74C3C" if profit < 0 else "#888")
    inv_this = 0
    if current:
        invs = get_team_investments(data, team["id"], current["id"])
        inv_this = sum(i["amount"] for i in invs)

    with col:
        st.markdown(f"""
        <div class="podium-card {medals_class[i]}">
          <div class="big-rank">{medals_icon[i]}</div>
          <div class="team-nm" style="color:{team['color']};">{team['name']}</div>
          <div style="font-size:1.4rem;font-weight:900;color:{pcolor};">{profit:+,}원</div>
          <div class="stat-row">예산: {team['budget']:,}원</div>
          <div class="stat-row">활동비: {team.get('activity_expense',0):,}원</div>
          {'<div class="stat-row">이번라운드: ' + f"{inv_this:,}원</div>" if inv_this > 0 else ""}
        </div>
        """, unsafe_allow_html=True)

st.markdown("---")

# ── Full table ────────────────────────────────────────────────────────────────
st.subheader("📋 전체 순위표")

rows = []
for rank, team in enumerate(teams_sorted):
    profit = team.get("total_profit", 0)
    inv_this = 0
    if current:
        invs = get_team_investments(data, team["id"], current["id"])
        inv_this = sum(i["amount"] for i in invs)

    rows.append({
        "순위": medals_icon[rank],
        "팀": team["name"],
        "현재 예산": f"{team['budget']:,}원",
        "이번 라운드 투자": f"{inv_this:,}원" if inv_this else "-",
        "누적 수익": f"{profit:+,}원",
        "획득 활동비": f"{team.get('activity_expense',0):,}원",
        "멤버": " · ".join(team["members"]),
    })

st.dataframe(pd.DataFrame(rows), hide_index=True, use_container_width=True)

# ── Round-by-round results ────────────────────────────────────────────────────
settled = [r for r in data["rounds"] if r["status"] == "settled"]
if settled:
    st.markdown("---")
    st.subheader("📅 라운드별 결과")

    for r in sorted(settled, key=lambda x: x["id"], reverse=True):
        summary = get_round_summary(data, r["id"])
        ranked = sorted(summary.values(), key=lambda x: x["total_profit"], reverse=True)

        with st.expander(f"📅 {r['name']} ({r['start_date']} ~ {r['end_date']})"):
            rrows = [
                {
                    "순위": medals_icon[i],
                    "팀": s["team"]["name"],
                    "투자금액": f"{s['total_invested']:,}원",
                    "수익금": f"{s['total_profit']:+,}원",
                    "수익률": f"{s['profit_rate']:+.1f}%",
                }
                for i, s in enumerate(ranked)
            ]
            st.dataframe(pd.DataFrame(rrows), hide_index=True, use_container_width=True)
