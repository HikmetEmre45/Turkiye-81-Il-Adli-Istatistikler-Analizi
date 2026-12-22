# Türkiye 81 İl Adli İstatistikleri
**Hikmet Emre Gültekin — Büyük Veri Analistliği / bağımsız öğrenci çalışması**

## Amaç
Türkiye'de hükümlü statüsünde ceza infaz kurumuna giriş kayıtlarının **suçun işlendiği il**, suç türü ve cinsiyet kırılımındaki tarihsel dağılımını incelemek. Veriler kişisel kayıtlar değil anonim toplulaştırılmış sayılardır.

## Veri kapsamı
- TÜİK MEDAS, gösterge O31103, 2007–2020, 81 il, dönem boyunca yayımlanmış 27 farklı suç kodu (Diğer ve Bilinmeyen dahil), kadın ve erkek.
- Tam panel: 61.236 olası il-yıl-suç türü-cinsiyet satırı. Sayısal değer yayımlanmış 34.669 satır; 26.567 satır boş veya kombinasyonu yayımlanmamış. Eksiklere sıfır yazılmamıştır.
- Yayımlanan sayılar toplamı: 2.273.514 giriş kaydı (81 il, 14 yıllık toplam). Bu sayı **tekil kişi veya tüm suç olayı sayısı değildir**.
- 2016–2020 TÜİK ülke toplamına yapılan çapraz kontrolde il toplamı her yıl %99,98'den fazlasını kapsıyor. Farklar kaynakta yayımlanan ulusal toplam ve il kırılımı arasındaki farktır; nedeni doğrulanamadığından tahminle tamamlanmadı.
- MEDAS seçicisinde daha fazla tarihsel kod vardır; 2007–2020 sorgusunda ülke çapında sayısal satır dönen tüm 27 kod korunmuştur. İki özgün MEDAS dışa aktarım dosyası değiştirilmeden saklandı. Yabancı Ülke kodu 98 ayrı çıktıdadır.
- 2025 Adalet Bakanlığı tablosu ülke genelindeki 26 suç grubu ve cinsiyet toplamları ile 2016–2025 tekil hükümlü serisidir. Bakanlık tablosundaki sayılar PDF'den elle aktarılmış ve toplamları doğrulanmıştır. **2021–2025 dönemine ait aynı 81 il × suç × cinsiyet düzeyinde veri bu çalışmada doğrulanamadı.** Ulusal tablolar il serisine eklenmedi.
- Eski TÜİK yöntemi birden fazla suçta en ağır cezayı esas alır; aynı kişinin yıl içerisindeki birden fazla giriş kaydı bulunabilir. Yeni Bakanlık yönteminde tekil hükümlüler ayrıdır ve 2025 suç kayıtlarında her mahkeme suçu sayılır.
- Coğrafi bölgeler il merkezi esas alınarak atanmıştır; istatistiki İBBS bölgeleriyle aynı değildir. Toplam sayılar nüfusa göre standartlaştırılmamıştır.
- Bu proje tarihsel betimleyici analizdir. İllerin tehlikelilik sıralaması, kişisel suç riski, güncel olay sıklığı, polis/jandarma görevlendirmesi, gözetim veya demografik profilleme için kullanılamaz.

## Dosyalar
- `ham_veri/TUIK_MEDAS_*.csv`: özgün MEDAS CSV (UTF-8 BOM, | ayracı).
- `ham_veri/Adalet_*.csv`: Bakanlık PDF tablolarından aktarılan ulusal veriler; orijinal kaynak bağlantısı aşağıda.
- `veri/81_il_2007_2020.csv`: birleştirilmiş uzun biçimli 81 il paneli.
- `veri/`: il, yıl, bölge, suç türü ve cinsiyet özetleri; kapsam ve kontrol tablosu; ulusal karşılaştırma.
- `grafikler/`: 14 ayrı PNG grafik.
- `Turkiye_81_Il_Adli_Istatistikler.xlsx`: filtrelenebilir tablolar ve yıllık grafik.
- [Logolu PowerPoint sunumu](Turkiye_81_Il_Adli_Istatistikler_Logolu_Sunum.pptx): 18 slayt.
- [Excel çalışma kitabı](Turkiye_81_Il_Adli_Istatistikler.xlsx).
- [Temiz ana veri kümesi](veri/81_il_2007_2020.csv).
- `analiz.py`: ham dosyalardan temiz tabloların, grafiklerin, Excel ve sunumun tekrar üretilmesi; doğrulama kontrolleri.

## Çalıştırma
Python 3.10+ ile:
```bash
pip install -r requirements.txt
python analiz.py
python sunum_filigran.py
```

## Grafik örnekleri

### 81 il toplamının yıllık değişimi
![Yıllık hükümlü giriş kayıtları](grafikler/04_yillar.png)

### 7 bölgenin yayımlanan giriş kayıtları
![Bölgesel toplamlar](grafikler/02_bolgeler.png)

### Suç türleri
![Suç kategorilerine göre tarihsel dağılım](grafikler/03_suclar.png)

### 2025 yılı ulusal suç kayıtları (ayrı ölçüm)
![2025 ulusal suç kayıtları](grafikler/06_2025_suclar.png)

## Veri sözlüğü
- yil: ceza infaz kurumuna giriş yılı, olayın gerçekleştiği yıl olmak zorunda değil.
- plaka, il, bolge: suçun işlendiği ilin kodu/adı/bölgesi.
- suc_kodu, suc_turu: MEDAS kodu ve kategorisi.
- cinsiyet: kaynakta yayımlanan Kadın/Erkek.
- hukumlu_giris_kaydi: yayımlanmış giriş kaydı sayısı; eksik hücre boş.
- veri_durumu: yayımlanan sayı, kaynak hücresi boş, kombinasyon yayımlanmamış.

## Resmî kaynaklar
1. TÜİK Biruni MEDAS [Ceza İnfaz Kurumu İstatistikleri](https://biruni.tuik.gov.tr/medas/?kn=90&locale=tr) — 22.12.2026 tarihinde çekildi.
2. TÜİK 2020 [haber bülteni](https://veriportali.tuik.gov.tr/tr/press/37202) ve [metaveri](https://veriportali.tuik.gov.tr/tr/press/37202/metadata).
3. Adalet Bakanlığı [Ceza İnfaz Kurumu İstatistikleri 2025](https://adlisicil.adalet.gov.tr/Resimler/SayfaDokuman/20260504092328900Haber%20B%C3%BClteni%20-%20CTE%20%204%20May%C4%B1s%202026%20Birle%C5%9Ftirilmi%C5%9F.pdf), s. 8 ve 10.

## Görsel kaynakları
Kurum logoları sadece kaynak ve görsel bağlam amacıyla kullanılmıştır. Proje, Adalet Bakanlığı veya CTE adına hazırlanmış resmî bir çalışma değildir. [CTE resmî logo sayfası](https://cte.adalet.gov.tr/Home/SayfaDetay/cte-logo); [Adalet Bakanlığı amblemi örneği](https://cte.adalet.gov.tr/Resimler/Dokuman/20260507135304786Ceza%20ve%20Tevkifevleri%20Genel%20M%C3%BCd%C3%BCrl%C3%BC%C4%9F%C3%BC%20%C4%B0le%20Tar%C4%B1m%20%C4%B0%C5%9Fletmeleri%20Genel%20M%C3%BCd%C3%BCrl%C3%BC%C4%9F%C3%BC%20Aras%C4%B1nda%20%C4%B0%C5%9Fbirli%C4%9Fi%20Protokol%C3%BC.pdf).
