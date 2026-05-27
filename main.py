import time
import os
import glob
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.common.action_chains import ActionChains 
from selenium.webdriver.common.keys import Keys

# ==========================================
# KONFIGURASI FOLDER & BROWSER
# ==========================================
folder_unduhan = os.path.expanduser("~/Downloads") 

options = Options()
options.add_experimental_option("detach", True) 
options.binary_location = "/Applications/Brave Browser.app/Contents/MacOS/Brave Browser"
options.add_argument("--disable-brave-extension")
options.add_argument("--disable-features=BraveShields")

prefs = {
    "download.default_directory": folder_unduhan, 
    "download.prompt_for_download": False,      
    "download.directory_upgrade": True,
    "safebrowsing.enabled": True
}
options.add_experimental_option("prefs", prefs)

print("Membuka Brave Browser (Mode Otomatisasi Massal)...")
driver = webdriver.Chrome(options=options)

url_login = "https://sehatindonesiaku.kemkes.go.id/login"
url_dashboard = "https://sehatindonesiaku.kemkes.go.id/analisa-itin-dashboard-kinerja-cakupan"

# ==========================================
# PROSES LOGIN MANUAL
# ==========================================
driver.get(url_login)
print("\nHalaman login terbuka!")
print("Silakan masukkan email, password, Captcha, dan klik 'Masuk' sekarang...")
time.sleep(45) # Jeda waktu untuk Anda login 
print("\nWaktu login habis. Memulai penarikan 20 Antigen...")

# ==========================================
# DAFTAR TARGET ANTIGEN 
# ==========================================
daftar_antigen = [
    {"nama": "BCG-1", "huruf": "b", "turun": 0},
    {"nama": "DPT-HB-Hib-1", "huruf": "d", "turun": 0},
    {"nama": "DPT-HB-Hib-2", "huruf": "d", "turun": 1},
    {"nama": "DPT-HB-Hib-3", "huruf": "d", "turun": 2},
    {"nama": "HB-1", "huruf": "h", "turun": 0},
    {"nama": "IDL-1", "huruf": "i", "turun": 0}, 
    {"nama": "IPV-1", "huruf": "i", "turun": 1},
    {"nama": "IPV-2", "huruf": "i", "turun": 2},
    {"nama": "MR-1", "huruf": "m", "turun": 0},
    {"nama": "PCV-1", "huruf": "p", "turun": 0},
    {"nama": "PCV-2", "huruf": "p", "turun": 1},
    {"nama": "POLIO-TETES-1", "huruf": "p", "turun": 2},
    {"nama": "POLIO-TETES-2", "huruf": "p", "turun": 3},
    {"nama": "POLIO-TETES-3", "huruf": "p", "turun": 4},
    {"nama": "POLIO-TETES-4", "huruf": "p", "turun": 5},
    {"nama": "ROTA-2-DOSIS-1", "huruf": "r", "turun": 0},
    {"nama": "ROTA-2-DOSIS-2", "huruf": "r", "turun": 1},
    {"nama": "ROTA-1", "huruf": "r", "turun": 2},
    {"nama": "ROTA-2", "huruf": "r", "turun": 3},
    {"nama": "ROTA-3", "huruf": "r", "turun": 4}
]

# ==========================================
# LOOPING PENARIKAN DATA
# ==========================================
for item in daftar_antigen:
    nama_file_target = item["nama"]
    huruf_awal = item["huruf"]
    langkah_turun = item["turun"]
    
    print(f"\n" + "="*50)
    print(f"🚀 MEMULAI PROSES TARIK DATA: {nama_file_target}")
    print("="*50)
    
    try:
        # 1. Refresh Dashboard (Kembali ke default: IDL)
        driver.get(url_dashboard)
        print("Memuat dashboard Tableau...")
        time.sleep(15) # Jeda diperlama agar halaman web benar-benar siap
        
        # 2. Masuk Iframe & Buka Dropdown
        iframe_element = driver.find_element(By.ID, "refIframe")
        driver.switch_to.frame(iframe_element)

        tombol_dropdown = driver.find_element(By.XPATH, "//span[starts-with(@aria-label, 'Jenis Vaksin')]")
        ActionChains(driver).move_to_element(tombol_dropdown).click().perform()
        time.sleep(3) # Tunggu animasi dropdown turun
        
        # Hapus sisa file "Data Detail Capaian" lama (jika ada yang nyangkut dari putaran sebelumnya)
        file_sampah = glob.glob(os.path.join(folder_unduhan, "Data Detail Capaian*.*"))
        for f in file_sampah:
            try: os.remove(f)
            except: pass

        # 3. MENGGUNAKAN TRIK NAVIGASI HURUF PERTAMA DENGAN JEDA MUTLAK
        print(f"Mengetik huruf '{huruf_awal.upper()}' sebagai jangkar...")
        ActionChains(driver).send_keys(huruf_awal).perform()
        time.sleep(2) # Waktu tunggu absolut agar lompatan abjad ter-render sempurna
        
        # Turun perlahan sesuai offset (DIPERBAIKI)
        if langkah_turun > 0:
            print(f"Turun {langkah_turun} langkah menuju target...")
            for i in range(langkah_turun): 
                # Mengirim ketukan satu per satu dengan jeda murni dari Python
                ActionChains(driver).send_keys(Keys.ARROW_DOWN).perform()
                print(f"  -> Ketukan panah bawah ke-{i+1} berhasil dikirim")
                time.sleep(1) # JEDA 1 DETIK PENUH PER KETUKAN
                
        # Konfirmasi Pilihan
        ActionChains(driver).send_keys(Keys.ENTER).perform()
        print("Vaksin terpilih. Menunggu grafik dirender (15 detik)...")
        time.sleep(15) 

        # 4. Menuju Halaman Download
        print("Beralih ke tabel detail...")
        tombol_menuju_download = driver.find_element(By.XPATH, "//*[contains(text(), 'Menuju Halaman Download')]")
        driver.execute_script("arguments[0].scrollIntoView({block: 'center'});", tombol_menuju_download)
        time.sleep(2) 
        ActionChains(driver).move_to_element(tombol_menuju_download).click().perform()
        
        print("Menunggu tabel detail terbuka (12 detik)...")
        time.sleep(12)
        
        # 5. Klik Download Excel/CSV awal
        print("Membuka popup unduhan Tableau...")
        tombol_excel = driver.find_element(By.XPATH, "//*[contains(text(), 'Download Excel/CSV')]")
        driver.execute_script("arguments[0].scrollIntoView({block: 'center'});", tombol_excel)
        time.sleep(2)
        ActionChains(driver).move_to_element(tombol_excel).click().perform()
        time.sleep(4) 
        
        # 6. Klik Download Biru
        print("Menyimpan file ke folder Downloads...")
        tombol_download_final = driver.find_element(By.XPATH, "//*[text()='Download']")
        driver.execute_script("arguments[0].click();", tombol_download_final)
        time.sleep(18) 
        
        # 7. Proses Rename File
        pencarian_file = os.path.join(folder_unduhan, "Data Detail Capaian*.*")
        daftar_file = glob.glob(pencarian_file)
        
        if daftar_file:
            file_terbaru = max(daftar_file, key=os.path.getctime)
            ekstensi = os.path.splitext(file_terbaru)[1]
            tanggal_hari_ini = time.strftime("%d%b%Y") 
            
            # Format akhir: Capaian_POLIO-TETES-2_27May2026.xlsx
            nama_baru = f"Capaian_{nama_file_target}_{tanggal_hari_ini}{ekstensi}"
            path_baru = os.path.join(folder_unduhan, nama_baru)
            
            os.rename(file_terbaru, path_baru)
            print(f"✅ BERHASIL: File disimpan sebagai '{nama_baru}'")
        else:
            print(f"❌ GAGAL RENAME: File mentah tidak ditemukan untuk {nama_file_target}.")
            
    except Exception as e:
        print(f"❌ TERJADI ERROR PADA ANTIGEN {nama_file_target}.")
        print("Sistem akan melewati antigen ini dan lanjut ke yang berikutnya.")
        time.sleep(5) # Jeda sebelum lanjut ke putaran berikutnya agar browser tidak crash

print("\n" + "="*50)
print("🎉 SELURUH PROSES PENARIKAN 20 ANTIGEN SELESAI! 🎉")
print("Silakan cek folder Downloads Anda.")
print("="*50)