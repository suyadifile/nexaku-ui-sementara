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
buka = f"am start -W -n {A}/com.v2ray.ang.ui.mobile.main.MainActivity"
link = "vless://11111111-2222-4333-8444-555555555555@10.0.2.2:18080?encryption=none&security=none&type=ws&path=%2Fvless#Nexaku-Budi-1"
versi = lambda: re.search(r"versionCode=(\d+)", sh(f"dumpsys package {A}"))[1]
r = adb("install", "-g", "lama.apk", t=300); ok("1.4.0 terpasang", "Success" in r.stdout and versi() == "13", r.stdout + r.stderr)
time.sleep(10); adb("shell", f"am start -W -a android.intent.action.VIEW -d 'https://nexaku.com/app#{quote(link, safe='')}' -n {A}/com.v2ray.ang.ui.UrlSchemeActivity"); time.sleep(12)
ok("config masuk di 1.4.0", tunggu(lambda: "Nexaku-Budi-1" in layar(), 40), layar()); foto("1-lama")
r = adb("install", "-r", "baru.apk", t=300); ok("1.4.1 menimpa 1.4.0 (kunci sama)", "Success" in r.stdout and versi() == "18", r.stdout + r.stderr)
time.sleep(5); sh(buka); time.sleep(10); t = layar(); ok("config lama tetap ada", "Nexaku-Budi-1" in t, t); foto("2-baru")
ketuk("Kelola config"); t = layar(); ok("tombol Ubah ada", "Ubah" in t, t); foto("3-kelola"); ketuk("Kembali")
r = adb("install", "-r", "lama.apk", t=300); ok("tidak bisa turun versi", "DOWNGRADE" in r.stdout + r.stderr, r.stdout + r.stderr)
f = sp.run(["adb", "logcat", "-d", "-s", "AndroidRuntime:E"], capture_output=True, text=True).stdout; ok("tidak mogok", A not in f, f[-2000:])
print("GAGAL:", gagal); sys.exit(gagal > 0)
