import streamlit as st
import datetime
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from database import salveaza_zi, salveaza_trade, get_toate_conturile

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SCREENSHOTS_DIR = os.path.join(BASE_DIR, "screenshots")

def show():
    st.title("📝 Jurnal Zilnic")

    col_data, col_info = st.columns([1, 3])
    with col_data:
        data_selectata = st.date_input(
            "Data",
            value=datetime.date.today(),
            min_value=datetime.date(2026, 1, 1),
            max_value=datetime.date(2030, 12, 31)
        )

    zi_ro = ["Luni","Marți","Miercuri","Joi","Vineri","Sâmbătă","Duminică"]
    zi = zi_ro[data_selectata.weekday()]

    with col_info:
        st.markdown("<br>", unsafe_allow_html=True)
        c1, c2, c3, c4 = st.columns(4)
        c1.metric("📅 Data", data_selectata.strftime("%d.%m.%Y"))
        c2.metric("📆 Zi", zi)
        c3.metric("📅 Luna", data_selectata.strftime("%B %Y"))
        tip_zi = c4.selectbox("Tip Zi", ["LIVE", "BACKTESTING"], key="tip_zi")

    st.divider()

    st.markdown('<div class="section-header section-header-amber">🕐 ORA NY DESCHIDERE</div>', unsafe_allow_html=True)
    c1, c2 = st.columns([1, 3])
    ny_deschide = c1.selectbox("NY Deschide la ora:", ["16:30", "15:30"], key="ny_deschide")
    c2.info("🟢 16:30 — restul anului  |  🔴 15:30 — când SUA e la ora de vară și România la iarnă (~2 săptămâni în martie)")

    st.divider()

    st.markdown('<div class="section-header">◀ ÎNAINTE DE NY — CONTEXT & BIAS</div>', unsafe_allow_html=True)

    st.markdown('<div class="section-header section-header-purple">BIAS</div>', unsafe_allow_html=True)
    bias_options = ["", "BULLISH", "BEARISH", "NEUTRAL", "SKIP"]
    c1, c2, c3, c4, c5 = st.columns(5)
    bias_daily  = c1.selectbox("Daily",  bias_options, key="bias_daily")
    bias_4h     = c2.selectbox("4H",     bias_options, key="bias_4h")
    bias_1h     = c3.selectbox("1H",     bias_options, key="bias_1h")
    bias_15min  = c4.selectbox("15min",  bias_options, key="bias_15min")
    bias_5min   = c5.selectbox("5min",   bias_options, key="bias_5min")

    st.markdown('<div class="section-header section-header-amber">SESIUNI & LICHIDITATE</div>', unsafe_allow_html=True)
    c1, c2, c3 = st.columns(3)
    londra_lich = c1.selectbox("Londra a luat lichiditate?", ["", "DA", "NU"], key="londra_lich")
    londra_ce   = c2.selectbox("Ce a luat?", ["", "High Asia", "Low Asia", "High + Low", "Nimic", "N/A"], key="londra_ce")
    directie_ny = c3.selectbox("Direcție așteptată NY", ["", "BULLISH", "BEARISH", "NECLAR"], key="directie_ny")

    st.markdown('<div class="section-header section-header-amber">DAILY & PREVIOUS DAILY</div>', unsafe_allow_html=True)
    c1, c2, c3, c4 = st.columns(4)
    daily_high = c1.selectbox("Daily High", ["", "Atins", "Neatins", "N/A"], key="daily_high")
    daily_low  = c2.selectbox("Daily Low",  ["", "Atins", "Neatins", "N/A"], key="daily_low")
    pdh        = c3.selectbox("PDH (Prev. Daily High)", ["", "Atins", "Neatins", "N/A"], key="pdh")
    pdl        = c4.selectbox("PDL (Prev. Daily Low)",  ["", "Atins", "Neatins", "N/A"], key="pdl")

    st.markdown('<div class="section-header">📝 CE S-A ÎNTÂMPLAT AZI</div>', unsafe_allow_html=True)
    note = st.text_area(
        "",
        height=100,
        key="note",
        placeholder="Ex: Londra a luat low-ul Asiei la 10:30, prețul s-a întors bullish..."
    )

    st.divider()

    st.markdown('<div class="section-header">▶ DUPĂ NY — TRADE-URI</div>', unsafe_allow_html=True)

    # Selectare cont global pentru ziua respectiva
    df_conturi = get_toate_conturile()
    if not df_conturi.empty:
        optiuni_conturi = ["— Fără cont —"] + df_conturi["nume"].tolist()
        cont_selectat = st.selectbox("🏦 Cont folosit azi", optiuni_conturi, key="cont_azi")
        if cont_selectat != "— Fără cont —":
            cont_id_global = int(df_conturi[df_conturi["nume"] == cont_selectat]["id"].values[0])
        else:
            cont_id_global = None
    else:
        st.info("💡 Nu ai conturi adăugate. Mergi la pagina **💰 Capital** să adaugi unul.")
        cont_id_global = None

    st.divider()

    if "numar_trades" not in st.session_state:
        st.session_state.numar_trades = 1

    if "trades_activi" not in st.session_state:
        st.session_state.trades_activi = [0]

    col_add, col_info2 = st.columns([1, 4])
    if col_add.button("➕ Adaugă Trade"):
        nou_idx = max(st.session_state.trades_activi) + 1
        st.session_state.trades_activi.append(nou_idx)
        st.rerun()

    trades_data = []

    for i in st.session_state.trades_activi:
        with st.container():
            col_titlu, col_sterge = st.columns([8, 1])
            col_titlu.markdown(f'<div class="section-header section-header-purple">🔹 TRADE {st.session_state.trades_activi.index(i)+1}</div>', unsafe_allow_html=True)

            if len(st.session_state.trades_activi) > 1:
                if col_sterge.button("❌", key=f"sterge_trade_{i}", help="Șterge acest trade"):
                    st.session_state.trades_activi.remove(i)
                    st.rerun()

            st.markdown('<div class="section-header section-header-amber">CONFLUENȚE</div>', unsafe_allow_html=True)
            c1, c2, c3, c4, c5 = st.columns(5)
            choch        = c1.selectbox("CHoCH/MSS",    ["", "DA", "NU"], key=f"choch_{i}")
            fvg          = c2.selectbox("FVG",          ["", "DA", "NU"], key=f"fvg_{i}")
            ob           = c3.selectbox("OB",           ["", "DA", "NU"], key=f"ob_{i}")
            zona_extrema = c4.selectbox("Zonă Extremă", ["", "DA", "NU"], key=f"zona_{i}")
            fva          = c5.selectbox("FVA",          ["", "DA", "NU"], key=f"fva_{i}")

            st.markdown('<div class="section-header section-header-red">ENTRY & REZULTAT</div>', unsafe_allow_html=True)
            c1, c2, c3 = st.columns(3)
            tip_entry = c1.selectbox("Tip Entry", ["", "IFVG", "CISD", "Rupere Structură", "No Setup"], key=f"entry_{i}")
            outcome   = c2.selectbox("Outcome",   ["", "WIN", "LOSS", "BE", "SKIP", "NO SETUP"], key=f"outcome_{i}")
            rr        = c3.number_input("R:R", min_value=0.0, max_value=20.0, step=0.25, value=0.0, key=f"rr_{i}")

            # ── RISC FINANCIAR ──
            st.markdown('<div class="section-header section-header-amber">💰 RISC FINANCIAR</div>', unsafe_allow_html=True)
            c1, c2, c3 = st.columns(3)
            risc_dolari  = c1.number_input("Risc ($)", min_value=0.0, step=10.0, value=0.0, key=f"risc_usd_{i}")
            risc_procent = c2.number_input("Risc (%)", min_value=0.0, max_value=100.0, step=0.1, value=0.0, key=f"risc_pct_{i}")

            # Calcul profit automat si preview
            if risc_dolari > 0 and outcome in ["WIN", "LOSS", "BE"]:
                if outcome == "WIN" and rr > 0:
                    profit_calc = round(risc_dolari * rr, 2)
                    c3.metric("Profit estimat", f"+${profit_calc:,.2f}")
                elif outcome == "LOSS":
                    profit_calc = -risc_dolari
                    c3.metric("Pierdere", f"-${risc_dolari:,.2f}")
                elif outcome == "BE":
                    profit_calc = 0.0
                    c3.metric("Break Even", "$0.00")
                else:
                    profit_calc = 0.0
            else:
                profit_calc = 0.0

            if outcome == "WIN":
                st.success(f"✅ WIN — R:R: {rr}R" + (f" — Profit: +${profit_calc:,.2f}" if risc_dolari > 0 and rr > 0 else ""))
            elif outcome == "LOSS":
                st.error("❌ LOSS" + (f" — Pierdere: -${risc_dolari:,.2f}" if risc_dolari > 0 else ""))
            elif outcome == "BE":
                st.warning("➖ Break Even")

            screenshots = st.file_uploader(
                f"📸 Poze Trade",
                type=["png", "jpg", "jpeg"],
                accept_multiple_files=True,
                key=f"screenshots_{i}"
            )

            if screenshots:
                st.markdown("**📸 Preview poze (grid)**")
                cols_img = st.columns(min(len(screenshots), 3))
                for idx, sc in enumerate(screenshots):
                    with cols_img[idx % 3]:
                        st.image(sc, caption=f"Screenshot {idx+1}", use_container_width=True)

                with st.expander("Vezi pozele la calitate maxima"):
                    for idx, sc in enumerate(screenshots):
                        st.image(sc, caption=f"Screenshot {idx+1}", use_container_width=True)

            trades_data.append({
                "idx": i,
                "choch": choch, "fvg": fvg, "ob": ob,
                "zona_extrema": zona_extrema, "fva": fva,
                "tip_entry": tip_entry, "outcome": outcome,
                "rr": rr, "screenshots": screenshots,
                "risc_dolari":  risc_dolari if risc_dolari > 0 else None,
                "risc_procent": risc_procent if risc_procent > 0 else None,
                "profit_dolari": profit_calc,
            })

            if i != st.session_state.trades_activi[-1]:
                st.divider()

    st.divider()

    if st.button("💾  SALVEAZĂ ZIUA", type="primary", use_container_width=True):
        if not bias_daily:
            st.error("⚠️ Completează cel puțin Bias Daily!")
        else:
            zi_data = {
                "data": data_selectata.strftime("%Y-%m-%d"),
                "zi": zi,
                "an": data_selectata.year,
                "luna": data_selectata.month,
                "tip_zi": tip_zi,
                "ny_deschide": ny_deschide,
                "bias_daily": bias_daily,
                "bias_4h": bias_4h,
                "bias_1h": bias_1h,
                "bias_15min": bias_15min,
                "bias_5min": bias_5min,
                "londra_lichiditate": londra_lich,
                "londra_ce_a_luat": londra_ce,
                "directie_ny": directie_ny,
                "daily_high": daily_high,
                "daily_low": daily_low,
                "pdh": pdh,
                "pdl": pdl,
                "note": note
            }
            zi_id = salveaza_zi(zi_data)
            os.makedirs(SCREENSHOTS_DIR, exist_ok=True)

            for num, trade in enumerate(trades_data):
                screenshot_paths = []
                if trade["screenshots"]:
                    for j, sc in enumerate(trade["screenshots"]):
                        filename = f"{data_selectata.strftime('%Y%m%d')}_trade{num+1}_{j+1}_{sc.name}"
                        path = os.path.join(SCREENSHOTS_DIR, filename)
                        with open(path, "wb") as f:
                            f.write(sc.getbuffer())
                        screenshot_paths.append(path)

                trade_data = {
                    "zi_id": zi_id,
                    "numar_trade": num + 1,
                    "choch_format": trade["choch"],
                    "fvg": trade["fvg"],
                    "ob": trade["ob"],
                    "zona_extrema": trade["zona_extrema"],
                    "fva": trade["fva"],
                    "tip_entry": trade["tip_entry"],
                    "outcome": trade["outcome"],
                    "rr": trade["rr"] if trade["rr"] > 0 else None,
                    "screenshot_paths": ",".join(screenshot_paths) if screenshot_paths else None,
                    "cont_id":       cont_id_global,
                    "risc_dolari":   trade["risc_dolari"],
                    "risc_procent":  trade["risc_procent"],
                    "profit_dolari": trade["profit_dolari"] if trade["profit_dolari"] != 0 else None,
                }
                salveaza_trade(trade_data)

            st.success(f"✅ Ziua de {data_selectata.strftime('%d.%m.%Y')} salvată — {tip_zi} — {len(trades_data)} trade-uri!")
            st.balloons()
            st.session_state.trades_activi = [0]