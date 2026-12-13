"""OrbitInsight: a beginner-friendly Streamlit app for Sentinel-2 data."""

from __future__ import annotations

import hashlib
import hmac
import re
import secrets
import uuid
from datetime import date, datetime
from decimal import Decimal, InvalidOperation
from pathlib import Path
from typing import Any

import mysql.connector
import pandas as pd
import plotly.express as px
import streamlit as st


DATABASE_NAME = "satellite_metadata"
AUTH_TABLE = "orbitinsight_users"
PBKDF2_ITERATIONS = 300_000
CSV_PATH = Path(__file__).with_name("sentinel2_metadata.csv")

METADATA_COLUMNS = (
    "product_id",
    "acquisition_datetime",
    "satellite_platform",
    "cloud_cover_percent",
    "processing_level",
    "instrument",
    "product_type",
    "west_longitude",
    "south_latitude",
    "east_longitude",
    "north_latitude",
)

APP_CSS = """
<style>
:root {
    --orbit-navy:#081426; --orbit-blue:#10233F; --orbit-cyan:#00D4FF;
    --orbit-electric:#287BFF; --orbit-ink:#13243b; --orbit-muted:#718198;
    --orbit-border:#e3eaf2; --orbit-paper:#F4F7FB;
}
html, body, [class*="css"] { font-family:'Segoe UI',Arial,sans-serif; }
.stApp { background:var(--orbit-paper); color:var(--orbit-ink); }
.main .block-container { max-width:1500px; padding:2rem 3rem 3rem; }
h1,h2,h3 { font-family:'Segoe UI',Arial,sans-serif !important; color:var(--orbit-navy); letter-spacing:-.035em; }
h1 { font-size:2.15rem !important; font-weight:700 !important; }
h2 { font-size:1.35rem !important; font-weight:600 !important; }
h3 { font-size:1.05rem !important; font-weight:600 !important; }
p,label,.stCaption { color:var(--orbit-muted); }
[data-testid="stSidebar"] { background:linear-gradient(175deg,#081426 0%,#10233F 100%); border-right:1px solid rgba(255,255,255,.07); }
[data-testid="stSidebar"] * { color:#eaf3ff; }
[data-testid="stSidebar"] [data-testid="stMarkdownContainer"] p { color:#9fb0c6; }
[data-testid="stSidebar"] hr { border-color:rgba(255,255,255,.13); }
[data-testid="stSidebar"] [data-testid="stRadio"] label { padding:.48rem .7rem; border-radius:9px; transition:background .18s ease; }
[data-testid="stSidebar"] [data-testid="stRadio"] label:hover { background:rgba(0,212,255,.10); }
[data-testid="stSidebar"] [data-testid="stRadio"] label p { color:#d7e3f2; font-weight:500; }
[data-testid="stSidebar"] [data-testid="stRadio"] > div { gap:.22rem; }
[data-testid="stMetric"] {
    background:#fff; border:1px solid var(--orbit-border); border-radius:16px;
    padding:1.1rem 1.25rem; box-shadow:0 5px 18px rgba(16,35,63,.045);
}
[data-testid="stMetricLabel"] p { color:#718198 !important; font-size:.82rem; font-weight:600; }
[data-testid="stMetricValue"] { color:var(--orbit-navy); font-family:'Segoe UI',Arial,sans-serif; }
[data-testid="stMetricDelta"] { color:var(--orbit-electric); }
.stButton > button,[data-testid="stFormSubmitButton"] > button {
    border:0; border-radius:10px; min-height:2.65rem; font-weight:600; color:#fff;
    background:linear-gradient(100deg,#287BFF,#1766e8);
    box-shadow:0 5px 14px rgba(40,123,255,.18); transition:transform .18s,box-shadow .18s;
}
.stButton > button:hover,[data-testid="stFormSubmitButton"] > button:hover {
    color:#fff; border:0; transform:translateY(-1px); box-shadow:0 8px 18px rgba(40,123,255,.27);
}
.stButton > button:focus,[data-testid="stFormSubmitButton"] > button:focus { color:#fff; border-color:var(--orbit-cyan); }
[data-baseweb="input"],[data-baseweb="select"] > div,[data-baseweb="textarea"] {
    border-radius:9px !important; border-color:#dce5ef !important; background:#fff !important;
}
[data-testid="stDataFrame"],[data-testid="stTable"] { border:1px solid var(--orbit-border); border-radius:13px; overflow:hidden; }
[data-testid="stDataFrame"] { background:#fff; }
[data-testid="stTabs"] [data-baseweb="tab-list"] { gap:.4rem; border-bottom-color:var(--orbit-border); }
[data-testid="stTabs"] [data-baseweb="tab"] { padding:.7rem 1.05rem; }
[data-testid="stTabs"] [aria-selected="true"] { color:var(--orbit-electric) !important; }
[data-testid="stForm"] {
    border:1px solid var(--orbit-border); border-radius:14px; padding:1.25rem;
    background:#fff; box-shadow:0 8px 24px rgba(8,20,38,.06);
}
[data-testid="stAlert"] { border-radius:11px; }
[data-testid="stPlotlyChart"] {
    background:#fff; border:1px solid var(--orbit-border); border-radius:15px;
    padding:.55rem; box-shadow:0 5px 18px rgba(16,35,63,.04);
}
.orbit-brand { display:flex; align-items:center; gap:.68rem; margin:.25rem 0 1.8rem; }
.orbit-mark {
    width:2.4rem; height:2.4rem; display:grid; place-items:center; border-radius:11px;
    color:#071629; font-size:1.15rem; font-weight:700;
    background:linear-gradient(145deg,#00D4FF,#70eaff); box-shadow:0 0 22px rgba(0,212,255,.22);
}
.orbit-brand-name { color:#fff; font:700 1.12rem 'Segoe UI',Arial,sans-serif; letter-spacing:-.03em; }
.orbit-brand-sub { color:#8da1ba; font-size:.68rem; letter-spacing:.12em; text-transform:uppercase; }
.page-heading {
    border:1px solid #e3eaf2; border-radius:17px; padding:1.45rem 1.7rem;
    margin:.2rem 0 1.35rem; background:linear-gradient(115deg,#fff 0%,#f8fbff 72%,#eef8ff 100%);
    box-shadow:0 6px 24px rgba(16,35,63,.035);
}
.page-eyebrow { color:#287BFF; font-size:.72rem; font-weight:700; letter-spacing:.15em; text-transform:uppercase; margin-bottom:.45rem; }
.page-title { color:#081426; font:700 1.9rem 'Segoe UI',Arial,sans-serif; letter-spacing:-.045em; line-height:1.15; }
.page-description { color:#718198; font-size:.94rem; margin-top:.45rem; }
.auth-scene {
    min-height:600px; position:relative; overflow:hidden; padding:2.5rem;
    display:flex; flex-direction:column; justify-content:space-between;
    border:1px solid rgba(119,193,255,.16); border-radius:24px;
    background:radial-gradient(ellipse at 75% 40%,rgba(0,212,255,.16),transparent 40%),linear-gradient(145deg,#10233F 0%,#081426 70%);
    box-shadow:0 22px 65px rgba(8,20,38,.22);
}
.auth-scene .orbit-brand { margin:0; }
.auth-kicker { color:#6ee6ff; font-size:.74rem; font-weight:700; letter-spacing:.17em; text-transform:uppercase; }
.auth-title { max-width:570px; color:white; font:700 clamp(2.2rem,4vw,3.8rem)/1.05 'Segoe UI',Arial,sans-serif; letter-spacing:-.055em; margin:.85rem 0; }
.auth-copy { max-width:460px; color:#afc0d5; font-size:1rem; line-height:1.7; }
.auth-foot { color:#7186a1; font-size:.78rem; letter-spacing:.04em; }
.orbit-art { position:absolute; width:min(48%,390px); right:3%; top:20%; opacity:.92; pointer-events:none; }
.auth-scene-copy { position:relative; z-index:1; margin-top:3rem; }
.auth-form-heading { margin:.3rem 0 .25rem; color:#fff; font:700 1.7rem 'Segoe UI',Arial,sans-serif; }
.auth-form-copy { color:#afc0d5; margin-bottom:1.1rem; }
body:has(.auth-scene) .stApp { background:radial-gradient(ellipse at 80% 10%,#10233F,#081426 70%); }
body:has(.auth-scene) .main .block-container { max-width:1400px; padding-top:2.2rem; }
body:has(.auth-scene) [data-testid="stHeader"] { background:transparent; }
body:has(.auth-scene) [data-testid="stTabs"] [data-baseweb="tab"] { color:#b7c8dc; }
body:has(.auth-scene) [data-testid="stTabs"] [aria-selected="true"] { color:#00D4FF !important; }
body:has(.auth-scene) [data-testid="stWidgetLabel"] p { color:#d7e3f2; }
body:has(.auth-scene) [data-testid="stForm"] [data-testid="stWidgetLabel"] p { color:#52657e; }
@media (max-width:900px) {
    .main .block-container { padding:1.3rem 1.15rem 2rem; }
    .auth-scene { min-height:390px; padding:1.7rem; }
    .orbit-art { width:42%; right:0; top:23%; }
}
</style>
"""


def get_connection() -> mysql.connector.MySQLConnection:
    """Connect using the existing Streamlit secrets configuration."""
    config = dict(st.secrets["mysql"])
    return mysql.connector.connect(**config)


def initialize_tables() -> None:
    """Create only the two new tables needed by OrbitInsight."""
    statements = (
        f"""
        CREATE TABLE IF NOT EXISTS `{AUTH_TABLE}` (
            user_id INT NOT NULL AUTO_INCREMENT PRIMARY KEY,
            username VARCHAR(40) NOT NULL UNIQUE,
            password_salt CHAR(32) NOT NULL,
            password_hash CHAR(64) NOT NULL,
            created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP
        ) ENGINE=InnoDB
        """,
        f"""
        CREATE TABLE IF NOT EXISTS `{DATABASE_NAME}` (
            product_id VARCHAR(150) NOT NULL PRIMARY KEY,
            acquisition_datetime DATETIME(3) NULL,
            satellite_platform VARCHAR(40) NULL,
            cloud_cover_percent DECIMAL(7, 4) NULL,
            processing_level VARCHAR(30) NULL,
            instrument VARCHAR(100) NULL,
            product_type VARCHAR(50) NULL,
            west_longitude DECIMAL(10, 7) NULL,
            south_latitude DECIMAL(10, 7) NULL,
            east_longitude DECIMAL(10, 7) NULL,
            north_latitude DECIMAL(10, 7) NULL,
            created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
            CONSTRAINT chk_metadata_cloud_cover
                CHECK (cloud_cover_percent IS NULL OR cloud_cover_percent BETWEEN 0 AND 100),
            CONSTRAINT chk_metadata_longitude
                CHECK (
                    (west_longitude IS NULL OR west_longitude BETWEEN -180 AND 180)
                    AND (east_longitude IS NULL OR east_longitude BETWEEN -180 AND 180)
                ),
            CONSTRAINT chk_metadata_latitude
                CHECK (
                    (south_latitude IS NULL OR south_latitude BETWEEN -90 AND 90)
                    AND (north_latitude IS NULL OR north_latitude BETWEEN -90 AND 90)
                )
        ) ENGINE=InnoDB
        """,
    )
    connection = get_connection()
    cursor = connection.cursor()
    try:
        for statement in statements:
            cursor.execute(statement)
        connection.commit()
    except mysql.connector.Error:
        connection.rollback()
        raise
    finally:
        cursor.close()
        connection.close()


def fetch_rows(query: str, params: tuple[Any, ...] = ()) -> pd.DataFrame:
    connection = get_connection()
    cursor = connection.cursor(dictionary=True)
    try:
        cursor.execute(query, params)
        return pd.DataFrame(cursor.fetchall())
    finally:
        cursor.close()
        connection.close()


def _password_digest(password: str, salt_hex: str) -> str:
    return hashlib.pbkdf2_hmac(
        "sha256",
        password.encode("utf-8"),
        bytes.fromhex(salt_hex),
        PBKDF2_ITERATIONS,
    ).hex()


def register_user(username: str, password: str) -> None:
    salt = secrets.token_hex(16)
    password_hash = _password_digest(password, salt)
    connection = get_connection()
    cursor = connection.cursor()
    try:
        cursor.execute(
            f"INSERT INTO `{AUTH_TABLE}` (username, password_salt, password_hash) "
            "VALUES (%s, %s, %s)",
            (username, salt, password_hash),
        )
        connection.commit()
    except mysql.connector.Error:
        connection.rollback()
        raise
    finally:
        cursor.close()
        connection.close()


def authenticate_user(username: str, password: str) -> bool:
    connection = get_connection()
    cursor = connection.cursor()
    try:
        cursor.execute(
            f"SELECT password_salt, password_hash FROM `{AUTH_TABLE}` WHERE username = %s",
            (username,),
        )
        result = cursor.fetchone()
        return bool(
            result
            and hmac.compare_digest(
                _password_digest(password, result[0]),
                result[1],
            )
        )
    finally:
        cursor.close()
        connection.close()


def parse_csv_value(column: str, value: str) -> Any:
    value = value.strip()
    if not value:
        return None
    if column == "acquisition_datetime":
        return datetime.fromisoformat(value.replace("Z", "+00:00")).replace(tzinfo=None)
    if column == "cloud_cover_percent" or column.endswith(("longitude", "latitude")):
        try:
            return Decimal(value)
        except InvalidOperation as error:
            raise ValueError(f"Invalid numeric value for {column}: {value}") from error
    return value


def import_csv() -> tuple[int, int, int]:
    if not CSV_PATH.is_file():
        raise FileNotFoundError(f"Dataset not found: {CSV_PATH.name}")

    import csv

    records: dict[str, tuple[Any, ...]] = {}
    duplicate_rows = 0
    missing_product_ids = 0
    with CSV_PATH.open("r", newline="", encoding="utf-8") as csv_file:
        reader = csv.DictReader(csv_file)
        missing_columns = set(METADATA_COLUMNS) - set(reader.fieldnames or [])
        if missing_columns:
            raise ValueError(f"CSV is missing columns: {', '.join(sorted(missing_columns))}")
        for row in reader:
            product_id = (row.get("product_id") or "").strip()
            if not product_id:
                missing_product_ids += 1
                continue
            if product_id in records:
                duplicate_rows += 1
                continue
            records[product_id] = tuple(
                product_id if column == "product_id" else parse_csv_value(column, row[column] or "")
                for column in METADATA_COLUMNS
            )

    if not records:
        return 0, duplicate_rows, missing_product_ids

    columns = ", ".join(f"`{column}`" for column in METADATA_COLUMNS)
    placeholders = ", ".join(["%s"] * len(METADATA_COLUMNS))
    connection = get_connection()
    cursor = connection.cursor()
    try:
        cursor.executemany(
            f"INSERT IGNORE INTO `{DATABASE_NAME}` ({columns}) VALUES ({placeholders})",
            list(records.values()),
        )
        inserted = cursor.rowcount
        connection.commit()
        return inserted, duplicate_rows + len(records) - inserted, missing_product_ids
    except mysql.connector.Error:
        connection.rollback()
        raise
    finally:
        cursor.close()
        connection.close()


def brand_markup() -> str:
    return (
        '<div class="orbit-brand"><div class="orbit-mark">O</div>'
        '<div><div class="orbit-brand-name">OrbitInsight</div>'
        '<div class="orbit-brand-sub">Satellite intelligence</div></div></div>'
    )


def page_header(eyebrow: str, title: str, description: str) -> None:
    st.markdown(
        f'<div class="page-heading"><div class="page-eyebrow">{eyebrow}</div>'
        f'<div class="page-title">{title}</div>'
        f'<div class="page-description">{description}</div></div>',
        unsafe_allow_html=True,
    )


def display_authentication() -> None:
    scene_col, form_col = st.columns([1.12, 0.88], gap="large")
    with scene_col:
        st.markdown(
            f"""
            <section class="auth-scene">
              {brand_markup()}
              <svg class="orbit-art" viewBox="0 0 440 380" fill="none" aria-hidden="true">
                <defs>
                  <radialGradient id="earth" cx="35%" cy="28%" r="75%">
                    <stop offset="0%" stop-color="#66E7FF"/>
                    <stop offset="55%" stop-color="#1689D8"/>
                    <stop offset="100%" stop-color="#123D79"/>
                  </radialGradient>
                  <linearGradient id="orbitLine" x1="20" y1="30" x2="400" y2="340">
                    <stop stop-color="#00D4FF" stop-opacity=".05"/>
                    <stop offset=".55" stop-color="#66E7FF" stop-opacity=".8"/>
                    <stop offset="1" stop-color="#287BFF" stop-opacity=".12"/>
                  </linearGradient>
                </defs>
                <ellipse cx="220" cy="198" rx="196" ry="78" transform="rotate(-27 220 198)"
                         stroke="url(#orbitLine)" stroke-width="1.5"/>
                <ellipse cx="220" cy="198" rx="158" ry="112" transform="rotate(32 220 198)"
                         stroke="#61DFFF" stroke-opacity=".22"/>
                <circle cx="220" cy="198" r="85" fill="url(#earth)"/>
                <path d="M157 175l22-22 25 8 12 21-15 17-28-3-16 18-11-18 11-21zm82-42 20 7 11 22-18 17-18-9 5-18-12-10 12-9zm19 90 23-5 18 17-8 22-24 8-17-17 8-25z"
                      fill="#9DF4E6" fill-opacity=".72"/>
                <circle cx="220" cy="198" r="98" stroke="#7AEAFF" stroke-opacity=".26"/>
                <g transform="translate(356 67) rotate(22)">
                  <path d="M0 0l17 10-17 10-17-10L0 0z" fill="#E8FAFF"/>
                  <path d="M-17 6h-24v8h24m34-8h24v8H17" fill="#287BFF" stroke="#9BEFFF" stroke-width="1.4"/>
                  <path d="M0 20v14" stroke="#9BEFFF" stroke-width="2"/>
                  <circle cy="10" r="3" fill="#00D4FF"/>
                </g>
                <circle cx="67" cy="93" r="2" fill="#8CEEFF"/>
                <circle cx="348" cy="292" r="2" fill="#8CEEFF"/>
                <circle cx="104" cy="287" r="1.5" fill="#fff" fill-opacity=".75"/>
              </svg>
              <div class="auth-scene-copy">
                <div class="auth-kicker">Earth observation · Sentinel-2</div>
                <div class="auth-title">A clearer view of our changing planet.</div>
                <div class="auth-copy">Explore satellite acquisitions, cloud conditions and mission intelligence in one unified workspace.</div>
              </div>
              <div class="auth-foot">ORBITAL DATA. ACTIONABLE INSIGHT.</div>
            </section>
            """,
            unsafe_allow_html=True,
        )

    with form_col:
        st.markdown(
            '<div class="auth-form-heading">Welcome to OrbitInsight</div>'
            '<div class="auth-form-copy">Sign in or create an account to continue.</div>',
            unsafe_allow_html=True,
        )
        login_tab, register_tab = st.tabs(["Login", "Register"])

        with login_tab:
            with st.form("login_form"):
                username = st.text_input("Username", key="login_username")
                password = st.text_input("Password", type="password", key="login_password")
                submitted = st.form_submit_button("Login", type="primary")
            if submitted:
                try:
                    if authenticate_user(username.strip(), password):
                        st.session_state["authenticated"] = True
                        st.session_state["username"] = username.strip()
                        st.rerun()
                    st.error("Username or password is incorrect.")
                except mysql.connector.Error:
                    st.error("Could not verify the account. Check the database connection and try again.")

        with register_tab:
            with st.form("register_form"):
                new_username = st.text_input("Choose a username", key="register_username")
                new_password = st.text_input("Choose a password", type="password", key="register_password")
                confirm_password = st.text_input(
                    "Confirm password", type="password", key="register_password_confirm"
                )
                submitted = st.form_submit_button("Create account", type="primary")
            if submitted:
                clean_username = new_username.strip()
                if not re.fullmatch(r"[A-Za-z0-9_]{3,40}", clean_username):
                    st.error("Use 3-40 letters, numbers, or underscores for the username.")
                elif len(new_password) < 8:
                    st.error("Use a password with at least 8 characters.")
                elif new_password != confirm_password:
                    st.error("The passwords do not match.")
                else:
                    try:
                        register_user(clean_username, new_password)
                        st.success("Account created. You can now log in.")
                    except mysql.connector.IntegrityError:
                        st.error("That username is already registered.")
                    except mysql.connector.Error:
                        st.error("Could not create the account. Check the database connection and try again.")


def dataset_filters() -> tuple[date, date, str, float, float, str]:
    dates = fetch_rows(
        f"SELECT MIN(DATE(acquisition_datetime)) AS first_date, "
        f"MAX(DATE(acquisition_datetime)) AS last_date FROM `{DATABASE_NAME}`"
    )
    if dates.empty or pd.isna(dates.loc[0, "first_date"]):
        earliest = latest = date.today()
    else:
        earliest = pd.Timestamp(dates.loc[0, "first_date"]).date()
        latest = pd.Timestamp(dates.loc[0, "last_date"]).date()
    platforms_frame = fetch_rows(
        f"SELECT DISTINCT satellite_platform FROM `{DATABASE_NAME}` "
        "WHERE satellite_platform IS NOT NULL ORDER BY satellite_platform"
    )
    platforms = ["All"] + platforms_frame["satellite_platform"].tolist()

    date_col, platform_col, cloud_col, search_col = st.columns([2, 1, 2, 2])
    with date_col:
        chosen_dates = st.date_input(
            "Acquisition date range",
            value=(earliest, latest),
            min_value=earliest,
            max_value=latest,
            key="dataset_dates",
        )
    with platform_col:
        chosen_platform = st.selectbox("Platform", platforms)
    with cloud_col:
        cloud_range = st.slider("Cloud cover (%)", 0.0, 100.0, (0.0, 100.0), 1.0)
    with search_col:
        search_text = st.text_input("Product ID contains")

    if not isinstance(chosen_dates, tuple) or len(chosen_dates) != 2:
        start_date = end_date = chosen_dates if isinstance(chosen_dates, date) else earliest
    else:
        start_date, end_date = chosen_dates
    return start_date, end_date, chosen_platform, cloud_range[0], cloud_range[1], search_text


def filtered_dataset(
    start_date: date,
    end_date: date,
    platform: str,
    min_cloud: float,
    max_cloud: float,
    search_text: str,
) -> pd.DataFrame:
    conditions = [
        "DATE(acquisition_datetime) BETWEEN %s AND %s",
        "cloud_cover_percent BETWEEN %s AND %s",
    ]
    params: list[Any] = [start_date, end_date, min_cloud, max_cloud]
    if platform != "All":
        conditions.append("satellite_platform = %s")
        params.append(platform)
    if search_text.strip():
        conditions.append("product_id LIKE %s")
        params.append(f"%{search_text.strip()}%")
    return fetch_rows(
        f"SELECT {', '.join(f'`{column}`' for column in METADATA_COLUMNS)} "
        f"FROM `{DATABASE_NAME}` WHERE {' AND '.join(conditions)} "
        "ORDER BY acquisition_datetime DESC, product_id",
        tuple(params),
    )


def render_dashboard() -> None:
    page_header(
        "Mission control / Overview",
        "Satellite Intelligence Overview",
        f"Welcome back, {st.session_state['username']}. Monitor the Sentinel-2 catalog and acquisition conditions.",
    )
    try:
        stats = fetch_rows(
            f"""
            SELECT COUNT(*) AS product_count,
                   ROUND(AVG(cloud_cover_percent), 2) AS average_cloud,
                   MIN(DATE(acquisition_datetime)) AS first_date,
                   MAX(DATE(acquisition_datetime)) AS last_date
            FROM `{DATABASE_NAME}`
            """
        ).iloc[0]
        metric_cols = st.columns(4)
        metric_cols[0].metric("Total satellite products", int(stats["product_count"]))
        metric_cols[1].metric(
            "Average cloud cover",
            f"{stats['average_cloud']}%" if pd.notna(stats["average_cloud"]) else "N/A",
        )
        metric_cols[2].metric("First acquisition", str(stats["first_date"] or "N/A"))
        metric_cols[3].metric("Latest acquisition", str(stats["last_date"] or "N/A"))

        st.subheader("Sentinel-2 product catalog")
        st.caption("Filter acquisitions by date, platform and cloud conditions.")
        start_date, end_date, platform, min_cloud, max_cloud, search_text = dataset_filters()
        dataset = filtered_dataset(
            start_date, end_date, platform, min_cloud, max_cloud, search_text
        )
        st.caption(f"{len(dataset)} matching products")
        st.dataframe(
            dataset,
            width="stretch",
            hide_index=True,
            column_config={
                "product_id": st.column_config.TextColumn("Product ID", width="large"),
                "acquisition_datetime": st.column_config.DatetimeColumn(
                    "Acquired (UTC)", format="YYYY-MM-DD HH:mm"
                ),
                "satellite_platform": st.column_config.TextColumn("Platform"),
                "cloud_cover_percent": st.column_config.NumberColumn(
                    "Cloud cover", format="%.2f%%"
                ),
                "processing_level": st.column_config.TextColumn("Processing level"),
                "instrument": st.column_config.TextColumn("Instrument"),
                "product_type": st.column_config.TextColumn("Product type"),
                "west_longitude": st.column_config.NumberColumn("West lon.", format="%.4f"),
                "south_latitude": st.column_config.NumberColumn("South lat.", format="%.4f"),
                "east_longitude": st.column_config.NumberColumn("East lon.", format="%.4f"),
                "north_latitude": st.column_config.NumberColumn("North lat.", format="%.4f"),
            },
        )

        if not dataset.empty:
            chart_cols = st.columns(2)
            cloud_data = dataset.dropna(subset=["cloud_cover_percent"])
            if not cloud_data.empty:
                chart_cols[0].plotly_chart(
                    px.histogram(
                        cloud_data,
                        x="cloud_cover_percent",
                        nbins=10,
                        title="Cloud cover distribution",
                        labels={"cloud_cover_percent": "Cloud cover (%)"},
                        color_discrete_sequence=["#287BFF"],
                        template="plotly_white",
                    ),
                    width="stretch",
                )
            platform_counts = (
                dataset["satellite_platform"].fillna("Unknown").value_counts().rename_axis("Platform")
                .reset_index(name="Products")
            )
            chart_cols[1].plotly_chart(
                px.bar(
                    platform_counts,
                    x="Platform",
                    y="Products",
                    title="Products by platform",
                    color_discrete_sequence=["#00A8CC"],
                    template="plotly_white",
                ),
                width="stretch",
            )
        else:
            st.info("No matching metadata yet. Import the CSV from Phase 2 to populate the dashboard.")
    except mysql.connector.Error:
        st.error("Could not load dashboard data. Check the database connection and try again.")


def render_phase_one() -> None:
    page_header(
        "Project phase 01 / Foundations",
        "Data modelling & dataset design",
        "Understand the Sentinel-2 data, its entities and how the relational model protects meaning.",
    )
    st.write(
        "The supplied CSV contains Sentinel-2 product metadata: a product identifier, "
        "acquisition time, platform, cloud percentage, processing details, instrument, "
        "product type, and a geographic bounding box. The 20 sample rows describe "
        "products; they are not the same entities as the existing satellite mission records."
    )
    st.subheader("Entities, keys, and relationships")
    st.markdown(
        """
        - **Satellite** (`satellite_id` PK): satellite name, agency, and status.
        - **Mission** (`mission_id` PK, `satellite_id` FK): mission name and launch year.
        - **Sensor** (`sensor_id` PK, `satellite_id` FK): sensor name and type.
        - **SentinelMetadata** (`product_id` PK): one Sentinel-2 product and its acquisition,
          cloud, processing, and bounding-box attributes.
        - A satellite can have many missions and sensors. The CSV platform label does not
          uniquely identify a row in the existing `Satellite` table, so no unsupported
          foreign-key relationship is invented for the imported products.
        """
    )
    st.subheader("Relational schema")
    st.code(
        "Satellite(satellite_id PK, satellite_name, agency, status)\n"
        "Mission(mission_id PK, satellite_id FK -> Satellite, mission_name, launch_year)\n"
        "Sensor(sensor_id PK, satellite_id FK -> Satellite, sensor_name, sensor_type)\n"
        "SentinelMetadata(product_id PK, acquisition_datetime, satellite_platform, "
        "cloud_cover_percent, processing_level, instrument, product_type, bounds)",
        language="text",
    )
    st.subheader("Normalization through 3NF")
    st.markdown(
        """
        1. **1NF:** each column stores one value; the four bounding-box coordinates have
           separate columns and there are no repeating groups.
        2. **2NF:** every relation has a single-column primary key, so non-key attributes
           depend on the whole key.
        3. **3NF:** mission and sensor facts stay in their own relations instead of being
           repeated with satellite facts. Product details depend on `product_id`; platform,
           instrument, and processing labels are stored as supplied metadata, not derived
           from another non-key column.
        """
    )
    st.info(
        "ER model: Satellite 1-to-many Mission; Satellite 1-to-many Sensor; SentinelMetadata is an "
        "independent product entity until a reliable product-to-satellite key is available."
    )


def render_phase_two() -> None:
    page_header(
        "Project phase 02 / Data engineering",
        "Database creation & preparation",
        "Safely prepare, import and query product metadata while preserving the original project tables.",
    )
    st.write(
        "OrbitInsight creates only `orbitinsight_users` and `satellite_metadata`, using "
        "`CREATE TABLE IF NOT EXISTS`. Existing project tables and records are not changed."
    )
    st.subheader("Import Sentinel-2 CSV")
    st.write(f"Source file: `{CSV_PATH.name}`. Blank optional fields become SQL NULL.")
    if st.button("Import CSV (skip existing product IDs)", type="primary"):
        try:
            inserted, duplicates, missing_ids = import_csv()
            st.success(
                f"Import finished: {inserted} inserted; {duplicates} duplicate records "
                f"skipped; {missing_ids} rows with missing product IDs skipped."
            )
        except (mysql.connector.Error, ValueError, OSError) as error:
            st.error(f"Import failed: {error}")

    st.subheader("SQL operations and aggregates")
    st.caption(
        "The CRUD exercise uses a generated temporary product inside a transaction and "
        "rolls it back, so no project record is changed."
    )
    if st.button("Run reversible INSERT / SELECT / UPDATE / DELETE demo"):
        demo_id = f"DEMO-{uuid.uuid4().hex}"
        connection = None
        cursor = None
        try:
            connection = get_connection()
            cursor = connection.cursor()
            connection.start_transaction()
            cursor.execute(
                f"INSERT INTO `{DATABASE_NAME}` (product_id, satellite_platform, product_type) "
                "VALUES (%s, %s, %s)",
                (demo_id, "demo-platform", "before-update"),
            )
            cursor.execute(
                f"SELECT product_id, product_type FROM `{DATABASE_NAME}` WHERE product_id = %s",
                (demo_id,),
            )
            inserted_row = cursor.fetchone()
            cursor.execute(
                f"UPDATE `{DATABASE_NAME}` SET product_type = %s WHERE product_id = %s",
                ("after-update", demo_id),
            )
            cursor.execute(
                f"SELECT product_id, product_type FROM `{DATABASE_NAME}` WHERE product_id = %s",
                (demo_id,),
            )
            updated_row = cursor.fetchone()
            cursor.execute(f"DELETE FROM `{DATABASE_NAME}` WHERE product_id = %s", (demo_id,))
            deleted_count = cursor.rowcount
            connection.rollback()
            st.success(
                "Transaction rolled back. "
                f"INSERT/SELECT: {inserted_row}; UPDATE/SELECT: {updated_row}; "
                f"DELETE matched {deleted_count} temporary row(s)."
            )
        except mysql.connector.Error as error:
            if connection is not None:
                connection.rollback()
            st.error(f"CRUD demonstration failed and was rolled back: {error}")
        finally:
            if cursor is not None:
                cursor.close()
            if connection is not None:
                connection.close()

    try:
        aggregates = fetch_rows(
            f"""
            SELECT COUNT(*) AS product_count,
                   ROUND(AVG(cloud_cover_percent), 2) AS average_cloud,
                   MIN(cloud_cover_percent) AS minimum_cloud,
                   MAX(cloud_cover_percent) AS maximum_cloud
            FROM `{DATABASE_NAME}`
            WHERE acquisition_datetime IS NOT NULL
            """
        )
        st.dataframe(aggregates, width="stretch", hide_index=True)
        st.write("Filtered and ordered sample (WHERE cloud cover <= 20%, newest first):")
        sample = fetch_rows(
            f"SELECT product_id, acquisition_datetime, satellite_platform, cloud_cover_percent "
            f"FROM `{DATABASE_NAME}` WHERE cloud_cover_percent <= %s "
            "ORDER BY acquisition_datetime DESC LIMIT 10",
            (20,),
        )
        st.dataframe(sample, width="stretch", hide_index=True)
    except mysql.connector.Error:
        st.error("Could not read the metadata table. Import the CSV or check the database.")


def create_analytics_views() -> list[str]:
    views = {
        "Sentinel2PlatformSummary": f"""
            SELECT satellite_platform, COUNT(*) AS product_count,
                   ROUND(AVG(cloud_cover_percent), 2) AS average_cloud_cover
            FROM `{DATABASE_NAME}`
            GROUP BY satellite_platform
        """,
        "Sentinel2CloudCoverSummary": f"""
            SELECT product_id, acquisition_datetime, satellite_platform, cloud_cover_percent
            FROM `{DATABASE_NAME}`
            WHERE cloud_cover_percent IS NOT NULL
        """,
    }
    connection = get_connection()
    cursor = connection.cursor()
    created: list[str] = []
    try:
        for view_name, select_sql in views.items():
            cursor.execute(
                "SELECT COUNT(*) FROM information_schema.VIEWS "
                "WHERE TABLE_SCHEMA = DATABASE() AND TABLE_NAME = %s",
                (view_name,),
            )
            if cursor.fetchone()[0]:
                continue
            cursor.execute(f"CREATE VIEW `{view_name}` AS {select_sql}")
            created.append(view_name)
        connection.commit()
        return created
    except mysql.connector.Error:
        connection.rollback()
        raise
    finally:
        cursor.close()
        connection.close()


def create_stored_procedure() -> bool:
    connection = get_connection()
    cursor = connection.cursor()
    try:
        cursor.execute(
            "SELECT COUNT(*) FROM information_schema.ROUTINES "
            "WHERE ROUTINE_SCHEMA = DATABASE() AND ROUTINE_NAME = %s "
            "AND ROUTINE_TYPE = 'PROCEDURE'",
            ("GetSentinel2ByPlatform",),
        )
        if cursor.fetchone()[0]:
            return False
        cursor.execute(
            f"""
            CREATE PROCEDURE GetSentinel2ByPlatform(IN requested_platform VARCHAR(40))
            BEGIN
                SELECT product_id, acquisition_datetime, satellite_platform, cloud_cover_percent
                FROM `{DATABASE_NAME}`
                WHERE satellite_platform = requested_platform
                ORDER BY acquisition_datetime DESC;
            END
            """
        )
        connection.commit()
        return True
    except mysql.connector.Error:
        connection.rollback()
        raise
    finally:
        cursor.close()
        connection.close()


def call_stored_procedure(platform: str) -> pd.DataFrame:
    connection = get_connection()
    cursor = connection.cursor(dictionary=True)
    try:
        cursor.callproc("GetSentinel2ByPlatform", (platform,))
        results = pd.DataFrame()
        for result_cursor in cursor.stored_results():
            results = pd.DataFrame(result_cursor.fetchall())
            result_cursor.close()
        return results
    finally:
        cursor.close()
        connection.close()


def render_phase_three() -> None:
    page_header(
        "Project phase 03 / Intelligence",
        "Querying & analytical operations",
        "Connect mission records to product metadata and explore reusable analytical queries.",
    )
    st.subheader("Existing satellite and mission relationships")
    try:
        inner_join = fetch_rows(
            """
            SELECT S.satellite_name, M.mission_name, M.launch_year
            FROM satellite AS S
            INNER JOIN mission AS M ON S.satellite_id = M.satellite_id
            ORDER BY M.launch_year
            """
        )
        left_join = fetch_rows(
            """
            SELECT S.satellite_name, M.mission_name, M.launch_year
            FROM satellite AS S
            LEFT JOIN mission AS M ON S.satellite_id = M.satellite_id
            ORDER BY S.satellite_name
            """
        )
        st.write("INNER JOIN - satellites with a matching mission")
        st.dataframe(inner_join, width="stretch", hide_index=True)
        st.write("LEFT JOIN - all satellites, including those without a mission")
        st.dataframe(left_join, width="stretch", hide_index=True)

        st.subheader("Nested query and aggregate")
        nested = fetch_rows(
            f"""
            SELECT product_id, satellite_platform, cloud_cover_percent
            FROM `{DATABASE_NAME}`
            WHERE cloud_cover_percent > (
                SELECT AVG(cloud_cover_percent) FROM `{DATABASE_NAME}`
            )
            ORDER BY cloud_cover_percent DESC
            """
        )
        st.dataframe(nested, width="stretch", hide_index=True)

        st.subheader("Views and stored procedure")
        if st.button("Create analytics views (leave existing views unchanged)"):
            created = create_analytics_views()
            if created:
                st.success(f"Created views: {', '.join(created)}")
            else:
                st.info("Both analytics views already exist; no existing view was changed.")
        st.caption(
            "The existing `SatelliteMissionView` remains available. The app adds two "
            "Sentinel-2 analytical views only if they do not already exist."
        )
        if st.button("Create optional GetSentinel2ByPlatform procedure"):
            was_created = create_stored_procedure()
            st.success(
                "Stored procedure created."
                if was_created
                else "Stored procedure already exists; it was not changed."
            )
        platforms = fetch_rows(
            f"SELECT DISTINCT satellite_platform FROM `{DATABASE_NAME}` "
            "WHERE satellite_platform IS NOT NULL ORDER BY satellite_platform"
        )["satellite_platform"].tolist()
        if platforms:
            platform = st.selectbox("Procedure platform", platforms, key="procedure_platform")
            if st.button("Run GetSentinel2ByPlatform"):
                st.dataframe(
                    call_stored_procedure(platform),
                    width="stretch",
                    hide_index=True,
                )
    except mysql.connector.Error as error:
        st.error(f"Could not run the analytical queries: {error}")


def render_phase_four() -> None:
    page_header(
        "Project phase 04 / Reliability",
        "Data integrity & transactions",
        "Demonstrate integrity rules and transaction behavior with reversible, isolated examples.",
    )
    st.write(
        "The new metadata table has a primary key on product_id, NOT NULL identity "
        "requirements, unique usernames in the authentication table, and CHECK constraints "
        "for cloud cover and geographic coordinates. The original Satellite, Mission, and "
        "Sensor primary/foreign-key relationships are preserved."
    )
    st.subheader("Safe START TRANSACTION / SAVEPOINT / ROLLBACK / COMMIT demo")
    st.caption(
        "A generated demonstration row is inserted, changed after a SAVEPOINT, and rolled "
        "back. A separate read-only transaction is committed. Neither transaction changes "
        "project data."
    )
    if st.button("Run safe transaction demo"):
        demo_id = f"TX-DEMO-{uuid.uuid4().hex}"
        connection = None
        cursor = None
        try:
            connection = get_connection()
            cursor = connection.cursor()
            connection.start_transaction()
            cursor.execute(
                f"INSERT INTO `{DATABASE_NAME}` (product_id, satellite_platform, product_type) "
                "VALUES (%s, %s, %s)",
                (demo_id, "transaction-demo", "before-savepoint"),
            )
            cursor.execute("SAVEPOINT before_demo_update")
            cursor.execute(
                f"UPDATE `{DATABASE_NAME}` SET product_type = %s WHERE product_id = %s",
                ("after-savepoint", demo_id),
            )
            cursor.execute("ROLLBACK TO SAVEPOINT before_demo_update")
            cursor.execute(
                f"SELECT product_type FROM `{DATABASE_NAME}` WHERE product_id = %s",
                (demo_id,),
            )
            restored_value = cursor.fetchone()[0]
            connection.rollback()

            connection.start_transaction()
            cursor.execute(f"SELECT COUNT(*) FROM `{DATABASE_NAME}`")
            visible_count = cursor.fetchone()[0]
            connection.commit()
            st.success(
                "SAVEPOINT restored the temporary row to "
                f"'{restored_value}'. Full ROLLBACK removed it. "
                f"Read-only transaction COMMIT completed ({visible_count} products counted)."
            )
        except mysql.connector.Error as error:
            if connection is not None:
                connection.rollback()
            st.error(f"Transaction demonstration failed and was rolled back: {error}")
        finally:
            if cursor is not None:
                cursor.close()
            if connection is not None:
                connection.close()

    st.subheader("Integrity validation")
    if st.button("Validate final Sentinel-2 dataset"):
        try:
            validation = fetch_rows(
                f"""
                SELECT COUNT(*) AS total_products,
                       COUNT(DISTINCT product_id) AS unique_products,
                       SUM(product_id IS NULL OR product_id = '') AS invalid_product_ids,
                       SUM(cloud_cover_percent < 0 OR cloud_cover_percent > 100)
                           AS invalid_cloud_values
                FROM `{DATABASE_NAME}`
                """
            )
            st.dataframe(validation, width="stretch", hide_index=True)
            values = validation.iloc[0]
            if (
                values["total_products"] == values["unique_products"]
                and not values["invalid_product_ids"]
                and not values["invalid_cloud_values"]
            ):
                st.success("Dataset integrity checks passed.")
            else:
                st.warning("Review the validation counts above.")
        except mysql.connector.Error as error:
            st.error(f"Dataset validation failed: {error}")

    st.subheader("ACID and concurrency")
    st.markdown(
        """
        - **Atomicity:** a transaction commits all its changes or rolls them all back.
        - **Consistency:** keys and constraints keep data within the defined rules.
        - **Isolation/concurrency:** concurrent transactions are coordinated by MySQL's
          isolation level and InnoDB locks; one transaction should not see another's
          uncommitted changes.
        - **Durability:** committed changes persist after the transaction completes.
        """
    )


def main() -> None:
    st.set_page_config(page_title="OrbitInsight", page_icon="O", layout="wide")
    st.markdown(APP_CSS, unsafe_allow_html=True)
    try:
        initialize_tables()
    except (mysql.connector.Error, KeyError) as error:
        st.error(
            "Could not initialize the OrbitInsight tables. Confirm MySQL is available and "
            "the [mysql] settings exist in .streamlit/secrets.toml."
        )
        if isinstance(error, mysql.connector.Error):
            st.caption(f"MySQL error: {error.msg}")
        st.stop()

    if not st.session_state.get("authenticated", False):
        display_authentication()
        return

    st.sidebar.markdown(brand_markup(), unsafe_allow_html=True)
    st.sidebar.markdown("---")
    st.sidebar.caption("MISSION WORKSPACE")
    st.sidebar.write(f"Signed in as **{st.session_state['username']}**")
    if st.sidebar.button("Logout"):
        st.session_state.pop("authenticated", None)
        st.session_state.pop("username", None)
        st.rerun()
    page = st.sidebar.radio(
        "Workspace",
        [
            "Dashboard",
            "01  Data model",
            "02  Data preparation",
            "03  Analytics",
            "04  Integrity",
        ],
    )
    if page == "Dashboard":
        render_dashboard()
    elif page == "01  Data model":
        render_phase_one()
    elif page == "02  Data preparation":
        render_phase_two()
    elif page == "03  Analytics":
        render_phase_three()
    else:
        render_phase_four()


if __name__ == "__main__":
    main()
