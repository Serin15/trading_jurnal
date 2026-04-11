import streamlit as st
import pandas as pd
import plotly.graph_objects as go
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from database import (
    get_toate_conturile, salveaza_cont, sterge_cont, get_trades_financiar, get_connection
)

LUNI = {1:"Ianuarie",2:"Februarie",3:"Martie",4:"Aprilie",
        5:"Mai",6:"Iunie",7:"Iulie",8:"August",
        9:"Septembrie",10:"Octombrie",11:"Noiembrie",12:"Decembrie"}

STATUS_OPTIUNI = ["Activ", "În curs", "Passed", "Funded", "Breached", "Blown"]

STATUS_CULORI = {
    "Activ":    "#00ff88",
    "În curs":  "#f0a500",
    "Passed":   "#7c6af7",
    "Funded":   "#00bfff",
    "Breached": "#ff8800",
    "Blown":    "#ff4444",
}

def calculeaza_pnl_per_cont(df_fin, cont_id):
    if df_fin.empty:
        return 0.0
    df = df_fin[df_fin["cont_id"] == cont_id]
    if df.empty:
        return 0.0
    return round(df["profit_dolari"].sum(), 2)

def show():
    st.title("💰 Capital & P&L")
    st.markdown("---")

    tab1, tab2, tab3 = st.tabs(["🏦 Conturi", "📅 P&L Lunar", "📈 Evoluție Capital"])

    df_conturi   = get_toate_conturile()
    df_fin_toate = get_trades_financiar()

    # ──────────────────────────────────────────
    # TAB 1 — CONTURI
    # ──────────────────────────────────────────
    with tab1:
        st.markdown('<div class="section-header">🏦 CONTURILE MELE</div>', unsafe_allow_html=True)

        if not df_conturi.empty:
            for _, cont in df_conturi.iterrows():
                pnl_auto      = calculeaza_pnl_per_cont(df_fin_toate, cont["id"])
                balanta_start = float(cont["balanta_start"]) if pd.notna(cont["balanta_start"]) else 0.0
                balanta_reala = balanta_start + pnl_auto
                pnl_pct       = (pnl_auto / balanta_start * 100) if balanta_start > 0 else 0.0
                culoare_pnl   = "#00ff88" if pnl_auto >= 0 else "#ff4444"
                status_curent = cont["status"] if cont["status"] in STATUS_OPTIUNI else "Activ"
                culoare_status = STATUS_CULORI.get(status_curent, "#e0e0e0")

                # Card vizual
                st.markdown(f"""
                    <div style="background:#1a1a1a;border:1px solid #2a2a2a;border-left:4px solid {culoare_status};
                                border-radius:12px;padding:20px;margin-bottom:8px">
                        <div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:16px">
                            <div>
                                <span style="font-size:17px;font-weight:700;color:#e0e0e0">{cont['nume']}</span>
                                <span style="margin-left:12px;font-size:11px;color:#888;background:#0d0d0d;
                                             padding:2px 10px;border-radius:4px">{cont['tip']}</span>
                                <span style="margin-left:6px;font-size:12px;color:#666">{cont['firma'] or ''}</span>
                            </div>
                            <span style="color:{culoare_status};font-weight:700;font-size:14px;
                                         background:{culoare_status}22;padding:4px 12px;border-radius:6px">
                                {status_curent}
                            </span>
                        </div>
                        <div style="display:grid;grid-template-columns:repeat(4,1fr);gap:20px">
                            <div>
                                <div style="font-size:10px;color:#555;letter-spacing:1px;margin-bottom:4px">MĂRIME CONT</div>
                                <div style="font-size:20px;color:#e0e0e0;font-weight:600">${cont['marime']:,.0f}</div>
                            </div>
                            <div>
                                <div style="font-size:10px;color:#555;letter-spacing:1px;margin-bottom:4px">BALANȚĂ START</div>
                                <div style="font-size:20px;color:#e0e0e0;font-weight:600">${balanta_start:,.2f}</div>
                            </div>
                            <div>
                                <div style="font-size:10px;color:#555;letter-spacing:1px;margin-bottom:4px">BALANȚĂ CURENTĂ</div>
                                <div style="font-size:20px;color:#00ff88;font-weight:600">${balanta_reala:,.2f}</div>
                            </div>
                            <div>
                                <div style="font-size:10px;color:#555;letter-spacing:1px;margin-bottom:4px">P&L TOTAL</div>
                                <div style="font-size:20px;color:{culoare_pnl};font-weight:600">
                                    ${pnl_auto:+,.2f} <span style="font-size:13px">({pnl_pct:+.1f}%)</span>
                                </div>
                            </div>
                        </div>
                    </div>
                """, unsafe_allow_html=True)

                # Stats trades
                if not df_fin_toate.empty:
                    trades_cont = df_fin_toate[df_fin_toate["cont_id"] == cont["id"]]
                    if not trades_cont.empty:
                        wins   = (trades_cont["outcome"] == "WIN").sum()
                        losses = (trades_cont["outcome"] == "LOSS").sum()
                        total  = wins + losses
                        wr     = round(wins / total * 100, 1) if total > 0 else 0
                        st.caption(f"📊 {total} trades — {wins} WIN / {losses} LOSS — Winrate: {wr}%")

                # Schimbare status direct vizibil
                col_status, col_sterge = st.columns([3, 1])
                with col_status:
                    idx_curent = STATUS_OPTIUNI.index(status_curent) if status_curent in STATUS_OPTIUNI else 0
                    nou_status = st.selectbox(
                        f"Status cont",
                        STATUS_OPTIUNI,
                        index=idx_curent,
                        key=f"status_{cont['id']}",
                        help="Activ / În curs / Passed / Funded / Breached / Blown"
                    )
                    if nou_status != status_curent:
                        conn_db = get_connection()
                        conn_db.execute("UPDATE conturi SET status = ? WHERE id = ?",
                                        (nou_status, int(cont["id"])))
                        conn_db.commit()
                        conn_db.close()
                        st.rerun()

                with col_sterge:
                    st.markdown("<br>", unsafe_allow_html=True)
                    if st.button("🗑️ Șterge", key=f"del_{cont['id']}", type="secondary"):
                        sterge_cont(cont["id"])
                        st.rerun()

                st.markdown("---")

        else:
            st.info("Nu ai niciun cont adăugat încă. Adaugă primul cont mai jos.")

        # Formular cont nou
        st.markdown('<div class="section-header section-header-purple">➕ ADAUGĂ CONT NOU</div>', unsafe_allow_html=True)
        with st.form("form_cont_nou", clear_on_submit=True):
            c1, c2, c3 = st.columns(3)
            nume   = c1.text_input("Nume cont", placeholder="Ex: Apex #1, FTMO Main")
            tip    = c2.selectbox("Tip", ["Challenge", "Funded", "Personal", "Demo"])
            firma  = c3.text_input("Firmă", placeholder="Ex: Apex, FTMO, MFF, Topstep")

            c1, c2, c3, c4 = st.columns(4)
            marime        = c1.number_input("Mărime cont ($)", min_value=0.0, step=1000.0, value=50000.0)
            balanta_start = c2.number_input("Balanță start ($)", min_value=0.0, step=100.0, value=50000.0)
            status        = c3.selectbox("Status", STATUS_OPTIUNI)
            data_start    = c4.date_input("Data start")

            submitted = st.form_submit_button("➕ Adaugă Cont", type="primary", use_container_width=True)
            if submitted:
                if not nume:
                    st.error("Completează numele contului!")
                else:
                    salveaza_cont({
                        "nume": nume, "tip": tip, "firma": firma,
                        "marime": marime, "balanta_start": balanta_start,
                        "balanta_curenta": balanta_start,
                        "status": status,
                        "data_start": data_start.strftime("%Y-%m-%d")
                    })
                    st.success(f"✅ Contul '{nume}' a fost adăugat!")
                    st.rerun()

    # ──────────────────────────────────────────
    # TAB 2 — P&L LUNAR
    # ──────────────────────────────────────────
    with tab2:
        st.markdown('<div class="section-header">📅 P&L PE LUNI</div>', unsafe_allow_html=True)

        if df_fin_toate.empty:
            st.info("Nu ai trade-uri cu date financiare încă. Completează câmpul Risc $ când adaugi un trade.")
            return

        optiuni = ["Toate"] + (df_conturi["nume"].tolist() if not df_conturi.empty else [])
        filtru  = st.selectbox("Filtru cont", optiuni, key="filtru_pnl")

        df_fin = df_fin_toate.copy()
        if filtru != "Toate" and not df_conturi.empty:
            cont_id_sel = int(df_conturi[df_conturi["nume"] == filtru]["id"].values[0])
            df_fin = df_fin[df_fin["cont_id"] == cont_id_sel]

        if df_fin.empty:
            st.info("Nu ai trade-uri pentru acest cont.")
            return

        # Sumar general
        pnl_total_gen    = df_fin["profit_dolari"].sum()
        total_riscat_gen = df_fin["risc_dolari"].sum()
        wins_t  = (df_fin["outcome"] == "WIN").sum()
        losses_t = (df_fin["outcome"] == "LOSS").sum()
        wr_t    = round(wins_t / (wins_t + losses_t) * 100, 1) if (wins_t + losses_t) > 0 else 0

        c1, c2, c3, c4 = st.columns(4)
        c1.metric("P&L Total",     f"${pnl_total_gen:+,.2f}")
        c2.metric("Total Riscat",  f"${total_riscat_gen:,.2f}")
        c3.metric("Total Trades",  len(df_fin))
        c4.metric("Winrate",       f"{wr_t}%")
        st.markdown("---")

        # Calcul lunar
        lunar = df_fin.groupby(["an", "luna"]).agg(
            nr_trades    = ("id",           "count"),
            wins         = ("outcome",       lambda x: (x == "WIN").sum()),
            losses       = ("outcome",       lambda x: (x == "LOSS").sum()),
            pnl_net      = ("profit_dolari", "sum"),
            total_riscat = ("risc_dolari",   "sum"),
            risc_mediu   = ("risc_dolari",   "mean"),
            rr_mediu     = ("rr",            lambda x: x[x > 0].mean()),
        ).reset_index()

        lunar["winrate"]  = (lunar["wins"] / lunar["nr_trades"] * 100).round(1)
        lunar["luna_str"] = lunar["luna"].map(LUNI) + " " + lunar["an"].astype(str)
        lunar = lunar.sort_values(["an","luna"], ascending=False)

        for _, row in lunar.iterrows():
            emoji   = "🟢" if row["pnl_net"] >= 0 else "🔴"
            culoare = "#00ff88" if row["pnl_net"] >= 0 else "#ff4444"

            st.markdown(f"### {emoji} {row['luna_str']}")
            c1, c2, c3, c4, c5, c6, c7 = st.columns(7)
            c1.metric("P&L Net",      f"${row['pnl_net']:+,.2f}")
            c2.metric("Total riscat", f"${row['total_riscat']:,.2f}" if pd.notna(row['total_riscat']) else "-")
            c3.metric("Risc mediu",   f"${row['risc_mediu']:,.2f}" if pd.notna(row['risc_mediu']) else "-")
            c4.metric("R:R Mediu",    f"{row['rr_mediu']:.2f}R" if pd.notna(row['rr_mediu']) else "-")
            c5.metric("Winrate",      f"{row['winrate']}%")
            c6.metric("WIN-uri",      int(row["wins"]))
            c7.metric("LOSS-uri",     int(row["losses"]))

            max_val = lunar["pnl_net"].abs().max() or 1
            pct     = abs(row["pnl_net"]) / max_val * 100
            st.markdown(f"""
                <div style="background:#1a1a1a;border-radius:6px;height:8px;margin-bottom:4px">
                    <div style="background:{culoare};width:{pct:.0f}%;height:8px;border-radius:6px"></div>
                </div>
            """, unsafe_allow_html=True)
            st.markdown("---")

    # ──────────────────────────────────────────
    # TAB 3 — EVOLUTIE CAPITAL
    # ──────────────────────────────────────────
    with tab3:
        st.markdown('<div class="section-header">📈 EVOLUȚIE CAPITAL</div>', unsafe_allow_html=True)

        if df_fin_toate.empty:
            st.info("Nu ai trade-uri cu date financiare încă.")
            return

        optiuni2 = df_conturi["nume"].tolist() if not df_conturi.empty else []
        if not optiuni2:
            st.info("Adaugă un cont mai întâi.")
            return

        filtru2   = st.selectbox("Cont", optiuni2, key="filtru_ev")
        cont_sel  = df_conturi[df_conturi["nume"] == filtru2].iloc[0]
        balanta_start = float(cont_sel["balanta_start"]) if pd.notna(cont_sel["balanta_start"]) else 0.0

        df_ev = df_fin_toate[df_fin_toate["cont_id"] == cont_sel["id"]].copy()

        if df_ev.empty:
            st.info("Nu ai trade-uri înregistrate pentru acest cont.")
            return

        df_ev = df_ev.sort_values("data").reset_index(drop=True)
        df_ev["capital_cumulat"] = balanta_start + df_ev["profit_dolari"].cumsum()
        df_ev["trade_nr"]        = range(1, len(df_ev) + 1)
        df_ev["peak"]            = df_ev["capital_cumulat"].cummax()
        df_ev["dd"]              = df_ev["capital_cumulat"] - df_ev["peak"]

        capital_final = df_ev["capital_cumulat"].iloc[-1]
        pnl_total     = capital_final - balanta_start
        pnl_pct       = pnl_total / balanta_start * 100 if balanta_start > 0 else 0
        max_dd        = df_ev["dd"].min()
        max_dd_pct    = max_dd / balanta_start * 100 if balanta_start > 0 else 0

        c1, c2, c3, c4 = st.columns(4)
        c1.metric("Balanță Start",   f"${balanta_start:,.2f}")
        c2.metric("Balanță Curentă", f"${capital_final:,.2f}", delta=f"{pnl_pct:+.1f}%")
        c3.metric("P&L Total",       f"${pnl_total:+,.2f}")
        c4.metric("Max Drawdown",    f"${max_dd:,.2f}", delta=f"{max_dd_pct:.1f}%", delta_color="inverse")

        st.markdown("---")

        # Curba capital
        st.markdown('<div class="section-header section-header-purple">📈 CURBA DE CAPITAL</div>', unsafe_allow_html=True)
        culori_puncte = ["#00ff88" if o == "WIN" else "#ff4444" if o == "LOSS" else "#f0a500"
                         for o in df_ev["outcome"]]

        fig = go.Figure()
        fig.add_trace(go.Scatter(
            x=df_ev["trade_nr"],
            y=df_ev["capital_cumulat"],
            mode="lines+markers",
            line=dict(color="#00ff88", width=2),
            marker=dict(color=culori_puncte, size=10, line=dict(width=1, color="#0d0d0d")),
            hovertemplate="Trade #%{x}<br>Capital: $%{y:,.2f}<extra></extra>",
            name="Capital"
        ))
        fig.add_hline(y=balanta_start, line_dash="dash",
                      line_color="#444", annotation_text="Start",
                      annotation_font_color="#666")
        fig.update_layout(
            xaxis_title="Nr. Trade", yaxis_title="Capital ($)",
            margin=dict(t=20, b=20),
            plot_bgcolor="#0d0d0d", paper_bgcolor="#0d0d0d",
            font=dict(color="#e0e0e0"),
            xaxis=dict(gridcolor="#1a1a1a", tickmode="linear"),
            yaxis=dict(gridcolor="#1a1a1a")
        )
        st.plotly_chart(fig, use_container_width=True)

        # Bar chart lunar
        st.markdown('<div class="section-header section-header-amber">📊 P&L LUNAR</div>', unsafe_allow_html=True)
        df_ev["luna_str"] = df_ev["luna"].map(LUNI) + " " + df_ev["an"].astype(str)
        lunar_ev = df_ev.groupby(["an","luna","luna_str"])["profit_dolari"].sum().reset_index()
        lunar_ev = lunar_ev.sort_values(["an","luna"])
        lunar_ev["culoare"] = lunar_ev["profit_dolari"].apply(lambda x: "#00ff88" if x >= 0 else "#ff4444")

        fig2 = go.Figure(go.Bar(
            x=lunar_ev["luna_str"],
            y=lunar_ev["profit_dolari"],
            marker_color=lunar_ev["culoare"],
            hovertemplate="%{x}<br>P&L: $%{y:+,.2f}<extra></extra>"
        ))
        fig2.add_hline(y=0, line_color="#444")
        fig2.update_layout(
            xaxis_title="", yaxis_title="P&L ($)",
            margin=dict(t=20, b=20),
            plot_bgcolor="#0d0d0d", paper_bgcolor="#0d0d0d",
            font=dict(color="#e0e0e0"),
            xaxis=dict(gridcolor="#1a1a1a"),
            yaxis=dict(gridcolor="#1a1a1a")
        )
        st.plotly_chart(fig2, use_container_width=True)

        # Drawdown
        st.markdown('<div class="section-header section-header-red">📉 DRAWDOWN</div>', unsafe_allow_html=True)
        fig3 = go.Figure()
        fig3.add_trace(go.Scatter(
            x=df_ev["trade_nr"],
            y=df_ev["dd"],
            fill="tozeroy",
            fillcolor="rgba(255,68,68,0.15)",
            line=dict(color="#ff4444", width=1.5),
            hovertemplate="Trade #%{x}<br>Drawdown: $%{y:,.2f}<extra></extra>",
            name="Drawdown"
        ))
        fig3.add_hline(y=0, line_color="#444")
        fig3.update_layout(
            xaxis_title="Nr. Trade", yaxis_title="Drawdown ($)",
            margin=dict(t=20, b=20),
            plot_bgcolor="#0d0d0d", paper_bgcolor="#0d0d0d",
            font=dict(color="#e0e0e0"),
            xaxis=dict(gridcolor="#1a1a1a", tickmode="linear"),
            yaxis=dict(gridcolor="#1a1a1a")
        )
        st.plotly_chart(fig3, use_container_width=True)