import sqlite3
import pandas as pd
import os

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.path.join(BASE_DIR, "trading_journal.db")

def get_connection():
    return sqlite3.connect(DB_PATH)

def init_db():
    conn = get_connection()
    c = conn.cursor()
    c.execute("""
        CREATE TABLE IF NOT EXISTS zile (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            data TEXT NOT NULL,
            zi TEXT,
            an INTEGER,
            luna INTEGER,
            tip_zi TEXT,
            ny_deschide TEXT,
            bias_daily TEXT,
            bias_4h TEXT,
            bias_1h TEXT,
            bias_15min TEXT,
            bias_5min TEXT,
            londra_lichiditate TEXT,
            londra_ce_a_luat TEXT,
            directie_ny TEXT,
            daily_high TEXT,
            daily_low TEXT,
            pdh TEXT,
            pdl TEXT,
            note TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)
    c.execute("""
        CREATE TABLE IF NOT EXISTS trades (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            zi_id INTEGER NOT NULL,
            numar_trade INTEGER NOT NULL,
            choch_format TEXT,
            fvg TEXT,
            ob TEXT,
            zona_extrema TEXT,
            fva TEXT,
            tip_entry TEXT,
            outcome TEXT,
            rr REAL,
            screenshot_paths TEXT,
            FOREIGN KEY (zi_id) REFERENCES zile(id)
        )
    """)
    conn.commit()
    conn.close()

def salveaza_zi(data):
    conn = get_connection()
    c = conn.cursor()
    c.execute("""
        INSERT INTO zile (
            data, zi, an, luna, tip_zi, ny_deschide,
            bias_daily, bias_4h, bias_1h, bias_15min, bias_5min,
            londra_lichiditate, londra_ce_a_luat, directie_ny,
            daily_high, daily_low, pdh, pdl, note
        ) VALUES (
            :data, :zi, :an, :luna, :tip_zi, :ny_deschide,
            :bias_daily, :bias_4h, :bias_1h, :bias_15min, :bias_5min,
            :londra_lichiditate, :londra_ce_a_luat, :directie_ny,
            :daily_high, :daily_low, :pdh, :pdl, :note
        )
    """, data)
    zi_id = c.lastrowid
    conn.commit()
    conn.close()
    return zi_id

def salveaza_trade(trade):
    conn = get_connection()
    c = conn.cursor()
    c.execute("""
        INSERT INTO trades (
            zi_id, numar_trade,
            choch_format, fvg, ob, zona_extrema, fva,
            tip_entry, outcome, rr, screenshot_paths
        ) VALUES (
            :zi_id, :numar_trade,
            :choch_format, :fvg, :ob, :zona_extrema, :fva,
            :tip_entry, :outcome, :rr, :screenshot_paths
        )
    """, trade)
    conn.commit()
    conn.close()

def get_toate_zilele():
    conn = get_connection()
    df = pd.read_sql("SELECT * FROM zile ORDER BY data DESC", conn)
    conn.close()
    return df

def get_trades_by_zi(zi_id):
    conn = get_connection()
    df = pd.read_sql(
        "SELECT * FROM trades WHERE zi_id = ? ORDER BY numar_trade",
        conn, params=(int(zi_id),)
    )
    conn.close()
    return df

def sterge_zi(id):
    conn = get_connection()
    c = conn.cursor()
    c.execute("DELETE FROM trades WHERE zi_id = ?", (int(id),))
    c.execute("DELETE FROM zile WHERE id = ?", (int(id),))
    conn.commit()
    conn.close()

def get_zile_filtrate(an=None, luna=None, tip_zi=None):
    conn = get_connection()
    query = "SELECT * FROM zile WHERE 1=1"
    params = []
    if an:
        query += " AND an = ?"
        params.append(an)
    if luna:
        query += " AND luna = ?"
        params.append(luna)
    if tip_zi:
        query += " AND tip_zi = ?"
        params.append(tip_zi)
    query += " ORDER BY data DESC"
    df = pd.read_sql(query, conn, params=params)
    conn.close()
    return df

def update_zi(zi_id, data):
    conn = get_connection()
    c = conn.cursor()
    c.execute("""
        UPDATE zile SET
            data = :data,
            zi = :zi,
            an = :an,
            luna = :luna,
            tip_zi = :tip_zi,
            ny_deschide = :ny_deschide,
            bias_daily = :bias_daily,
            bias_4h = :bias_4h,
            bias_1h = :bias_1h,
            bias_15min = :bias_15min,
            bias_5min = :bias_5min,
            londra_lichiditate = :londra_lichiditate,
            londra_ce_a_luat = :londra_ce_a_luat,
            directie_ny = :directie_ny,
            daily_high = :daily_high,
            daily_low = :daily_low,
            pdh = :pdh,
            pdl = :pdl,
            note = :note
        WHERE id = :id
    """, {**data, "id": int(zi_id)})
    conn.commit()
    conn.close()
