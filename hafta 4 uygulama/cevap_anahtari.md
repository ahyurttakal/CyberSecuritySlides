# Hafta 4 Laboratuvarı · Cevap Anahtarı

**YALNIZCA ÖĞRETİM ÜYESİ İÇİN. ÖĞRENCİLERE DAĞITMAYIN.**

Bu lab, 4. haftanın dört bölümünü tek bir giriş uygulaması üzerinde uygulatıyor: parola saklama (scrypt), ikinci faktör (TOTP), oturum/çerez sertleştirme ve JWT bütünlüğü. Öğrenci kasıtlı zayıf bir uygulamayı adım adım onarıyor; saldırı yok, savunma var.

## Dosyalar

| Dosya | İçerik |
|---|---|
| `uygulama_cozum.py` | Giriş uygulamasının tümüyle sertleştirilmiş hali (GUVENLI_SAKLAMA zaten True) |
| `gorev5_jwt_incele_cozum.py` | JWT betiğinin doldurulmuş hali |

Çözüm dosyaları öğrenci şablonlarıyla aynı iskelete sahiptir; tek fark işaretli bölümlerin dolu olması ve çerez/oturum görevlerinde güçlü sürümün yazılı olması.

## Neden scrypt, neden stdlib

2. ve 3. haftadaki gibi bu paket de yalnızca Python standart kütüphanesini kullanır; `hashlib.scrypt`, `hmac`, `http.server` hepsi stdlib'de. Böylece lab internetsiz ve kurulumsuz çalışır. scrypt, Argon2id ile aynı aileden (tuzlu, yavaş, belleğe dayalı) olduğu için dersin parola saklama ilkesini birebir taşır. İsterseniz öğrencilere `argon2-cffi` ile Argon2id'ye geçmeyi bonus olarak verebilirsiniz; Kali'de `pip`/`apt` ile gelir ama internet gerektirir.

Paket bu ortamda uçtan uca denendi: Python 3.13, `hashlib.scrypt`, `curl` ile beş görev de doğrulandı. Aşağıdaki çıktılar o denemeden.

## Derse hazırlık

- Lab Kali'de ek kurulum istemez. Görev 3'te öğrencilerin kod üretebilmesi için bir yol gösterin: telefonda bir doğrulayıcı uygulama, ya da Kali'de `oathtool` (genelde kuruludur; `apt install oathtool`), ya da BENIOKU'daki Python tek satırı.
- BENIOKU'daki `[teslim yeri]` ve `[son teslim tarihi]` alanlarını doldurun.
- Sunumun 35. slaytındaki `[ders sayfası bağlantısı]` alanına bu yönergenin adresini yazın.
- Uygulama `http://127.0.0.1:8000` üzerinde HTTP ile çalışır; bu yüzden çerezde `Secure` bayrağı bilerek yok (Secure olsaydı çerez HTTP'de hiç gönderilmez, lab çalışmazdı). Öğrenciye gerçek dağıtımda Secure'un şart olduğunu söyletin (Soru 4.1).

## Zaman planı (2 saat)

| Görev | Süre |
|---|---|
| 0 · kurulum | 5 dk |
| 1 · scrypt | 25 dk |
| 2 · ölçüm | 10 dk |
| 3 · TOTP | 30 dk |
| 4 · oturum | 25 dk |
| 5 · JWT | 20 dk |

## Beklenen çıktılar

**Görev 1.** `GUVENLI_SAKLAMA=False` iken başlangıç satırı `parola biçimi: duz`; görevler bitip `True` yapılınca `parola biçimi: scrypt` ve giriş çalışır. Saklanan kayıt `scrypt$16384$8$1$<tuz>$<özet>` biçiminde, her çalıştırmada farklı (tuz rastgele).

**Görev 2 (bu ortamda ölçülen, maxmem ile):**

| scrypt n | Süre |
|---|---|
| 16384 | ~36 ms |
| 32768 | ~86 ms |
| 65536 | ~190 ms |

n iki katına çıkınca süre kabaca iki katına çıkar. Donanıma göre değişir; önemli olan maliyetin n ile doğru orantılı artması.

**Görev 3.** `/totp-kur` bir base32 gizli anahtar ve `otpauth://totp/GirisLab:ayse?secret=...&issuer=GirisLab` verir. Doğru kod girilince TOTP etkinleşir. Sonrasında TOTP'siz giriş 401, parola+TOTP ile giriş 200 döner. (Denemede doğrulandı.)

**Görev 4.** Güçlü çerez başlığı: `oturum=<kimlik>; Path=/; HttpOnly; SameSite=Lax; Max-Age=1800`. Girişte her seferinde yeni `token_urlsafe(32)` kimliği üretilir.

**Görev 5.** Gövde base64 çözülünce `{"sub":"ayse@ornek.com","rol":"ogrenci",...}` okunur. Rol `admin` yapılıp eski imzayla gönderildiğinde doğrulama **REDDEDİLİR**. (Denemede doğrulandı.)

## Soruların cevapları

**2.1** Kullanıcı girişte yalnızca bir kez ~çeyrek saniye bekler, fark etmez. Saldırgan milyarlarca aday denemek ister; her adayda aynı maliyeti ödediği için toplam maliyet astronomik olur. Yavaşlık yalnızca çok sayıda deneme yapan tarafı cezalandırır. Maliyet parametresi (scrypt'te n, Argon2id'de bellek/zaman) donanım hızlandıkça artırılır.

**4.1** HttpOnly: JavaScript çereze erişemez, böylece siteye enjekte edilen kod (XSS) oturum çerezini çalamaz. SameSite=Lax: çerez başka bir siteden gelen isteklere eklenmez, bu CSRF'yi zorlaştırır. Max-Age: çerezin ömrünü sınırlar, çalınsa bile süresiz kullanılmaz. Secure bu lab HTTP üzerinde çalıştığı için eklenmedi; gerçek dağıtımda HTTPS ile şarttır, yoksa çerez açık ağda yakalanabilir. Tam puan için öğrencinin Secure'un neden lab dışında gerekli olduğunu açıklaması beklenir.

**4.2** Zayıf sürümde uygulama, istekle gelen mevcut oturum kimliğini yeniden kullanıyor. Saldırgan kurbana önceden bir kimlik verebilseydi (oturum sabitleme), kurban o kimlikle giriş yapınca kimlik hâlâ saldırganın bildiği değer olurdu ve saldırgan aynı çerezle içeri girerdi. Güçlü sürüm girişten sonra her zaman yeni kimlik ürettiği için saldırganın bildiği eski kimlik işe yaramaz. Ders: kimlik doğrulama durumu değişince (giriş, yetki yükseltme) oturum kimliği yenilenmeli.

**5.1** JWT gövdesi yalnızca base64, şifreli değil; token'ı gören herkes okur. Bu yüzden içine parola, kart numarası, kişisel sır gibi gizli kalması gereken hiçbir şey konmaz. İmza gizlilik değil bütünlük sağlar: içeriği gizlemez, değiştirilmesini engeller. Tam puan için "imza neyi sağlar, neyi sağlamaz" ayrımını yapan cevap beklenir. İsteğe bağlı derinlik: eski kütüphanelerdeki `alg: none` açığı; sunucu beklediği algoritmayı sabitlemelidir.

## Puanlama ayrıntısı

| Görev | Puan | Dağılım |
|---|---|---|
| 1 | 25 | 1a+1b kod 15 · gözlem ekran görüntüleri 10 |
| 2 | 10 | ölçümler 6 · soru 2.1 4 |
| 3 | 25 | totp_kodu kod 12 · TOTP'li/siz giriş ekran görüntüleri 13 |
| 4 | 25 | çerez 8 · oturum yenileme 8 · sorular 4.1 ve 4.2 9 |
| 5 | 15 | 5a+5b kod 8 · çıktı + soru 5.1 7 |

## Sık yapılan hatalar

- **1b'de `hmac.compare_digest` yerine `==`:** çalışır ama zamanlama saldırısına açıktır; derste neden sabit zamanlı karşılaştırma gerektiğini hatırlatın.
- **Görev 2'de maxmem unutulması:** n=32768'de "memory limit exceeded"; BENIOKU'daki komut maxmem veriyor, bu hatayı görürlerse n'i düşürsünler ya da maxmem eklesinler.
- **TOTP saat kayması:** uygulama ±1 dilim tolere eder; sanal makinenin saati çok kaymışsa düzeltin.
- **4b'yi atlayıp yalnızca 4a yapmak:** çerez bayrakları eklenir ama oturum sabitleme açık kalır; ikisi ayrı görevdir.
- **Çıkışta yalnızca çerez silmek:** uygulama çıkışta oturumu sunucudan da siliyor (`OTURUMLAR.pop`); öğrenciye bunun neden gerekli olduğunu sorun.

## Kopya ipuçları

- scrypt kaydındaki tuz ve özet her çalıştırmada farklıdır; iki raporda aynı `scrypt$...$<tuz>$<özet>` görünüyorsa dosya kopyalanmıştır.
- TOTP gizli anahtarı `/totp-kur` her açıldığında yeniden üretilir; ekran görüntülerindeki gizli anahtarlar öğrenciden öğrenciye farklı olmalı.
