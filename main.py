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

print("Membuka Brave Browser (Mode Otomatisasi Super Massal)...")
driver = webdriver.Chrome(options=options)

url_login = "https://sehatindonesiaku.kemkes.go.id/login"
url_dashboard = "https://sehatindonesiaku.kemkes.go.id/analisa-itin-dashboard-kinerja-cakupan"

# ==========================================
# PROSES LOGIN MANUAL
# ==========================================
driver.get(url_login)
print("\nHalaman login terbuka!")
print("Silakan masukkan email, password, Captcha, dan klik 'Masuk' sekarang...")
time.sleep(45) 
print("\nWaktu login habis. Memulai penarikan 24 Antigen (Bayi + Baduta)...")

# ==========================================
# DAFTAR TARGET 24 ANTIGEN (BAYI + BADUTA)
# ==========================================
daftar_antigen = [
    # ---- KELOMPOK BAYI (Tab Default) ----
    {"tab": "bayi", "nama": "BCG-1", "huruf": "b", "turun": 0},
    {"tab": "bayi", "nama": "DPT-HB-Hib-1", "huruf": "d", "turun": 0},
    {"tab": "bayi", "nama": "DPT-HB-Hib-2", "huruf": "d", "turun": 1},
    {"tab": "bayi", "nama": "DPT-HB-Hib-3", "huruf": "d", "turun": 2},
    {"tab": "bayi", "nama": "HB-1", "huruf": "h", "turun": 0},
    {"tab": "bayi", "nama": "IDL-1", "huruf": "i", "turun": 0}, 
    {"tab": "bayi", "nama": "IPV-1", "huruf": "i", "turun": 1},
    {"tab": "bayi", "nama": "IPV-2", "huruf": "i", "turun": 2},
    {"tab": "bayi", "nama": "MR-1", "huruf": "m", "turun": 0},
    {"tab": "bayi", "nama": "PCV-1", "huruf": "p", "turun": 0},
    {"tab": "bayi", "nama": "PCV-2", "huruf": "p", "turun": 1},
    {"tab": "bayi", "nama": "POLIO-TETES-1", "huruf": "p", "turun": 2},
    {"tab": "bayi", "nama": "POLIO-TETES-2", "huruf": "p", "turun": 3},
    {"tab": "bayi", "nama": "POLIO-TETES-3", "huruf": "p", "turun": 4},
    {"tab": "bayi", "nama": "POLIO-TETES-4", "huruf": "p", "turun": 5},
    {"tab": "bayi", "nama": "ROTA-2-DOSIS-1", "huruf": "r", "turun": 0},
    {"tab": "bayi", "nama": "ROTA-2-DOSIS-2", "huruf": "r", "turun": 1},
    {"tab": "bayi", "nama": "ROTA-1", "huruf": "r", "turun": 2},
    {"tab": "bayi", "nama": "ROTA-2", "huruf": "r", "turun": 3},
    {"tab": "bayi", "nama": "ROTA-3", "huruf": "r", "turun": 4},

    # ---- KELOMPOK BADUTA (Perlu Pindah Tab) ----
    {"tab": "baduta", "nama": "DPT-HB-Hib-4", "huruf": "d", "turun": 0},
    {"tab": "baduta", "nama": "BADUTA-LENGKAP-1", "huruf": "i", "turun": 0},
    {"tab": "baduta", "nama": "MR-2", "huruf": "m", "turun": 0},
    {"tab": "baduta", "nama": "PCV-3", "huruf": "p", "turun": 0}
]

# ==========================================
# LOOPING PENARIKAN DATA
# ==========================================
for item in daftar_antigen:
    kategori_tab = item["tab"]
    nama_file_target = item["nama"]
    huruf_awal = item["huruf"]
    langkah_turun = item["turun"]
    
    print(f"\n" + "="*50)
    print(f"🚀 MEMULAI PROSES TARIK DATA: {nama_file_target} (Tab: {kategori_tab.upper()})")
    print("="*50)
    
    try:
        # 1. Refresh Dashboard 
        driver.get(url_dashboard)
        print("Memuat dashboard Tableau secara default...")
        time.sleep(15) 
        
        # 2. LOGIKA PINDAH TAB
        if kategori_tab == "baduta":
            print("Mendeteksi kebutuhan data Baduta. Mengklik tab 'Imunisasi Rutin Baduta Provinsi'...")
            try:
                tombol_tab_baduta = driver.find_element(By.XPATH, "//*[contains(text(), 'Imunisasi Rutin Baduta Provinsi')]")
                driver.execute_script("arguments[0].click();", tombol_tab_baduta)
                
                # PERBAIKAN UTAMA: Jeda diperlama dari 12 menjadi 20 detik agar aman pada load pertama
                print("Tab Baduta berhasil diklik. Menunggu Tableau merender data Baduta (20 detik)...")
                time.sleep(20)
            except Exception as e:
                print(f"[WARNING] Gagal pindah ke tab Baduta: {e}")

        # 3. Masuk Iframe & Buka Dropdown
        iframe_element = driver.find_element(By.ID, "refIframe")
        driver.switch_to.frame(iframe_element)

        tombol_dropdown = driver.find_element(By.XPATH, "//span[starts-with(@aria-label, 'Jenis Vaksin')]")
        ActionChains(driver).move_to_element(tombol_dropdown).click().perform()
        time.sleep(3) 
        
        # Bersihkan sisa file mentah lama
        file_sampah = glob.glob(os.path.join(folder_unduhan, "Data Detail Capaian*.*"))
        for f in file_sampah:
            try: os.remove(f)
            except: pass

        # 4. Navigasi Huruf Jangkar dengan Reset Posisi
        print(f"Me-reset kursor ke atas (BCG-1/DPT-4), lalu mengetik '{huruf_awal.upper()}'...")
        actions_reset = ActionChains(driver)
        actions_reset.send_keys(Keys.HOME)   
        actions_reset.pause(1.5)             
        actions_reset.send_keys(huruf_awal)  
        actions_reset.perform()
        time.sleep(2) 
        
        # Turun perlahan jika diperlukan
        if langkah_turun > 0:
            print(f"Turun {langkah_turun} langkah menuju target...")
            for i in range(langkah_turun): 
                ActionChains(driver).send_keys(Keys.ARROW_DOWN).perform()
                print(f"  -> Ketukan panah bawah ke-{i+1} dikirim")
                time.sleep(1) 
                
        # Konfirmasi
        ActionChains(driver).send_keys(Keys.ENTER).perform()
        print("Vaksin terpilih. Menunggu grafik dirender (15 detik)...")
        time.sleep(15) 

        # 5. Buka Halaman Tabel
        print("Beralih ke tabel detail...")
        tombol_menuju_download = driver.find_element(By.XPATH, "//*[contains(text(), 'Menuju Halaman Download')]")
        driver.execute_script("arguments[0].scrollIntoView({block: 'center'});", tombol_menuju_download)
        time.sleep(2) 
        ActionChains(driver).move_to_element(tombol_menuju_download).click().perform()
        
        print("Menunggu tabel detail terbuka (12 detik)...")
        time.sleep(12)
        
        # 6. Buka Popup Download
        print("Membuka popup unduhan Tableau...")
        tombol_excel = driver.find_element(By.XPATH, "//*[contains(text(), 'Download Excel/CSV')]")
        driver.execute_script("arguments[0].scrollIntoView({block: 'center'});", tombol_excel)
        time.sleep(2)
        ActionChains(driver).move_to_element(tombol_excel).click().perform()
        time.sleep(4) 
        
        # 7. Eksekusi Unduhan
        print("Menyimpan file ke folder Downloads...")
        tombol_download_final = driver.find_element(By.XPATH, "//*[text()='Download']")
        driver.execute_script("arguments[0].click();", tombol_download_final)
        time.sleep(18) 
        
        # 8. Proses Rename File Dinamis
        pencarian_file = os.path.join(folder_unduhan, "Data Detail Capaian*.*")
        daftar_file = glob.glob(pencarian_file)
        
        if daftar_file:
            file_terbaru = max(daftar_file, key=os.path.getctime)
            ekstensi = os.path.splitext(file_terbaru)[1]
            tanggal_hari_ini = time.strftime("%d%b%Y") 
            
            nama_baru = f"Capaian_{kategori_tab.upper()}_{nama_file_target}_{tanggal_hari_ini}{ekstensi}"
            path_baru = os.path.join(folder_unduhan, nama_baru)
            
            os.rename(file_terbaru, path_baru)
            print(f"✅ BERHASIL: File diamankan sebagai '{nama_baru}'")
        else:
            print(f"❌ GAGAL RENAME: File mentah tidak ditemukan untuk {nama_file_target}.")
            
    except Exception as e:
        print(f"❌ TERJADI ERROR PADA ANTIGEN {nama_file_target}: {e}")
        print("Sistem akan melewati antigen ini dan lanjut ke yang berikutnya.")
        time.sleep(5) 

print("\n" + "="*50)
print("🎉 SELURUH PROSES PENARIKAN 24 ANTIGEN SELESAI! 🎉")
print("Data Bayi dan Baduta sudah siap digunakan.")
print("="*50)