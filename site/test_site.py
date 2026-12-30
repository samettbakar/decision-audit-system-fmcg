"""FMCG sistemi için test ve sürüm kapısı. Bir kontrol kalırsa çıkış kodu 1. Yalnız Python standart kütüphanesi.

  python3 test_site.py                  klasörü sınar; bu Mac'te sonuç dosyalarından yeniden hesaplayıp karşılaştırır
  python3 test_site.py --yayin <klasör> yayımlanacak dosyaları ayrı klasöre koyar ve sınar (GitHub Actions bunu çalıştırır)
  python3 test_site.py --canli <link>   yayındaki sayfayı dışarıdan sınar
"""

import base64
import hashlib
import json
import math
import re
import shutil
import sys
from pathlib import Path

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
SONUC, STANDART = HERE.parent / "veri" / "sonuc", HERE.parent / "veri" / "standart"  # yalnız bu Mac'te var
ADRES = "https://samettbakar.github.io/decision-audit-system-fmcg"
YAYIN = ["index.html", "data.json", "onizleme.png", "ikon.svg", "font/archivo-latin.woff2", "font/archivo-latin-ext.woff2", "font/OFL.txt"]
ANAHTAR = re.compile(rb"AIza[0-9A-Za-z_-]{30,}|nvapi-[0-9A-Za-z_-]{20,}|sk-[0-9A-Za-z_-]{20,}|AKIA[0-9A-Z]{16}|gh[pousr]_[0-9A-Za-z]{30,}|"
                     rb"-----BEGIN [A-Z ]*PRIVATE KEY|(?:API_KEY|SECRET|TOKEN)\s*=\s*['\"]?\w{12,}")
# Sonuç olmayan sayılar: tarih, künye, deneyim, yöntem ölçüsü, 100 kutuluk raf. Bunların dışındaki her sayı data.json'da bulunmak zorunda.
SERBEST = {"100", "2019", "2020", "2026", "10", "35", "28", "1", "95", "90", "67", "8", "617", "626"}
SAYI = re.compile(r"\d+(?:[.,]\d+)*")
sonuclar = []


def yaz(x, tur):
    """(İngilizce, Türkçe) gösterim."""
    if tur == "yuzde":
        s = f"{math.floor(abs(x) * 10 + 1e-9) / 10:.1f}"
        return s + "%", "%" + s.replace(".", ",")
    if tur == "tutar":
        n = math.floor(x) if x > 0 else -round(-x)
        s = ("+" if n > 0 else "\u2212") + f"{abs(n):,}"
        return s, s.replace(",", ".")
    s = f"{math.floor(x + 1e-9):,}"
    return s, s.replace(",", ".")


def ozet(html, etiket):
    return " ".join("'sha256-" + base64.b64encode(hashlib.sha256(g.encode()).digest()).decode() + "'" for g in re.findall(rf"<{etiket}>(.*?)</{etiket}>", html, re.S))


def kural(html):
    """İçerik kuralı: sayfa yalnız kendi yazı tipini ve görselini yükler; hiçbir yere bağlanamaz, form gönderemez."""
    return (f"default-src 'none'; script-src {ozet(html, 'script')}; style-src {ozet(html, 'style')}; font-src 'self'; img-src 'self'; "
            "connect-src 'none'; base-uri 'none'; form-action 'none'")


def kontrol(ad, gecti, ek=""):
    sonuclar.append(bool(gecti))
    print(f"  {'GEÇTİ' if gecti else 'KALDI'}  {ad}{' | ' + str(ek) if ek != '' else ''}")


def duz(x):
    return re.sub(r"[+%\u2212\s]", "", x)


def metinler(html):
    """Sayfadaki bütün yazılar: İngilizce gövde ve sözlük, Türkçe sözlük."""
    betik = re.findall(r"<script>(.*?)</script>", html, re.S)[0]
    govde = re.sub(r"<(script|style)[^>]*>.*?</\1>", " ", html, flags=re.S)
    bas = " ".join(re.findall(r'(?:content|aria-label)="([^"]*[a-z ]{8,}[^"]*)"', re.sub(r'<meta (?:http-equiv|name="viewport")[^>]*>', "", govde)))
    en = re.sub(r"<[^>]+>", " ", govde) + " " + bas
    sozluk = betik[:betik.index("const $ = s")]
    en_s, tr_s = sozluk[sozluk.index("\n en:{"):sozluk.index("\n tr:{")], sozluk[sozluk.index("\n tr:{"):]
    tirnak = lambda b: " ".join(re.findall(r'"((?:[^"\\]|\\.)*)"', b))
    return {"en": en + " " + tirnak(en_s), "tr": tirnak(sozluk[:sozluk.index("const S = {")]) + " " + tirnak(tr_s)}


def sayilar(html, veri):
    print("1. Sayfadaki her sayı kaynağıyla aynı mı")
    r, n = veri["rakamlar"], veri["nedenler"]
    for dil, metin in metinler(html).items():
        izinli = {duz(x["goster"][dil]) for x in r.values()} | {str(x["buyuk"]) for x in n if "buyuk" in x} | SERBEST
        metin = re.sub(r"doi\.org/\S+|https?://\S+|67\(8\)", " ", metin)
        bulunan = {m.rstrip(".,") for m in SAYI.findall(metin)}
        kontrol(f"kaynaksız sayı yok ({dil})", not bulunan - izinli, sorted(bulunan - izinli) or f"{len(bulunan)} farklı sayı arandı")
    for ad, yazi in {"başlık sonucu": ["67.1% of the extra units still had not been needed", "%67,1'ine hâlâ ihtiyaç duyulmamıştı"],
                     "kâr artışı": ["3.4% less stock, profit intact", "%3,4 daha az stok, kâr yerinde", "stock fell by 69,836 in local currency and profit rose by 1,924", "69.836 azaldı, kâr 1.924 arttı", "+0.2% or \u22120.1%", "+%0,2 ya da \u2212%0,1", "518 of 28,030 orders across 5,317", "5.317 üründe 28.030 siparişin 518'ini"],
                     "kâr artışının koşulu": ["10.7% lower, the change is \u22122,539 (\u22125,413 to \u2212183)", "%10,7 düşürüyorsa fark \u22122.539 olur (\u22125.413 ile \u2212183 arası)"],
                     "simüle ve çıkarım etiketi": ["Simulated on real sales", "simüle edildi", "Inferred. The data holds no written reasons", "Çıkarım. Veride yazılı neden yok"],
                     "gecikme ve boş kayıt": ["13,166 of 64,276", "12,820 of 77,096", "64.276 teslimatın 13.166'sı", "77.096 siparişin 12.820'sinde"],
                     "veri kaynağı": ["Zhao", "Naval Research Logistics", "10.1002/nav.21957"]}.items():
        eksik = [y for y in yazi if y not in html]
        kontrol(ad, not eksik, eksik or "")
    yanlis = [k for k, x in r.items() if tuple(x["goster"].values()) != yaz(x["deger"], x["birim"])]
    kontrol("gösterim ham değerden üretiliyor", not yanlis, yanlis or f"{len(r)} sayı")
    buyuk = [k for k, x in r.items() if x["deger"] > 0 and float(duz(x["goster"]["en"]).replace(",", "")) > x["deger"] + 1e-6]
    kontrol("yukarı yuvarlanan sayı yok", not buyuk, buyuk or "")
    top = lambda k: sum(x[k] for x in n)
    kontrol("neden tablosu toplamları tutuyor", (top("artis"), top("olculen"), top("kazanan"), top("kazanan_gercek")) == tuple(int(r[k]["deger"]) for k in ("artis", "olculen", "kazanan", "kazanan_gercek")),
            f"{top('artis')} / {top('olculen')} / {top('kazanan')} / {top('kazanan_gercek')}")
    e = veri["egri"]
    kontrol("28 günlük raf: 28 değer, hiç artmıyor, sonu %67,1", len(e) == 28 and all(a >= b for a, b in zip(e, e[1:])) and e[-1] == 67.1 and all(a <= b for a, b in zip(e, veri["egri_ham"])))
    kontrol("her sayının ölçüsü, türü ve dosyası yazılı", all(x["olcu"]["en"] and x["olcu"]["tr"] and x["dosya"] and x["tur"] in ("real", "calculated", "simulated", "assumed") for x in r.values()))
    gomulu = json.loads(re.search(r'id="veri">(.*?)</script>', html, re.S).group(1))
    kontrol("sayfanın içindeki veri data.json ile birebir aynı", gomulu == veri)
    yasak = [y for y in ("184", "7,275", "55 of 56", "310") if re.search(rf"(?<![\d.,]){re.escape(y)}(?![\d.,]*\d)", " ".join(metinler(html).values()))]
    kontrol("perakende sonucu karışmamış", not yasak, yasak or "")


def kaynak(veri):
    if not SONUC.exists():
        return
    print("2. Sonuç dosyalarından yeniden hesap")
    sys.path.insert(0, str(HERE))
    try:
        import veri_hazirla as vh
        yeni = json.loads(json.dumps(vh.hesapla(), ensure_ascii=False))
    except ImportError as e:
        return kontrol("yeniden hesap yapılabildi", False, f"eksik paket: {e.name}")
    fark = [k for k in veri["rakamlar"] if veri["rakamlar"][k] != yeni["rakamlar"].get(k)]
    kontrol("data.json sonuç dosyalarıyla birebir aynı", yeni == veri, fark or f"{len(yeni['rakamlar'])} sayı, {len(yeni['nedenler'])} neden, 28 gün")


def salt_okunur(html):
    print("3. Sayfa salt okunur mu")
    kontrol("form, dış istek, depolama yok", not re.search(r"<form|<iframe|fetch\(|XMLHttpRequest|sendBeacon|WebSocket|EventSource|localStorage|indexedDB|document\.cookie|eval\(|innerHTML", html))
    csp = re.search(r'Content-Security-Policy" content="([^"]*)"', html).group(1)
    kontrol("içerik kuralı geçerli ve bağlantı kapalı", csp == kural(html) and "default-src 'none'" in csp and "connect-src 'none'" in csp and "form-action 'none'" in csp)
    kontrol("dışarıdan dosya yüklenmiyor", not re.search(r'(?:src|srcset)="https?:|url\(https?:|@import|<link[^>]+stylesheet', html))
    kontrol("canlı AI çağrısı yok", not re.search(r"googleapis|openai|anthropic|generativelanguage|gemini", html, re.I))
    kontrol("LinkedIn görseli tam adresle", f'property="og:image" content="{ADRES}/onizleme.png"' in html)


def icerik(dosyalar):
    print("4. Anahtar, ham veri, kişisel bilgi var mı")
    b = [ad for ad, x in dosyalar.items() if ANAHTAR.search(x)]
    kontrol("anahtar yok", not b, b or f"{len(dosyalar)} dosya tarandı")
    kontrol("yalnız izin verilen dosyalar", set(dosyalar) == set(YAYIN), sorted(set(dosyalar) ^ set(YAYIN)) or "")
    metin = (dosyalar["index.html"] + dosyalar["data.json"]).decode()
    kontrol("e-posta, telefon, bilgisayar yolu yok", not re.search(r"[\w.+-]+@[\w-]+\.\w{2,}|/Users/|/home/|\+90[ \d]{9,}", metin))
    w = int.from_bytes(dosyalar["onizleme.png"][16:20], "big"), int.from_bytes(dosyalar["onizleme.png"][20:24], "big")
    kontrol("önizleme görseli 1200 × 630", w == (1200, 630), w)
    parca = {dosyalar["onizleme.png"][m.start():m.end()] for m in re.finditer(rb"iTXt|tEXt|zTXt|eXIf|caBX", dosyalar["onizleme.png"])}
    kontrol("görsellerde gömülü ek bilgi yok", not parca and b"<metadata" not in dosyalar["ikon.svg"], sorted(parca) or "")
    if STANDART.exists():
        try:
            import duckdb
        except ImportError:
            return kontrol("ürün ve marka kodu araması yapılabildi", False, "duckdb yok")
        kod = {str(x) for k in ("urun", "marka") for x, in duckdb.sql(f"select distinct {k} from '{STANDART}/urun.parquet' where {k} is not null").fetchall()}
        kod = {k for k in kod if len(k) >= 5}
        sizan = kod & set(re.findall(r"[\w-]{5,}", metin))
        kontrol("ürün ya da marka kodu yok", not sizan, sorted(sizan)[:5] or f"{len(kod):,} kod arandı")


def canli(link):
    import urllib.error
    import urllib.request
    link = link.rstrip("/")

    def ac(yol, metot="GET"):
        try:
            with urllib.request.urlopen(urllib.request.Request(link + yol, method=metot, data=b"{}" if metot != "GET" else None), timeout=30) as y:
                return y.status, y.read()
        except urllib.error.HTTPError as e:
            return e.code, b""
    dosyalar = {ad: ac("/" + ad)[1] for ad in YAYIN}
    html, veri = ac("/")[1].decode(), json.loads(dosyalar["data.json"])
    sayilar(html, veri)
    salt_okunur(html)
    icerik(dosyalar)
    print("5. Canlı sayfa")
    ayni = [ad for ad in YAYIN if dosyalar[ad] != (HERE / ad).read_bytes()]
    kontrol("yayındaki dosyalar bu klasördekiyle birebir aynı", not ayni, ayni or f"{len(YAYIN)} dosya")
    yazma = {m: ac("/data.json", m)[0] for m in ("POST", "PUT", "DELETE")}
    kontrol("yazma denemeleri reddedildi", all(400 <= k < 500 for k in yazma.values()), yazma)


def main():
    if len(sys.argv) == 3 and sys.argv[1] == "--canli":
        canli(sys.argv[2])
    else:
        html, veri = (HERE / "index.html").read_text(encoding="utf-8"), json.loads((HERE / "data.json").read_text(encoding="utf-8"))
        sayilar(html, veri)
        kaynak(veri)
        salt_okunur(html)
        icerik({ad: (HERE / ad).read_bytes() for ad in YAYIN})
        if len(sys.argv) == 3 and sys.argv[1] == "--yayin" and all(sonuclar):
            for ad in YAYIN:
                (Path(sys.argv[2]) / ad).parent.mkdir(parents=True, exist_ok=True)
                shutil.copyfile(HERE / ad, Path(sys.argv[2]) / ad)
    print(f"Sonuç: {sum(sonuclar)}/{len(sonuclar)} geçti")
    return 0 if all(sonuclar) else 1


if __name__ == "__main__":
    sys.exit(main())
