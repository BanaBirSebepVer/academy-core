---
layout: lesson/week
order: 2
label: Hafta 2
topic: Veri Okuryazarlığı ve İlişkisel Veri Mantığı
reading: Ödev 1 Verilir
sitemap: false
---

Satır ve sütunlardan oluşan tablo yapılarının kavranması ve iki aktör, kavram ya da nesne arasındaki **düğüm–bağ (node–edge)** ilişki şemasının oluşturulması.

**Ödev 1 (Teslim: Hafta 3):** İlk iki haftanın konularını birleştirerek; etik sınırlar içinde seçilen açık bir konuyu (örneğin bir futbolcunun oynadığı takımlar ve takım arkadaşları, bir yemeğin malzemeleri veya bir dizideki karakterler arası ilişkiler) `Kaynak -> Hedef` mantığıyla CSV/tablo formatında düğüm–bağ ilişkisine dönüştürme.

#### Yapılandırılmış Veri ve Tablo Mantığı (Satır–Sütun Yapısı)
**Veri Okuryazarlığı Nedir?** Ham rakam ve metin yığınlarını okuyabilme, farklı kaynaklardan gelen verilerin ne anlattığını sorgulayabilme ve hatalı/eksik veriyi ayırt edebilme becerisi.

**Tablo Anatomisi:**
  - **Satır (Row / Kayıt):** Tek bir gözlemi, olayı, gönderiyi veya ilişki çiftini temsil eden yatay birim.
  - **Sütun (Column / Değişken):** Kayıtlara ait ortak özellikleri (örneğin tarih, kullanıcı adı, etkileşim türü, ağırlık) tutan dikey alan.
  - **Hücre (Cell):** Bir satır ile bir sütunun kesiştiği en küçük tekil veri birimi.

**Temel Veri Türleri:**
  - **Metin (String / Kategorik):** İsimler, etiketler, şehirler, gönderi içerikleri.
  - **Sayısal (Numeric):** Beğeni sayıları, tekrar sıklığı, ağırlık puanları.
  - **Tarih / Zaman (Datetime):** Paylaşım anı, başlangıç ve bitiş yılları.

**Tablo Tasarımında Temel Kurallar:** Birleştirilmiş hücrelerden kaçınma, her sütunda tek bir bilgi türü tutma ve tutarlı isimlendirme standardı (örneğin aynı kişiyi veya kurumu farklı yazımlarla kaydetmeme).

#### Düz Tablolardan İlişkisel Veriye Geçiş
**Klasik Tablo ile İlişkisel Tablo Farkı:** Klasik tablolar tekil varlıkların özelliklerini (örneğin bir kullanıcının takipçi sayısını) listelerken; ilişkisel tablolar varlıklar arasındaki **bağlantıları** (kim kiminle, ne üzerinden, kaç kez etkileşime girdi) kaydeder.

**İlişki Matrisi ve İkili Eşleştirme Mantığı:** Karmaşık bir sosyal olayın veya topluluğun, iki varlık arasındaki ikili bağlantılara (`A -> B`) indirgenerek ifade edilmesi.

#### Düğüm ve Bağ (Node–Edge) Kavramları
**Düğüm (Node / Aktör):** Ağ içerisindeki her bir tekil varlık (sosyal medya hesabı, kişi, kurum, haber kaynağı, kavram veya nesne).

**Bağ / Kenar (Edge / İlişki):** İki düğümü birbirine bağlayan etkileşim veya ortaklık (mention/bahsetme, retweet/paylaşım, aynı takımda oynama, ortak içerik paylaşma).

**İlişkinin Yönü:**
  - **Yönlü İlişki (Directed):** Etkileşimin tek taraflı bir başlangıcı ve hedefi olması (örneğin A hesabının B hesabından bahsetmesi: `A -> B`).
  - **Yönsüz İlişki (Undirected):** Karşılıklı veya ortaklığa dayalı simetrik bağlantı (örneğin iki oyuncunun aynı takımda oynaması veya iki yemeğin aynı malzemeyi paylaşması: `A — B`).

**İlişki Ağırlığı (Weight):** İki düğüm arasındaki bağın gücü veya tekrar sıklığı (örneğin bir hesabın diğerinden 1 kez değil 15 kez bahsetmesi).

#### `Kaynak -> Hedef` (`Source -> Target`) Tablo Kurgulama Pratiği
**Temel Sütun Yapısı:** `Relations` ve benzeri ağ görselleştirme sistemlerinin okuyabildiği evrensel tablo şeması:
  - `Source` (Kaynak Düğüm): İlişkiyi başlatan veya birinci taraf olan varlık.
  - `Target` (Hedef Düğüm): İlişkinin yöneldiği veya ikinci taraf olan varlık.
  - `Type` / `Relation` (İlişki Türü - İsteğe Bağlı): Bağlantının niteliğini açıklayan etiket (örneğin "bahsetti", "takım arkadaşı", "ortak malzeme").
  - `Weight` (Ağırlık - İsteğe Bağlı): Bağlantının sıklığını gösteren sayısal değer.

**Sınıf İçi Uygulama (Manuel İlişki Tablosu Oluşturma):**
  - Google Sheets üzerinde boş bir çalışma sayfası açma.
  - Günlük hayattan seçilen somut bir senaryoyu (`Kaynak -> Hedef`) satır satır tabloya işleme ve dosyayı `.csv` formatında dışa aktarma.

#### Ödev 1 Yönergesi (Teslim: Hafta 3)
**Amaç:** 1. haftada öğrenilen etik/açık veri formatları (CSV) ile 2. haftada işlenen `Kaynak -> Hedef` düğüm–bağ mantığını birleştirmek.

**Görev:** Kişisel veri ihlali oluşturmayan açık ve kamuya mal olmuş bir konu seçerek (örneğin bir futbolcunun kariyerindeki takımlar ve takım arkadaşları, bir yemeğin malzemeleri ile diğer yemekler arasındaki ortaklıklar veya kurgusal bir dizideki karakterlerin etkileşimleri) Google Sheets üzerinde en az 20 satırlık `Source` ve `Target` sütunlarından oluşan bir ilişki tablosu hazırlamak ve `.csv` formatında teslim etmek.