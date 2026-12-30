# Nexaku VPN

Aplikasi VPN Android untuk akun Nexaku: tempel config, tekan START. Login member tidak wajib; kalau masuk, akun VPN, beli, perpanjang, dan isi saldo ada di dalam aplikasi.

Dasar kode: [v2rayNG](https://github.com/2dust/v2rayNG) oleh 2dust (GPL-3.0). Perubahan Nexaku ada di `nexaku-vpn.patch` dan ikut berlisensi GPL-3.0.

Setiap perubahan di cabang ini dirakit dan diuji di HP virtual. APK di cabang `hasil-rakitan` memakai tanda tangan sementara, hanya untuk uji. APK resmi ditandatangani terpisah.

## Privasi

Aplikasi mengirim statistik anonim ke nexaku.com paling banyak sekali sehari: ID acak buatan aplikasi, versi aplikasi, versi Android, jenis CPU, dan model HP. Tidak dikirim: config, akun, situs yang dibuka, atau isi lalu lintas. Bisa dimatikan di Menu, Statistik anonim.

## Pembaruan

Aplikasi menanyakan versi terbaru ke nexaku.com paling banyak sekali sehari dan saat Menu, Periksa pembaruan ditekan. APK diunduh dari nexaku.com, sidiknya dicocokkan, lalu dipasang lewat pemasang Android.
