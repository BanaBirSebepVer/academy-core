# Akademisyenler İçin Adım Adım Kişisel Web Sitesi Kurulum ve Yönetim Rehberi (Kodlama Bilgisi Gerektirmez)

> **English Guide:** For the English version of this handbook, please see [TUTORIAL.md](TUTORIAL.md).

Hoş geldiniz! Bu kapsamlı uygulama rehberi; öğretim üyeleri, öğretim görevlileri, araştırma görevlileri ve lisansüstü araştırmacılar (örneğin fakülte içi dijital görünürlük atölyeleri) için özel olarak hazırlanmıştır. **Kendi akademik web sitenizi kurmak ve yönetmek için hiçbir yazılım, kodlama, Git veya komut satırı (terminal) bilgisine ihtiyacınız yoktur.** Bu kılavuzdaki tüm adımlar, bilgisayarınıza hiçbir program kurmadan **%100 internet tarayıcınız üzerinden** (GitHub web arayüzünde) gerçekleştirilir.

---

## İçindekiler

1. [Giriş: Neden Bu Sistem ve Ne İnşa Edeceksiniz? (5 Dakikalık Genel Bakış)](#1-giriş-neden-bu-sistem-ve-ne-inşa-edeceksiniz-5-dakikalık-genel-bakış)
2. [Adım 1: Şablonu Kopyalama ve GitHub Pages'i Açma (Canlı Web Adresinizi Alma)](#2-adım-1-şablonu-kopyalama-ve-github-pagesi-açma-canlı-web-adresinizi-alma)
3. [Adım 2: GitHub Actions İzinlerini Etkinleştirme (KRİTİK — ORCID Senkronizasyonu ve Yayınlama İçin Zorunlu)](#3-adım-2-github-actions-izinlerini-etkinleştirme-kritik--orcid-senkronizasyonu-ve-yayınlama-için-zorunlu)
4. [Adım 3: Akademik Kimliğinizi Tanımlama (`_data/person.yml`)](#4-adım-3-akademik-kimliğinizi-tanımlama-_datapersonyml)
5. [Adım 4: Profil Fotoğrafınızı ve Özgeçmişinizi Yükleme (`assets/images/`)](#5-adım-4-profil-fotoğrafınızı-ve-özgeçmişinizi-yükleme-assetsimages)
6. [Adım 5: ORCID Yayınlarını Yönetme ve Zenginleştirme (`_publications/`)](#6-adım-5-orcid-yayınlarını-yönetme-ve-zenginleştirme-_publications)
7. [Adım 6: Ayrıntılı Dersler, Haftalık Ders İzlencesi ve Notlandırma Tabloları Oluşturma (`_lessons/`)](#7-adım-6-ayrıntılı-dersler-haftalık-ders-izlencesi-ve-notlandırma-tabloları-oluşturma-_lessons)
8. [Adım 7: Yeni Özel Sayfalar Ekleme ve Otomatik Menü Entegrasyonu (`pages/`)](#8-adım-7-yeni-özel-sayfalar-ekleme-ve-otomatik-menü-entegrasyonu-pages)
9. [Adım 8: Projeler, Özgeçmiş (CV) Kayıtları ve Akademik Yazılar Ekleme](#9-adım-8-projeler-özgeçmiş-cv-kayıtları-ve-akademik-yazılar-ekleme)
10. [Adım 9: Site Ayarları, Kurumsal Renkler, Diller ve Sorun Giderme (SSS)](#10-adım-9-site-ayarları-kurumsal-renkler-diller-ve-sorun-giderme-sss)
11. [İsteğe Bağlı Ek: Bilgisayarınızda Yerel Önizleme (İleri Düzey / İsteğe Bağlı)](#isteğe-bağlı-ek-bilgisayarınızda-yerel-önizleme-ileri-düzey--isteğe-bağlı)

---

## 1. Giriş: Neden Bu Sistem ve Ne İnşa Edeceksiniz? (5 Dakikalık Genel Bakış)

### Neden Ticari Site Kurucular Yerine Bu Mimari Tercih Edilmeli?
Pek çok akademisyen ya üniversitelerin güncellemesi zor standart personel sayfalarıyla yetinmek zorunda kalmakta ya da ticari web sitesi platformlarına her yıl sunucu (hosting) ve abonelik ücreti ödemektedir. Abonelik yenilenmediğinde veya ticari platform kapandığında yılların akademik arşivi bir gecede kaybolabilmektedir.

**Academy**, **kişisel akademik arşiviniz** ile **tasarım motorunu** birbirinden ayırarak bu sorunu kalıcı olarak çözer:

- **İçeriğiniz Sade Metin Dosyalarında Saklanır:** Özgeçmişiniz, yayınlarınız, ders izlenceleriniz ve projeleriniz doğrudan sizin GitHub hesabınızda, okunaklı düz metin dosyaları (`.md` ve `.yml`) halinde tutulur. Otuz yıl sonra dahi hiçbir özel programa bağımlı kalmadan her bilgisayarda açılabilir.
- **Sıfır Sunucu ve Barındırma Ücreti:** GitHub Pages, kamuya açık akademik web sitelerini reklamsız, güvenli (`HTTPS`) ve tamamen ücretsiz olarak barındırır.
- **Otomatik Yayın ve Dizgi Asistanı (GitHub Actions):** Tarayıcınızda bir metin dosyasını düzenleyip **Commit changes** ("Değişiklikleri Kaydet") düğmesine bastığınızda, arka planda çalışan otomatik dizgi asistanı (**GitHub Actions**) [`academy-theme`](https://github.com/BanaBirSebepVer/academy-core) tasarım motorunu çağırır; sayfalarınızı oluşturur, fotoğraflarınızı hızlı `.webp` formatına dönüştürür, APA/IEEE/Oxford/BibTeX atıf kutularını üretir ve yaklaşık **60–90 saniye** içinde güncel sitenizi yayına alır.

### Sitenizin Hazır Olarak Sunduğu Temel Özellikler
- **Çok Dilli Yapı (TR / EN ve Diğer Diller):** Türkçe ve İngilizce sayfalar, dersler ve yayınlar arasında tek tıklamayla karşılıklı geçiş imkânı.
- **Otomatik ORCID Yayın Senkronizasyonu:** ORCID ve Crossref üzerindeki kamuya açık yayınlarınızı çeker; anasayfa CV'nizde dile göre otomatik çevrilmiş yayın türlerine (*Makale*, *Kitap*, *Kitap Bölümü*, *Bildiri*, *Tez* vb.) göre gruplar ve yıllara göre yeniden eskiye sıralar.
- **Modüler Üniversite Ders İzlenceleri (Syllabus):** Ders tanımı, öğrenme çıktıları, ders kuralları, tıklayınca genişleyen 14 haftalık ders planı ve toplam ağırlığın **%100** olup olmadığını otomatik denetleyen değerlendirme tabloları.
- **Tek Tuşla Baskıya Hazır Akademik CV ve Ders İzlencesi:** Anasayfanızdayken `Ctrl + P` (Windows) veya `Cmd + P` (Mac) tuşlarına bastığınızda menüler gizlenir ve resmi siyah-beyaz akademik özgeçmiş çıktısı üretilir; herhangi bir ders sayfasında aynı işlemi yaptığınızda resmi ders izlencesi (syllabus) çıktısı alınır.
- **Google Akademik (Scholar), SEO ve Yapay Zeka Uyumluluğu:** Google Scholar meta etiketleri, Schema.org JSON-LD yapısal verileri ve yapay zeka araştırma asistanlarının çalışmalarınıza doğru atıf yapmasını sağlayan `/llms.txt`, `/llms-full.txt` ve `/ai.json` dizinleri otomatik üretilir.

### Başlamadan Önce Hazırlamanız Gereken 3 Şey
1. **Ücretsiz Bir GitHub Hesabı:** [github.com](https://github.com) adresinden hesap açın. Kurumsal `.edu.tr` / `.edu` e-posta adresinizi kullanmanız (veya hesabınıza eklemeniz), GitHub Education akademisyen haklarından yararlanmanız açısından önerilir.
2. **16 Haneli ORCID Numaranız:** Örneğin `0000-0002-1825-0097` ([orcid.org](https://orcid.org) hesabınızdaki yayınların görünürlük ayarının **Everyone / Herkes** olduğundan emin olun).
3. **Masaüstünüzde Küçük Bir Klasör:** İçine net bir **profil fotoğrafı** (ör. `ayse-yilmaz.jpg`) ve isteğe bağlı olarak **PDF özgeçmişinizi** (ör. `ayse-yilmaz-cv.pdf`) koyun.

---

## 2. Adım 1: Şablonu Kopyalama ve GitHub Pages'i Açma (Canlı Web Adresinizi Alma)

### 1.1 Şablon Depoyu Kendi Hesabınıza Kopyalayın
1. Web tarayıcınızdan [GitHub](https://github.com) hesabınıza giriş yapın.
2. Başlangıç şablonu sayfasını açın: **[https://github.com/BanaBirSebepVer/Academy](https://github.com/BanaBirSebepVer/Academy)**.
3. Sayfanın sağ üst köşesindeki **Use this template → Create a new repository** düğmesine tıklayın *(bu düğme görünmüyorsa **Fork** düğmesine tıklayabilirsiniz; her iki yöntem de şablonun size ait bağımsız bir kopyasını oluşturur)*.
4. **Depo Adınızı (`Repository name`) Dikkatle Seçin:**
   - **Önerilen — `<github-kullanici-adiniz>.github.io`:** Örneğin GitHub kullanıcı adınız `ayseyilmaz` ise, depo adını tam olarak **`ayseyilmaz.github.io`** yazdığınızda siteniz doğrudan ana kök adreste yayınlanır:
     `https://ayseyilmaz.github.io`
   - **Alternatif — `Academy` (veya başka bir isim):** Hesabınızda zaten başka bir `.github.io` sitesi varsa ve depo adını `Academy` bırakırsanız, siteniz bir alt klasör adresinde yayınlanır:
     `https://ayseyilmaz.github.io/Academy/`
   > **Bu isim neden önemli?** GitHub, `<kullanici-adi>.github.io` adını hesabınızın birincil kişisel alan adı olarak tanır. Bu adı seçtiğinizde kartvizit ve e-posta imzanızda `/Academy/` uzantısı olmayan yalın ve prestijli bir web adresine sahip olursunuz.
5. Görünürlük seçeneğinin **Public** (Herkese Açık — ücretsiz GitHub Pages yayını için gereklidir) olduğundan emin olun ve **Create repository** (veya **Create fork**) düğmesine tıklayın.

### 1.2 GitHub Pages Yayınını Etkinleştirin
Şimdi GitHub'a web sitenizi otomatik yayın asistanı aracılığıyla yayına almasını söyleyelim:

1. Kendi deponuzun üst menüsündeki **Settings** (Ayarlar — dişli çark simgesi) sekmesine tıklayın.
2. Sol taraftaki menüde *Code and automation* başlığı altındaki **Pages** sekmesine tıklayın.
3. **Build and deployment** bölümü altındaki **Source** (Kaynak) açılır kutusunu bulun.
4. **Source** seçeneğini **GitHub Actions** olarak değiştirin *(ayrıca bir kaydet düğmesi yoktur; seçtiğiniz anda otomatik kaydedilir)*.

### 1.3 Sitenizin Yayın Durumunu Nasıl Takip Edebilirsiniz?
- Deponuzun üst menüsündeki **Actions** sekmesine tıklayın.
- Siteniz derlenirken (`Deploy Academic Site to GitHub Pages`) yanında dönen **sarı/turuncu bir daire** görürsünüz.
- Yaklaşık 60–90 saniye içinde işlem tamamlandığında bu simge **yeşil onay işaretine (✓)** dönüşür ve canlı site adresiniz **Settings → Pages** sayfasının en üstünde (*"Your site is live at ..."*) görüntülenir.

---

## 3. Adım 2: GitHub Actions İzinlerini Etkinleştirme (KRİTİK — ORCID Senkronizasyonu ve Yayınlama İçin Zorunlu)

> **⚠️ LÜTFEN BU ADIMI ATLAMAYIN:**
> GitHub'da bir depoyu kopyaladığınızda veya çatalladığınızda (fork), GitHub güvenlik önlemi olarak arka plan otomasyonlarını varsayılan biçimde **salt okunur (read-only)** modda başlatır. Neden? Çünkü GitHub, güvenilir bir otomasyon dahi olsa siz açıkça izin vermeden hiçbir aracın deponuza yeni dosya yazmasına müsaade etmez. **Read and write permissions** (Okuma ve yazma izni) verilmediği sürece, ORCID botu çektiği yayınları `_publications/` klasörünüze kaydedemez.

Bu ayarı yalnızca bir kez yapmanız yeterlidir:

### 2.1 İş Akışlarına Okuma ve Yazma İzni Verin
1. Deponuzun üst menüsünden **Settings** sekmesine tıklayın.
2. Sol menüden **Actions** başlığına ve hemen altındaki **General** seçeneğine tıklayın.
3. Sayfanın alt kısmındaki **Workflow permissions** (İş akışı izinleri) bölümüne inin.
4. **Read and write permissions** (*"Workflows have read and write permissions in the repository for all scopes"*) seçeneğini işaretleyin.
5. Hemen altındaki **Save** (Kaydet) düğmesine tıklayın.

### 2.2 Otomasyonları Etkinleştirin
1. Üst menüden **Actions** sekmesine tıklayın.
2. *Depoyu Fork yöntemiyle kopyaladıysanız*, karşınıza sarı veya yeşil renkli bir bilgilendirme kutusu çıkabilir. **"I understand my workflows, go ahead and enable them"** düğmesine tıklayarak otomasyonları açın.
3. Sol menüde iki adet otomatik asistan göreceksiniz:
   - **Deploy Academic Site to GitHub Pages** — Her dosya kaydettiğinizde sitenizi derleyip yayınlar.
   - **Sync ORCID Publications** — ORCID yayınlarınızı `_publications/` klasörüne aktarır (Adım 3'te ORCID numaranızı girdikten hemen sonra çalışacaktır!).

---

## 4. Adım 3: Akademik Kimliğinizi Tanımlama (`_data/person.yml`)

### Neden Tüm Kişisel Bilgiler Tek Bir Dosyada Tutulur? ("Tek Doğruluk Kaynağı")
Klasik web sitelerinde akademik unvanınız ve üniversite bilginiz anasayfada, özgeçmiş başlığında, iletişim sayfasında ve yan menüde ayrı ayrı yazılır. Unvanınız yükseldiğinde on farklı sayfayı tek tek düzeltmek zorunda kalırsınız.

**Academy** altyapısında **`_data/person.yml`** dosyası sizin **Tek Doğruluk Kaynağınızdır (Single Source of Truth)**. Unvanınızı, kurumunuzu, fotoğrafınızı veya sosyal ağ bağlantınızı yalnızca bu dosyada bir kez güncellediğinizde; tüm dillerdeki anasayfa, yazdırılabilir CV başlığı, yan menü, Google Scholar etiketleri ve atıf kartları kendiliğinden güncellenir.

### Tarayıcı Üzerinden `_data/person.yml` Nasıl Düzenlenir?
1. Deponuzun sol üstündeki **Code** sekmesine tıklayın.
2. **`_data`** klasörüne, ardından **`person.yml`** dosyasına tıklayın.
3. Dosya kutusunun sağ üst köşesindeki **Kalem simgesine (✏️ Edit this file)** tıklayın.
4. Aşağıdaki alan rehberine göre örnek bilgileri kendi bilgilerinizle değiştirin.
5. Sağ üstteki yeşil **Commit changes...** düğmesine ve açılan onay penceresindeki **Commit changes** düğmesine tıklayarak kaydedin.

### Kodlama Bilmeyenler İçin 3 Basit YAML Kuralı (Kütüphane Katalog Kartı Mantığı)
`.yml` (YAML) dosyalarını bir kütüphanenin düzenli katalog fişi gibi düşünebilirsiniz (`alan_adi: "değer"`). Bilgisayarın fişi hatasız okuması için yalnızca şu üç kurala dikkat edin:
1. **Metinleri Düz Çift Tırnak (`" "`) İçinde Tutun:** Örneğin `title: "Öğretim Üyesi"`. Özgeçmiş metninizin içinde tırnak işareti kullanmanız gerekirse, dışarıdaki `"..."` yapısını bozmamak için içeride tek tırnak (`'`) veya eğik matbaa tırnağı (`“ ”`) kullanın.
2. **Satır Başı Boşluklarını (Girintileri) Koruyun:** `orcid:` satırının başında **2 boşluk**, `profiles:` → `tr:` altındaki `prefix:` satırının başında **4 boşluk** bulunur. Klavyedeki `Tab` tuşunu kullanmayın; her satırı bir üstteki kardeş satırla aynı hizada tutun.
3. **İki Nokta ve Boşluğu (`: `) Silmeyin:** İki nokta üst üsteden sonra daima bir boşluk bırakın (`name: "Ayşe Yılmaz"` doğru; `name:"Ayşe Yılmaz"` hatalı).

### `_data/person.yml` Tüm Alanların Açıklamalı Şablonu

```yaml
name: "Ayşe Yılmaz"
username: "ayseyilmaz"
email: "ayse.yilmaz@universite.edu.tr"
country: "TR"
avatar: "/assets/images/ayse-yilmaz.jpg"
favicon: "/assets/images/favicon.ico"

socials:
  orcid: "0000-0002-1825-0097"
  google_scholar: "https://scholar.google.com/citations?user=PROFIL_KODUNUZ"
  github: "https://github.com/ayseyilmaz"
  linkedin: "https://linkedin.com/in/ayseyilmaz"
  x: ""
  email: "ayse.yilmaz@universite.edu.tr"
  website: "https://ayseyilmaz.github.io"

profiles:
  tr:
    prefix: "Doç. Dr."
    title: "Öğretim Üyesi"
    institution: "Örnek Üniversitesi"
    faculty: "İletişim Fakültesi"
    department: "Yeni Medya ve İletişim Bölümü"
    fields: "Medya Sosyolojisi, Dijital Kültür ve Veri Gazeteciliği"
    keywords: ["Medya Sosyolojisi", "Veri Gazeteciliği", "Ağ Analizi"]
    bio: "Medya sosyolojisi ve dijital iletişim alanında çalışan öğretim üyesiyim..."
    languages:
      - name: "Türkçe (Anadil)"
      - name: "İngilizce (İleri Düzey)"

  en:
    prefix: "Assoc. Prof. Dr."
    title: "Associate Professor"
    institution: "Sample University"
    faculty: "Faculty of Communication"
    department: "Department of New Media and Communication"
    fields: "Media Sociology, Digital Culture, and Data Journalism"
    keywords: ["Media Sociology", "Data Journalism", "Network Analysis"]
    bio: "I am an Associate Professor working at the intersection of media sociology and digital communication..."
    languages:
      - name: "Turkish (Native)"
      - name: "English (Fluent)"
```

| Alan Adı | Ne İşe Yarar? |
| :--- | :--- |
| `name` | Unvansız adınız ve soyadınız (akademik unvanlar her dilde doğru kısaltılması için aşağıda `prefix` alanına yazılır). |
| `username` | Boşluksuz, küçük harfli kısa kullanıcı tanımınız. |
| `email` | Yazdırılabilir CV başlığında ve akademik üst verilerde görünen kurumsal e-posta adresiniz. |
| `country` | İki harfli ülke kodu (ör. `"TR"`, `"US"`, `"GB"`, `"DE"`). |
| `avatar` | `assets/images/` klasöründeki profil fotoğrafınızın yolu (daima `/assets/images/...` ile başlar). |
| `favicon` | Tarayıcı sekmesindeki küçük simge (`"/assets/images/favicon.ico"` olarak bırakabilirsiniz). |
| `socials.orcid` | 16 haneli ORCID numaranız. Kaydettiğinizde yayınlarınız otomatik çekilir; `""` yaparsanız çekilen ORCID dosyaları temizlenir. |
| `socials.*` | Google Scholar, GitHub, LinkedIn, ResearchGate (`researchgate`), Academia.edu (`academia`), Scopus (`scopus`), Web of Science (`web_of_science`), YouTube (`youtube`), Bluesky (`bluesky`) veya X (`x`) profil adresleriniz. Kullanmadıklarınızı `""` bırakın; boş bırakılan simgeler sitede otomatik gizlenir. |
| `profiles.<dil>.prefix` | Dile özgü akademik unvan kısaltması (`"Dr. Öğr. Üyesi"`, `"Doç. Dr."`, `"Prof. Dr."` / İngilizcede `"Asst. Prof. Dr."`, `"Assoc. Prof. Dr."`, `"Prof. Dr."`). |
| `profiles.<dil>.title` | Kadro/görev unvanı (`"Öğretim Üyesi"` / `"Associate Professor"`). |
| `profiles.<dil>.institution` / `faculty` / `department` | İlgili dilde üniversite, fakülte ve bölüm adınız. |
| `profiles.<dil>.fields` & `keywords` | Çalışma alanlarınız ve anahtar kelimeleriniz. |
| `profiles.<dil>.bio` | Anasayfanızda yer alan kısa akademik özgeçmiş paragrafınız. |
| `profiles.<dil>.languages` | Anasayfa CV'nizin en altında listelenen bildiğiniz diller. |

> **İlk ORCID Yayın Aktarımını Başlatın:**
> `_data/person.yml` dosyasına 16 haneli ORCID numaranızı yazıp **Commit changes** dediğiniz anda GitHub arka planda **Sync ORCID Publications** iş akışını otomatik başlatır! Dilediğiniz zaman elle başlatmak için: üst menüden **Actions** → soldan **Sync ORCID Publications** → sağdan **Run workflow** → yeşil **Run workflow** düğmesine tıklayabilirsiniz.

---

## 5. Adım 4: Profil Fotoğrafınızı ve Özgeçmişinizi Yükleme (`assets/images/`)

### 4.1 Yüklemeden Önce Dosya Adlarını Düzenleyin
Masaüstünüzdeki fotoğraf veya PDF dosyasını yüklemeden önce; **yalnızca küçük İngilizce harfler, rakamlar ve kısa çizgi (`-`)** içerecek şekilde yeniden adlandırın (boşluk ve `ç, ğ, ı, ö, ş, ü` kullanmayın):
- Doğru: `ayse-yilmaz.jpg`, `ayse-yilmaz-cv.pdf`
- Hatalı: `Ayşe Yılmaz Fotoğraf (Son).JPG`

> **⚠️ Büyük/Küçük Harf Duyarlılığı Uyarısı:**
> Windows ve macOS bilgisayarlar `.JPG` ile `.jpg` uzantısını aynı sayar; **ancak GitHub Pages'in çalıştığı Linux web sunucularında `ayse-yilmaz.JPG` ile `ayse-yilmaz.jpg` birbirinden tamamen farklı iki dosyadır!** Yüklediğiniz dosya adı ile `_data/person.yml` içine yazdığınız yolun harfi harfine aynı olmasına dikkat edin.

### 4.2 Tarayıcıdan Fotoğraf ve CV PDF Yükleme
1. GitHub deponuzda sırasıyla **`assets`** ve **`images`** klasörlerine tıklayın.
2. Sağ üstteki **Add file → Upload files** düğmesine tıklayın.
3. Masaüstünüzdeki profil fotoğrafınızı (`ayse-yilmaz.jpg`) —ve isterseniz PDF özgeçmişinizi (`ayse-yilmaz-cv.pdf`)— sürükleyip tarayıcı ekranına bırakın.
4. Sayfanın altındaki yeşil **Commit changes** düğmesine tıklayın.
5. Şimdi **`_data/person.yml`** dosyasını kalem simgesiyle (✏️) açıp `avatar` satırını kontrol edin:
   ```yaml
   avatar: "/assets/images/ayse-yilmaz.jpg"
   ```
   *(Not: Siz `.jpg` veya `.png` yükleyip dosyalarınıza `.jpg` / `.png` yazmaya devam edersiniz; site yayınlanırken `academy-theme` arka planda tüm görsellerinizi yüksek hızlı `.webp` formatına otomatik dönüştürür ve sayfa bağlantılarını günceller, yalnızca `favicon` dosyalarına dokunmaz.)*
6. Yüklediğiniz `ayse-yilmaz-cv.pdf` dosyasına sitenizin her yerinden `/assets/images/ayse-yilmaz-cv.pdf` bağlantısıyla erişebilirsiniz *(ipucu: ayrıca canlı anasayfanızdayken `Ctrl + P` / `Cmd + P` → **PDF Olarak Kaydet** seçeneğiyle her zaman güncel, resmi formatta bir akademik CV PDF'i üretebilirsiniz)*.

---

## 6. Adım 5: ORCID Yayınlarını Yönetme ve Zenginleştirme (`_publications/`)

### 5.1 ORCID Neleri Otomatik Getirir, Neleri Sizin Tamamlamanız Gerekir?
Akademik veritabanlarının çalışma mantığını şeffaf biçimde bilmek işinizi kolaylaştırır:
- **ORCID ve Crossref'in Otomatik Getirdiği Alanlar:** Yayın başlığı (`title`), yayın türü (`publication_type` / `entryType`), yazarlar (`author` / `authors`), dergi adı (`journal`), yayınevi (`publisher`), cilt (`volume`), sayı (`issue`), sayfa aralığı (`pages`), yıl ve tarih (`year`, `date`), DOI numarası (`doi` — üstelik ORCID'de DOI alanı boş bırakılmış olsa bile dış bağlantı adresinin içinde geçen DOI numarası otomatik ayıklanır) ve çevrimiçi bağlantı (`link`).
- **ORCID Veritabanında Genellikle Bulunmayan Alanlar:** Tez danışmanı (`advisor`), tez derecesi (`degree`), üniversite/fakülte/bölüm (`institution`, `faculty`, `department`), kitap editörleri (`editors`), baskı bilgisi (`edition`), basım yeri (`publisher_place`), konferans şehri ve tarihi (`conference_location`, `conference_date`), tam özet metni, anahtar kelimeler (`keywords`), tam metin PDF yolu (`pdf`) ve kapak görseli (`image`).

Alan adlarını ezberlemek zorunda kalmamanız için `academy-sync`, **`_publications/tr/`** ve **`_publications/en/`** klasörlerinde yeni bir yayın dosyası oluştururken **APA 7. Sürüm standartlarındaki tüm künye alanlarını** (`publication.yml` şeması) boş `""` veya `[]` şablonlarıyla hazır olarak getirir!

### 5.2 Tarayıcıda Bir Yayının Künyesini Zenginleştirme
1. Deponuzda **`_publications`** → **`tr`** (Türkçe görünüm için) veya **`en`** (İngilizce görünüm için) klasörüne girin.
2. Düzenlemek istediğiniz `.md` dosyasına ve ardından sağ üstteki **Kalem simgesine (✏️)** tıklayın.
3. Üstteki iki `---` çizgisi arasında 7 bölüme ayrılmış künye kartını, altta ise `### Özet` bölümünü göreceksiniz:

```yaml
---
# Core Metadata
ref: "2019-civil-disobedience-in-spain"
lang: "tr"
layout: "publication/single"
scraped_by: "orcid"
scraped_orcid: "0000-0002-1825-0097"
title: "Civil Disobedience in Spain: Comparison of BBC’s and TRT’s Representation of Catalan Autonomy"
publication_type: "Kitap Bölümü"
type_label: "Kitap Bölümü"
type_url: ""
entryType: "incollection"

# Authors & Contributors
author: "Can Bekcan"
authors:
  - "Can Bekcan"
editors: "M. Ersoy & N. Türksoy"

# Source Details (Journal, Book, Conference, Thesis)
journal: ""
volume: ""
issue: ""
article_number: ""
issn: ""
book_title: "5th International Conference in Communication and Media Studies"
edition: "1. Baskı"
isbn: "978-9963-00-000-0"
conference_name: "5th International Conference in Communication and Media Studies"
conference_location: "Gazimağusa"
conference_date: "Eylül 2019"
degree: ""
institution: "Doğu Akdeniz Üniversitesi"
faculty: "İletişim Fakültesi"
department: "Yeni Medya ve Gazetecilik Bölümü"
advisor: ""

# Publication & Pagination
year: 2019
date: "2019-09-15"
publisher: "EMU Press"
publisher_place: "Famagusta"
pages: "13-19"

# Identifiers & Online Access
doi: ""
link: "https://www.researchgate.net/publication/..."
pdf: "/assets/images/publications/bolum-2019.pdf"

# Keywords
keywords:
  - "Sivil İtaatsizlik"
  - "Medya Temsili"
  - "Barış Gazeteciliği"

# Visual & Sorting
image: "/assets/images/publications/crcp-2019.png"
image_srcset: ""
image_width: ""
image_height: ""
order: ""
---

### Özet

Yayın özetinizi buraya yapıştırabilirsiniz.

#### Anahtar Kelimeler
Sivil İtaatsizlik, Medya Temsili, Barış Gazeteciliği.
```

> **`keywords` Alanının Çifte Faydası:** Yayınlarınıza eklediğiniz anahtar kelimeler hem **Yayınlar** sayfasında konuya göre filtreleme yapılmasını sağlar hem de anasayfanızın üst kısmındaki **En Çok Çalışılan İlk 5 Araştırma Alanı (#etiket)** bulutunu otomatik üretir!

### 5.3 Kod Tarafından Korunan Güvenceler (Elle Yaptığınız Düzenlemeler Asla Silinmez!)
Akademisyenlerin en haklı endişesi şudur: *"Dosya adını kısaltırsam, başlıktaki yazım hatasını düzeltirsem, tez danışmanımı ve özetimi eklersem; bir sonraki otomatik ORCID senkronizasyonu emeklerimin üzerine yazar mı?"*

**Hayır — senkronizasyon motoru mevcut düzenlemelerinizi koruyacak biçimde tasarlanmıştır:**
1. **Otomatik Tür Çevirisi ve Yıl Gruplaması:** Yayın türleri dil sözlüklerinden (`locales/tr.yml` ve `locales/en.yml`) otomatik çekilir (`Makale` / `Article`, `Kitap` / `Book`, `Kitap Bölümü` / `Book Chapter`, `Bildiri` / `Conference Paper`, `Tez` / `Thesis`, `Rapor` / `Report`, `Çalışma Tebliği` / `Working Paper`). Anasayfa CV'nizde yayınlarınız önce türüne göre gruplanır, her türün altında ise **tekrarsız biçimde en yeni yıldan en eski yıla doğru** sıralanır.
2. **Dolu Alanların Üzerine Asla Yazılmaz:** Sizin doldurduğunuz veya düzelttiğiniz hiçbir alan (`title`, `publisher`, `date`, `advisor`, `type_label` vb.) sonraki ORCID güncellemelerinde değiştirilmez. Yalnızca hâlâ boş (`""` veya `[]`) bırakılmış bir alan varsa ve ORCID'e yeni veri eklenmişse o boşluk tamamlanır.
3. **Kısaltılan Dosya Adları ve `ref` Değerleri Akıllı Eşleştirilir:** Uzun bir dosya adını `2019-sivil-itaatsizlik.md` olarak kısaltsanız dahi sistem dosyayı `scraped_orcid` + DOI / bağlantı / normalize başlık + yıl üzerinden tanır ve **asla mükerrer (ikinci) dosya oluşturmaz**.
4. **Sildiğiniz Gereksiz Satırlar Geri Eklenmez:** Bir makale dosyasından `advisor` veya `isbn` satırlarını silerseniz, sonraki güncellemeler sildiğiniz satırları geri getirmez.
5. **Özet Metniniz (%100) Korunur:** İkinci `---` çizgisinin altındaki Markdown metninize kesinlikle dokunulmaz.

### 5.4 ORCID'de Bulunmayan Bir Yayını Elle Ekleme ve TR/EN Eşleştirme
1. **`_publications/tr`** (veya **`_publications/en`**) klasörüne girip **Add file → Create new file** düğmesine tıklayın.
2. Dosyaya `2024-medya-etigi.md` gibi Türkçe karaktersiz bir ad verin.
3. Yukarıdaki şablonu yapıştırın; **`scraped_by: ""` ve `scraped_orcid: ""` alanlarını boş bırakın** (veya bu iki satırı tamamen silin; böylece sistem bu yayının elle eklendiğini bilir ve ORCID temizliklerinde ona asla dokunmaz).
4. **Türkçe ve İngilizce Sürümleri Eşleştirme:** Hem `_publications/tr/2024-medya-etigi.md` hem de `_publications/en/2024-media-ethics.md` dosyasına **birebir aynı `ref`** değerini verin (ör. `ref: "2024-medya-etigi"`), `lang` alanlarını ise `"tr"` ve `"en"` yapın. Böylece ziyaretçi o yayın sayfasındayken `TR | EN` bayrağına tıkladığında doğrudan diğer dildeki karşılığına geçer!

---

## 7. Adım 6: Ayrıntılı Dersler, Haftalık Ders İzlencesi ve Notlandırma Tabloları Oluşturma (`_lessons/`)

**Academy** sisteminde her ders tek bir sıkışık sayfa değil, **modüler bir üniversite ders izlencesi (syllabus) klasörüdür**. Her ders `_lessons/tr/` (Türkçe dersler) ve/veya `_lessons/en/` (İngilizce dersler) altında kendi klasörüne sahiptir. Ana ders dosyası; ders tanımı, öğrenme çıktıları, kurallar, 14 haftalık program ve sınav/değerlendirme modüllerini tek bir profesyonel sayfada birleştirir.

> **Ekstra CV Otomasyonu:** Derslerinizin künyesine girdiğiniz `institution` ve `appointments` bilgileri, **anasayfa CV'nizdeki "Akademik Atamalar" (*Academic Appointments*) bölümünü de kronolojik olarak otomatik oluşturur!**

### 6.1 Adım Adım: Tarayıcıda Yeni Ders Klasörü ve Ana Ders Dosyası Oluşturma
Örneğin **Veri Gazeteciliği (`YMGA204`)** dersini Türkçe (ve/veya İngilizce) olarak ekleyelim:

1. **`_lessons`** → **`tr`** klasörüne girin (İngilizce karşılığı için **`_lessons`** → **`en`**).
2. Sağ üstten **Add file → Create new file** düğmesine tıklayın.
3. Üstteki *Name your file...* kutusuna önce **ders klasörünün adını**, ardından eğik çizgi **`/`** işaretini (GitHub'da `/` yazdığınız anda otomatik yeni klasör açılır!) ve ana dosya adını yazın:
   `veri-gazeteciligi/veri-gazeteciligi.md`
   *(İngilizce karşılığı için `_lessons/en/` içinde `data-journalism/data-journalism.md` açabilirsiniz.)*
4. Aşağıdaki doğrulanmış ana ders şablonunu yapıştırın:

```yaml
---
ref: "veri-gazeteciligi"
lang: "tr"
layout: "lesson/single"
title: "Veri Gazeteciliği"
course_code: "YMGA204"
course_order: 2
term: "2026 Güz"
category: "Veri ve Dijital Platformlar"
institution: "Doğu Akdeniz Üniversitesi"
faculty: "İletişim Fakültesi"
department: "Yeni Medya ve Gazetecilik Bölümü"
institution_url: "https://www.emu.edu.tr"
institution_initial: "DAÜ"
instructor: "Doç. Dr. Ayşe Yılmaz"
appointments:
  - instructor_title: "Öğretim Üyesi"
    course_date: "2024 - Devam"
    instructor_title_duration: "2024 - Devam"
duties:
  - "Açık veri kaynaklarından veri toplama, temizleme ve görselleştirme üzerine uygulamalı laboratuvar derslerini yürüttüm."
description: "Açık veri madenciliği, veri temizleme, doğrulama yöntemleri ve görsel veri hikayeciliği uygulamaları."
active_nav: "dersler"
lecture_notes_url: ""
discord: ""
teams: ""
whatsapp: ""
telegram: ""
slack: ""
zoom: ""
email: "ayse.yilmaz@universite.edu.tr"
modules:
  - description.md
  - outcomes.md
  - policy.md
  - grading.md
  - week-01.md
  - week-02.md
  - notes.md
---
```

5. **Commit changes** düğmesine tıklayarak kaydedin.

#### Ana Ders Künye Alanlarının Açıklaması
- `ref`: Türkçe ve İngilizce ders sayfalarını birbirine bağlayan ortak kimlik (hem `veri-gazeteciligi.md` hem de `data-journalism.md` dosyasında `ref: "veri-gazeteciligi"` yazılır).
- `layout`: Ana ders dosyasında mutlaka `"lesson/single"` olmalıdır.
- `course_code`, `term`, `category`, `course_order`: Ders kodu rozetini, dönemi (ör. `"2026 Güz"` veya kredi/derslik bilgisiyle birlikte `"2026 Güz • 3 Kredi / 6 AKTS • Lab B-12"`), ders alanını (yan menüde aynı kategorideki benzer dersleri otomatik listeler!) ve sıralamayı belirler.
- `discord`, `teams`, `whatsapp`, `telegram`, `slack`, `zoom`, `email`: Dolu bıraktığınız iletişim kanalları ders başlığında ve yan menüde şık birer düğme olarak görünür; `""` bıraktıklarınız gizlenir.
- `modules`: Ders sayfasında alt bölümlerin **hangi sırayla** dizileceğini belirleyen dosya listesidir. Burada adı geçen her dosya aynı ders klasörünün (`_lessons/tr/veri-gazeteciligi/`) içine eklenir.

---

### 6.2 Ders İçeriği, Öğrenme Çıktıları, Kurallar ve Notlar Modüllerini Ekleme
Yeni açtığınız `_lessons/tr/veri-gazeteciligi/` klasörünün içine girip **Add file → Create new file** diyerek `modules:` listesinde belirttiğiniz yardımcı dosyaları oluşturun:

#### A. Ders İçeriği ve Bitirme Koşulları (`description.md`)
```markdown
---
layout: lesson/description
title: "Ders İçeriği ve Bitirme Koşulları"
sitemap: false
---

Bu ders, kamu yararı taşıyan açık veri setlerinin gazetecilik ilkeleri doğrultusunda toplanması, temizlenmesi, analiz edilmesi ve görselleştirilmesini kapsar.

- **Kredi / AKTS:** 3 Ulusal Kredi / 6 AKTS (Haftalık 2 saat kuramsal ders + 2 saat bilgisayar laboratuvarı)
- **Derslik ve Saat:** Salı 10:30–12:20, Medya Laboratuvarı 2

> ℹ️ **Yazılım Notu:** Derste kullanılan tüm veri analiz ve görselleştirme araçları ücretsizdir.
{: .lesson-info}

> ⚠️ **Devam Zorunluluğu:** Öğrencilerin ders ve laboratuvar oturumlarına en az **%70** oranında katılması zorunludur.
{: .lesson-warning}
```
*(Alıntı satırlarının hemen altına eklenen `{: .lesson-info}` mavi bilgi kutusu, `{: .lesson-warning}` ise sarı/turuncu uyarı kutusu oluşturur!)*

#### B. Öğrenme Çıktıları (`outcomes.md`)
```markdown
---
layout: lesson/outcomes
title: "Öğrenme Çıktıları"
order: 1
sitemap: false
---

Bu dersi başarıyla tamamlayan öğrenciler:

- Ulusal ve uluslararası açık veri portallarından yapılandırılmış veri setlerine erişebilir.
- Ham tablo verilerindeki tutarsızlıkları temizleyip temel istatistiksel doğrulamaları yapabilir.
- Etik ilkelere uygun, erişilebilir veri grafikleri ve haber dosyaları üretebilir.
```

#### C. Ders Kuralları (`policy.md`) ve Ders Kaynakları (`notes.md`)
Etik ilkeler ve teslim kuralları için `policy.md` dosyasında `layout: lesson/policy`, yardımcı bağlantılar ve okuma kaynakları için `notes.md` dosyasında `layout: lesson/notes` kullanın. Alt modül dosyalarının Google'da tek başına ayrı sayfa gibi listelenmemesi için hepsine `sitemap: false` ekleyin.

---

### 6.3 Haftalık Ders İçeriği (*Haftalık Program* — `week-01.md` ... `week-14.md`)
`modules:` listesinde yer alan ve `layout: lesson/week` kullanan tüm dosyalar, `order` numarasına göre sıralanarak otomatik olarak **etkileşimli Haftalık Ders Planı Tablosuna** dönüştürülür.

Ders klasörünüzün içinde **Add file → Create new file** düğmesine tıklayın, dosya adını **`week-01.md`** yazın ve aşağıdaki doğrulanmış alanları kullanın:

```markdown
---
layout: lesson/week
order: 1
label: "1. Hafta"
topic: "Veri Gazeteciliğine Giriş ve Açık Veri Kaynakları"
reading: "Veri Gazeteciliği El Kitabı, Bölüm 1–2"
sitemap: false
---

İlk haftada araştırmacı veri gazeteciliğinin tarihsel gelişimi, geleneksel habercilikten farkları ve açık veri kavramı incelenir.

- **Laboratuvar Uygulaması:** TÜİK ve uluslararası açık veri portallarından örnek CSV tablolarının indirilmesi.
- **Ödev / Hazırlık:** Ulusal basında yayınlanmış iki adet veri grafiği örneğini inceleyerek derse getiriniz.
```

- **`order`** *(sayı, zorunlu)*: `1`, `2`, `3`, ..., `14` — haftaların tabloda doğru sırayla dizilmesini sağlar.
- **`label`** *(metin, zorunlu)*: `"1. Hafta"`, `"7. Hafta (Ara Sınav)"` vb.
- **`topic`** *(metin, zorunlu)*: Tablonun orta sütununda görünen ana ders konusu.
- **`reading`**: Sağ sütunda görünen okuma, ödev veya uygulama bilgisi *(ayrıca `assignment` veya `practice` alanı da desteklenir; yoksa `"—"` yazabilirsiniz)*.
- **`---` Altındaki Ayrıntı Metni (Açılır Çekmece):** İkinci `---` çizgisinin altına yazdığınız açıklamalar sayesinde tablodaki o haftanın satırında tıklanabilir bir **`▾` açılır ok simgesi** belirir! Öğrenciler satıra tıkladığında haftanın detaylı uygulama yönergesi açılır; ders izlencesini yazdırdığınızda (`Ctrl + P` / `Cmd + P`) ise tüm haftaların detayları kağıt üzerinde otomatik açık görünür.

---

### 6.4 Notlandırma ve Değerlendirme Sistemi (*Sınavlar & Notlandırma*)
Tema içinde akıllı bir **%100 Ağırlık Denetleyicisi** bulunur: Tanımladığınız vize, ödev, proje ve final yüzdelerini (`percentage`) otomatik toplar; toplam **%100'den eksikse veya %100'ü aşıyorsa** sayfada size otomatik uyarı kutusu gösterir!

Notlandırmayı ihtiyacınıza göre desteklenen **iki yöntemden biriyle** tanımlayabilirsiniz:

#### Yöntem A (En Pratik): Tüm Sınav ve Ödevleri Tek Bir `grading.md` Dosyasında Tanımlama
Ders klasörünüzün içinde **`grading.md`** oluşturun (ve `modules:` listesine `- grading.md` ekleyin):

```markdown
---
layout: lesson/grading
title: "Sınavlar ve Değerlendirme Sistemi"
sitemap: false
items:
  - title: "Ara Sınav (Vize)"
    percentage: 30
    description: "7. haftada yapılacak kavramsal yazılı sınav ve laboratuvar veri temizleme uygulaması."
  - title: "Haftalık Uygulama Ödevleri"
    percentage: 20
    description: "Dönem boyunca teslim edilecek 4 adet veri doğrulama ve grafik ödevi (her biri %5)."
  - title: "Derse Katılım ve Laboratuvar Performansı"
    percentage: 10
    description: "Haftalık haber odası tartışmalarına ve sınıf içi uygulamalara aktif katılım."
  - title: "Final Veri Haberi Projesi"
    percentage: 40
    description: "Temizlenmiş veri seti, metodoloji notu ve en az iki özgün görselleştirme içeren kapsamlı veri haberi dosyası."
---

Tüm ödevler ilan edilen teslim tarihine kadar veri kaynakları belgelenmiş şekilde teslim edilmelidir.
```

#### Yöntem B (Ayrıntılı Rubrikler İçin): Her Değerlendirme Kalemi İçin Ayrı Dosya
Her sınav veya proje için uzun değerlendirme ölçütleri (rubrik) yazmak isterseniz (örnek dersteki `practicals.md` ve `final-project.md` gibi), her birini ayrı dosya olarak oluşturup `modules:` listesinde alt alta sıralayabilirsiniz (`- vize.md`, `- odevler.md`, `- final-projesi.md`):

```markdown
---
layout: lesson/grading
title: "Final Veri Haberi Projesi"
percentage: 40
order: 3
sitemap: false
---

Öğrenciler kamuya açık veri setlerine dayanan 1.500 kelimelik özgün bir veri haberi hazırlar.

**Değerlendirme Ölçütleri:**
- Veri setinin özgünlüğü ve kaynak doğrulaması (10 puan)
- Veri temizleme doğruluğu ve metodolojik şeffaflık (10 puan)
- Grafiklerin okunabilirliği ve erişilebilirliği (10 puan)
- Haber yazım kalitesi ve gazetecilik etiği (10 puan)
```
`modules:` listesinde peş peşe gelen tüm `lesson/grading` dosyaları otomatik olarak *Sınavlar & Notlandırma* başlığı altında kartlar halinde birleştirilir ve toplamlarının `100` olup olmadığı denetlenir.

---

## 8. Adım 7: Yeni Özel Sayfalar Ekleme ve Otomatik Menü Entegrasyonu (`pages/`)

### Sitenin Sol Menüsü Yeni Sayfaları Otomatik Nasıl Tanır?
Sitenize yeni bir sayfa eklemek için hiçbir HTML menü koduna dokunmanız gerekmez. Temanın gezinme motoru (`navigation.html`), Türkçe sitede **`pages/tr/`**, İngilizce sitede ise **`pages/en/`** klasöründeki `.md` dosyalarını otomatik tarar ve **`nav_order`** numarasına göre menüye yerleştirir!

Mevcut başlangıç sayfalarının `nav_order` sıralaması şöyledir:
`1` Hakkımda/CV (`home`) • `2` Akademik (`academic` — altında *Dersler* ve *Yayınlar* açılır menüsüyle) • `3` Projeler (`projects`) • `4` Yazılar (`post`) • `5` Araştırma (`research-hub`) • `6` İletişim (`contact`).

Tarayıcınızdan üç farklı türde özel sayfa ekleyebilirsiniz:

### 7.1 Durum A: Ana Menüye Yepyeni Bir Sayfa Ekleme (Örn. *Okuma Listesi* veya *Öğrenci Kaynakları*)
1. **`pages`** → **`tr`** klasörüne girin ve **Add file → Create new file** düğmesine tıklayın.
2. Dosya adını **`okuma-listesi.md`** yazın.
3. Aşağıdaki şablonu yapıştırın:

```markdown
---
ref: "reading-list"
lang: "tr"
layout: "page"
title: "Önerilen Okuma Listesi ve Öğrenci Kaynakları"
nav_title: "Okuma Listesi"
nav_order: 6
permalink: /okuma-listesi/
active_nav: "reading-list"
---

# Önerilen Okuma Listesi ve Öğrenci Kaynakları

Lisans ve lisansüstü öğrencilerim için temel başvuru kitapları, tez yazım kılavuzları ve araştırma kaynakları aşağıda derlenmiştir.

## Temel Kitaplar
- **Medya Sosyolojisi:** Shoemaker, P. J., & Reese, S. D. (2014). *Mediating the Message in the 21st Century*.
- **İçerik Analizi:** Krippendorff, K. (2018). *Content Analysis: An Introduction to Its Methodology*.
```
4. **Commit changes** ile kaydedin.
5. Şimdi İngilizce karşılığını oluşturup bayrak değiştiriciye bağlayın:
   - **`pages`** → **`en`** klasöründe **`reading-list.md`** dosyasını oluşturun.
   - **Birebir aynı `ref: "reading-list"`** değerini kullanın; `lang: "en"`, `nav_title: "Reading List"`, `nav_order: 6` ve `permalink: /en/reading-list/` olarak kaydedin.

### 7.2 Durum B: Mevcut Bir Menünün Altına Açılır Alt Menü (Dropdown) Sayfası Ekleme
Yeni sayfanızın (örneğin *Tez Danışmanlığı İlkeleri*) sol menüdeki **Akademik** başlığının altında (*Dersler* ve *Yayınlar* ile birlikte) açılır alt menü olarak görünmesini istiyorsanız, künyeye **`parent: academic`** (üst sayfanın `ref` değeri) eklemeniz yeterlidir:

```yaml
---
ref: "supervision"
lang: "tr"
layout: "page"
title: "Lisansüstü Tez Danışmanlığı İlkeleri"
nav_title: "Tez Danışmanlığı"
parent: academic
nav_order: 3
permalink: /tez-danismanligi/
active_nav: "supervision"
---
```

### 7.3 Durum C: Menüde Görünmeyen Bağlantı Sayfası (`nav_exclude: true`) veya Kartlı Araştırma Merkezi (`folder-page`)
- **Menüden Gizli Doğrudan Bağlantı Sayfası:** Yalnızca QR kod veya e-posta bağlantısıyla paylaşmak istediğiniz ama sol menüyü kalabalıklaştırmasını istemediğiniz bir sayfa için künyesine `nav_exclude: true` ekleyin.
- **Arama ve Filtre Destekli Klasör Vitrin Sayfası (`pages/tr/arastirma/` örneği):** `pages/tr/arastirma/index.md` (`layout: folder-page`) ve yanındaki `01-ornek-arastirma-alani.md` dosyalarını inceleyebilirsiniz. `pages/<dil>/` altında yeni bir klasör açıp `index.md` dosyasına `layout: folder-page` verdiğinizde, aynı klasöre eklediğiniz diğer tüm `.md` sayfaları (`nav_exclude: true`, `order: 1`, `category`, `badge_label`, `excerpt`) otomatik olarak aranabilir ve filtrelenebilir kartlar halinde listelenir!

---

## 9. Adım 8: Projeler, Özgeçmiş (CV) Kayıtları ve Akademik Yazılar Ekleme

Deponuzdaki tüm içerik klasörlerinin altında **`tr/`** ve **`en/`** alt klasörleri bulunur. Herhangi bir bölüme yeni kayıt eklemek için ilgili klasörün `tr/` (ve `en/`) alt klasörüne girip **Add file → Create new file** düğmesine tıklayın, `02-kisa-baslik.md` gibi bir ad verin ve aşağıdaki şablonları kullanın.

### 8.1 Araştırma Projeleri (`_project/tr/` & `_project/en/`)
Hem üst/sol menüdeki **Projeler** sayfasında (kendi detay sayfasıyla birlikte) hem de anasayfa CV'nizdeki **Projeler** başlığı altında görünür:
```markdown
---
ref: "dijital-okuryazarlik-projesi"
lang: "tr"
title: "Gençlik ve Dijital Medya Okuryazarlığı Araştırması"
subtitle: "Proje Yürütücüsü • TÜBİTAK 1001"
role: "Proje Yürütücüsü"
organization: "Örnek Üniversitesi"
start_year: "2024"
end_year: "Devam"
category: "research"
badge_label: "TÜBİTAK Projesi"
badge_color: "#03cc85"
status: "Aktif (2024 – Devam)"
link: "https://ornekproje.org"
link_text: "Proje Sayfası"
tags: ["Medya Okuryazarlığı", "Gençlik Çalışmaları"]
order: 1
details:
  - "12 üniversitede yürütülen saha araştırması ve dijital okuryazarlık ölçeği geliştirme çalışması."
---

Projenin amacı, yöntemi ve çıktıları hakkında ayrıntılı açıklamayı buraya Markdown olarak yazabilirsiniz.
```

### 8.2 Anasayfa Özgeçmiş (CV) Bölümleri İçin Hızlı Kopyala-Yapıştır Şablonları

#### A. Eğitim Bilgileri (`_educations/tr/` & `_educations/en/`)
```yaml
---
degree: "Doktora (Ph.D.)"
year: "2020"
field: "İletişim ve Medya Çalışmaları"
institution: "Doğu Akdeniz Üniversitesi"
order: 1
---
```

#### B. Ödüller ve Burslar (`_awards/tr/` & `_awards/en/`)
```yaml
---
title: "Doktora Sonrası Araştırma Bursu | Oxford Üniversitesi"
start_year: "2021"
end_year: "2022"
order: 1
details:
  - "Karşılaştırmalı dijital gazetecilik araştırmaları kapsamında tam zamanlı misafir araştırmacı bursu."
---
```

#### C. Konferans Sunumları (`_conferences/tr/` & `_conferences/en/`)
*(Anasayfa CV'nizde yıllara göre yeniden eskiye otomatik gruplanır!)*
```yaml
---
title: "Kamu Yayıncılığında Algoritmik Eşik Bekçiliği"
conference: "IAMCR Yıllık Konferansı"
conference_url: "https://iamcr.org"
year: "2025"
author: "Ayşe Yılmaz"
order: 1
---
```

#### D. Akademik ve İdari Görevler / Üniversite Hizmetleri (`_academic_positions/tr/` & `_academic_positions/en/`)
```yaml
---
title: "Bölüm Başkan Yardımcısı | Örnek Üniversitesi"
role: "Bölüm Başkan Yardımcısı"
institution: "Örnek Üniversitesi - İletişim Fakültesi"
link: "https://universite.edu.tr"
start_year: "2023"
end_year: "Devam"
order: 1
details:
  - "Müfredat akreditasyon süreçleri, Erasmus+ ikili anlaşmaları ve dönemlik ders planlamalarının koordinasyonu."
---
```

#### E. Mesleki ve Sektör Deneyimi (`_experiences/tr/` & `_experiences/en/`)
```yaml
---
title: "Dijital Haber Editörü | Kamu Yayıncılığı Masası"
role: "Dijital Haber Editörü"
company: "Ulusal Haber Ajansı"
link: ""
start_year: "2016"
end_year: "2019"
order: 1
details:
  - "Gerçek zamanlı haber doğrulama süreçleri ve multimedya içerik yönetimi."
---
```

#### F. Bilimsel Kuruluş Üyelikleri ve Hakemlikler (`_memberships/tr/` & `_memberships/en/`)
```yaml
---
title: "Avrupa İletişim Araştırmaları ve Eğitimi Derneği (ECREA)"
role: "Üye"
organization: "ECREA"
link: "https://ecrea.eu"
start_year: "2022"
end_year: "Devam"
order: 1
---
```

#### G. Ek Beceriler ve Sertifikalar (`_certificates/tr/` & `_certificates/en/`)
```yaml
---
title: "Hesaplamalı Sosyal Bilimler Yaz Enstitüsü Sertifikası"
certificate: "SICSS Katılımcı Sertifikası"
issuer: "Summer Institute in Computational Social Science"
link: ""
issuer_link: "https://compsocialscience.github.io/summer-institute/"
start_year: "2023"
end_year: "2023"
order: 1
---
```

### 8.3 Akademik Blog Yazıları ve Denemeler (`_posts/tr/` & `_posts/en/`)
> **Yazılar İçin Zorunlu Dosya Adı Kuralı:** Jekyll altyapısında yazı dosyalarının adı mutlaka **`YYYY-AA-GG-yazi-basligi.md`** tarih formatıyla başlamalıdır. Örneğin: `_posts/tr/2026-10-15-universite-seminerlerinde-yapay-zeka-etigi.md`.

```markdown
---
ref: "ethics-of-ai-in-education"
lang: "tr"
layout: "post/single"
title: "Üniversite Seminerlerinde Üretken Yapay Zeka Etiği"
date: 2026-10-15
categories: ["Yükseköğretim"]
tags: ["Yapay Zeka Etiği", "Pedagoji"]
excerpt: "İletişim fakültelerinde şeffaf yapay zeka okuryazarlığının araştırma seminerlerine entegrasyonu üzerine notlar."
featured_image: "/assets/images/featured-image/ai-seminar.jpg"
---

Yazınızı `## Alt Başlıklar`, **kalın vurgular**, *italik ifadeler* ve `[bağlantılar](https://...)` kullanarak buraya yazabilirsiniz.
```

---

## 10. Adım 9: Site Ayarları, Kurumsal Renkler, Diller ve Sorun Giderme (SSS)

### 9.1 Site Adresi, Varsayılan Dil ve 4 Renkli Kurumsal Palet (`_config.yml`)
Deponuzun ana dizinindeki **`_config.yml`** dosyasını kalem simgesiyle (✏️) açın:

```yaml
url: "https://ayseyilmaz.github.io"
baseurl: ""
theme: academy-theme

default_lang: "tr"
languages: ["tr", "en"]

# İsteğe Bağlı 4 Renkli Tema Paleti (Varsayılan renkleri kullanmak için silebilirsiniz)
colors:
  primary: "#03cc85"
  secondary: "#03bb7a"
  tertiary: "#2b2b36"
  quaternary: "#3182ce"
```

- **`url` ve `baseurl`:**
  - Deponuzun adı **`ayseyilmaz.github.io`** ise `url: "https://ayseyilmaz.github.io"` ve `baseurl: ""` (boş çift tırnak) yazın.
  - Deponuzun adı **`Academy`** ise `url: "https://ayseyilmaz.github.io"` ve `baseurl: "/Academy"` yazın.
- **`default_lang` ve `languages`:**
  - Sitenizin ana adresinde (`/`) İngilizce açılmasını, Türkçenin `/tr/` altında yer almasını isterseniz `default_lang: "en"` ve `languages: ["en", "tr"]` yapabilirsiniz (bu durumda `pages/en/index.md` içinde `permalink: /`, `pages/tr/index.md` içinde `permalink: /tr/` olmalıdır).
  - Tek dilli bir site isterseniz `languages: ["tr"]` yazmanız yeterlidir; dil değiştirme bayrakları otomatik gizlenir.
- **`colors` (4 Renkli Kurumsal Renk Paleti):**
  - `primary`: Ana vurgu rengi (düğmeler, tarih rozetleri, aktif menü çizgisi — varsayılan zümrüt yeşili `#03cc85`).
  - `secondary`: İkincil rozet ve vurgu rengi (varsayılan `#03bb7a`).
  - `tertiary`: Koyu yan menü, üst bant arka planı ve ana başlık mürekkep rengi (varsayılan `#2b2b36`).
  - `quaternary`: Bilgilendirme bağlantıları, etiketler ve ikincil vurgular (varsayılan `#3182ce`).
  - Üniversitenizin kurumsal renk kodlarını (ör. bordo `"#8c1515"` veya lacivert `"#002147"`) yazabilir ya da varsayılan renkler için `colors:` bloğunu olduğu gibi bırakabilirsiniz.

---

### 9.2 Sorun Giderme ve Sıkça Sorulan Sorular (En Sık Karşılaşılan 6 Durum)

#### 1. "ORCID numaramı kaydettim ama yayınlarım `_publications/` klasörüne gelmedi. Neden?"
Lütfen sırasıyla şu üç noktayı kontrol edin:
1. **Yazma İzni (En Sık Neden):** **Settings → Actions → General → Workflow permissions** bölümünde **Read and write permissions** seçeneğinin işaretli olduğundan ve **Save** düğmesine bastığınızdan emin olun. Yazma izni yoksa GitHub, botun deponuza yeni `.md` dosyası kaydetmesini engeller.
2. **İş Akışını Etkinleştirip Çalıştırma:** **Actions** sekmesine girin; sarı/yeşil bir onay düğmesi varsa etkinleştirin, soldan **Sync ORCID Publications** iş akışını seçip sağdan **Run workflow → Run workflow** düğmesine tıklayın.
3. **ORCID Görünürlük Ayarı:** [orcid.org](https://orcid.org) hesabınızdaki yayınların **Everyone (Herkese Açık)** olarak işaretlendiğinden emin olun.

#### 2. "Bir dosyayı düzenledikten sonra `Actions` sekmesinde kırmızı `✕` işareti çıktı! Sitem bozuldu mu?"
Hayır, canlı siteniz bozulmadı! GitHub hatalı derlemeyi yayına almaz; siz hatayı düzeltene kadar bir önceki sorunsuz sürümünüz yayında kalmaya devam eder. Kırmızı `✕` genellikle YAML künye kartındaki (`--- ... ---`) küçük bir tırnak veya boşluk hatasından kaynaklanır:
- **Hatalı satırı bulma:** **Actions** sekmesine girin → kırmızı `✕` işaretli işleme tıklayın → **Build Jekyll 4 Site** kutusuna tıklayın → en alttaki hata mesajında dosya adını ve satır numarasını okuyun (ör. `YAML Exception reading _data/person.yml ... at line 28`).
- **Hataların %99'u şu iki nedenden biridir:**
  1. İlgili satırda kapatılmamış bir çift tırnak `"` (veya cümlenin ortasında fazladan kullanılmış düz `"`).
  2. Satır başındaki boşluk hizasının kayması veya `Tab` karakteri kullanılması.

#### 3. "Profil fotoğrafım, yayın kapağım veya CV PDF bağlantım açılmıyor (kırık görsel / 404 hatası)!"
- **Dosya yolunu ve büyük/küçük harf uyumunu kontrol edin:**
  - `assets/images/` içine `Ayse-Yilmaz.JPG` yükleyip `_data/person.yml` içine `"/assets/images/ayse-yilmaz.jpg"` yazarsanız Linux sunucusu dosyayı bulamaz (`.JPG` ≠ `.jpg`).
  - Dosya yollarının daima eğik çizgiyle (`"/assets/images/..."`) başladığından emin olun.

#### 4. "Yeni eklediğim sayfa veya ders menüde ya da dil değiştiricide görünmüyor!"
- **Sol Menüde Görünmüyorsa:**
  - Sayfanın doğrudan **`pages/tr/`** veya **`pages/en/`** klasörü içinde olduğundan, künyesinde `nav_exclude: true` bulunmadığından ve `lang` değerinin klasörle eşleştiğinden (`"tr"` / `"en"`) emin olun.
- **Dersler Listesinde veya Dil Değiştiricide Görünmüyorsa:**
  - Ana ders dosyasında `layout: "lesson/single"` yazdığından emin olun.
  - Türkçe ve İngilizce karşılık dosyalarının **birebir aynı `ref`** değerini taşıdığını (ör. her ikisinde de `ref: "veri-gazeteciligi"`) ve `lang` alanlarının farklı (`"tr"` ve `"en"`) olduğunu doğrulayın.

#### 5. "Otomatik ORCID güncellemeleri ne sıklıkla çalışır? Hemen güncellemek istersem ne yapmalıyım?"
- **Otomatik Takvim ve Değişiklik Algılama:** `.github/workflows/sync-orcid.yml` iş akışı; (a) siz `_data/person.yml` veya `_config.yml` dosyasını her güncellediğinizde otomatik olarak, ayrıca (b) varsayılan takvimle **her ayın 1'inde gece 03:00'te (UTC)** (`cron: "0 3 1 * *"`) kendiliğinden çalışır. *(İpucu: Otomatik kontrolün **her hafta Pazartesi 03:00'te** çalışmasını isterseniz `.github/workflows/sync-orcid.yml` içindeki `"0 3 1 * *"` satırını `"0 3 * * 1"` olarak değiştirebilirsiniz.)*
- **Anında Manuel Güncelleme (10 Saniyede):** ORCID profilinize bugün yeni bir makale eklediyseniz beklemek zorunda değilsiniz: **Actions → Sync ORCID Publications → Run workflow → Run workflow** düğmesine tıkladığınızda yeni yayınınız bir dakika içinde sitenize eklenir.

#### 6. "ORCID senkronizasyonunu tamamen kapatmak (veya otomatik çekilen ORCID yayınlarını kaldırmak) istersem ne yapmalıyım?"
1. **`_data/person.yml`** dosyasını açın ve `orcid` alanını boş çift tırnak yapın:
   ```yaml
   socials:
     orcid: ""
   ```
2. **Commit changes** düğmesine tıklayın.
3. Sistem otomatik çalışarak yalnızca `scraped_by: "orcid"` etiketli dosyaları temizler; sizin elle oluşturduğunuz yayınlara kesinlikle dokunmaz!

---

## İsteğe Bağlı Ek: Bilgisayarınızda Yerel Önizleme (İleri Düzey / İsteğe Bağlı)

> *Sitenizi kurmak, düzenlemek veya yayınlamak için bu bölüme hiçbir zaman ihtiyacınız yoktur. Bu ek yalnızca bilgisayarında Ruby (`>= 3.1`), Bundler, Python 3 ve Git kurulu olan ve değişiklikleri GitHub'a göndermeden önce çevrimdışı test etmek isteyen ileri düzey kullanıcılar için eklenmiştir.*

```bash
git clone https://github.com/<kullanici-adiniz>/<depo-adiniz>.git
cd <depo-adiniz>
bundle install
./serve.sh          # http://localhost:4000 adresinde canlı yerel önizleme başlatır
./serve.sh --build  # Statik site dosyalarını ./_site klasörüne derler
```

- `bundle exec academy-sync` — ORCID yayın senkronizasyonunu yerel bilgisayarda çalıştırır.
- `bundle exec academy-verify --skip-network` — Tüm Markdown künye (front-matter) kartlarını hataya karşı denetler.
