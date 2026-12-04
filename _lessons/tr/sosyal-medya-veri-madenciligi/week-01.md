---
layout: lesson/week
order: 1
label: Hafta 1
topic: Veri Gazeteciliğine Giriş, Dijital İzler ve Kazıma Etiği
reading: Teori
sitemap: false
---

Dersin işleyişinin ve dönem boyunca kullanılacak kodsuz araçların tanıtımı. Dijital ortamdaki veri izlerinin nasıl oluştuğu, kişisel verilerin korunması (KVKK/GDPR) sınırları, platform kullanım kuralları ve açık veri dosya türlerinin (tablo/CSV ve yapılandırılmış metin/JSON) incelenmesi.



#### Dersin İşleyişi ve Dönem Yol Haritası

**Dersin Amacı ve Kapsamı:** Kod yazma bilgisi gerektirmeden (no-code yaklaşımla) sosyal medya ve açık web kaynaklarından veri toplama, temizleme, ağ haritası olarak görselleştirme ve gazetecilik standartlarında haberleştirme süreci.

**Kullanılacak Araç Seti:**
  - Veri Toplama: Eğitmen tarafından GitHub üzerinde paylaşılan hazır veri kazıma arayüzleri.
  - Veri Temizleme: Google Sheets (tablo düzenleme ve filtreleme işlemleri).
  - Ağ Görselleştirme: `BanaBirSebepVer/Relations` açık kaynak ilişki ağı görselleştirme sistemi.
  - Metin Analizi ve Doğrulama: Büyük Dil Modelleri (ChatGPT, Claude, Gemini).

**Değerlendirme ve Teslim Takvimi:** 14 haftalık akış; 4 adet ödev (verildikten bir hafta sonra teslim), 7. haftada Vize Projesi ve 14. haftada Final Projesi teslimi; %70 devam zorunluluğu.

#### Veri Gazeteciliği ve Dijital İzler
**Veri Gazeteciliği Nedir?** Geleneksel haber kaynaklarının (demeç, basın bülteni) ötesine geçerek yapılandırılmış ham veriler içerisinden örüntü, ilişki ve haber değeri çıkarma pratiği.

**Dijital İz Kavramı (Digital Footprint):**
  - **Aktif Dijital İzler:** Kullanıcıların bilerek paylaştığı içerikler (gönderiler, yorumlar, etiketler/hashtag'ler, bahsetmeler/mention'lar).
  - **Pasif Dijital İzler:** Platformların arka planda kaydettiği üst veriler (zaman damgası, etkileşim sayısı, bağlantı ilişkileri).

**Sosyal Medya Verisinin Doğası:** Yığın halindeki dağınık (yapılandırılmamış) sosyal medya akışlarının satır ve sütunlardan oluşan analiz edilebilir tablolara dönüştürülmesi süreci.

#### Veri Kazıma (Web Scraping) Etiği ve Yasal Sınırlar
**Kişisel Verilerin Korunması (KVKK ve GDPR):**
  - Kişisel veri ve alenileştirilmiş (herkese açık) veri ayrımı.
  - Rıza dışı özel nitelikli veri toplamanın, bireyleri hedef göstermenin ve kimlik bilgilerini ifşa etmenin hukuki ve etik sorumlulukları.

**Platform Kuralları ve Teknik Etik:**
  - Web sitelerinin veri çekme izinlerini tanımlayan `robots.txt` dosyası ve Hizmet Şartları (Terms of Service) kavramları.
  - Hedef sunuculara aşırı yük bindirmeme (rate limit kurallarına uyma) ve yalnızca akademik/gazetecilik kamu yararı çerçevesinde veri toplama.

**Üretken Yapay Zeka Kullanım Etiği:** Veri analizinde yapay zekadan yararlanma sınırları, kaynak doğrulama zorunluluğu ve halüsinasyon (uydurma veri) riskine karşı editöryal kontrol.

#### Açık Veri Kaynakları ve Temel Dosya Formatları
**Açık Veri (Open Data) Ekosistemi:** Herkesin erişimine, kullanımına ve paylaşımına açık resmi ve kurumsal veri portalları (örneğin TÜİK Veri Portalı, Google Dataset Search).

**Temel Veri Formatlarının İncelenmesi:**
- **CSV (Comma-Separated Values):** Virgül veya noktalı virgülle ayrılmış düz metin tabanlı tablo formatı; Excel ve Google Sheets ile doğrudan açılabilen temel çalışma dosyası.
- **XLSX (Excel Çalışma Kitabı):** Çok sayfalı ve biçimlendirilmiş tablo yapısı.
- **JSON (JavaScript Object Notation):** Sosyal medya platformlarının ve web arayüzlerinin veri aktarımında kullandığı, `anahtar: değer` (key-value) çiftlerinden oluşan hiyerarşik veri formatı.

**Sınıf İçi İnceleme:** Örnek bir açık veri setinin (CSV ve JSON dosyalarının) açılarak satır (kayıt/gözlem) ve sütun (değişken/özellik) yapısının incelenmesi.