import streamlit as st
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import pandas as pd
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from database import get_toate_zilele, get_trades_by_zi, get_zile_filtrate

def show():
    st.title("📊 Statistici")
    st.markdown("---")

    # Filtre
    c1, c2, c3 = st.columns(3)
    an_filter  = c1.selectbox("An", ["Toate", 2026, 2027, 2028], key="stat_an")
    luna_filter = c2.selectbox("Luna", ["Toate",1,2,3,4,5,6,7,8,9,10,11,12],
                               key="stat_luna",
                               format_func=lambda x: x if x == "Toate" else luna_nume(x))
    tip_filter = c3.selectbox("Tip Zi", ["Toate","LIVE","BACKTESTING"], key="stat_tip")

    an   = None if an_filter == "Toate" else an_filter
    luna = None if luna_filter == "Toate" else luna_filter
    tip  = None if tip_filter == "Toate" else tip_filter

    df_zile = get_zile_filtrate(an=an, luna=luna, tip_zi=tip)

    if df_zile.empty:
        st.info("Nu ai zile salvate cu aceste filtre.")
        return

    toate_trades = []
    for _, zi in df_zile.iterrows():
        trades = get_trades_by_zi(zi["id"])
        if not trades.empty:
            trades["data"]             = zi["data"]
            trades["zi"]               = zi["zi"]
            trades["tip_zi"]           = zi["tip_zi"]
            trades["bias_daily"]       = zi["bias_daily"]
            trades["londra_ce_a_luat"] = zi["londra_ce_a_luat"]
            trades["directie_ny"]      = zi["directie_ny"]
            trades["daily_high"]       = zi.get("daily_high", "")
            trades["daily_low"]        = zi.get("daily_low", "")
            trades["pdh"]              = zi.get("pdh", "")
            trades["pdl"]              = zi.get("pdl", "")
            toate_trades.append(trades)

    if not toate_trades:
        st.info("Nu ai niciun trade salvat.")
        return

    df = pd.concat(toate_trades, ignore_index=True)
    df_trades = df[df["outcome"].isin(["WIN","LOSS","BE"])].copy()

    if df_trades.empty:
        st.info("Nu ai niciun trade cu outcome salvat.")
        return

    wins    = len(df_trades[df_trades["outcome"] == "WIN"])
    losses  = len(df_trades[df_trades["outcome"] == "LOSS"])
    total   = wins + losses
    winrate = round(wins / total * 100, 1) if total > 0 else 0
    rr_mediu = df_trades[df_trades["outcome"] == "WIN"]["rr"].mean()
    rr_mediu = round(rr_mediu, 2) if pd.notna(rr_mediu) else 0
    be_uri  = len(df_trades[df_trades["outcome"] == "BE"])

    # Metric cards
    c1, c2, c3, c4, c5, c6 = st.columns(6)
    c1.metric("Total Trade-uri", total)
    c2.metric("WIN-uri", wins)
    c3.metric("LOSS-uri", losses)
    c4.metric("BE-uri", be_uri)
    c5.metric("Winrate", f"{winrate}%", delta="Bun" if winrate >= 60 else "Sub target")
    c6.metric("R:R Mediu", f"{rr_mediu}R")

    if tip_filter == "LIVE":
        st.success("🟢 Statistici LIVE TRADING")
    elif tip_filter == "BACKTESTING":
        st.info("🔵 Statistici BACKTESTING")
    else:
        st.markdown("📊 Statistici combinate LIVE + BACKTESTING")

    st.markdown("---")

    # ── GRAFICE GENERALE ──
    c1, c2 = st.columns(2)

    with c1:
        st.subheader("Win / Loss / BE")
        counts = df_trades["outcome"].value_counts()
        fig = px.pie(
            values=counts.values, names=counts.index,
            color=counts.index,
            color_discrete_map={"WIN":"#1D9E75","LOSS":"#D85A30","BE":"#BA7517"},
            hole=0.4
        )
        fig.update_layout(margin=dict(t=20,b=20))
        st.plotly_chart(fig, use_container_width=True)

    with c2:
        st.subheader("Winrate pe Tip Entry")
        entry_types = ["IFVG","CISD","Rupere Structură"]
        wr_entry = []
        for et in entry_types:
            sub = df_trades[df_trades["tip_entry"] == et]
            w = len(sub[sub["outcome"] == "WIN"])
            l = len(sub[sub["outcome"] == "LOSS"])
            wr = round(w/(w+l)*100, 1) if (w+l) > 0 else 0
            wr_entry.append({"Entry": et, "Winrate": wr, "Total": w+l})
        df_entry = pd.DataFrame(wr_entry)
        fig2 = px.bar(df_entry, x="Entry", y="Winrate",
                      color="Winrate",
                      color_continuous_scale=["#D85A30","#BA7517","#1D9E75"],
                      text="Winrate", range_y=[0,100])
        fig2.update_traces(texttemplate='%{text}%', textposition='outside')
        fig2.update_layout(margin=dict(t=20,b=20), coloraxis_showscale=False)
        st.plotly_chart(fig2, use_container_width=True)

    c1, c2 = st.columns(2)

    with c1:
        st.subheader("Winrate pe Zi a Săptămânii")
        zile = ["Luni","Marți","Miercuri","Joi","Vineri"]
        wr_zi = []
        for zi in zile:
            sub = df_trades[df_trades["zi"] == zi]
            w = len(sub[sub["outcome"] == "WIN"])
            l = len(sub[sub["outcome"] == "LOSS"])
            wr = round(w/(w+l)*100, 1) if (w+l) > 0 else 0
            wr_zi.append({"Zi": zi, "Winrate": wr})
        df_zi = pd.DataFrame(wr_zi)
        fig3 = px.bar(df_zi, x="Zi", y="Winrate",
                      color="Winrate",
                      color_continuous_scale=["#D85A30","#BA7517","#1D9E75"],
                      text="Winrate", range_y=[0,100])
        fig3.update_traces(texttemplate='%{text}%', textposition='outside')
        fig3.update_layout(margin=dict(t=20,b=20), coloraxis_showscale=False)
        st.plotly_chart(fig3, use_container_width=True)

    with c2:
        st.subheader("Londra — Ce a Luat")
        londra = df_zile[
            df_zile["londra_ce_a_luat"].notna() &
            (df_zile["londra_ce_a_luat"] != "") &
            (df_zile["londra_ce_a_luat"] != "N/A") &
            (df_zile["londra_ce_a_luat"] != "Nimic")
        ]
        if not londra.empty:
            counts_l = londra["londra_ce_a_luat"].value_counts()
            fig4 = px.pie(
                values=counts_l.values, names=counts_l.index,
                color=counts_l.index,
                color_discrete_map={
                    "High Asia":"#534AB7",
                    "Low Asia":"#BA7517",
                    "High + Low":"#D85A30"
                },
                hole=0.4
            )
            fig4.update_layout(margin=dict(t=20,b=20))
            st.plotly_chart(fig4, use_container_width=True)
        else:
            st.info("Nu ai date despre Londra încă.")

    st.markdown("---")

    # ── SECTIUNE NOUA: DAILY & PREVIOUS DAILY ──
    st.subheader("📊 Analiză NY — Daily & Previous Daily")
    st.caption("Corelația dintre ce a atins NY și rezultatul trade-urilor tale")

    campuri_ny = {
        "daily_high": "Daily High",
        "daily_low":  "Daily Low",
        "pdh":        "PDH (Prev. Daily High)",
        "pdl":        "PDL (Prev. Daily Low)",
    }

    # Grafic 1 — Distributie Atins/Neatins pentru fiecare camp
    st.markdown("#### Cât de des atinge NY fiecare nivel?")
    c1, c2 = st.columns(2)

    cols_grafic = [c1, c2, c1, c2]
    for idx, (camp, label) in enumerate(campuri_ny.items()):
        col = cols_grafic[idx]
        with col:
            if camp in df_zile.columns:
                data_camp = df_zile[
                    df_zile[camp].notna() &
                    (df_zile[camp] != "") &
                    (df_zile[camp] != "N/A")
                ][camp].value_counts()

                if not data_camp.empty:
                    fig = px.pie(
                        values=data_camp.values,
                        names=data_camp.index,
                        title=label,
                        color=data_camp.index,
                        color_discrete_map={
                            "Atins":   "#1D9E75",
                            "Neatins": "#D85A30",
                        },
                        hole=0.4
                    )
                    fig.update_layout(margin=dict(t=40,b=10))
                    st.plotly_chart(fig, use_container_width=True)
                else:
                    st.info(f"Nu ai date pentru {label} încă.")
            else:
                st.info(f"Nu ai date pentru {label} încă.")

    st.markdown("---")

    # Grafic 2 — Winrate cand e Atins vs Neatins
    st.markdown("#### Winrate când nivelul e Atins vs Neatins")
    st.caption("Asta îți arată exact în ce context câștigi mai mult")

    wr_ny_data = []
    for camp, label in campuri_ny.items():
        if camp not in df_trades.columns:
            continue
        for status in ["Atins", "Neatins"]:
            sub = df_trades[df_trades[camp] == status]
            w = len(sub[sub["outcome"] == "WIN"])
            l = len(sub[sub["outcome"] == "LOSS"])
            total_sub = w + l
            wr = round(w / total_sub * 100, 1) if total_sub > 0 else None
            if wr is not None:
                wr_ny_data.append({
                    "Nivel": label,
                    "Status": status,
                    "Winrate": wr,
                    "Total trades": total_sub
                })

    if wr_ny_data:
        df_wr_ny = pd.DataFrame(wr_ny_data)
        fig_wr = px.bar(
            df_wr_ny,
            x="Nivel",
            y="Winrate",
            color="Status",
            barmode="group",
            text="Winrate",
            color_discrete_map={
                "Atins":   "#1D9E75",
                "Neatins": "#D85A30",
            },
            range_y=[0, 100],
            hover_data=["Total trades"]
        )
        fig_wr.update_traces(texttemplate='%{text}%', textposition='outside')
        fig_wr.update_layout(
            margin=dict(t=20, b=20),
            legend_title_text="",
            xaxis_title="",
            yaxis_title="Winrate %"
        )
        st.plotly_chart(fig_wr, use_container_width=True)
    else:
        st.info("Nu ai suficiente date pentru acest grafic încă. Adaugă câteva zile cu Daily High/Low completat.")

    st.markdown("---")

    # Grafic 3 — Heatmap: Combinatii Daily High + Daily Low
    st.markdown("#### Combinații NY — ce se întâmplă când atinge ambele / unul / niciunul?")

    if "daily_high" in df_trades.columns and "daily_low" in df_trades.columns:
        df_combo = df_trades[
            df_trades["daily_high"].isin(["Atins","Neatins"]) &
            df_trades["daily_low"].isin(["Atins","Neatins"])
        ].copy()

        if not df_combo.empty:
            df_combo["Combinatie"] = df_combo["daily_high"] + " High / " + df_combo["daily_low"] + " Low"
            combo_stats = []
            for combo in df_combo["Combinatie"].unique():
                sub = df_combo[df_combo["Combinatie"] == combo]
                w = len(sub[sub["outcome"] == "WIN"])
                l = len(sub[sub["outcome"] == "LOSS"])
                total_c = w + l
                wr = round(w / total_c * 100, 1) if total_c > 0 else 0
                combo_stats.append({"Combinatie": combo, "Winrate": wr, "Total": total_c})

            df_combo_stats = pd.DataFrame(combo_stats).sort_values("Winrate", ascending=False)
            fig_combo = px.bar(
                df_combo_stats,
                x="Combinatie",
                y="Winrate",
                color="Winrate",
                text="Winrate",
                color_continuous_scale=["#D85A30","#BA7517","#1D9E75"],
                range_y=[0,100],
                hover_data=["Total"]
            )
            fig_combo.update_traces(texttemplate='%{text}%', textposition='outside')
            fig_combo.update_layout(
                margin=dict(t=20,b=20),
                coloraxis_showscale=False,
                xaxis_title="",
                yaxis_title="Winrate %"
            )
            st.plotly_chart(fig_combo, use_container_width=True)
        else:
            st.info("Nu ai suficiente date pentru combinații încă.")

    st.markdown("---")

    # ── LIVE vs BACKTESTING ──
    st.subheader("📊 LIVE vs BACKTESTING")
    c1, c2 = st.columns(2)
    for tip, col in [("LIVE", c1), ("BACKTESTING", c2)]:
        sub = df_trades[df_trades["tip_zi"] == tip]
        if not sub.empty:
            w = len(sub[sub["outcome"] == "WIN"])
            l = len(sub[sub["outcome"] == "LOSS"])
            wr = round(w/(w+l)*100,1) if (w+l) > 0 else 0
            rr = sub[sub["outcome"]=="WIN"]["rr"].mean()
            rr = round(rr,2) if pd.notna(rr) else 0
            col.metric(f"{tip} — Winrate", f"{wr}%")
            col.metric(f"{tip} — R:R Mediu", f"{rr}R")
            col.metric(f"{tip} — Total", w+l)
        else:
            col.info(f"Nu ai date {tip}.")

    st.markdown("---")

    # ── EVOLUTIE R:R CUMULAT ──
    st.subheader("Evoluție R:R Cumulat")
    df_rr = df_trades[df_trades["rr"].notna() & (df_trades["rr"] > 0)].copy()
    if not df_rr.empty:
        df_rr = df_rr.sort_values("data")
        df_rr["rr_calc"] = df_rr.apply(
            lambda r: r["rr"] if r["outcome"]=="WIN"
            else -1 if r["outcome"]=="LOSS" else 0, axis=1
        )
        df_rr["rr_cumulat"] = df_rr["rr_calc"].cumsum()
        fig5 = go.Figure()
        fig5.add_trace(go.Scatter(
            x=df_rr["data"], y=df_rr["rr_cumulat"],
            mode="lines+markers",
            line=dict(color="#185FA5", width=2),
            marker=dict(
                color=["#1D9E75" if o=="WIN" else "#D85A30" for o in df_rr["outcome"]],
                size=8
            ),
            name="R:R Cumulat"
        ))
        fig5.add_hline(y=0, line_dash="dash", line_color="#888780")
        fig5.update_layout(margin=dict(t=20,b=20),
                           xaxis_title="Data", yaxis_title="R:R Cumulat")
        st.plotly_chart(fig5, use_container_width=True)
    else:
        st.info("Nu ai date de R:R încă.")

    st.markdown("---")

    # ── TABEL TOATE TRADE-URILE ──
    st.subheader("📋 Toate Trade-urile")
    cols = ["data","zi","tip_zi","bias_daily","londra_ce_a_luat",
            "directie_ny","daily_high","daily_low","pdh","pdl",
            "tip_entry","outcome","rr"]
    cols_ex = [c for c in cols if c in df_trades.columns]

    def color_outcome(val):
        if val == "WIN":  return "background-color: #E1F5EE; color: #1D9E75; font-weight: bold"
        if val == "LOSS": return "background-color: #FAECE7; color: #D85A30; font-weight: bold"
        if val == "BE":   return "background-color: #FAEEDA; color: #BA7517; font-weight: bold"
        return ""

    styled = df_trades[cols_ex].style.map(color_outcome, subset=["outcome"])
    st.dataframe(styled, use_container_width=True, hide_index=True)

def luna_nume(nr):
    luni = {1:"Ianuarie",2:"Februarie",3:"Martie",4:"Aprilie",
            5:"Mai",6:"Iunie",7:"Iulie",8:"August",
            9:"Septembrie",10:"Octombrie",11:"Noiembrie",12:"Decembrie"}
    return luni.get(nr, str(nr))