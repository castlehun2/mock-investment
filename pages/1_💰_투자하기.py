import streamlit as st
from data_manager import (
    load_data, save_data, get_current_round, get_team,
    get_team_holdings, get_team_investments,
    add_investment, delete_investment, toggle_sell_status,
    split_holding, find_existing_holding,
    get_stock_options, get_stock_by_option, add_custom_stock,
)

st.set_page_config(page_title="투자하기", page_icon="💰", layout="wide")

st.markdown("""
<style>
  .holding-card {
    background:#1a1a2e; border-radius:12px;
    padding:1rem 1.2rem; margin-bottom:.5rem;
  }
  .status-sell    { border-left:5px solid #E74C3C; }
  .status-holding { border-left:5px solid #2ECC71; }
  .market-badge {
    font-size:.72rem; padding:.2rem .55rem; border-radius:12px;
    font-weight:700; display:inline-block; margin-left:.4rem;
  }
  .krx   { background:#1c3d5a; color:#5db8e8; }
  .us    { background:#1a3a28; color:#4cd97b; }
  .other { background:#3a2a1a; color:#e8a84d; }
  .badge-sell { background:#E74C3C; color:white; font-size:.7rem; padding:.15rem .5rem; border-radius:10px; }
  .badge-hold { background:#2ECC71; color:#000;  font-size:.7rem; padding:.15rem .5rem; border-radius:10px; }
</style>
""", unsafe_allow_html=True)

st.title("💰 투자하기")
st.caption("보유 종목 관리 및 신규 매수를 할 수 있습니다.")

data = load_data()
current = get_current_round(data)

if not current:
    st.warning("⏸ 현재 진행 중인 라운드가 없습니다. 어드민 페이지에서 라운드를 생성해 주세요.")
    st.stop()

st.info(f"🟢 현재 라운드: **{current['name']}** ({current['start_date']} ~ {current['end_date']})")

# ── Team selector ─────────────────────────────────────────────────────────────
team_names = {t["name"]: t["id"] for t in data["teams"]}
selected_name = st.selectbox("📌 내 팀 선택", list(team_names.keys()))
team_id = team_names[selected_name]
team = get_team(data, team_id)

holdings = get_team_holdings(data, team_id)
held_value = sum(i["amount"] for i in holdings)

c1, c2, c3 = st.columns(3)
c1.metric("💰 가용 예산", f"{team['budget']:,}원")
c2.metric("📦 보유 평가금액", f"{held_value:,}원")
c3.metric("📈 누적 수익", f"{team.get('total_profit', 0):+,}원")

st.markdown("---")

# ══════════════════════════════════════════════════════════════════════════════
# SECTION 1 — 보유 종목 관리
# ══════════════════════════════════════════════════════════════════════════════
st.subheader("📦 보유 종목 관리")

if not holdings:
    st.info("현재 보유 중인 종목이 없습니다. 아래에서 신규 매수하세요.")
else:
    st.caption("각 종목에서 **추가 매수**, **일부 매도**, **전량 매도 전환**을 할 수 있습니다.")

    for inv in holdings:
        is_sell = inv["status"] == "sell_this_round"
        card_cls = "status-sell" if is_sell else "status-holding"
        badge = '<span class="badge-sell">📤 이번 주 매도</span>' if is_sell else '<span class="badge-hold">🤝 계속 보유</span>'
        market_lbl = inv.get("market", "")
        badge_cls = "krx" if "KRX" in market_lbl else ("us" if ("NYSE" in market_lbl or "NASDAQ" in market_lbl) else "other")
        cur_price = inv.get("current_price", inv["buy_price"])
        unrealized = (cur_price - inv["buy_price"]) * inv["quantity"]
        u_color = "#2ECC71" if unrealized >= 0 else "#E74C3C"

        # ── 종목 카드 (한 줄 HTML — 개행 시 마크다운 파서 오작동 방지) ──────────
        ticker_html = f'<span style="color:#888;font-size:.8rem;">&nbsp;{inv["ticker"]}</span>' if inv.get("ticker") else ""
        card_html = (
            f'<div class="holding-card {card_cls}">'
            f'<div style="display:flex;justify-content:space-between;align-items:center;">'
            f'<div><strong style="font-size:1.05rem;">{inv["stock_name"]}</strong>'
            f'<span class="market-badge {badge_cls}">{market_lbl}</span>'
            f'{ticker_html}&nbsp;{badge}</div>'
            f'<div style="text-align:right;">'
            f'<span style="color:#aaa;font-size:.85rem;">평균단가 {inv["buy_price"]:,}원 × {inv["quantity"]}주</span><br>'
            f'<strong style="color:#F39C12;">{inv["amount"]:,}원</strong>'
            f'&nbsp;<span style="color:{u_color};font-size:.85rem;">({unrealized:+,}원)</span>'
            f'</div></div></div>'
        )
        st.markdown(card_html, unsafe_allow_html=True)

        # ── 액션 버튼 3개 ────────────────────────────────────────────────────
        key = f"action_{inv['id']}"
        if key not in st.session_state:
            st.session_state[key] = None  # None | "add" | "partial_sell"

        col_add, col_partial, col_toggle, col_spacer = st.columns([1, 1, 1, 3])

        with col_add:
            if st.button("➕ 추가 매수", key=f"btn_add_{inv['id']}", use_container_width=True):
                st.session_state[key] = None if st.session_state[key] == "add" else "add"
                st.rerun()

        with col_partial:
            if st.button("✂️ 일부 매도", key=f"btn_partial_{inv['id']}", use_container_width=True):
                st.session_state[key] = None if st.session_state[key] == "partial_sell" else "partial_sell"
                st.rerun()

        with col_toggle:
            toggle_label = "🔄 전량 보유로" if is_sell else "🔄 전량 매도로"
            if st.button(toggle_label, key=f"btn_toggle_{inv['id']}", use_container_width=True):
                toggle_sell_status(data, inv["id"], current["id"])
                save_data(data)
                st.rerun()

        # ── 추가 매수 인라인 폼 ───────────────────────────────────────────────
        if st.session_state[key] == "add":
            with st.container():
                st.markdown(f"**➕ {inv['stock_name']} 추가 매수**")
                with st.form(f"add_more_{inv['id']}"):
                    am1, am2, am3 = st.columns(3)
                    with am1:
                        add_price = st.number_input(
                            "추가 매수가 (원)", min_value=1,
                            value=inv.get("current_price", inv["buy_price"]), step=100,
                        )
                    with am2:
                        add_qty = st.number_input("수량 (주)", min_value=1, step=1, value=1)
                    with am3:
                        add_total = add_price * add_qty
                        new_total_amt = inv["amount"] + add_total
                        new_total_qty = inv["quantity"] + add_qty
                        new_avg = round(new_total_amt / new_total_qty)
                        st.metric("추가 금액", f"{add_total:,}원")

                    st.caption(
                        f"기존: {inv['buy_price']:,}원 × {inv['quantity']}주 &nbsp;→&nbsp; "
                        f"합산 후: 평균 **{new_avg:,}원** × {new_total_qty}주 = **{new_total_amt:,}원**"
                    )

                    if st.form_submit_button("✅ 추가 매수 등록", type="primary", use_container_width=True):
                        if add_total > team["budget"]:
                            st.error(f"예산 부족. 가용: {team['budget']:,}원")
                        else:
                            add_investment(
                                data, team_id, current["id"],
                                inv["stock_name"], inv["market"], inv.get("ticker", ""),
                                add_price, add_qty, status=inv["status"],
                            )
                            save_data(data)
                            st.session_state[key] = None
                            st.success(f"✅ 추가 매수 완료! 새 평균단가 {new_avg:,}원")
                            st.rerun()

        # ── 일부 매도 인라인 폼 ───────────────────────────────────────────────
        elif st.session_state[key] == "partial_sell":
            with st.container():
                st.markdown(f"**✂️ {inv['stock_name']} 일부 매도 설정**")
                with st.form(f"partial_sell_{inv['id']}"):
                    ps1, ps2 = st.columns(2)
                    with ps1:
                        sell_qty = st.number_input(
                            f"매도 수량 (최대 {inv['quantity']}주)",
                            min_value=1, max_value=inv["quantity"],
                            step=1, value=1,
                        )
                    with ps2:
                        remain = inv["quantity"] - sell_qty
                        sell_amt = inv["buy_price"] * sell_qty
                        st.metric("매도 예정 금액", f"{sell_amt:,}원")

                    if sell_qty < inv["quantity"]:
                        st.caption(
                            f"매도 후 잔여: **{remain}주** @ {inv['buy_price']:,}원 = {inv['buy_price']*remain:,}원 계속 보유"
                        )
                    else:
                        st.caption("⚠️ 전량 매도 처리됩니다.")

                    if st.form_submit_button("📤 이번 주 매도 등록", type="primary", use_container_width=True):
                        split_holding(data, inv["id"], sell_qty, current["id"])
                        save_data(data)
                        st.session_state[key] = None
                        msg = f"{sell_qty}주 매도 등록" + (f", {remain}주 계속 보유" if remain > 0 else " (전량)")
                        st.success(f"✅ {inv['stock_name']} {msg}")
                        st.rerun()

        st.markdown("")  # 카드 간격

    sell_cnt = sum(1 for i in holdings if i["status"] == "sell_this_round")
    hold_cnt = sum(1 for i in holdings if i["status"] == "holding")
    st.caption(f"📤 이번 주 매도 예정: **{sell_cnt}건** &nbsp;|&nbsp; 🤝 계속 보유: **{hold_cnt}건**")

st.markdown("---")

# ══════════════════════════════════════════════════════════════════════════════
# SECTION 2 — 신규 종목 매수
# ══════════════════════════════════════════════════════════════════════════════
st.subheader("➕ 신규 종목 매수")
st.caption("국내 약 220종목·미국 약 270종목 목록에서 선택하거나, 없으면 '🔍 직접 입력'으로 추가하세요.")

with st.form("invest_form", clear_on_submit=True):
    # ── 종목 선택 ─────────────────────────────────────────────────────────────
    stock_option = st.selectbox(
        "종목 선택 *",
        options=get_stock_options(data),
        help="목록에 없으면 '🔍 직접 입력'을 선택하세요. 직접 입력한 종목은 이후 목록에 자동 추가됩니다.",
    )

    selected_stock = get_stock_by_option(stock_option, data)
    is_manual = (stock_option == "🔍 직접 입력")

    if is_manual:
        mi1, mi2, mi3 = st.columns([2, 1, 1])
        with mi1:
            stock_name = st.text_input("종목명 *", placeholder="예: 코스피200 ETF, 팔란티어")
        with mi2:
            ticker = st.text_input("티커(선택)", placeholder="예: 005930, PLTR")
        with mi3:
            market = st.selectbox("시장", ["국내(KRX)", "미국(NYSE)", "미국(NASDAQ)", "기타"])
    else:
        stock_name = selected_stock["name"] if selected_stock else ""
        market = selected_stock["market"] if selected_stock else ""
        ticker = selected_stock["ticker"] if selected_stock else ""

    fc3, fc4, fc5 = st.columns(3)
    with fc3:
        buy_price = st.number_input("매수가 (원) *", min_value=1, step=100,
                                    help="국내: 원화 기준 / 해외: 원화 환산가 입력")
    with fc4:
        quantity = st.number_input("수량 (주) *", min_value=1, step=1, value=1)
    with fc5:
        status_choice = st.radio(
            "이번 주 전략",
            options=["sell_this_round", "holding"],
            format_func=lambda x: "📤 이번 주 매도" if x == "sell_this_round" else "🤝 일단 보유",
            index=0,
        )

    st.metric("총 투자금액", f"{buy_price * quantity:,}원")
    submitted = st.form_submit_button("✅ 매수 등록", use_container_width=True, type="primary")

if submitted:
    final_name = stock_name.strip() if is_manual else (selected_stock["name"] if selected_stock else "")
    final_market = market if is_manual else (selected_stock["market"] if selected_stock else "")
    final_ticker = ticker if is_manual else (selected_stock["ticker"] if selected_stock else "")

    if not final_name:
        st.error("종목을 선택하거나 직접 입력해 주세요.")
    elif buy_price * quantity > team["budget"]:
        st.error(f"예산 부족. 가용: {team['budget']:,}원 / 요청: {buy_price*quantity:,}원")
    else:
        existing = find_existing_holding(data, team_id, final_name)
        if existing:
            st.warning(
                f"⚠️ **{final_name}** 은(는) 이미 보유 중입니다. "
                f"위의 보유 종목 카드에서 **➕ 추가 매수** 버튼을 이용해 주세요."
            )
        else:
            result, merged = add_investment(
                data, team_id, current["id"], final_name,
                final_market, final_ticker, buy_price, quantity, status=status_choice,
            )
            if is_manual and final_name:
                added = add_custom_stock(data, final_name, final_ticker, final_market)
                if added:
                    st.toast(f"⭐ '{final_name}' 종목이 목록에 저장되었습니다.", icon="⭐")
            save_data(data)
            action = "매도 예정" if status_choice == "sell_this_round" else "보유"
            st.success(f"✅ **{final_name}** {buy_price*quantity:,}원 신규 매수 등록 ({action})")
            st.rerun()
