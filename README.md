# Türkiye 81 İl Orman Yangınları Analizi ve 2027 Tahminlemesi
**Hikmet Emre Gültekin — Büyük Veri Analistliği / Bağımsız öğrenci çalışması**

## Amaç
OGM'nin yıllık verilerinden 81 ilin orman yangını geçmişini, çıkış nedenlerinin yayımlanmış dağılımını ve 2027 yıllık yangın adedi için veri temelli bir hazırlık senaryosunu ortaya koymak. Bu çalışma yangın çıkacağı gün veya kesin yeri öngörmez; resmî afet uyarısı değildir.

## Gerçek veriler
- 2014–2025: 12 yıl, 81 il, 972 il-yıl kaydı. 32.705 olay, yaklaşık 342.212 hektar.
- *Kapsam*: OGM orman yangınları; tüm yapı ve kırsal alan yangınları olarak yorumlanmamalı.
- İl düzeyi: yangın sayısı ve yanan alan. Kaynak tabloların sıfırı ifade eden "-" veya "_" işaretleri 0 olarak işlendi. Her yıl 81 ilin sayısal toplamı ulusal OGM tablosuyla birebir uyuşur; alan farkları 1 ha altında yuvarlamadır.
- Nedenler: 2014–2025 orman bölge müdürlüğü (OBM) kaynak tablolarından ihmal, kaza, kasıt, doğal ve bilinmeyen. OBM sınırları il sınırlarıyla özdeş değildir; il bazlı neden verisi doğrulanmadı. 2025 neden alanı ayrı tablo.
- OGM'nin 1988–2025 ulusal tablosu ayrı dosyadır. Ulusal tabloda 2022 ve 2024 neden kayıtlarında yıllık OBM kaynaklarıyla kategori bazında farklılık bulunur; orijinal değerler ayrı tutuldu, yeniden dağıtılmadı.
- Model tahmini 2025 yıl sonu verisiyle doğrudan iki yıl ileri yapılmıştır. 2026 tamamlanmış yıl verisi yoktur.

## Model ve sonuçlar
Zamana göre sıralı eğitim; 2021–2024 yuvarlanan iki yıllık öngörü hatası ile model seçimi; 2025 bağımsız nihai test. Her eğitim tarihinde hedef yıl sonucu o tarihte bilinmesi gerekenlerle sınırlı; rastgele yıl karıştırması yok.
- Adaylar: Random Forest, Gradient Boosting, XGBoost, son yıl ve geçmiş yılların ortalaması.
- **Yangın adedi**: en düşük 2021–2024 doğrulama MAE'si son 3 yıl ortalamasında (12,83 yangın/il). 2025 bağımsız test MAE 13,22 ve R² 0,767. R² doğruluk yüzdesi değildir.
- 2027 il toplamlarının birleşimi: 3.200 yangın (yuvarlanmış gösterim); 81 il CSV'sinde ondalıklı tahminler korunmuştur.
- İl senaryo aralıkları: geriye dönük hata dağılımının 10. ve 90. yüzdelikleri. Kesin güven aralığı değil; aralıkların Türkiye toplamını oluşturmak için toplanması uygun değildir.
- **Yanan alan:** Gradient Boosting doğrulama dönemindeki en iyi MAE'ye sahip olsa da 2025 testinde R² yaklaşık -0,094 ve aşırı düşük toplam tahmin üretti. Excel/CSV'deki alan çıktıları yalnızca keşifsel karşılaştırmadır; 2027 hektar tahmini olarak güvenilir değildir. Bu nedenle sunumun ana tahmini yalnız yangın adedidir.
- 2027 neden senaryosu: yalnız ulusal düzeyde 2023–2025 geniş neden grubu payları sabit kalır varsayımı. Gerçek sebep tahmini değildir ve illere neden atanmaz.
- Meteorolojik durum, kuraklık, orman alanı, müdahale kapasitesi ve insan davranışı modelde açıklayıcı değişken olarak bulunmuyor; bu nedenle istatistiksel tahminler 2027 fiilî yangın tehlikesini ölçmez.

## Öne çıkan sonuç görselleri

### Geçmiş gerçek veriler
![Yıllık yangın ve yanan alan](grafikler/01_yillik.png)

### 2025 nedenleri (ülke geneli)
![2025 yangın nedenleri](grafikler/06_neden_2025.png)

### Model doğrulama
![Yangın adedi MAE karşılaştırması](grafikler/09_model_adet.png)

### 2027 iki yıl ileri senaryo
![2027 il tahmin haritası](grafikler/13_tahmin_harita.png)

### 2027: 7 bölgeye göre tahmini adet
![2027 bölge karşılaştırması](grafikler/12_2027_bolge.png)

## Dosyalar
- `ham_veri/`: 2014–2025 il ve OBM neden tabloları, 2025 OBM alan, 1988–2025 ulusal seri (OGM kaynak dosyaları).
- `veri/`: temiz CSV'ler, ulusal toplam kontrolü.
- `sonuclar/`: tüm model testleri, 81 il tahmini, yedi bölge özetleri ve koşullu ulusal neden senaryosu.
- `grafikler/`: 23 grafik (haritalar dahil).
- [Excel çalışma kitabı](Turkiye_81_Il_Orman_Yanginlari_2027.xlsx): 16 filtrelenebilir çalışma sayfası.
- [972 gerçek il-yıl kaydı](veri/il_2014_2025.csv) ve [2027 81 il senaryosu](sonuclar/2027_81_il_tahmin.csv).
- [Logolu PowerPoint sunumu](Turkiye_Orman_Yanginlari_81_Il_2027_Sunumu.pptx): 28 slayt.
- `analiz.py`, `sunum.py`, `download.py`, `kaynaklar.json`: tekrar üretilebilir kod ve doğrudan kaynak bağlantıları.
- `logos/`: OGM ve Tarım ve Orman Bakanlığı amblemleri; görsel unsur olarak kullanılmıştır, kurum onayı anlamına gelmez.

## Çalıştırma
```bash
pip install -r requirements.txt
python analiz.py
python sunum.py
```
Ham veriler zaten dosyadadır; gerekirse `python download.py` ile kaynaktan tekrar indirilebilir.

## Kaynaklar
- [OGM Ormancılık İstatistikleri](https://www.ogm.gov.tr/tr/e-kutuphane/kitaplik/Ormancilik-istatistikleri): 2014–2022 tabloları 12.4 ve 12.6; 2023 tabloları 2.12 ve 2.14; 2024–2025 tabloları 2.14 ve 2.16; 2025 2.11 ve 2.15. Erişim: 22 Aralık 2026.
- [OGM 2025 resmî istatistik duyurusu](https://www.ogm.gov.tr/tr/duyurular/resmi-istatistik-programi-kapsaminda-yer-alan-ormancilik-istatistikleri-2025-yayinlandi).
- [TÜİK Resmî İstatistik Programı](https://www.tuik.gov.tr/media/corporatecontent/RIP_2017-2021_BKK.pdf#page=160): ormancılık verilerini OGM üretir. Biruni/MEDAS'ta aynı kapsamda daha yeni, ayrı bir il-yıl serisi doğrulanmadı.
- [Türkiye il sınırları, GeoJSON](https://github.com/gorkemguler/kaza-analiz-paneli) (MIT, yalnız görsel coğrafi sınırlar).
- Logolar: [OGM](https://www.ogm.gov.tr/_catalogs/masterpage/ogm/assets/images/ogm-logo.png), [Bakanlık resmi amblemi](https://www.ogm.gov.tr/_catalogs/masterpage/OGM/assets/images/logo-image-bakanlik.png); yüksek çözünürlüklü Bakanlık mührü [resmî protokol belgesinden](https://cte.adalet.gov.tr/Resimler/Dokuman/20260507135304786Ceza%20ve%20Tevkifevleri%20Genel%20M%C3%BCd%C3%BCrl%C3%BC%C4%9F%C3%BC%20%C4%B0le%20Tar%C4%B1m%20%C4%B0%C5%9Fletmeleri%20Genel%20M%C3%BCd%C3%BCrl%C3%BC%C4%9F%C3%BC%20Aras%C4%B1nda%20%C4%B0%C5%9Fbirli%C4%9Fi%20Protokol%C3%BC.pdf) alınmıştır.
