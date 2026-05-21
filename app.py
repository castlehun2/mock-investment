import streamlit as st
import pandas as pd
from data_manager import (
    load_data, get_current_round, get_round_summary, get_team_investments
)

st.set_page_config(
    page_title="드림플러스 인베스트 클럽 2기",
    page_icon="📈",
    layout="wide",
    initial_sidebar_state="expanded",
)

st.markdown("""
<style>
  .header-box {
    background: linear-gradient(135deg, #0f2027, #203a43, #2c5364);
    padding: 2rem 2.5rem;
    border-radius: 14px;
    margin-bottom: 1.8rem;
    color: white;
  }
  .header-box h1 { font-size: 2.2rem; font-weight: 800; margin: 0; }
  .header-box p  { font-size: 1rem; opacity: .75; margin: .4rem 0 0; }

  .round-banner {
    padding: 1rem 1.5rem;
    border-radius: 10px;
    margin-bottom: 1.5rem;
    display: flex; justify-content: space-between; align-items: center;
  }
  .round-open   { background: #0d2b1f; border-left: 5px solid #2ECC71; color: #eee; }
  .round-none   { background: #1e1e1e; border-left: 5px solid #555;    color: #aaa; }

  .rank-card {
    background: #1a1a2e;
    border-radius: 12px;
    padding: 1rem 1.2rem;
    margin-bottom: .6rem;
    border-left: 5px solid var(--team-color);
  }
  .rank-num  { font-size: 1.4rem; font-weight: 900; }
  .team-name { font-size: 1.1rem; font-weight: 700; }
  .budget-text { font-size: .9rem; color: #aaa; }
  .profit-pos  { color: #2ECC71; font-weight: 700; }
  .profit-neg  { color: #E74C3C; font-weight: 700; }
  .profit-zero { color: #888; }

  .medal-1 { color: #FFD700; }
  .medal-2 { color: #C0C0C0; }
  .medal-3 { color: #CD7F32; }
</style>
""", unsafe_allow_html=True)


def fmt(n):
    if n is None:
        return "-"
    sign = "+" if n > 0 else ""
    if abs(n) >= 10_000:
        man = n // 10_000
        won = abs(n) % 10_000
        base = f"{man:+,}만" if man != 0 else ""
        tail = f" {won:,}원" if won else "원"
        return base + tail
    return f"{sign}{n:,}원"


def main():
    data = load_data()
    current = get_current_round(data)

    # ── Header ────────────────────────────────────────────────────────────────
    st.markdown("""
    <div class="header-box">
      <h1>📈 드림플러스 인베스트 클럽 2기</h1>
      <p>5개조 25명 모의투자 플랫폼 &nbsp;|&nbsp; 매주 투자 → 수익금 = 실제 팀 활동비</p>
    </div>
    """, unsafe_allow_html=True)

    # ── Round banner ──────────────────────────────────────────────────────────
    if current:
        st.markdown(f"""
        <div class="round-banner round-open">
          <div>
            <strong>🟢 현재 라운드: {current['name']}</strong><br>
            <small>{current['start_date']} ~ {current['end_date']}</small>
          </div>
          <span style="background:#2ECC71;color:#000;padding:.3rem .9rem;
                       border-radius:20px;font-size:.8rem;font-weight:700;">진행 중</span>
        </div>
        """, unsafe_allow_html=True)
    else:
        st.markdown("""
        <div class="round-banner round-none">
          <div><strong>⏸ 진행 중인 라운드 없음</strong><br>
          <small>어드민 페이지에서 새 라운드를 생성하세요</small></div>
        </div>
        """, unsafe_allow_html=True)

    # ── Key metrics ───────────────────────────────────────────────────────────
    settled = [r for r in data["rounds"] if r["status"] == "settled"]
    total_activity = sum(t.get("activity_expense", 0) for t in data["teams"])
    best = max(data["teams"], key=lambda t: t.get("total_profit", 0))

    c1, c2, c3, c4 = st.columns(4)
    c1.metric("👥 참여 팀", f"{len(data['teams'])}개조 25명")
    c2.metric("📅 완료 라운드", f"{len(settled)}회")
    c3.metric("🏆 누적 1위", best["name"],
              f"수익 {best['total_profit']:+,}원" if best["total_profit"] != 0 else "")
    c4.metric("💵 총 활동비 풀", f"{total_activity:,}원")

    st.markdown("---")

    # ── Team Rankings ─────────────────────────────────────────────────────────
    col_left, col_right = st.columns([3, 2])

    with col_left:
        st.subheader("📊 팀 현황 순위")
        teams_sorted = sorted(
            data["teams"],
            key=lambda t: (t.get("total_profit", 0), t["budget"]),
            reverse=True,
        )
        medals = ["🥇", "🥈", "🥉", "4위", "5위"]

        for rank, team in enumerate(teams_sorted):
            inv_this_round = 0
            if current:
                invs = get_team_investments(data, team["id"], current["id"])
                inv_this_round = sum(i["amount"] for i in invs)

            profit = team.get("total_profit", 0)
            profit_cls = "profit-pos" if profit > 0 else ("profit-neg" if profit < 0 else "profit-zero")
            profit_str = f"{profit:+,}원" if profit != 0 else "±0원"

            st.markdown(f"""
            <div class="rank-card" style="--team-color:{team['color']};">
              <div style="display:flex;justify-content:space-between;align-items:center;">
                <div>
                  <span class="rank-num">{medals[rank]}</span>
                  <span class="team-name" style="margin-left:.6rem;color:{team['color']};">
                    {team['name']}
                  </span>
                </div>
                <div style="text-align:right;">
                  <span class="budget-text">예산 {team['budget']:,}원</span><br>
                  <span class="{profit_cls}">누적 수익 {profit_str}</span>
                </div>
              </div>
              <div class="budget-text" style="margin-top:.4rem;">
                {"이번 라운드 투자: " + f"{inv_this_round:,}원" if inv_this_round > 0 else "이번 라운드 미투자"}
                &nbsp;|&nbsp; 멤버: {', '.join(team['members'])}
              </div>
            </div>
            """, unsafe_allow_html=True)

    with col_right:
        st.subheader("📜 최근 결산 결과")
        if not settled:
            st.info("아직 결산된 라운드가 없습니다.")
        else:
            for r in sorted(settled, key=lambda x: x["id"], reverse=True)[:2]:
                summary = get_round_summary(data, r["id"])
                with st.expander(f"📅 {r['name']}  ({r['start_date']} ~ {r['end_date']})"):
                    rows = sorted(summary.values(),
                                  key=lambda x: x["total_profit"], reverse=True)
                    for i, s in enumerate(rows):
                        p = s["total_profit"]
                        color = "#2ECC71" if p > 0 else ("#E74C3C" if p < 0 else "#888")
                        icon = medals[i] if i < 3 else medals[i]
                        st.markdown(
                            f"{icon} **{s['team']['name']}** &nbsp; "
                            f"<span style='color:{color};font-weight:700;'>{p:+,}원 "
                            f"({s['profit_rate']:+.1f}%)</span>",
                            unsafe_allow_html=True,
                        )

        # Activity expense summary
        st.subheader("🎁 팀별 활동비 현황")
        ae_data = [
            {"팀": t["name"], "활동비": f"{t.get('activity_expense',0):,}원",
             "누적수익": f"{t.get('total_profit',0):+,}원"}
            for t in sorted(data["teams"],
                            key=lambda t: t.get("activity_expense", 0), reverse=True)
        ]
        st.dataframe(pd.DataFrame(ae_data), hide_index=True, use_container_width=True)


main()
