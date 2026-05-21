import streamlit as st
import pandas as pd
from data_manager import (
    load_data, save_data, get_current_round, get_round_sell_investments,
    get_team_holdings, create_round, update_sell_price, update_current_price,
    settle_round, add_monthly_budget, get_round_summary,
)

st.set_page_config(page_title="어드민", page_icon="⚙️", layout="wide")

st.title("⚙️ 어드민 패널")

# ── Admin auth ────────────────────────────────────────────────────────────────
if "admin_ok" not in st.session_state:
    st.session_state.admin_ok = False

if not st.session_state.admin_ok:
    with st.form("login"):
        pw = st.text_input("관리자 비밀번호", type="password")
        if st.form_submit_button("로그인"):
            if pw == "dreamplus2":
                st.session_state.admin_ok = True
                st.rerun()
            else:
                st.error("비밀번호가 틀렸습니다.")
    st.caption("(데모 비밀번호: **dreamplus2**)")
    st.stop()

st.success("✅ 관리자 로그인 완료")

data = load_data()
current = get_current_round(data)

tab1, tab2, tab3, tab4, tab5 = st.tabs(
    ["📅 라운드 관리", "💹 시세 입력", "✅ 결산", "💰 예산 관리", "👥 멤버 관리"]
)

# ════════════════════════════════════════════════════════════════════════════════
# TAB 1 — Round management
# ════════════════════════════════════════════════════════════════════════════════
with tab1:
    st.subheader("📅 라운드 관리")
    if current:
        st.info(f"🟢 진행 중: **{current['name']}** ({current['start_date']} ~ {current['end_date']})")
        st.warning("새 라운드를 만들려면 현재 라운드를 결산하세요.")
    else:
        with st.form("new_round"):
            st.subheader("새 라운드 생성")
            round_name = st.text_input("라운드 이름", placeholder="예: 5월 3주차")
            c1, c2 = st.columns(2)
            with c1:
                start = st.date_input("시작일")
            with c2:
                end = st.date_input("종료일")
            if st.form_submit_button("🚀 라운드 생성", type="primary"):
                if not round_name.strip():
                    st.error("라운드 이름을 입력하세요.")
                elif end <= start:
                    st.error("종료일이 시작일보다 뒤여야 합니다.")
                else:
                    create_round(data, round_name.strip(), str(start), str(end))
                    save_data(data)
                    st.success(f"✅ '{round_name}' 생성 완료!")
                    st.rerun()

    st.markdown("---")
    st.subheader("전체 라운드 목록")
    status_map = {"open": "🟢 진행중", "settled": "✅ 결산완료"}
    rows = [
        {"라운드": r["name"], "시작일": r["start_date"],
         "종료일": r["end_date"], "상태": status_map.get(r["status"], r["status"])}
        for r in sorted(data["rounds"], key=lambda x: x["id"], reverse=True)
    ]
    st.dataframe(pd.DataFrame(rows), hide_index=True, use_container_width=True)

# ════════════════════════════════════════════════════════════════════════════════
# TAB 2 — 시세 입력 (매도 종가 + 보유 현재가)
# ════════════════════════════════════════════════════════════════════════════════
with tab2:
    st.subheader("💹 시세 입력")
    if not current:
        st.warning("진행 중인 라운드가 없습니다.")
    else:
        # ── 이번 주 매도 예정 ─────────────────────────────────────────────────
        sell_invs = get_round_sell_investments(data, current["id"])
        st.markdown("### 📤 매도 예정 종목 — 종가 입력")
        st.caption("이번 주에 매도할 종목의 최종 종가를 입력하세요. 수익/손실이 확정됩니다.")

        if not sell_invs:
            st.info("이번 라운드에 매도 예정인 종목이 없습니다.")
        else:
            for inv in sell_invs:
                team = next(t for t in data["teams"] if t["id"] == inv["team_id"])
                done = inv.get("sell_price") is not None
                with st.expander(
                    f"{'✅' if done else '⏳'} {team['name']} · {inv['stock_name']} ({inv['market']}) — {inv['amount']:,}원",
                    expanded=not done,
                ):
                    col_info, col_form = st.columns([2, 1])
                    with col_info:
                        st.markdown(f"- 매수가: **{inv['buy_price']:,}원** × {inv['quantity']}주 = **{inv['amount']:,}원**")
                        if done:
                            p = inv.get("profit", 0) or 0
                            c = "green" if p > 0 else ("red" if p < 0 else "gray")
                            st.markdown(
                                f"- 매도가: **{inv['sell_price']:,}원** → "
                                f"<span style='color:{c};font-weight:700;'>{p:+,}원 ({inv.get('profit_rate',0):+.1f}%)</span>",
                                unsafe_allow_html=True,
                            )
                    with col_form:
                        with st.form(f"sell_{inv['id']}"):
                            sell = st.number_input(
                                "종가 입력 (원)",
                                min_value=1,
                                value=inv.get("sell_price") or inv["buy_price"],
                                step=100,
                            )
                            if st.form_submit_button("저장", type="primary"):
                                update_sell_price(data, inv["id"], sell)
                                save_data(data)
                                st.success("저장!")
                                st.rerun()

        st.markdown("---")

        # ── 보유 종목 현재가 업데이트 ─────────────────────────────────────────
        st.markdown("### 🤝 보유 종목 — 현재가 업데이트")
        st.caption("계속 보유 중인 종목의 현재 시세를 업데이트하면 미실현 손익이 반영됩니다.")

        all_holdings = [
            i for i in data["investments"]
            if i["status"] == "holding"
        ]

        if not all_holdings:
            st.info("현재 계속 보유 중인 종목이 없습니다.")
        else:
            for inv in all_holdings:
                team = next(t for t in data["teams"] if t["id"] == inv["team_id"])
                cur = inv.get("current_price", inv["buy_price"])
                unreal = (cur - inv["buy_price"]) * inv["quantity"]
                u_color = "green" if unreal >= 0 else "red"
                with st.expander(
                    f"🤝 {team['name']} · {inv['stock_name']} — "
                    f"현재가 {cur:,}원 "
                    f"({'▲' if unreal>=0 else '▼'}{abs(unreal):,}원)",
                    expanded=False,
                ):
                    col_i, col_f = st.columns([2, 1])
                    with col_i:
                        st.markdown(
                            f"- 매수가: **{inv['buy_price']:,}원** × {inv['quantity']}주\n"
                            f"- 현재가: **{cur:,}원** → "
                            f"<span style='color:{u_color};font-weight:700;'>{unreal:+,}원</span>",
                            unsafe_allow_html=True,
                        )
                    with col_f:
                        with st.form(f"cur_{inv['id']}"):
                            new_price = st.number_input("현재가 (원)", min_value=1,
                                                        value=cur, step=100)
                            if st.form_submit_button("업데이트"):
                                update_current_price(data, inv["id"], new_price)
                                save_data(data)
                                st.success("업데이트!")
                                st.rerun()

# ════════════════════════════════════════════════════════════════════════════════
# TAB 3 — 결산
# ════════════════════════════════════════════════════════════════════════════════
with tab3:
    st.subheader("✅ 라운드 결산")
    st.info("결산은 **매도 예정 종목만** 처리합니다. 보유 중인 종목은 그대로 유지됩니다.")

    if not current:
        st.warning("진행 중인 라운드가 없습니다.")
    else:
        sell_invs = get_round_sell_investments(data, current["id"])
        missing = [i for i in sell_invs if i.get("sell_price") is None]
        all_holdings = [i for i in data["investments"] if i["status"] == "holding"]

        col_l, col_r = st.columns(2)
        with col_l:
            st.markdown("#### 📤 이번 주 매도 처리")
            if not sell_invs:
                st.info("매도 예정 종목이 없습니다.")
            else:
                rows = []
                for inv in sell_invs:
                    team = next(t for t in data["teams"] if t["id"] == inv["team_id"])
                    p = inv.get("profit")
                    rows.append({
                        "팀": team["name"],
                        "종목": inv["stock_name"],
                        "투자금액": f"{inv['amount']:,}원",
                        "예상 손익": f"{p:+,}원" if p is not None else "미입력",
                    })
                st.dataframe(pd.DataFrame(rows), hide_index=True, use_container_width=True)

        with col_r:
            st.markdown("#### 🤝 계속 보유 종목")
            if not all_holdings:
                st.info("보유 종목 없음")
            else:
                rows = []
                for inv in all_holdings:
                    team = next(t for t in data["teams"] if t["id"] == inv["team_id"])
                    unreal = (inv.get("current_price", inv["buy_price"]) - inv["buy_price"]) * inv["quantity"]
                    rows.append({
                        "팀": team["name"],
                        "종목": inv["stock_name"],
                        "투자금액": f"{inv['amount']:,}원",
                        "미실현 손익": f"{unreal:+,}원",
                    })
                st.dataframe(pd.DataFrame(rows), hide_index=True, use_container_width=True)

        st.markdown("---")

        if missing:
            st.error(f"⚠️ 종가 미입력: {', '.join(i['stock_name'] for i in missing)}")
        elif not sell_invs:
            st.warning("매도 예정 종목이 없습니다. 투자하기 페이지에서 매도 전략을 설정하세요.")
        else:
            st.success("✅ 모든 매도 예정 종목의 종가가 입력되었습니다.")
            if st.button("🏁 결산 실행 (매도 종목만 처리)", type="primary", use_container_width=True):
                ok, msg = settle_round(data, current["id"])
                if ok:
                    save_data(data)
                    st.success(f"🎉 {msg}! 보유 종목은 다음 라운드에 계속 이어집니다.")
                    st.balloons()
                    st.rerun()
                else:
                    st.error(msg)

# ════════════════════════════════════════════════════════════════════════════════
# TAB 4 — Budget management
# ════════════════════════════════════════════════════════════════════════════════
with tab4:
    st.subheader("💰 월별 예산 적립")
    brows = [
        {
            "팀": t["name"],
            "가용 예산": f"{t['budget']:,}원",
            "누적 수익": f"{t.get('total_profit',0):+,}원",
            "활동비": f"{t.get('activity_expense',0):,}원",
        }
        for t in data["teams"]
    ]
    st.dataframe(pd.DataFrame(brows), hide_index=True, use_container_width=True)

    col_a, col_b = st.columns(2)
    with col_a:
        if st.button("➕ 전 팀 120만원 적립", type="primary", use_container_width=True):
            add_monthly_budget(data)
            save_data(data)
            st.success("✅ 전 팀 120만원 적립 완료!")
            st.rerun()
    with col_b:
        with st.expander("⚙️ 특정 팀 수동 조정"):
            with st.form("manual_budget"):
                t_sel = st.selectbox("팀", [t["name"] for t in data["teams"]])
                amount = st.number_input("금액 (음수 차감)", step=10000, value=0)
                if st.form_submit_button("적용"):
                    t_obj = next(t for t in data["teams"] if t["name"] == t_sel)
                    t_obj["budget"] += amount
                    save_data(data)
                    st.success(f"{t_sel} {amount:+,}원 조정 완료")
                    st.rerun()

# ════════════════════════════════════════════════════════════════════════════════
# TAB 5 — Member management
# ════════════════════════════════════════════════════════════════════════════════
with tab5:
    st.subheader("👥 멤버 관리")
    for team in data["teams"]:
        with st.expander(f"{team['name']} — {', '.join(team['members'])}"):
            with st.form(f"members_{team['id']}"):
                new_members = st.text_area("멤버 수정 (쉼표 구분)", value=", ".join(team["members"]))
                if st.form_submit_button("저장"):
                    updated = [m.strip() for m in new_members.split(",") if m.strip()]
                    if updated:
                        team["members"] = updated
                        save_data(data)
                        st.success("저장 완료!")
                        st.rerun()

    st.markdown("---")
    if st.button("🔒 로그아웃"):
        st.session_state.admin_ok = False
        st.rerun()
