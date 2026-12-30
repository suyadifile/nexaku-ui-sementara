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
sh("settings put global hide_error_dialogs 1"); apk = glob.glob("apk/*x86_64*.apk")[0]; r = adb("install", "-g", apk, t=300); ok("terpasang", "Success" in r.stdout, r.stdout + r.stderr)
print(sh(f"cmd package resolve-activity --brief {A}")); time.sleep(15); sh(f"monkey -p {A} -c android.intent.category.LAUNCHER 1"); time.sleep(10)
t = layar(); foto("1-kosong"); ok("layar awal", all(x in t for x in ["Nexaku VPN", "START", "Tempel config", "Pindai QR", "Portal Nexaku"]), t); ok("tanpa merek lain", not re.search("suyadi|v2rayng", t, re.I), t)
ketuk("START"); t = layar(); ok("START tanpa akun membuka pilihan", "Tambah akun VPN" in t, t); foto("2-tambah"); ketuk("Batal")
# akun lewat link web, seperti yang dikirim di WhatsApp
adb("shell", f"am start -W -a android.intent.action.VIEW -d 'https://nexaku.com/app#{quote(link, safe='')}' -n {A}/com.v2ray.ang.ui.UrlSchemeActivity"); time.sleep(6)
t = layar(); foto("3-akun"); ok("link memasukkan akun", "Nexaku-Budi-1" in t and "VLESS, 10.0.2.2" in t, t)
# salin, hapus, lalu tempel dari papan klip
ketuk("Kelola"); foto("4-daftar"); ketuk("Salin"); time.sleep(2); ketuk("Hapus"); t = layar(); ok("tanya sebelum menghapus", "Hapus akun ini?" in t, t)
n = len([x for x in pohon().iter("node") if x.get("text") == "Hapus"]); ketuk("Hapus", n - 1); time.sleep(3); t = layar(); ok("akun terhapus", "Belum ada akun" in t, t); ketuk("Kembali"); time.sleep(1)
ketuk("Tempel config"); ok("tempel config", tunggu(lambda: "Akun yang dipakai" in layar() and "Nexaku-Budi-1" in layar(), 15), layar())
# sambungkan
ketuk("START"); time.sleep(4)
for b in ("OK", "Oke", "ALLOW", "Allow"):
    if ketuk(b, wajib=False) if b in layar().split("\n") else False: break
s = tunggu(lambda: "Tersambung" in layar(), 40); t = layar(); ok("tersambung", s and "STOP" in t, t); time.sleep(6)
ok("lalu lintas lewat server VPN", tunggu(lambda: "accepted" in srv(), 40), srv()[-900:]); foto("5-tersambung")
ketuk("Ketuk untuk tes koneksi", wajib=False); ok("tes koneksi", tunggu(lambda: "Internet lancar" in layar(), 40), layar()); foto("6-tes")
geser = lambda: (sh("input swipe 500 1500 500 600 600"), time.sleep(2), "Bagikan ke hotspot" in layar())[-1]; tunggu(geser, 25); t = layar(); foto("7-bawah"); ok("kecepatan dan hotspot tampil", "Unggah" in t and "Bagikan ke hotspot" in t, t); [sh("input swipe 500 600 500 1500 600") for _ in range(3)]; time.sleep(1)
sh("input keyevent HOME"); time.sleep(5); sh(buka); time.sleep(4); t = layar(); ok("tetap tersambung setelah ditutup", "Tersambung" in t, t); m = re.search(r"(\d\d):(\d\d):(\d\d)", t); ok("lama sambungan tidak mengulang", m and int(m[1]) * 3600 + int(m[2]) * 60 + int(m[3]) >= 15, t)
sh("cmd statusbar expand-notifications"); time.sleep(3); foto("8-notifikasi"); t = layar(); ok("notifikasi", "Nexaku" in t and not re.search("suyadi|v2rayng", t, re.I), t); sh("cmd statusbar collapse"); time.sleep(2)
ketuk("Kelola"); ketuk("Hapus"); n = len([x for x in pohon().iter("node") if x.get("text") == "Hapus"]); ketuk("Hapus", n - 1); time.sleep(3); t = layar(); ok("akun yang sedang tersambung tidak terhapus", "Nexaku-Budi-1" in t, t); ketuk("Kembali")
ketuk("STOP"); ok("terputus", tunggu(lambda: "Belum tersambung" in layar(), 20), layar())
ketuk("Menu"); foto("9-menu"); t = layar(); ok("menu pembaruan", re.search("Periksa pembaruan|Perbarui aplikasi", t) and "Versi " in t, t)
if "Perbarui aplikasi" in t: # server sedang menawarkan versi uji untuk HP virtual
    ketuk("Perbarui aplikasi"); ok("versi baru ditawarkan", tunggu(lambda: "Ukuran" in layar() and "Perbarui" in layar(), 20), layar()); foto("13-pembaruan"); sh(f"appops set {A} REQUEST_INSTALL_PACKAGES allow"); ketuk("Perbarui")
    fokus = lambda: "".join(x for x in sh("dumpsys window").splitlines() if "mCurrentFocus" in x); ok("terunduh, pemasang Android terbuka", tunggu(lambda: "packageinstaller" in fokus().lower(), 120), fokus() + layar()); foto("14-pemasang")
    sh("input keyevent BACK"); time.sleep(3)
    for b in ("CANCEL", "Cancel"):
        if b in layar().split("\n"): ketuk(b, wajib=False); time.sleep(2); break
    t = layar(); ok("kembali ke aplikasi, tinggal pasang", "Siap dipasang" in t, t); foto("15-siap"); ketuk("Tutup"); ketuk("Menu"); t = layar()
ok("statistik bisa dimatikan", "Statistik anonim: nyala" in t, t); ketuk("Pengaturan"); time.sleep(3); foto("10-pengaturan"); sh("input keyevent BACK"); time.sleep(2)
adb("shell", f"am start -W -a android.intent.action.SEND -t text/plain --es android.intent.extra.TEXT 'halo ini bukan config' -n {A}/com.v2ray.ang.ui.UrlSchemeActivity"); time.sleep(4); t = layar(); ok("teks sembarangan tidak merusak", "START" in t and "Nexaku-Budi-1" in t, t)
if int(sh("getprop ro.build.version.sdk")) >= 29: sh("cmd uimode night yes"); time.sleep(3); sh(buka); time.sleep(3); foto("11-gelap"); sh("cmd uimode night no")
sh("wm size 720x1280; wm density 360; settings put system font_scale 1.3"); time.sleep(3); sh(buka); time.sleep(4); foto("12-kecil")
f = sp.run(["adb", "logcat", "-d", "-s", "AndroidRuntime:E"], capture_output=True, text=True).stdout; ok("tidak pernah mogok", "FATAL" not in f, f[-3000:])
print("GAGAL:", gagal); sys.exit(gagal > 0)
