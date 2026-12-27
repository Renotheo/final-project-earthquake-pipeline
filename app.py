import streamlit as st
import pandas as pd
import psycopg2
import plotly.express as px

st.set_page_config(
    page_title="USGS Earthquake Monitoring Dashboard",
    page_icon="🌍",
    layout="wide"
)

# --- Koneksi Database ---
@st.cache_resource
def get_connection():
    return psycopg2.connect(
        host=st.secrets["SUPABASE_HOST"],
        port=st.secrets["SUPABASE_PORT"],
        dbname=st.secrets["SUPABASE_DB"],
        user=st.secrets["SUPABASE_USER"],
        password=st.secrets["SUPABASE_PASSWORD"],
        connect_timeout=10
    )

@st.cache_data(ttl=300)
def load_table(table_name):
    conn = get_connection()
    return pd.read_sql(f"SELECT * FROM {table_name};", conn)

# --- Load Data ---
try:
    df_clean = load_table("fp_earthquakes_clean")
    df_quarantine = load_table("fp_earthquakes_quarantine")
    df_daily = load_table("fp_summary_daily")
    df_mag = load_table("fp_summary_magnitude")
    df_depth = load_table("fp_summary_depth")
    df_region = load_table("fp_summary_region")
    df_audit = load_table("fp_pipeline_audit")
except Exception as e:
    st.error(f"Gagal terhubung ke Supabase: {e}")
    st.stop()

# Konversi kolom tanggal
if "event_date_utc" in df_clean.columns:
    df_clean["event_date_utc"] = pd.to_datetime(df_clean["event_date_utc"]).dt.date
if "event_date_utc" in df_daily.columns:
    df_daily["event_date_utc"] = pd.to_datetime(df_daily["event_date_utc"]).dt.date

# --- Header ---
st.title("🌍 Global Earthquake Data Pipeline Dashboard")
st.caption("Final Project Infrastruktur & Platform Sains Data — Reno Theo Priangga (L200240123 | IPDS B) | Sumber: USGS API (UTC)")

# --- Sidebar Filters ---
st.sidebar.header("🔎 Filter Data")
min_mag = st.sidebar.slider("Minimum Magnitudo", float(df_clean["magnitude"].min()), float(df_clean["magnitude"].max()), 2.5, 0.1)
selected_depth = st.sidebar.multiselect(
    "Kategori Kedalaman",
    options=sorted(df_clean["depth_category"].dropna().unique()),
    default=sorted(df_clean["depth_category"].dropna().unique())
)
selected_regions = st.sidebar.multiselect(
    "Filter Wilayah/Negara (opsional)",
    options=sorted(df_clean["region_country"].dropna().unique()),
    default=[]
)

df_filtered = df_clean[
    (df_clean["magnitude"] >= min_mag) &
    (df_clean["depth_category"].isin(selected_depth))
]
if selected_regions:
    df_filtered = df_filtered[df_filtered["region_country"].isin(selected_regions)]

# --- KPI Cards ---
c1, c2, c3, c4 = st.columns(4)
c1.metric("Total Gempa (Filtered)", f"{len(df_filtered):,}")
c2.metric("Magnitudo Maksimum", f"{df_filtered['magnitude'].max():.1f}" if len(df_filtered) else "-")
c3.metric("Rata-rata Kedalaman", f"{df_filtered['depth_km'].mean():.1f} km" if len(df_filtered) else "-")
c4.metric("Data Dikarantina", f"{len(df_quarantine):,}")

st.divider()

# --- Tabs ---
tab1, tab2, tab3, tab4 = st.tabs([
    "🗺️ Peta & Tren Harian",
    "📊 Distribusi & Wilayah",
    "🛡️ Karantina & Audit Log",
    "📋 Data Explorer"
])

with tab1:
    st.subheader("Peta Sebaran Episentrum Gempa")
    if len(df_filtered) > 0:
        fig_map = px.scatter_geo(
            df_filtered,
            lat="latitude",
            lon="longitude",
            color="magnitude",
            size=df_filtered["magnitude"].clip(lower=1.0),
            hover_name="place",
            hover_data=["event_date_utc", "magnitude", "depth_km", "depth_category"],
            color_continuous_scale="Turbo",
            projection="natural earth",
            height=450
        )
        st.plotly_chart(fig_map, use_container_width=True)
    else:
        st.info("Tidak ada data yang sesuai filter.")

    st.subheader("Tren Jumlah Gempa Harian (UTC)")
    if len(df_daily) > 0:
        fig_daily = px.line(
            df_daily.sort_values("event_date_utc"),
            x="event_date_utc",
            y="total_events",
            markers=True,
            labels={"event_date_utc": "Tanggal (UTC)", "total_events": "Jumlah Gempa"}
        )
        st.plotly_chart(fig_daily, use_container_width=True)

with tab2:
    col_a, col_b = st.columns(2)
    with col_a:
        st.subheader("Ringkasan Kategori Magnitudo")
        fig_mag = px.bar(
            df_mag,
            x="magnitude_category",
            y="total_events",
            color="magnitude_category",
            text_auto=True,
            labels={"magnitude_category": "Kategori Magnitudo", "total_events": "Jumlah"}
        )
        st.plotly_chart(fig_mag, use_container_width=True)

    with col_b:
        st.subheader("Ringkasan Kategori Kedalaman")
        fig_depth = px.pie(
            df_depth,
            names="depth_category",
            values="total_events",
            hole=0.4
        )
        st.plotly_chart(fig_depth, use_container_width=True)

    st.subheader("Top 15 Wilayah/Negara dengan Kejadian Gempa Terbanyak")
    top_reg = df_region.sort_values("total_events", ascending=False).head(15)
    fig_reg = px.bar(
        top_reg,
        x="total_events",
        y="region_country",
        orientation="h",
        color="avg_magnitude",
        color_continuous_scale="OrRd",
        labels={"total_events": "Total Kejadian", "region_country": "Wilayah", "avg_magnitude": "Rata-rata Mag"}
    )
    fig_reg.update_layout(yaxis={"categoryorder": "total ascending"})
    st.plotly_chart(fig_reg, use_container_width=True)

with tab3:
    st.subheader("Riwayat Eksekusi Pipeline (fp_pipeline_audit)")
    st.dataframe(df_audit, use_container_width=True)

    st.subheader("Data Masuk Karantina (fp_earthquakes_quarantine)")
    st.caption("Record dari USGS API yang ditolak oleh PySpark Data Quality Gate (misal kedalaman negatif).")
    st.dataframe(df_quarantine, use_container_width=True)

with tab4:
    st.subheader("Tabel Data Gempa Bersih (Filtered)")
    st.dataframe(df_filtered.head(200), use_container_width=True)
    st.download_button(
        label="⬇️ Download Data Filtered (CSV)",
        data=df_filtered.to_csv(index=False).encode("utf-8"),
        file_name="earthquakes_filtered.csv",
        mime="text/csv"
    )
