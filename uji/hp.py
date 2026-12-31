import glob, os, re, subprocess as sp, sys, time, xml.etree.ElementTree as ET
from urllib.parse import quote
A = "com.nexaku.vpn"; os.makedirs("hasil", exist_ok=True); gagal = 0; log = open("hasil/uji.txt", "w")
def adb(*a, t=90): return sp.run(["adb", *a], capture_output=True, text=True, timeout=t)
def sh(c): return adb("shell", c).stdout
def ok(n, b, ket=""):
    global gagal; gagal += not b; s = ("ok    " if b else "GAGAL ") + n + ("" if b else "  <- " + str(ket)[:900]); print(s, flush=True); log.write(s + "\n"); log.flush()
def pohon():
    for _ in range(4):
        sh("uiautomator dump /sdcard/u.xml"); x = adb("exec-out", "cat", "/sdcard/u.xml").stdout
        try: return ET.fromstring(x[x.index("<?xml"):])
        except (ValueError, ET.ParseError): time.sleep(1)
    return ET.Element("x")
def layar(): return "\n".join(n.get("text") or n.get("content-desc") or "" for n in pohon().iter("node") if n.get("text") or n.get("content-desc"))
def ketuk(teks, ke=0, wajib=True):
    for _ in range(6):
        n = [x for x in pohon().iter("node") if (x.get("text") or "") == teks]
        if len(n) > ke:
            a, b, c, d = map(int, re.findall(r"\d+", n[ke].get("bounds"))); sh(f"input tap {(a+c)//2} {(b+d)//2}"); time.sleep(1.5); return True
        time.sleep(1.5)
    if wajib: ok("tombol " + teks, False, layar())
    return False
def tunggu(f, s=30):
    e = time.time() + s
    while time.time() < e:
        if f(): return True
        time.sleep(1.5)
    return False
def foto(n): open(f"hasil/{n}.png", "wb").write(sp.run(["adb", "exec-out", "screencap", "-p"], capture_output=True).stdout)
def srv(): return open("server.log").read()
buka = f"am start -W -n {A}/com.v2ray.ang.ui.mobile.main.MainActivity"
link = "vless://11111111-2222-4333-8444-555555555555@10.0.2.2:18080?encryption=none&security=none&type=ws&path=%2Fvless#Nexaku-Budi-1"
sh("settings put global hide_error_dialogs 1; setprop debug.nexaku.api http://10.0.2.2:8099"); apk = glob.glob("apk/*x86_64*.apk")[0]; r = adb("install", "-g", apk, t=300); ok("terpasang", "Success" in r.stdout, r.stdout + r.stderr)
print(sh(f"cmd package resolve-activity --brief {A}")); time.sleep(15); sh(f"monkey -p {A} -c android.intent.category.LAUNCHER 1"); time.sleep(10)
t = layar(); foto("1-kosong"); ok("layar awal", all(x in t for x in ["Nexaku VPN", "START", "Unduh", "Unggah", "Belum ada config", "Tempel config", "Kelola config", "Masuk"]), t); ok("tanpa merek lain", not re.search("suyadi|v2rayng", t, re.I), t)
ketuk("START"); t = layar(); ok("START tanpa akun membuka pilihan", "Tambah akun VPN" in t and "Masuk member" in t, t); foto("2-tambah"); ketuk("Batal")
# akun lewat link web, seperti yang dikirim di WhatsApp
adb("shell", f"am start -W -a android.intent.action.VIEW -d 'https://nexaku.com/app#{quote(link, safe='')}' -n {A}/com.v2ray.ang.ui.UrlSchemeActivity"); time.sleep(6)
t = layar(); foto("3-akun"); ok("link memasukkan akun", "Nexaku-Budi-1" in t and "VLESS, 10.0.2.2" in t, t)
# salin, hapus, lalu tempel dari papan klip
ketuk("Kelola config"); foto("4-daftar"); ketuk("Salin"); time.sleep(2); ketuk("Hapus"); t = layar(); ok("tanya sebelum menghapus", "Hapus akun ini?" in t, t)
n = len([x for x in pohon().iter("node") if x.get("text") == "Hapus"]); ketuk("Hapus", n - 1); time.sleep(3); t = layar(); ok("akun terhapus", "Belum ada config" in t, t); ketuk("Kembali"); time.sleep(1)
ketuk("Tempel config"); ok("tempel config", tunggu(lambda: "Nexaku-Budi-1" in layar(), 15), layar())
# "Ubah" ada di semua config, juga yang tidak dipakai (1.4.1)
dua = "vless://22222222-3333-4444-8555-666666666666@10.0.2.9:18081?encryption=none&security=none&type=ws&path=%2Flain#Nexaku-Lain-2"
adb("shell", f"am start -W -a android.intent.action.VIEW -d 'https://nexaku.com/app#{quote(dua, safe='')}' -n {A}/com.v2ray.ang.ui.UrlSchemeActivity"); time.sleep(6); sh(buka); time.sleep(3)
ketuk("Kelola config"); isi = lambda: [x for x in layar().split("\n") if x.startswith("Nexaku-") or x in ("Dipakai", "Tidak dipakai", "Pakai", "Ubah", "Salin", "Hapus")]; t = isi(); foto("40-dua-config")
nama = [x for x in t if x.startswith("Nexaku-")]; keadaan = [x for x in t if x in ("Dipakai", "Tidak dipakai")]; ok("dua config, satu dipakai", len(nama) == 2 and sorted(keadaan) == ["Dipakai", "Tidak dipakai"], t)
ok("urutan tombol", [x for x in t if x in ("Pakai", "Ubah", "Salin", "Hapus")] == sum((["Pakai", "Ubah", "Salin", "Hapus"] if k == "Tidak dipakai" else ["Ubah", "Salin", "Hapus"] for k in keadaan), []), t)
i = keadaan.index("Tidak dipakai"); alamat = "10.0.2.9" if nama[i] == "Nexaku-Lain-2" else "10.0.2.2"; ketuk("Ubah", i); ok("Ubah pada config yang tidak dipakai membuka isinya", tunggu(lambda: alamat in layar() and "Nexaku" in layar(), 20) and "Kelola config" not in layar(), layar()); foto("41-ubah")
sh("input keyevent BACK"); time.sleep(2)
if "Kelola config" not in layar(): sh("input keyevent BACK"); time.sleep(2)
ok("yang dipakai tidak berganti", [x for x in isi() if x in ("Dipakai", "Tidak dipakai")] == keadaan, isi())
def letak(): return [tuple(map(int, re.findall(r"\d+", x.get("bounds")))) for x in pohon().iter("node") if x.get("text") in ("Pakai", "Ubah", "Salin", "Hapus")]
if nama[i] == "Nexaku-Budi-1": ketuk("Pakai"); time.sleep(1)
tinggi = {d - b for a, b, c, d in letak()}; ok("tombol sebaris, tulisan tidak terpotong", len({b for a, b, c, d in letak()}) == 2 and max(tinggi) - min(tinggi) <= 2, letak())
sh("wm size 720x1280; wm density 360; settings put system font_scale 1.3"); time.sleep(3); sh(buka); time.sleep(4)
if "Tidak dipakai" not in layar(): ketuk("Kelola config")
foto("42-kecil-besar"); tinggi = {d - b for a, b, c, d in letak()}; ok("layar kecil huruf besar: tulisan tetap satu baris", len(tinggi) and max(tinggi) - min(tinggi) <= 2 and max(tinggi) < 90, letak())
sh("wm size reset; wm density reset; settings put system font_scale 1.0"); time.sleep(3); sh(buka); time.sleep(4)
if "Tidak dipakai" not in layar(): ketuk("Kelola config")
ketuk("Hapus", [x for x in isi() if x.startswith("Nexaku-")].index("Nexaku-Lain-2")); n = len([x for x in pohon().iter("node") if x.get("text") == "Hapus"]); ketuk("Hapus", n - 1); time.sleep(3); t = layar(); ok("config lain dihapus", "Nexaku-Lain-2" not in t and "Nexaku-Budi-1" in t, t); ketuk("Kembali"); time.sleep(1)
# sambungkan
ketuk("START"); time.sleep(4)
for b in ("OK", "Oke", "ALLOW", "Allow"):
    if ketuk(b, wajib=False) if b in layar().split("\n") else False: break
s = tunggu(lambda: "Tersambung" in layar(), 40); t = layar(); ok("tersambung", s and "STOP" in t, t); time.sleep(6)
ok("lalu lintas lewat server VPN", tunggu(lambda: "accepted" in srv(), 40), srv()[-900:]); foto("5-tersambung")
ketuk("Ketuk untuk tes koneksi", wajib=False); ok("tes koneksi", tunggu(lambda: "Internet lancar" in layar(), 40), layar()); foto("6-tes")
t = layar(); foto("7-kecepatan"); ok("kecepatan tampil", re.search(r"Total [\d.]+ (KB|MB)", t), t)
sh("input keyevent HOME"); time.sleep(5); sh(buka); time.sleep(4); t = layar(); ok("tetap tersambung setelah ditutup", "Tersambung" in t, t); m = re.search(r"(\d\d):(\d\d):(\d\d)", t); ok("lama sambungan tidak mengulang", m and int(m[1]) * 3600 + int(m[2]) * 60 + int(m[3]) >= 15, t)
sh("cmd statusbar expand-notifications"); time.sleep(3); foto("8-notifikasi"); t = layar(); ok("notifikasi", "Nexaku" in t and not re.search("suyadi|v2rayng", t, re.I), t); sh("cmd statusbar collapse"); time.sleep(2)
ketuk("Kelola config"); ketuk("Hapus"); n = len([x for x in pohon().iter("node") if x.get("text") == "Hapus"]); ketuk("Hapus", n - 1); time.sleep(3); t = layar(); ok("akun yang sedang tersambung tidak terhapus", "Nexaku-Budi-1" in t, t); ketuk("Kembali")
ketuk("STOP"); ok("terputus", tunggu(lambda: "Belum tersambung" in layar(), 20), layar())
ketuk("Menu"); foto("9-menu"); t = layar(); ok("menu pembaruan", re.search("Periksa pembaruan|Perbarui aplikasi", t) and "Versi " in t, t)
if "Perbarui aplikasi" in t: # server sedang menawarkan versi uji untuk HP virtual
    ketuk("Perbarui aplikasi"); ok("versi baru ditawarkan", tunggu(lambda: "Ukuran" in layar() and "Perbarui" in layar(), 20), layar()); foto("13-pembaruan"); sh(f"appops set {A} REQUEST_INSTALL_PACKAGES allow"); ketuk("Perbarui")
    fokus = lambda: "".join(x for x in sh("dumpsys window").splitlines() if "mCurrentFocus" in x); ok("terunduh, pemasang Android terbuka", tunggu(lambda: "packageinstaller" in fokus().lower(), 120), fokus() + layar()); foto("14-pemasang")
    sh("input keyevent BACK"); time.sleep(3)
    for b in ("CANCEL", "Cancel"):
        if b in layar().split("\n"): ketuk(b, wajib=False); time.sleep(2); break
    t = layar(); ok("kembali ke aplikasi, tinggal pasang", "Siap dipasang" in t, t); foto("15-siap"); ketuk("Tutup"); ketuk("Menu"); t = layar()
ok("statistik bisa dimatikan", "Statistik anonim: nyala" in t and "Bagikan ke hotspot" in t, t); ketuk("Pengaturan"); time.sleep(3); foto("10-pengaturan"); sh("input keyevent BACK"); time.sleep(2)
adb("shell", f"am start -W -a android.intent.action.SEND -t text/plain --es android.intent.extra.TEXT 'halo ini bukan config' -n {A}/com.v2ray.ang.ui.UrlSchemeActivity"); time.sleep(4); t = layar(); ok("teks sembarangan tidak merusak", "START" in t and "Nexaku-Budi-1" in t, t)
# member di dalam aplikasi, dengan server tiruan
def cari(teks, ke=0):
    for _ in range(6):
        if len([x for x in layar().split("\n") if x == teks]) > ke: return ketuk(teks, ke)
        sh("input swipe 500 1400 500 800 500"); time.sleep(1.5)
    ok("tombol " + teks, False, layar()); return False
def cari_ada(teks):
    if teks in layar(): return True
    sh("input swipe 500 1400 500 900 500"); return False
def ketik(label, isi): ketuk(label); sh(f"input text '{isi}'"); time.sleep(1)
def tutupketik():
    if "mInputShown=true" in sh("dumpsys input_method"): sh("input keyevent BACK"); time.sleep(1.5)
ketuk("Masuk"); t = layar(); foto("20-masuk"); ok("layar masuk", all(x in t for x in ["Masuk member", "Masuk dengan Google", "Daftar member", "Lupa password"]), t)
ketik("Email", "ani@contoh.id"); ketik("Password", "salah"); tutupketik(); ketuk("Masuk"); ok("password salah ditolak", tunggu(lambda: "Email atau password salah" in layar(), 15), layar())
n = [x for x in pohon().iter("node") if "EditText" in x.get("class", "")]; a, b, c, d = map(int, re.findall(r"\d+", n[-1].get("bounds"))); sh(f"input tap {(a+c)//2} {(b+d)//2}"); time.sleep(1); sh("input keyevent MOVE_END; for i in 1 2 3 4 5 6; do input keyevent DEL; done; input text rahasia-ani-1"); tutupketik(); foto("21-isi"); ketuk("Masuk")
ok("masuk member", tunggu(lambda: "Akun VPN saya" in layar() and "Rp25.000" in layar(), 25), layar()); time.sleep(4); t = layar(); foto("22-akun"); ok("akun dan sisa hari", "Nexaku-Ani-1" in t and "Sisa 4 hari" in t and "Sudah habis" in t and "Akun saya" in t, t)
cari("Sambungkan"); ok("sambungkan dari akun member", tunggu(lambda: "Tersambung" in layar() and "STOP" in layar(), 40), layar()); t = layar(); foto("23-sambung"); ok("config member dipakai", "Nexaku-Ani-1" in t and "sisa 4 hari" in t, t)
ketuk("Akun saya"); time.sleep(2); cari("Perpanjang"); ok("harga perpanjang", tunggu(lambda: "Rp6.300" in layar(), 20), layar()); foto("24-panjang"); cari("Bayar dari saldo"); ok("perpanjang", tunggu(lambda: "ditambah 30 hari" in layar(), 20), layar()); t = layar(); ok("sisa hari dan saldo berubah", "Sisa 34 hari" in t and "Rp18.700" in t, t)
cari("Beli akun VPN"); tunggu(lambda: "Mau berapa hari?" in layar(), 20); foto("25-beli"); cari("2 HP"); time.sleep(1); cari("Bayar dari saldo"); ok("PIN diminta", tunggu(lambda: "Masukkan PIN" in layar(), 15), layar()); ketik("PIN 6 angka", "123456"); foto("26-pin"); tutupketik(); ketuk("Lanjut"); ok("beli akun", tunggu(lambda: "sudah jadi" in layar(), 20), layar()); t = layar(); ok("harga 2 HP dipotong", "Rp9.880" in t, t)
sh("input swipe 500 800 500 1500 300"); ketuk("Isi saldo"); tunggu(lambda: "Mau isi berapa?" in layar(), 15); foto("27-isi"); cari("Tampilkan QRIS"); ok("QRIS tampil", tunggu(lambda: "Rp20.537" in layar(), 15), layar()); foto("28-qris"); cari("Simpan gambar QRIS"); time.sleep(3); foto("29-simpan")
if int(sh("getprop ro.build.version.sdk")) >= 29: ok("QRIS tersimpan di galeri", "QRIS-Nexaku-20537" in sh("ls /sdcard/Pictures/Nexaku"), layar())
else: sh("input keyevent BACK"); time.sleep(2)
ok("saldo masuk sendiri", tunggu(lambda: "Saldo masuk Rp20.537" in layar(), 60), layar())
cari("Beli paket data"); tunggu(lambda: "Nomor HP yang diisi" in layar(), 15); time.sleep(2); ketik("Nomor HP yang diisi", "081234567890")
tutupketik(); foto("35-data")
if int(sh("getprop ro.build.version.sdk")) < 29: sh("input tap 550 880"); time.sleep(3) # pembaca layar Android 9 menyimpan tampilan lama selama kolom masih aktif
t = layar(); ok("paket sesuai kartu", "Kartu Telkomsel" in t and "Rp14.500" in t and "Sedang tutup" in t and "XL Data" not in t and "Telkomsel 5.000" not in t, t)
ketuk("Telkomsel Data 22 GB 7 Hari"); cari("Bayar dari saldo"); t = layar(); foto("36-yakin"); ok("tanya nomor dulu", "Nomornya sudah benar?" in t and "081234567890" in t, t); ketuk("Bayar"); ok("PIN paket data", tunggu(lambda: "Masukkan PIN" in layar(), 15), layar()); ketik("PIN 6 angka", "123456"); tutupketik(); ketuk("Lanjut"); ok("paket data diproses", tunggu(lambda: "sedang diproses" in layar(), 20), layar()); foto("37-diproses")
ok("status berubah sendiri", tunggu(lambda: cari_ada("Berhasil"), 60), layar()); sh("input swipe 500 700 500 1700 300"); ketuk("Kembali")
sh("input swipe 500 700 500 1700 300"); cari("Edit"); ok("edit membuka config", tunggu(lambda: "10.0.2.2" in layar() and "18080" in layar(), 20), layar()); foto("38-edit"); sh("input keyevent BACK"); time.sleep(2)
if "Akun VPN saya" not in layar(): sh("input keyevent BACK"); time.sleep(2)
t = layar(); foto("39-tombol"); ok("kembali dari edit", "Akun VPN saya" in t, t)
cari("Riwayat saldo"); ok("riwayat", tunggu(lambda: "Perpanjang VPN" in layar() and "-Rp6.300" in layar(), 15), layar()); foto("30-riwayat"); ketuk("Kembali"); cari("Bantuan"); time.sleep(1); foto("31-bantuan"); ketuk("Kembali")
cari("Keluar"); time.sleep(1); t = layar(); ok("tanya sebelum keluar", "Keluar dari akun member?" in t, t); n = len([x for x in layar().split("\n") if x == "Keluar"]); ketuk("Keluar", n - 1); ok("keluar", tunggu(lambda: "Masuk member" in layar(), 25), layar())
ketuk("VPN"); time.sleep(2); t = layar(); foto("32-keluar"); ok("config member ikut hilang, tempelan tetap", "Nexaku-Ani" not in t and "Nexaku-Budi-1" in t and "Belum tersambung" in t, t)
ketuk("Masuk"); ketuk("Masuk dengan Google"); time.sleep(6); foto("33-google"); adb("shell", f"am start -W -a android.intent.action.VIEW -d 'nexaku://masuk?tiket={'ab'*24}' -n {A}/com.v2ray.ang.ui.UrlSchemeActivity"); ok("masuk lewat Google", tunggu(lambda: "Akun VPN saya" in layar(), 25), layar()); ketuk("VPN"); time.sleep(2)
if int(sh("getprop ro.build.version.sdk")) >= 29: sh("cmd uimode night yes"); time.sleep(3); sh(buka); time.sleep(3); foto("11-gelap"); sh("cmd uimode night no")
sh("wm size 720x1280; wm density 360; settings put system font_scale 1.3"); time.sleep(3); sh(buka); time.sleep(4); foto("12-kecil")
# seperti kuota yang hanya jalan lewat VPN: sambungan langsung ke situs mana pun tersambung, tapi datanya tidak pernah sampai. Memakai nexaku.com yang asli.
sh("wm size reset; wm density reset; settings put system font_scale 1.0; setprop debug.nexaku.api ''"); adb("root"); time.sleep(5); adb("wait-for-device"); uid = re.search(r"(?:userId|appId|uid)=(\d+)", sh(f"dumpsys package {A}"))[1]
for ip in ("iptables", "ip6tables"): print(sh(f"{ip} -I OUTPUT -m owner --uid-owner {uid} -p tcp --dport 443 -m length --length 100:65535 -j DROP 2>&1"))
sh(f"am force-stop {A}"); time.sleep(2); sh(buka); time.sleep(5)
if "STOP" not in layar(): ketuk("START")
ok("tersambung lagi", tunggu(lambda: "Tersambung" in layar(), 40), layar()); ketuk("Akun saya" if "Akun saya" in layar() else "Masuk"); ok("sesi palsu ditolak server asli, lewat VPN", tunggu(lambda: "Masuk member" in layar(), 60), layar())
ketik("Email", "uji-hp-virtual@contoh.id"); ketik("Password", "bukan-sandi-1"); tutupketik(); ketuk("Masuk"); ok("server asli menjawab lewat VPN", tunggu(lambda: re.search("salah|terdaftar", layar()), 60), layar()); foto("34-lewat-vpn")
ketuk("VPN"); ketuk("STOP"); tunggu(lambda: "Belum tersambung" in layar(), 20); ketuk("Masuk"); ketik("Email", "uji-hp-virtual@contoh.id"); ketik("Password", "bukan-sandi-1"); tutupketik(); ketuk("Masuk"); ok("tanpa VPN memang terhalang", tunggu(lambda: "Tidak bisa menghubungi" in layar(), 60), layar())
f = sp.run(["adb", "logcat", "-d", "-s", "AndroidRuntime:E"], capture_output=True, text=True).stdout; ok("tidak pernah mogok", "FATAL" not in f, f[-3000:])
print("GAGAL:", gagal); sys.exit(gagal > 0)
