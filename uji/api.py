# Server member tiruan untuk uji di HP virtual. Bentuk jawabannya sama dengan nexaku.com.
import base64, hashlib, json, struct, time, zlib
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
U, HARI = "11111111-2222-4333-8444-555555555555", 86400
S = {"saldo": 25000, "akun": [["1", "Nexaku-Ani-1", time.time() + 3.5 * HARI, 1], ["2", "Nexaku-Ani-2", time.time() - HARI, 1]], "buku": [["deposit_approved", 25000]], "tagihan": None, "pesan": [], "kunci": ""}
iso = lambda t: time.strftime("%Y-%m-%dT%H:%M:%S.000Z", time.gmtime(t)); T = "ab" * 32
def png():
    n = 232; b = b"".join(b"\0" + bytes(0 if ((x // 8) * 7 + (y // 8) * 5 + (x // 8) * (y // 8)) % 3 == 0 else 255 for x in range(n)) for y in range(n)); c = lambda k, d: struct.pack(">I", len(d)) + k + d + struct.pack(">I", zlib.crc32(k + d))
    return base64.b64encode(b"\x89PNG\r\n\x1a\n" + c(b"IHDR", struct.pack(">IIBBBBB", n, n, 8, 0, 0, 0, 0)) + c(b"IDAT", zlib.compress(b)) + c(b"IEND", b"")).decode()
def tagihan():
    q = S["tagihan"]
    if q and time.time() - q[1] > 25: S["saldo"] += q[0]; S["buku"].insert(0, ["deposit_approved", q[0]]); S["tagihan"] = q = None
    return q and {"id": "9", "amount_idr": q[0], "base_idr": 20000, "expires_at": iso(q[1] + 900), "auto_seconds": 300, "gateway": False, "qr": "data:image/png;base64," + png()}
class H(BaseHTTPRequestHandler):
    def out(s, d, st=200): b = json.dumps(d).encode(); s.send_response(st); s.send_header("content-type", "application/json"); s.send_header("content-length", str(len(b))); s.end_headers(); s.wfile.write(b)
    def do_GET(s): s.jawab("GET")
    def do_POST(s): s.jawab("POST")
    def jawab(s, m):
        b = json.loads(s.rfile.read(int(s.headers.get("content-length") or 0)) or "{}"); p, _, qs = s.path.partition("?"); p = p.replace("/v1/member", "")
        if p == "/auth/token": return s.out({"access_token": T}) if (b["username"], b["password"]) == ("ani@contoh.id", "rahasia-ani-1") else s.out({"detail": "Email atau password salah"}, 401)
        if p == "/auth/google/start": S["kunci"] = qs[4:]; return s.out({"ok": True})
        if p == "/auth/google/finish": return s.out({"access_token": T}) if hashlib.sha256(b["kunci"].encode()).hexdigest() == (S["kunci"] or hashlib.sha256(b["kunci"].encode()).hexdigest()) and b["tiket"] == "ab" * 24 else s.out({"detail": "Login Google belum selesai."}, 401)
        if s.headers.get("authorization") != "Bearer " + T: return s.out({"detail": "Belum login"}, 401)
        tagihan(); a = p.split("/")
        for o in S["pesan"]:
            if time.time() - time.mktime(time.strptime(o["created_at"][:19], "%Y-%m-%dT%H:%M:%S")) + time.timezone > 30: o["status"] = "success"
        if p == "/me": return s.out({"id": "1", "email": "ani@contoh.id", "display_name": "Ani"})
        if p == "/wallet": return s.out({"member_id": "1", "balance_idr": S["saldo"]})
        if p == "/wallet/ledger": return s.out([{"id": str(i), "kind": k, "amount_idr": n, "created_at": iso(time.time())} for i, (k, n) in enumerate(S["buku"])])
        if p == "/accounts": return s.out([{"id": i, "username": n, "status": "active" if h > time.time() else "expired", "expires_at": iso(h), "device_limit": d, "renewable": True} for i, n, h, d in S["akun"]])
        if p == "/catalog": return s.out({"daily": {"price_per_day": 210, "min_days": 7, "max_days": 365, "presets": [7, 15, 30, 60, 90, 180, 365], "devices": [{"count": 1, "discount": 0}, {"count": 2, "discount": 30}, {"count": 3, "discount": 40}]}, "servers": [{"id": "2", "name": "Indonesia", "online": True, "left": 60}]})
        if p == "/accounts/purchase":
            if s.headers.get("x-pin") != "123456": return s.out({"detail": "Masukkan PIN untuk melanjutkan."}, 428)
            n = 210 * b["duration_days"] * b["device_limit"] * {1: 100, 2: 70, 3: 60}[b["device_limit"]] // 100
            if n != b["expected_price_idr"]: return s.out({"detail": "Harga berubah."}, 409)
            S["saldo"] -= n; S["buku"].insert(0, ["vpn_purchase", -n]); S["akun"].insert(0, [str(len(S["akun"]) + 1), b["username"], time.time() + b["duration_days"] * HARI - 60, b["device_limit"]]); return s.out({"id": "3"}, 202)
        if a[1] == "accounts" and a[-1] == "client-config": n = next(x[1] for x in S["akun"] if x[0] == a[2]); return s.out({"username": n, "protocol": "vless", "uri": f"vless://{U}@10.0.2.2:18080?encryption=none&security=none&type=ws&path=%2Fvless#{n}"})
        if a[1] == "accounts" and a[-1] == "renew":
            for x in S["akun"]:
                if x[0] == a[2]: x[2] = max(x[2], time.time()) + b["duration_days"] * HARI
            S["saldo"] -= 210 * b["duration_days"]; S["buku"].insert(0, ["vpn_renewal", -210 * b["duration_days"]]); return s.out({"ok": True}, 202)
        if p == "/deposits/quote" and m == "GET": return s.out({"quote": tagihan(), "min_idr": 10000, "auto": True})
        if p == "/deposits/quote": S["tagihan"] = [b["amount_idr"] + 537, time.time()]; return s.out(tagihan(), 201)
        if p == "/ppob": return s.out({"enabled": True, "products": [{"sku": k, "name": n, "brand": m_, "kind": j, "description": d, "open": o, "price_idr": h} for k, n, m_, j, d, o, h in PRODUK], "orders": S["pesan"]})
        if p == "/ppob/orders":
            x = next(x for x in PRODUK if x[0] == b["sku"])
            if s.headers.get("x-pin") != "123456": return s.out({"detail": "Masukkan PIN untuk melanjutkan."}, 428)
            if b["expected_price_idr"] != x[6] or b["customer_no"] != "081234567890": return s.out({"detail": "Data tidak cocok"}, 422)
            o = {"id": "p1", "name": x[1], "customer_no": b["customer_no"], "status": "pending", "created_at": iso(time.time()), "price_idr": x[6], "message": ""}; S["pesan"].insert(0, o); S["saldo"] -= x[6]; S["buku"].insert(0, ["ppob_purchase", -x[6]])
            return s.out(o, 201)
        return s.out({"ok": True})
PRODUK = [["t1", "Telkomsel Data 22 GB 7 Hari", "TELKOMSEL", "data", "", True, 14500], ["t2", "Telkomsel Data 50 GB", "TELKOMSEL", "data", "", False, 90000], ["x1", "XL Data 15 GB", "XL", "data", "", True, 8000], ["p1", "Telkomsel 5.000", "TELKOMSEL", "pulsa", "", True, 5500]]
ThreadingHTTPServer(("0.0.0.0", 8099), H).serve_forever()
