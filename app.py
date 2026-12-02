from pathlib import Path

import altair as alt
import pandas as pd
import streamlit as st


DATA_FILE = Path(__file__).with_name("penjualan_kedai_kopi_sintetis.csv")
BULAN = ["Jan", "Feb", "Mar", "Apr", "Mei", "Jun", "Jul", "Agu", "Sep", "Okt", "Nov", "Des"]
HARI = ["Senin", "Selasa", "Rabu", "Kamis", "Jumat", "Sabtu", "Minggu"]
KOPI = "#966247"
HIJAU = "#27776F"


def rupiah(nilai):
    return f"Rp{nilai:,.0f}".replace(",", ".")


@st.cache_data(show_spinner=False)
def baca_data(path, versi_file):
    # Waktu modifikasi file membuat cache diperbarui saat CSV diekspor ulang.
    return pd.read_csv(path, parse_dates=["tanggal"])


st.set_page_config(page_title="Penjualan Kedai Kopi", page_icon="☕", layout="wide")
st.title("Penjualan Kedai Kopi")
st.caption("Data sintetis untuk latihan analisis · Agustus–Oktober 2026")

if not DATA_FILE.is_file():
    st.error(f"Simpan {DATA_FILE.name} di folder yang sama dengan app.py.")
    st.stop()

df = baca_data(DATA_FILE, DATA_FILE.stat().st_mtime_ns)
tanggal_awal = df["tanggal"].min().date()
tanggal_akhir = df["tanggal"].max().date()

with st.sidebar:
    st.header("Filter data")
    rentang = st.date_input(
        "Tanggal transaksi",
        value=(tanggal_awal, tanggal_akhir),
        min_value=tanggal_awal,
        max_value=tanggal_akhir,
        format="DD/MM/YYYY",
        key="rentang",
    )
    cabang = st.selectbox("Cabang", ["Semua cabang", *sorted(df["cabang"].unique())], key="cabang")
    kanal = st.selectbox("Kanal", ["Semua kanal", *sorted(df["kanal"].unique())], key="kanal")
    produk = st.multiselect(
        "Produk", sorted(df["produk"].unique()), placeholder="Semua produk", key="produk",
    )
    st.caption("Kosongkan pilihan produk untuk menampilkan semua produk.")

if len(rentang) != 2:
    st.info("Pilih tanggal awal dan tanggal akhir untuk melihat hasilnya.")
    st.stop()

awal, akhir = rentang
data = df[df["tanggal"].between(pd.Timestamp(awal), pd.Timestamp(akhir))]
if cabang != "Semua cabang":
    data = data[data["cabang"].eq(cabang)]
if kanal != "Semua kanal":
    data = data[data["kanal"].eq(kanal)]
if produk:
    data = data[data["produk"].isin(produk)]

pendapatan = data["pendapatan"].sum()
transaksi = data["id_transaksi"].nunique()
st.caption(f"{awal:%d/%m/%Y} – {akhir:%d/%m/%Y}")

kpi = st.columns(4)
kpi[0].metric("Pendapatan setelah diskon", rupiah(pendapatan), border=True)
kpi[1].metric("Transaksi", transaksi, border=True)
kpi[2].metric("Unit terjual", int(data["jumlah"].sum()), border=True)
kpi[3].metric("Rata-rata per transaksi", rupiah(pendapatan / transaksi) if transaksi else "—", border=True)

if data.empty:
    st.info("Tidak ada transaksi yang cocok. Coba perluas tanggal atau ubah filter.")
    st.stop()

ringkasan, rincian = st.tabs(["Ringkasan", "Rincian transaksi"])

with ringkasan:
    kiri, kanan = st.columns(2, gap="medium")

    with kiri, st.container(border=True):
        st.subheader("Pendapatan bulanan")
        bulan_dipilih = pd.period_range(awal, akhir, freq="M")
        bulanan = (
            data.groupby(data["tanggal"].dt.to_period("M"))["pendapatan"]
            .sum()
            .reindex(bulan_dipilih, fill_value=0)
            .rename_axis("periode")
            .reset_index()
        )
        bulanan["bulan"] = [f"{BULAN[p.month - 1]} {p.year}" for p in bulan_dipilih]
        bulanan["juta"] = bulanan["pendapatan"] / 1_000_000
        bulanan["nilai"] = bulanan["pendapatan"].map(rupiah)

        grafik_bulan = alt.Chart(bulanan.drop(columns="periode")).mark_bar(
            color=KOPI, size=36, cornerRadiusTopLeft=4, cornerRadiusTopRight=4,
        ).encode(
            x=alt.X("bulan:N", sort=bulanan["bulan"].tolist(), title=None, axis=alt.Axis(labelAngle=0)),
            y=alt.Y("juta:Q", title="Juta rupiah"),
            tooltip=[alt.Tooltip("bulan:N", title="Bulan"), alt.Tooltip("nilai:N", title="Pendapatan")],
        ).properties(height=220)
        st.altair_chart(grafik_bulan, width="stretch")

    with kanan, st.container(border=True):
        st.subheader("Pendapatan menurut produk")
        per_produk = data.groupby("produk", as_index=False).agg(
            pendapatan=("pendapatan", "sum"), unit=("jumlah", "sum"),
        )
        per_produk["juta"] = per_produk["pendapatan"] / 1_000_000
        per_produk["nilai"] = per_produk["pendapatan"].map(rupiah)
        grafik_produk = alt.Chart(per_produk).mark_bar(
            color=HIJAU, cornerRadiusTopRight=3, cornerRadiusBottomRight=3,
        ).encode(
            x=alt.X("juta:Q", title="Juta rupiah"),
            y=alt.Y("produk:N", sort="-x", title=None, axis=alt.Axis(labelLimit=150)),
            tooltip=[
                alt.Tooltip("produk:N", title="Produk"),
                alt.Tooltip("nilai:N", title="Pendapatan"),
                alt.Tooltip("unit:Q", title="Unit terjual"),
            ],
        ).properties(height=220)
        st.altair_chart(grafik_produk, width="stretch")

    kiri, kanan = st.columns(2, gap="medium")

    with kiri, st.container(border=True):
        st.subheader("Rata-rata transaksi menurut hari")
        kalender = pd.date_range(awal, akhir, freq="D")
        harian = data.groupby("tanggal").size().reindex(kalender, fill_value=0)
        rata_harian = (
            harian.groupby(harian.index.dayofweek).mean()
            .rename("rata_rata").rename_axis("urutan_hari").reset_index()
        )
        rata_harian["hari"] = [HARI[indeks] for indeks in rata_harian["urutan_hari"]]
        grafik_harian = alt.Chart(rata_harian).mark_bar(
            cornerRadiusTopLeft=4, cornerRadiusTopRight=4,
        ).encode(
            x=alt.X("hari:N", sort=HARI, title=None, axis=alt.Axis(labelAngle=0)),
            y=alt.Y("rata_rata:Q", title="Transaksi per hari"),
            color=alt.condition("datum.urutan_hari >= 5", alt.value(KOPI), alt.value(HIJAU)),
            tooltip=[alt.Tooltip("hari:N", title="Hari"), alt.Tooltip("rata_rata:Q", title="Rata-rata", format=".1f")],
        ).properties(height=190)
        st.altair_chart(grafik_harian, width="stretch")
        st.caption("Tanggal tanpa transaksi dihitung sebagai nol.")

    with kanan, st.container(border=True):
        st.subheader("Pendapatan per cabang dan kanal")
        cabang_kanal = data.pivot_table(
            index="cabang", columns="kanal", values="pendapatan", aggfunc="sum", fill_value=0,
        )
        cabang_kanal["Total"] = cabang_kanal.sum(axis=1)
        cabang_kanal = cabang_kanal.sort_values("Total", ascending=False).rename_axis("Cabang").rename_axis(None, axis=1)
        st.dataframe(
            cabang_kanal.reset_index(), hide_index=True, width="stretch",
            column_config={nama: st.column_config.NumberColumn(format="Rp %d") for nama in cabang_kanal.columns},
        )

with rincian:
    st.subheader("Daftar transaksi")
    st.dataframe(
        data[["id_transaksi", "tanggal", "cabang", "kanal", "produk", "jumlah", "nilai_diskon", "pendapatan"]]
        .sort_values(["tanggal", "id_transaksi"], ascending=False),
        hide_index=True,
        width="stretch",
        column_config={
            "id_transaksi": "ID transaksi",
            "tanggal": st.column_config.DateColumn("Tanggal", format="DD/MM/YYYY"),
            "cabang": "Cabang",
            "kanal": "Kanal",
            "produk": "Produk",
            "jumlah": "Unit",
            "nilai_diskon": st.column_config.NumberColumn("Diskon", format="Rp %d"),
            "pendapatan": st.column_config.NumberColumn("Pendapatan", format="Rp %d"),
        },
    )
