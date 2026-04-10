import streamlit as st
import os
import sys
import datetime

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from database import get_toate_zilele, get_trades_by_zi, sterge_zi, get_zile_filtrate, update_zi

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SCREENSHOTS_DIR = os.path.join(BASE_DIR, "screenshots")

def show():
    st.title("📋 Istoric Trade-uri")
    st.markdown("---")

    st.subheader("🔍 Filtrează")
    c1, c2, c3, c4 = st.columns(4)

    an_filter   = c1.selectbox("An", ["Toate", 2026, 2027, 2028], key="filter_an")
    luna_filter = c2.selectbox("Luna", ["Toate", 1,2,3,4,5,6,7,8,9,10,11,12], key="filter_luna",
                               format_func=lambda x: x if x == "Toate" else datetime_luna(x))
    tip_filter  = c3.selectbox("Tip Zi", ["Toate", "LIVE", "BACKTESTING"], key="filter_tip")
    bias_filter = c4.multiselect("Bias Daily", ["BULLISH","BEARISH","NEUTRAL","SKIP"], default=[])

    an   = None if an_filter == "Toate" else an_filter
    luna = None if luna_filter == "Toate" else luna_filter
    tip  = None if tip_filter == "Toate" else tip_filter

    df = get_zile_filtrate(an=an, luna=luna, tip_zi=tip)

    if bias_filter:
        df = df[df["bias_daily"].isin(bias_filter)]

    if df.empty:
        st.info("Nu există zile salvate cu aceste filtre.")
        return

    st.markdown("---")
    st.subheader(f"📅 {len(df)} zile găsite")

    cols_display = ["data","zi","tip_zi","ny_deschide","bias_daily","londra_ce_a_luat","directie_ny","daily_high","daily_low","pdh","pdl"]
    cols_ex = [c for c in cols_display if c in df.columns]

    def color_tip(val):
        if val == "LIVE":        return "background-color: #003322; color: #00ff88; font-weight: bold"
        if val == "BACKTESTING": return "background-color: #1a1a3e; color: #7c6af7; font-weight: bold"
        return ""

    styled = df[cols_ex].style.map(color_tip, subset=["tip_zi"])
    st.dataframe(styled, use_container_width=True, hide_index=True)

    st.markdown("---")
    st.subheader("🔎 Vezi detalii zi")

    date_disponibile = df["data"].tolist()
    data_selectata = st.selectbox("Selectează ziua", options=date_disponibile)

    if data_selectata:
        rand = df[df["data"] == data_selectata].iloc[0]

        tip = rand.get("tip_zi","")
        if tip == "LIVE":
            st.success("🟢 LIVE TRADING")
        elif tip == "BACKTESTING":
            st.info("🔵 BACKTESTING")

        c1, c2, c3 = st.columns(3)
        c1.metric("Zi", rand.get("zi",""))
        c2.metric("NY Deschide", rand.get("ny_deschide",""))
        c3.metric("Direcție NY", rand.get("directie_ny",""))

        c1, c2 = st.columns(2)
        with c1:
            st.markdown("**◀ Înainte de NY**")
            st.write(f"Bias Daily: **{rand.get('bias_daily','')}**")
            st.write(f"Bias 4H: **{rand.get('bias_4h','')}**")
            st.write(f"Bias 1H: **{rand.get('bias_1h','')}**")
            st.write(f"Bias 15min: **{rand.get('bias_15min','')}**")
            st.write(f"Bias 5min: **{rand.get('bias_5min','')}**")
        with c2:
            st.markdown("**🌍 Sesiuni & Lichiditate**")
            st.write(f"Londra lichiditate: **{rand.get('londra_lichiditate','')}**")
            st.write(f"Ce a luat: **{rand.get('londra_ce_a_luat','')}**")
            st.write(f"Daily High: **{rand.get('daily_high','')}**")
            st.write(f"Daily Low: **{rand.get('daily_low','')}**")
            st.write(f"PDH: **{rand.get('pdh','')}**")
            st.write(f"PDL: **{rand.get('pdl','')}**")

        if rand.get("note"):
            st.markdown("**📝 Note**")
            st.info(rand["note"])
        st.markdown("---")
        st.subheader("Editeaza ziua")

        with st.form("edit_zi"):
            col_data, col_info = st.columns([1, 3])
            with col_data:
                data_dt = datetime.datetime.strptime(rand.get("data"), "%Y-%m-%d").date()
                data_selectata_edit = st.date_input(
                    "Data",
                    value=data_dt,
                    min_value=datetime.date(2026, 1, 1),
                    max_value=datetime.date(2030, 12, 31)
                )

            zi_ro = ["Luni", "Marti", "Miercuri", "Joi", "Vineri", "Sambata", "Duminica"]
            zi = zi_ro[data_selectata_edit.weekday()]

            with col_info:
                st.markdown("<br>", unsafe_allow_html=True)
                c1, c2, c3, c4 = st.columns(4)
                c1.metric("Data", data_selectata_edit.strftime("%d.%m.%Y"))
                c2.metric("Zi", zi)
                c3.metric("Luna", data_selectata_edit.strftime("%B %Y"))
                c4.selectbox("Tip Zi", ["LIVE", "BACKTESTING"],
                             index=0 if rand.get("tip_zi") == "LIVE" else 1,
                             key="edit_tip_zi")

            tip_zi = st.session_state.get("edit_tip_zi", rand.get("tip_zi") or "BACKTESTING")

            st.markdown("**NY Deschide**")
            ny_deschide = st.selectbox("NY Deschide la ora:", ["16:30", "15:30"],
                                       index=0 if rand.get("ny_deschide") == "16:30" else 1,
                                       key="edit_ny_deschide")

            st.markdown("**Bias**")
            bias_options = ["", "BULLISH", "BEARISH", "NEUTRAL", "SKIP"]
            c1, c2, c3, c4, c5 = st.columns(5)
            bias_daily = c1.selectbox("Daily", bias_options, index=bias_options.index(rand.get("bias_daily") or ""), key="edit_bias_daily")
            bias_4h = c2.selectbox("4H", bias_options, index=bias_options.index(rand.get("bias_4h") or ""), key="edit_bias_4h")
            bias_1h = c3.selectbox("1H", bias_options, index=bias_options.index(rand.get("bias_1h") or ""), key="edit_bias_1h")
            bias_15min = c4.selectbox("15min", bias_options, index=bias_options.index(rand.get("bias_15min") or ""), key="edit_bias_15min")
            bias_5min = c5.selectbox("5min", bias_options, index=bias_options.index(rand.get("bias_5min") or ""), key="edit_bias_5min")

            st.markdown("**Sesiuni & Lichiditate**")
            c1, c2, c3 = st.columns(3)
            londra_lich = c1.selectbox("Londra a luat lichiditate?", ["", "DA", "NU"],
                                       index=["", "DA", "NU"].index(rand.get("londra_lichiditate") or ""),
                                       key="edit_londra_lich")
            londra_ce = c2.selectbox("Ce a luat?", ["", "High Asia", "Low Asia", "High + Low", "Nimic", "N/A"],
                                     index=["", "High Asia", "Low Asia", "High + Low", "Nimic", "N/A"].index(rand.get("londra_ce_a_luat") or ""),
                                     key="edit_londra_ce")
            directie_ny = c3.selectbox("Directie asteptata NY", ["", "BULLISH", "BEARISH", "NECLAR"],
                                       index=["", "BULLISH", "BEARISH", "NECLAR"].index(rand.get("directie_ny") or ""),
                                       key="edit_directie_ny")

            st.markdown("**Daily & Previous Daily**")
            c1, c2, c3, c4 = st.columns(4)
            daily_high = c1.selectbox("Daily High", ["", "Atins", "Neatins", "N/A"],
                                      index=["", "Atins", "Neatins", "N/A"].index(rand.get("daily_high") or ""),
                                      key="edit_daily_high")
            daily_low = c2.selectbox("Daily Low", ["", "Atins", "Neatins", "N/A"],
                                     index=["", "Atins", "Neatins", "N/A"].index(rand.get("daily_low") or ""),
                                     key="edit_daily_low")
            pdh = c3.selectbox("PDH (Prev. Daily High)", ["", "Atins", "Neatins", "N/A"],
                               index=["", "Atins", "Neatins", "N/A"].index(rand.get("pdh") or ""),
                               key="edit_pdh")
            pdl = c4.selectbox("PDL (Prev. Daily Low)", ["", "Atins", "Neatins", "N/A"],
                               index=["", "Atins", "Neatins", "N/A"].index(rand.get("pdl") or ""),
                               key="edit_pdl")

            note = st.text_area("Note", value=rand.get("note") or "", height=120, key="edit_note")

            salveaza = st.form_submit_button("Salveaza modificarile")

        if salveaza:
            zi_data = {
                "data": data_selectata_edit.strftime("%Y-%m-%d"),
                "zi": zi,
                "an": data_selectata_edit.year,
                "luna": data_selectata_edit.month,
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
                "note": note,
            }
            update_zi(int(rand["id"]), zi_data)
            st.success("Zi actualizata cu succes.")
            st.rerun()

        st.markdown("---")

        trades = get_trades_by_zi(rand["id"])

        if trades.empty:
            st.info("Nu există trade-uri salvate pentru această zi.")
        else:
            st.subheader(f"▶ {len(trades)} Trade-uri")

            for _, trade in trades.iterrows():
                outcome = trade.get("outcome","")
                icon = {"WIN":"✅","LOSS":"❌","BE":"➖"}.get(outcome,"🔹")

                with st.expander(f"{icon} Trade {int(trade['numar_trade'])} — {outcome} | {trade.get('tip_entry','')} | R:R: {trade.get('rr') or '—'}"):
                    c1, c2, c3 = st.columns(3)
                    c1.metric("Outcome", outcome)
                    c2.metric("Tip Entry", trade.get("tip_entry","—"))
                    c3.metric("R:R", f"{trade.get('rr') or '—'}R")

                    c1, c2, c3, c4, c5 = st.columns(5)
                    c1.write(f"CHoCH: **{trade.get('choch_format','')}**")
                    c2.write(f"FVG: **{trade.get('fvg','')}**")
                    c3.write(f"OB: **{trade.get('ob','')}**")
                    c4.write(f"Zonă Extremă: **{trade.get('zona_extrema','')}**")
                    c5.write(f"FVA: **{trade.get('fva','')}**")

                    if trade.get("screenshot_paths"):
                        raw_paths = str(trade["screenshot_paths"]).split(",")
                        valid_paths = []
                        for p in raw_paths:
                            p = p.strip()
                            if not p:
                                continue
                            if os.path.exists(p):
                                valid_paths.append(p)
                            else:
                                filename = os.path.basename(p)
                                local = os.path.join(SCREENSHOTS_DIR, filename)
                                if os.path.exists(local):
                                    valid_paths.append(local)

                        if valid_paths:
                            st.markdown("**Screenshot-uri (grid)**")
                            cols_img = st.columns(min(len(valid_paths), 3))
                            for idx, path in enumerate(valid_paths):
                                with cols_img[idx % 3]:
                                    st.image(path, caption=f"Screenshot {idx+1}", use_container_width=True)

                            with st.expander("Vezi pozele la calitate maxima"):
                                for idx, path in enumerate(valid_paths):
                                    st.image(path, caption=f"Screenshot {idx+1}", use_container_width=True)
                        else:
                            st.warning("⚠️ Pozele nu au fost găsite.")

        st.markdown("---")
        if st.button("🗑️ Șterge această zi", type="secondary"):
            sterge_zi(int(rand["id"]))
            st.success("Zi ștearsă!")
            import time; time.sleep(1)
            st.rerun()

def datetime_luna(nr):
    luni = {1:"Ianuarie",2:"Februarie",3:"Martie",4:"Aprilie",
            5:"Mai",6:"Iunie",7:"Iulie",8:"August",
            9:"Septembrie",10:"Octombrie",11:"Noiembrie",12:"Decembrie"}
    return luni.get(nr, str(nr))

