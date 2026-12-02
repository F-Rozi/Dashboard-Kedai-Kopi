# Dashboard Kedai Kopi

Dashboard Streamlit untuk mengeksplorasi 700 transaksi sintetis kedai kopi selama Agustus–Oktober 2026. Gunakan filter tanggal, cabang, kanal, dan produk untuk melihat perubahan metrik dan grafik.

## Video demo

[Buka video demo di Google Drive](https://drive.google.com/drive/folders/1amAIwsKnSsCmyLWnEQTwno0_PDvznO0t?usp=sharing)

## Isi proyek

- `app.py` menjalankan dashboard Streamlit.
- `analisis_penjualan_kedai_kopi.ipynb` berisi notebook analisis.
- `penjualan_kedai_kopi_sintetis.csv` berisi data sintetis yang dibaca dashboard. Simpan file ini di folder yang sama dengan `app.py`.

## Menjalankan dashboard dengan Conda di Windows

Unduh proyek dari menu **Code → Download ZIP** di GitHub, lalu ekstrak. Jika sudah memakai Git, kamu juga bisa menjalankan `git clone https://github.com/F-Rozi/Dashboard-Kedai-Kopi.git`.

### 1. Instal Miniconda

Jalankan di Windows PowerShell. Lewati langkah ini jika Conda sudah terpasang.

```powershell
winget install --id Anaconda.Miniconda3 --exact --source winget
```

### 2. Siapkan Conda di PowerShell VS Code

Buka **Anaconda Prompt** atau **Miniconda Prompt** dari Start Menu, lalu jalankan perintah berikut.

```powershell
conda --version
conda init powershell
```

Tutup dan buka ulang VS Code, lalu buka terminal PowerShell baru. Jika profil PowerShell gagal dimuat, jalankan langkah berikutnya langsung dari Anaconda Prompt atau Miniconda Prompt.

### 3. Buat dan aktifkan environment

```powershell
conda --version
conda create -n kedai-kopi-demo python=3.11 pip
conda activate kedai-kopi-demo
conda env list
```

Ketik `y` jika diminta konfirmasi. Environment aktif ditandai dengan `(kedai-kopi-demo)` di prompt dan `*` di daftar environment. Setelah environment dibuat, kamu cukup menjalankan `conda activate kedai-kopi-demo` di terminal baru.

### 4. Instal paket dan cek versinya

```powershell
python -m pip install streamlit altair "pandas==2.2.3" "numpy==2.0.2"
python -c "import pandas, numpy; print('pandas:', pandas.__version__); print('NumPy:', numpy.__version__)"
```

`python -m pip` memasang paket untuk Python yang sedang aktif. Pada langkah ini, paket terpasang di environment `kedai-kopi-demo`.

### 5. Jalankan dashboard

Ganti contoh path di bawah dengan lokasi folder `Dashboard-Kedai-Kopi` di laptopmu. Jika terminal VS Code sudah terbuka di folder yang berisi `app.py`, langsung jalankan perintah Streamlit.

```powershell
cd "C:\path\ke\Dashboard-Kedai-Kopi"
python -m streamlit run app.py
```

Buka **Local URL** yang tampil di terminal jika browser belum terbuka. Tekan `Ctrl+C` di terminal untuk menghentikan dashboard.
