# SPDX-License-Identifier: GPL-3.0-only
"""Independent project registers. A leading # denotes a nonnegative decimal."""
import json
from decimal import Decimal, localcontext

from calculation_registry import decimal_text

TEMPLATES = {}


def group(title, definitions):
    for key, name, fields in definitions:
        columns = []
        for field in fields.split("|"):
            columns.append({"label": field.lstrip("#"), "numeric": field.startswith("#")})
        TEMPLATES[key] = dict(group=title, name=name, columns=columns)


group("Proje yönetimi", [
    ("profile", "Proje kartı", "Parametre|Değer|Birim|Geçerlilik|Açıklama"),
    ("staff", "Teknik kadro", "Görev|Ekip|Başlangıç|Bitiş|#Kişi"),
    ("design", "Proje ve onay takibi", "Disiplin|Kesim|Revizyon|Teslim|Durum|Hedef tarih"),
    ("changes", "Revizyon günlüğü", "Kayıt|Tarih|Önceki sürüm|Yeni sürüm|Gerekçe|Durum"),
    ("plan", "İş programı", "Faaliyet|Kesim|Başlangıç|Bitiş|Birim|#Hedef|#Gerçekleşen"),
    ("completion", "İkmal işleri", "Poz|Kesim|Dönem|Birim|#Öngörülen|#Tamamlanan|#Kalan"),
])
group("Hakediş ve bütçe", [
    ("payments", "Hakediş icmali", "Belge no|Dönem|#İmalat|#Fiyat farkı artışı|#Kesinti|#Ödenecek"),
    ("offer", "Birim fiyat teklif cetveli", "Poz|İmalat|Birim|#Miktar|#Teklif fiyatı|#Tutar"),
    ("alternatives", "Alternatif maliyetler", "Alternatif|Kesim|Poz|Birim|#Miktar|#Fiyat|#Tutar"),
    ("proposal", "Yeni fiyat takip defteri", "Poz|Analiz no|Tarih|Birim|#Önerilen fiyat|Durum"),
    ("quotes", "Tedarik teklifleri", "Malzeme|Tedarikçi kodu|Tarih|Birim|#Miktar|#Birim fiyat|#Nakliye"),
])
group("Şantiye ve tedarik", [
    ("fuel", "Yakıt faturaları", "Belge no|Tarih|Ekipman|#Litre|#Fiyat / L|#Tutar"),
    ("plant", "Üretim tesisi maliyetleri", "Tesis|Dönem|Gider|Birim|#Üretim|#Maliyet"),
    ("camp", "Kamp ve yemek giderleri", "Dönem|Bölüm|Gider|#Kişi gün|#Tutar"),
    ("purchase", "Malzeme alımları", "Malzeme|Dönem|Depo|Birim|#Miktar|#Fiyat|#Tutar"),
    ("mix", "Beton ve agrega girdileri", "Karışım|Bileşen|Birim|#Dozaj|#Birim fiyat|#Tutar"),
    ("steel", "Donatı stok hareketleri", "Dönem|Depo|Çap / sınıf|#Giriş kg|#Çıkış kg|#Sayım kg"),
    ("paving", "Kaplama elemanları", "Kesim|Tip|Birim|#Teslim|#Döşenen|#Maliyet"),
])
group("Güzergâh ve lojistik", [
    ("route", "Hat envanteri", "Kesim|Başlangıç km|Bitiş km|Özellik|Yön|Durum"),
    ("variant", "Güzergâh seçenekleri", "Seçenek|Başlangıç km|Bitiş km|#Uzunluk m|Karar"),
    ("section", "Tip kesitler", "Tip|Kesim|#Platform m|#Şerit m|#Banket m|Not"),
    ("facilities", "Tesis konumları", "Tesis|Tür|Bağlantı km|Yön|#Servis yolu m"),
    ("haul", "Nakliye planı", "Malzeme|Çıkış|Varış|#Mesafe km|#Kütle t|#Bedel"),
])
group("Yapılar ve drenaj", [
    (key, name, "Yapı no|Kesim|Konum km|Tip|#Uzunluk m|#Genişlik m|#Yükseklik m|Durum")
    for key, name in [("bridge", "Köprü ve üst geçit"), ("culvert", "Menfez ve alt geçit"),
                      ("wall", "İstinat ve iksa"), ("masonry", "Taş duvar"),
                      ("channel", "Açık kanal"), ("tunnel", "Tünel")]
] + [
    ("structures", "Yapı metraj icmali", "Yapı no|Grup|Poz|Birim|#Proje|#Uygulama|Dönem"),
    ("reinforced", "Donatılı zemin", "Yapı no|Aşama|Kesim|#Cephe m²|#Dolgu m³|#Donatı m²"),
    ("pile", "Kazık imalatları", "Kazık no|Tür|Konum km|#Çap mm|#Boy m|Tarih"),
])
group("Zemin ve toprak işleri", [
    ("bore", "Sondaj kayıtları", "Kuyu no|Konum km|Taraf|#Derinlik m|Zemin|Tarih"),
    ("pit", "Araştırma çukurları", "Çukur no|Konum km|#Derinlik m|Numune|Gözlem"),
    ("cut", "Yarma ve dolgu kesimleri", "Kesim|Başlangıç km|Bitiş km|Tür|#Yükseklik m|Kritik durum"),
    ("volumes", "Enkesit kübajları", "Kesim|İstasyon km|#Aralık m|#Yarma m²|#Dolgu m²|#Yarma m³|#Dolgu m³"),
    ("strip", "Sıyırma ve kaya dolgusu", "Kesim|Başlangıç km|Bitiş km|#Sıyırma m³|#Kaya m³"),
    ("layers", "Üstyapı tabakaları", "Kesim|Tabaka|Başlangıç km|Bitiş km|#Kalınlık cm|#Alan m²|#Hacim m³"),
    ("summary", "Kübaj icmali", "Kesim|Revizyon|Malzeme|#Proje m³|#Gerçekleşen m³"),
])


def columns(key):
    if key not in TEMPLATES:
        raise ValueError("Unknown register")
    return TEMPLATES[key]["columns"]


def listing(w, project, key):
    fields = columns(key)
    rows = [dict(id=r["id"], revision=r["revision"], values=json.loads(r["payload"]))
            for r in w.db.execute("""SELECT id,revision,payload FROM register_entries
                WHERE project_id=? AND template=? ORDER BY id""", (project, key))]
    totals = {}
    with localcontext() as ctx:
        ctx.prec = 50
        for index, field in enumerate(fields):
            if key != "summary" and field["numeric"] and field["label"].endswith((" m³", " kg", "Tutar", "Litre", "Ödenecek")):
                values = [Decimal(r["values"][index]) for r in rows if r["values"][index]]
                if values:
                    totals[field["label"]] = format(sum(values), "f")
    return dict(rows=rows, totals=totals)


def save(w, project, key, values, entry=None, revision=None):
    fields = columns(key)
    if len(values) != len(fields) or not values[0].strip():
        raise ValueError("İlk alan zorunludur. Sütunları kontrol edin.")
    if (entry is None) != (revision is None) or any(len(v) > 500 for v in values):
        raise ValueError("Invalid revision or field length")
    cleaned = []
    for field, raw in zip(fields, values):
        value = raw.strip()
        if field["numeric"] and value:
            value = decimal_text(value.replace(",", "."))
        cleaned.append(value)
    payload = json.dumps(cleaned, ensure_ascii=False)
    with w.db:
        w.db.execute("BEGIN IMMEDIATE")
        if entry is None:
            entry = w._insert("INSERT INTO register_entries(project_id,template,payload) VALUES(?,?,?)",
                              (project, key, payload))
            version = 1
        else:
            cursor = w.db.execute("""UPDATE register_entries SET payload=?,revision=revision+1,
                updated_at=CURRENT_TIMESTAMP WHERE project_id=? AND template=? AND id=? AND revision=?""",
                                  (payload, project, key, entry, revision))
            if cursor.rowcount != 1:
                raise ValueError("Kayıt değişmiş veya bulunamadı. Güncel kaydı kontrol edin.")
            version = revision + 1
        w._audit(project, "register", entry, "save", dict(template=key, revision=version, values=cleaned))
        return dict(id=entry, revision=version)
