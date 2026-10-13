# Hafta 4 Laboratuvarı: Bir Giriş Sistemini Sertleştir

**Süre:** 2 saat · **Ortam:** Kali sanal makinesi · **Araç:** yalnızca Python 3 (standart kütüphane)

Bu laboratuvarda size kasıtlı olarak zayıf yazılmış küçük bir giriş uygulaması veriliyor. Göreviniz saldırmak değil, **onarmak**: parolayı güvenli saklamak, ikinci faktör eklemek, oturum çerezini sertleştirmek ve bir JWT'nin neden kurcalanamadığını göstermek. Dersin dört bölümünü kendi elinizle kuracaksınız.

Uygulama yalnızca `127.0.0.1` dinler, verileri bellekte tutar (her başlatmada sıfırlanır) ve yalnızca Python standart kütüphanesini kullanır; ek kurulum, internet gerekmez.

## Bir not: neden scrypt?

Derste parola saklama için Argon2id'yi öne çıkardık. Bu lab, hiçbir şey kurmanız gerekmesin diye Python'un standart kütüphanesinde hazır gelen **scrypt**'i kullanıyor. scrypt de tıpkı Argon2id gibi tuzlu, yavaş ve belleğe dayalı bir fonksiyondur; güvenlik ilkesi birebir aynıdır. Üretimde ilk tercih Argon2id olur, ama buradaki kazanım (tuz + yavaşlık + bellek maliyeti) aynen geçerlidir.

## Hazırlık

Klasörü Kali'ye kopyalayın, terminalde klasöre girin ve ortamı kontrol edin:
```
python3 gorev0_kurulum_kontrol.py
```
Uygulamayı çalıştırmak için:
```
python3 uygulama.py
```
Tarayıcıda `http://127.0.0.1:8000` açın. Hazır kullanıcı: **ayse / Ankara1923!**  Durdurmak için terminalde Ctrl+C.

Dosyalardaki ` YAPILACAK ` açıklamaları hangi satırı doldurmanız gerektiğini söyler. Bazı görevlerde ise çalışan ama **zayıf** bir sürüm vardır; onu kod içindeki yönerge doğrultusunda güçlü sürümle değiştirirsiniz.

## Görev 1 · Parolayı güvenli sakla (25 dk)

**1a + 1b.** `uygulama.py` içinde `parola_hash_uret` ve `parola_dogrula` fonksiyonlarındaki iki `YAPILACAK` bölümünü doldurun (scrypt ile özetleme ve doğrulama).

**Anahtarı çevirin.** Dosyanın başındaki `GUVENLI_SAKLAMA = False` satırını `True` yapın. Bu, uygulama başlarken hazır kullanıcının parolasını düz metinden scrypt kaydına taşır.

> 1a ve 1b'yi doldurmadan `True` yaparsanız uygulama başlangıçta `NotImplementedError` ile durur; bu beklenen davranıştır, görevleri bitirince düzelir.

**Gözlemleyin.** Önce `False` ile çalıştırıp başlangıç satırında `parola biçimi: duz` yazdığını görün. Sonra görevleri bitirip `True` yapın; `parola biçimi: scrypt` olmalı ve giriş hâlâ çalışmalı. **Ekran görüntüsü:** iki başlangıç satırı.

## Görev 2 · "Yavaş" olduğunu ölçün (10 dk)

`python3 -c` ile scrypt'in tek bir özeti ne kadar sürede hesapladığını ölçün:
```
python3 -c "import time,hashlib,secrets; mm=128*1024*1024; t=time.perf_counter(); hashlib.scrypt(b'Ankara1923!', salt=secrets.token_bytes(16), n=16384, r=8, p=1, dklen=32, maxmem=mm); print((time.perf_counter()-t)*1000, 'ms')"
```
Sonra `n` değerini 16384'ten 32768'e çıkarıp tekrar ölçün. Süre nasıl değişti? (Yüksek `n` daha çok bellek ister; bu yüzden komutta `maxmem` veriyoruz, yoksa OpenSSL "memory limit exceeded" hatası verir. Bu da belleğe dayalı fonksiyonun maliyetini somut gösterir.) **Soru 2.1:** Giriş 0,25 saniye sürerse bir kullanıcı bunu fark eder mi; milyar parola deneyen bir saldırgan için bu ne anlama gelir?

## Görev 3 · İkinci faktör ekle: TOTP (30 dk)

**Doldurun.** `uygulama.py` içinde `totp_kodu` fonksiyonundaki `YAPILACAK (3)` bölümünü RFC 6238'e göre doldurun (HMAC-SHA1, zaman dilimi, 6 hane).

**Deneyin.** Uygulamayı çalıştırıp `http://127.0.0.1:8000/totp-kur` adresine gidin. Ekranda bir gizli anahtar ve bir `otpauth://` adresi göreceksiniz. İki yol var:
- Telefonunuzdaki bir doğrulayıcı uygulamaya gizli anahtarı elle girin, ya da
- Masaüstünde kod üretin: `oathtool --totp -b <GIZLI>` (Kali'de `apt` ile gelir; yoksa aşağıdaki Python tek satırı).

Ürettiğiniz kodu kurulum sayfasına girip TOTP'yi etkinleştirin. Artık ana sayfadan giriş yaparken parolaya ek olarak TOTP kodu da istenmeli. **Ekran görüntüsü:** TOTP'siz girişin reddi ve TOTP'li girişin başarısı.

Python ile kod üretmek isterseniz:
```
python3 -c "import base64,hmac,hashlib,struct,time; k=base64.b32decode('GIZLI'); c=int(time.time())//30; h=hmac.new(k,struct.pack('>Q',c),hashlib.sha1).digest(); o=h[-1]&15; print(str((struct.unpack('>I',h[o:o+4])[0]&0x7fffffff)%10**6).zfill(6))"
```

## Görev 4 · Oturumu sertleştir (25 dk)

**4a · Çerez bayrakları.** `cerez_basligi` fonksiyonundaki zayıf sürüm (`oturum=...; Path=/`) hiçbir koruma bayrağı koymuyor. Yönergedeki güçlü sürümle değiştirin: `HttpOnly`, `SameSite=Lax`, `Max-Age`. **Soru 4.1:** Her bayrak hangi saldırıyı zorlaştırır? Secure bayrağını bu lab neden eklemiyor?

**4b · Oturum sabitleme.** `/giris` işleyicisindeki zayıf sürüm, istekle gelen mevcut çerez kimliğini yeniden kullanıyor. Güçlü sürümle değiştirin: girişten sonra her zaman yeni kimlik üretin. **Soru 4.2:** Saldırgan kurbana önceden bir oturum kimliği verebilseydi, zayıf sürümde ne olurdu?

**Doğrulayın.** Tarayıcının geliştirici araçlarında (F12 → Depolama/Çerezler) oturum çerezini bulun; HttpOnly sütununun işaretli olduğunu gösterin. **Ekran görüntüsü.**

## Görev 5 · JWT'yi incele (20 dk)

`gorev5_jwt_incele.py` içindeki iki `YAPILACAK` bölümünü doldurun (gövdeyi base64 çözme; imzayı yeniden hesaplayıp karşılaştırma). Sonra çalıştırın:
```
python3 gorev5_jwt_incele.py
```
Çıktıda gövdenin düz okunabildiğini ve rol "admin" yapılıp eski imzayla gönderildiğinde doğrulamanın reddedildiğini göreceksiniz. **Ekran görüntüsü.** **Soru 5.1:** JWT gövdesi şifreli olmadığına göre, içine neyi koymamalıyız ve neden?

## Rapor

`rapor_sablonu.md` iskeletini doldurun: istenen ekran görüntüleri ve soruların cevapları. Tek PDF olarak teslim edin: [teslim yeri], [son teslim tarihi].

## Puanlama

| Bölüm | Puan |
|---|---|
| Görev 1 (scrypt) | 25 |
| Görev 2 (ölçüm + 2.1) | 10 |
| Görev 3 (TOTP) | 25 |
| Görev 4 (çerez + oturum, 4.1 ve 4.2) | 25 |
| Görev 5 (JWT, 5.1) | 15 |

## Sık karşılaşılan sorunlar

- **`Address already in use`:** Eski bir uygulama 8000'de açık; o terminalde Ctrl+C yapın.
- **`True` yapınca NotImplementedError:** Görev 1a/1b henüz boş; doldurun. Beklenen davranış.
- **TOTP kodu tutmuyor:** Telefonun ya da makinenin saati kaymış olabilir; uygulama ±1 dilim tolere eder, ama büyük kaymalarda saati düzeltin.
- **Tarayıcıda HttpOnly çerezi JavaScript'te okuyamıyorum:** Amaç bu; `document.cookie` oturum çerezini göstermemeli.
