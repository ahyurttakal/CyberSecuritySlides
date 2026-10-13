#!/usr/bin/env python3
"""
Hafta 4 · Görev 5: JWT incele ve kurcalamayı yakala

Çalıştırma:  python3 gorev5_jwt_incele.py

Bu betik bir HS256 JWT üretir, içini çözer, sonra gövdeyi kurcalayıp imzanın
neden tutmadığını gösterir. İşaretli ( YAPILACAK ) iki bölümü doldurun.
Yalnızca standart kütüphane; dış bağımlılık yok.
"""
import base64
import hashlib
import hmac
import json
import sys

ANAHTAR = b"sunucunun-gizli-imza-anahtari"


def b64url(ham):
    return base64.urlsafe_b64encode(ham).decode().rstrip("=")


def b64url_coz(metin):
    return base64.urlsafe_b64decode(metin + "=" * (-len(metin) % 4))


def jwt_uret(govde):
    baslik = {"alg": "HS256", "typ": "JWT"}
    p1 = b64url(json.dumps(baslik, separators=(",", ":")).encode())
    p2 = b64url(json.dumps(govde, separators=(",", ":"), ensure_ascii=False).encode())
    imza = b64url(hmac.new(ANAHTAR, f"{p1}.{p2}".encode(), hashlib.sha256).digest())
    return f"{p1}.{p2}.{imza}"


def govde_coz(token):
    """Token'ın orta parçasını (gövde) çözüp sözlük olarak döndürür."""
    # YAPILACAK (5a): Token'ı "." ile üç parçaya ayırın. Orta parçayı b64url_coz ile çözün ve json.loads ile
    #   sözlüğe çevirip döndürün.
    raise NotImplementedError("Görev 5a henüz tamamlanmadı. Dosyadaki 'YAPILACAK (5a)' açıklamasına bakın.")


def imza_gecerli_mi(token):
    """Token'ın imzası, ANAHTAR ile yeniden hesaplanınca tutuyor mu?"""
    # YAPILACAK (5b): Token'ı üçe ayırın (p1, p2, imza). Beklenen imzayı b64url(hmac.new(ANAHTAR, f"{p1}.{p2}",
    #   sha256).digest()) ile hesaplayın. Gelen imza ile hmac.compare_digest kullanarak
    #   karşılaştırıp True/False döndürün.
    raise NotImplementedError("Görev 5b henüz tamamlanmadı. Dosyadaki 'YAPILACAK (5b)' açıklamasına bakın.")


def main():
    try:
        token = jwt_uret({"sub": "ayse@ornek.com", "rol": "ogrenci",
                          "iat": 1760336400, "exp": 1760337300})
        print("=== Üretilen JWT ===")
        print(token)
        print("\n=== Gövde (base64 çözülünce herkes okur) ===")
        print(json.dumps(govde_coz(token), ensure_ascii=False, indent=2))
        print("\n=== Asıl token doğrulanıyor mu? ===")
        print("  ", "geçerli" if imza_gecerli_mi(token) else "GEÇERSİZ")

        print("\n=== Kurcalama: rol 'admin' yapılıp eski imzayla gönderiliyor ===")
        p1, p2, imza = token.split(".")
        sahte_govde = govde_coz(token)
        sahte_govde["rol"] = "admin"
        sahte_p2 = b64url(json.dumps(sahte_govde, separators=(",", ":"), ensure_ascii=False).encode())
        sahte_token = f"{p1}.{sahte_p2}.{imza}"
        print("  Yeni gövde rol:", govde_coz(sahte_token)["rol"])
        print("  Doğrulama sonucu:", "GEÇER (!)" if imza_gecerli_mi(sahte_token) else "REDDEDİLİR")
    except NotImplementedError as hata:
        print(f"[EKSİK] {hata}")
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
