#!/usr/bin/env python3
"""
Hafta 4 · Giriş sistemini sertleştirme laboratuvarı

Bu küçük giriş uygulaması KASITLI OLARAK zayıf yazıldı. Göreviniz onu adım adım
güvenli hale getirmek. İşaretli ( YAPILACAK ) bölümleri doldurdukça uygulama
güçlenecek.

Çalıştırma (hafta4_lab klasöründe):
    python3 uygulama.py
Sonra tarayıcıda:  http://127.0.0.1:8000
Durdurmak için:    Ctrl+C

Yalnızca 127.0.0.1 dinlenir; dış ağ bağlanamaz. Kullanıcı verisi bellekte tutulur,
her başlatmada sıfırlanır. Tek kullanıcı önceden tanımlı:  ayse / Ankara1923!
"""
import base64
import hashlib
import hmac
import http.cookies
import http.server
import json
import os
import secrets
import struct
import time
import urllib.parse

ADRES, PORT = "127.0.0.1", 8000

# GÖREV 1: Parola saklamayı scrypt'e çevirmeyi tamamlayınca bunu True yapın.
# True olduğunda uygulama, başlangıçta hazır kullanıcının parolasını scrypt
# kaydına taşır. (Görev 1a ve 1b doldurulmadan True yaparsanız uygulama,
# parola_hash_uret içindeki NotImplementedError ile durur; bu beklenen davranış.)
GUVENLI_SAKLAMA = False

# --- Kullanıcı deposu (bellekte) -------------------------------------------
# parola_kaydi: Görev 1'den ÖNCE düz metin parola; sonra scrypt kaydı olacak.
KULLANICILAR = {
    "ayse": {
        "parola_kaydi": "Ankara1923!",   # KASITLI ZAYIF: düz metin
        "parola_bicimi": "duz",          # "duz" | "scrypt"
        "totp_gizli": None,              # Görev 3'te doldurulacak
    }
}

# --- Oturum deposu (bellekte) ----------------------------------------------
OTURUMLAR = {}   # oturum_kimligi -> {"kullanici": ad, "giris_tam": bool}

# JWT görevleri için sunucunun imza anahtarı (yalnızca örnek)
JWT_ANAHTAR = b"ders-ornegi-imza-anahtari-degistir"


# ===========================================================================
# GÖREV 1 · Parola saklama: düz metinden scrypt'e
# ===========================================================================
def parola_hash_uret(parola):
    """Parolayı rastgele tuzla scrypt'ten geçirip saklanacak kaydı döndürür.
    Kayıt biçimi:  scrypt$<n>$<r>$<p>$<tuz_b64>$<ozet_b64>"""
    # YAPILACAK (1a): Rastgele 16 baytlık bir tuz üretin (secrets.token_bytes(16)).
    #   hashlib.scrypt(parola.encode(), salt=tuz, n=16384, r=8, p=1, dklen=32) ile özeti alın. Sonra
    #   "scrypt$16384$8$1$<tuz>$<ozet>" biçiminde, tuz ve özeti base64.b64encode(...).decode() ile
    #   kodlayarak bir dizge döndürün.
    raise NotImplementedError("Görev 1a henüz tamamlanmadı. Dosyadaki 'YAPILACAK (1a)' açıklamasına bakın.")


def parola_dogrula(kullanici, girilen):
    """Girilen parola kullanıcının kaydıyla uyuşuyor mu?"""
    kayit = kullanici["parola_kaydi"]
    if kullanici["parola_bicimi"] == "duz":
        # Görev 1'den önceki zayıf hal: düz karşılaştırma.
        return secrets.compare_digest(kayit, girilen)
    # YAPILACAK (1b): scrypt kaydını "$" ile parçalara ayırın: etiket, n, r, p, tuz_b64, ozet_b64. Girilen
    #   parolayı aynı tuz ve parametrelerle scrypt'ten geçirin. Sonucu, kayıttaki özetle
    #   hmac.compare_digest ile karşılaştırıp True/False döndürün. (base64.b64decode ile tuz ve
    #   özeti geri açın; n, r, p'yi int() yapın.)
    raise NotImplementedError("Görev 1b henüz tamamlanmadı. Dosyadaki 'YAPILACAK (1b)' açıklamasına bakın.")


# ===========================================================================
# GÖREV 3 · TOTP doğrulama (RFC 6238, elle)
# ===========================================================================
def totp_kodu(gizli_b32, zaman=None, dilim=30, hane=6):
    """base32 gizli anahtardan o anki TOTP kodunu üretir."""
    if zaman is None:
        zaman = time.time()
    anahtar = base64.b32decode(gizli_b32)
    sayac = int(zaman) // dilim
    # YAPILACAK (3): RFC 6238: mesaj = struct.pack(">Q", sayac). h = hmac.new(anahtar, mesaj,
    #   hashlib.sha1).digest(). ofset = h[-1] & 0x0F. kesit = struct.unpack(">I",
    #   h[ofset:ofset+4])[0] & 0x7FFFFFFF. Kodu (kesit % 10**hane) olarak hesaplayıp hane kadar başa
    #   sıfır ekleyerek dizge döndürün: str(...).zfill(hane).
    raise NotImplementedError("Görev 3 henüz tamamlanmadı. Dosyadaki 'YAPILACAK (3)' açıklamasına bakın.")


def totp_dogrula(gizli_b32, girilen):
    """Küçük saat kaymalarına tolerans için komşu dilimleri de kabul eder."""
    simdi = time.time()
    for kayma in (-1, 0, 1):
        if hmac.compare_digest(totp_kodu(gizli_b32, simdi + kayma * 30), girilen.strip()):
            return True
    return False


# ===========================================================================
# GÖREV 4 · Oturum ve çerez
# ===========================================================================
def yeni_oturum(kullanici_adi, giris_tam):
    """Yeni bir oturum kimliği üretir ve depoya yazar."""
    kimlik = secrets.token_urlsafe(32)
    OTURUMLAR[kimlik] = {"kullanici": kullanici_adi, "giris_tam": giris_tam}
    return kimlik


def cerez_basligi(oturum_kimligi):
    """Oturum çerezinin Set-Cookie başlığını kurar.
    GÖREV 4a: Zayıf sürüm hiçbir bayrak koymuyor. Güçlü sürümle değiştirin:
    HttpOnly (JS erişemez), SameSite=Lax (CSRF), Max-Age (ömür). Gerçek HTTPS
    dağıtımında ayrıca Secure eklenir; bu lab HTTP'de çalıştığı için eklenmedi."""
    return "oturum=" + oturum_kimligi + "; Path=/"


def oturumu_bul(istek):
    kurabiye = http.cookies.SimpleCookie(istek.headers.get("Cookie", ""))
    if "oturum" in kurabiye:
        return OTURUMLAR.get(kurabiye["oturum"].value)
    return None


# --- HTTP işleyici ---------------------------------------------------------
class Isleyici(http.server.BaseHTTPRequestHandler):
    def _yanit(self, govde, kod=200, ek_baslik=None):
        ham = govde.encode("utf-8")
        self.send_response(kod)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Content-Length", str(len(ham)))
        if ek_baslik:
            for ad, deger in ek_baslik:
                self.send_header(ad, deger)
        self.end_headers()
        self.wfile.write(ham)

    def _sayfa(self, govde):
        return ("<!doctype html><html lang=tr><head><meta charset=utf-8>"
                "<title>Giris Lab</title><style>body{font-family:sans-serif;"
                "max-width:640px;margin:48px auto;line-height:1.5}"
                "input{padding:6px;margin:4px 0}</style></head><body>" + govde +
                "</body></html>")

    def do_GET(self):
        yol = urllib.parse.urlparse(self.path).path
        oturum = oturumu_bul(self)
        if yol == "/":
            if oturum and oturum["giris_tam"]:
                self._yanit(self._sayfa(
                    f"<h1>Merhaba, {oturum['kullanici']}</h1>"
                    "<p><a href='/panel'>Panele git</a> · <a href='/cikis'>Çıkış</a></p>"))
            else:
                self._yanit(self._sayfa(
                    "<h1>Giriş</h1><form method=post action=/giris>"
                    "Kullanıcı: <input name=kullanici value=ayse><br>"
                    "Parola: <input name=parola type=password><br>"
                    "TOTP (varsa): <input name=totp><br>"
                    "<button>Giriş yap</button></form>"
                    "<p><a href='/totp-kur'>TOTP kur</a></p>"))
        elif yol == "/panel":
            if oturum and oturum["giris_tam"]:
                self._yanit(self._sayfa("<h1>Gizli panel</h1><p>Yalnızca giriş yapanlar görür.</p>"
                                        "<p><a href='/'>Ana sayfa</a></p>"))
            else:
                self._yanit(self._sayfa("<h1>Erişim yok</h1><p>Önce giriş yapın.</p>"), 403)
        elif yol == "/totp-kur":
            gizli = base64.b32encode(secrets.token_bytes(10)).decode()
            KULLANICILAR["ayse"]["totp_gizli_bekleyen"] = gizli
            uri = f"otpauth://totp/GirisLab:ayse?secret={gizli}&issuer=GirisLab"
            self._yanit(self._sayfa(
                f"<h1>TOTP kurulumu</h1><p>Gizli anahtar: <code>{gizli}</code></p>"
                f"<p>otpauth URI (QR için):<br><code>{uri}</code></p>"
                "<form method=post action=/totp-dogrula>"
                "Uygulamadaki kod: <input name=totp><br><button>Doğrula ve etkinleştir</button></form>"))
        elif yol == "/cikis":
            # GÖREV 4c: çıkışta oturumu sunucudan da sil
            kurabiye = http.cookies.SimpleCookie(self.headers.get("Cookie", ""))
            if "oturum" in kurabiye:
                OTURUMLAR.pop(kurabiye["oturum"].value, None)
            self._yanit(self._sayfa("<h1>Çıkış yapıldı</h1><p><a href='/'>Ana sayfa</a></p>"),
                        ek_baslik=[("Set-Cookie", "oturum=; Path=/; Max-Age=0")])
        else:
            self._yanit(self._sayfa("<h1>404</h1>"), 404)

    def do_POST(self):
        uzunluk = int(self.headers.get("Content-Length", 0))
        veri = urllib.parse.parse_qs(self.rfile.read(uzunluk).decode("utf-8"))
        yol = urllib.parse.urlparse(self.path).path
        if yol == "/giris":
            ad = veri.get("kullanici", [""])[0]
            parola = veri.get("parola", [""])[0]
            totp = veri.get("totp", [""])[0]
            kullanici = KULLANICILAR.get(ad)
            if not kullanici or not parola_dogrula(kullanici, parola):
                self._yanit(self._sayfa("<h1>Giriş başarısız</h1><p><a href='/'>Tekrar dene</a></p>"), 401)
                return
            # İkinci faktör kuruluysa TOTP iste
            if kullanici["totp_gizli"]:
                if not totp or not totp_dogrula(kullanici["totp_gizli"], totp):
                    self._yanit(self._sayfa("<h1>TOTP gerekli ya da yanlış</h1>"
                                            "<p><a href='/'>Tekrar dene</a></p>"), 401)
                    return
            # GÖREV 4b: Oturum sabitlemeyi önleyin. Zayıf sürüm, istekle gelen
            # mevcut çerez kimliğini (saldırgan önceden koymuş olabilir) yeniden
            # kullanıyor. Güçlü sürüm girişten sonra HER ZAMAN yeni kimlik üretir.
            mevcut = http.cookies.SimpleCookie(self.headers.get("Cookie", ""))
            if "oturum" in mevcut:
                kimligi = mevcut["oturum"].value
                OTURUMLAR[kimligi] = {"kullanici": ad, "giris_tam": True}
            else:
                kimligi = yeni_oturum(ad, True)
            self._yanit(self._sayfa(f"<h1>Hoş geldin, {ad}</h1><p><a href='/'>Devam</a></p>"),
                        ek_baslik=[("Set-Cookie", cerez_basligi(kimligi))])
        elif yol == "/totp-dogrula":
            bekleyen = KULLANICILAR["ayse"].get("totp_gizli_bekleyen")
            totp = veri.get("totp", [""])[0]
            if bekleyen and totp_dogrula(bekleyen, totp):
                KULLANICILAR["ayse"]["totp_gizli"] = bekleyen
                self._yanit(self._sayfa("<h1>TOTP etkinleşti</h1><p>Bundan sonra giriş TOTP ister."
                                        "</p><p><a href='/'>Ana sayfa</a></p>"))
            else:
                self._yanit(self._sayfa("<h1>Kod doğrulanamadı</h1><p><a href='/totp-kur'>Tekrar</a></p>"), 401)
        else:
            self._yanit(self._sayfa("<h1>404</h1>"), 404)

    def log_message(self, bicim, *d):
        print(f"[istek] {self.address_string()} {bicim % d}")


def baslangic_goecisi():
    """GÜVENLI_SAKLAMA açıksa hazır kullanıcıyı düz metinden scrypt'e taşır."""
    if GUVENLI_SAKLAMA and KULLANICILAR["ayse"]["parola_bicimi"] == "duz":
        KULLANICILAR["ayse"]["parola_kaydi"] = parola_hash_uret("Ankara1923!")
        KULLANICILAR["ayse"]["parola_bicimi"] = "scrypt"


def main():
    baslangic_goecisi()
    print(f"Giriş lab sunucusu: http://{ADRES}:{PORT}  (Ctrl+C ile durdurun)")
    print(f"Hazır kullanıcı:  ayse / Ankara1923!   ·   parola biçimi: "
          f"{KULLANICILAR['ayse']['parola_bicimi']}")
    try:
        http.server.HTTPServer((ADRES, PORT), Isleyici).serve_forever()
    except KeyboardInterrupt:
        print("\nDurduruldu.")


if __name__ == "__main__":
    main()
