#!/usr/bin/env python3
"""
Hafta 4 · Görev 0: ortam kontrolü
Çalıştırma:  python3 gorev0_kurulum_kontrol.py
"""
import socket
import sys

sorun = 0


def tamam(m): print(f"[TAMAM] {m}")
def uyari(m): print(f"[UYARI] {m}")
def hata(m):
    global sorun; sorun += 1; print(f"[HATA]  {m}")


print("Hafta 4 laboratuvar ortamı kontrol ediliyor...\n")

if sys.version_info >= (3, 8):
    tamam(f"Python {sys.version.split()[0]}")
else:
    hata("Python 3.8 ya da daha yenisi gerekli.")

try:
    import hashlib
    hashlib.scrypt(b"x", salt=b"y" * 16, n=16384, r=8, p=1, dklen=32)
    tamam("hashlib.scrypt çalışıyor (parola saklama için, standart kütüphane)")
except Exception as e:
    hata(f"hashlib.scrypt çalışmadı: {e}")

for ad in ("hmac", "base64", "struct", "json", "http.server", "http.cookies", "secrets"):
    try:
        __import__(ad); tamam(f"{ad} var")
    except ImportError:
        hata(f"{ad} bulunamadı (standart kütüphanede olmalı)")

deneme = socket.socket()
try:
    deneme.bind(("127.0.0.1", 8000)); tamam("8000 numaralı port boş")
except OSError:
    uyari("8000 numaralı port kullanımda; çalışan eski bir uygulamayı kapatın (Ctrl+C).")
finally:
    deneme.close()

print()
if sorun == 0:
    print("Ortam hazır. Bu lab yalnızca standart kütüphane kullanır; ek kurulum gerekmez.")
    print("Bir TOTP uygulaması (telefonda Google/Microsoft Authenticator, ya da masaüstünde")
    print("oathtool) Görev 3'ü denemek için yararlı olur ama şart değil.")
else:
    print(f"{sorun} sorun var. [HATA] satırlarını düzeltip yeniden çalıştırın.")
sys.exit(1 if sorun else 0)
