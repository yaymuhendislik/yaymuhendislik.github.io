import sys
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.comments import Comment
from openpyxl.utils import get_column_letter as L
from openpyxl.worksheet.datavalidation import DataValidation
from openpyxl.formatting.rule import FormulaRule

OUT = sys.argv[1]
F = "Arial"
BLUE = Font(name=F, color="0000FF")
BLK = Font(name=F)
BOLD = Font(name=F, bold=True)
GRN = Font(name=F, color="008000")
H1 = Font(name=F, bold=True, size=14)
HDR = Font(name=F, bold=True, color="FFFFFF")
HFILL = PatternFill("solid", fgColor="1F4E78")
YEL = PatternFill("solid", fgColor="FFFF00")
GRY = PatternFill("solid", fgColor="F2F2F2")
RED = PatternFill("solid", fgColor="F8CBAD")
thin = Side(style="thin", color="BFBFBF")
BOX = Border(left=thin, right=thin, top=thin, bottom=thin)
TL = '#,##0.00 "TL";-#,##0.00 "TL";"-"'
QTY = '#,##0.000;-#,##0.000;"-"'
PCT = '0.0%;-0.0%;"-"'
NHAK = 12          # hakediş sütunu
NPOZ = 40          # poz satırı
NMET = 400         # metraj satırı

wb = Workbook()

def hdr(ws, row, titles, widths=None):
    for i, t in enumerate(titles, 1):
        c = ws.cell(row=row, column=i, value=t)
        c.font = HDR; c.fill = HFILL; c.border = BOX
        c.alignment = Alignment(wrap_text=True, vertical="center", horizontal="center")
    if widths:
        for i, w in enumerate(widths, 1):
            ws.column_dimensions[L(i)].width = w

def inp(c, v, fmt=None, note=None):
    c.value = v; c.font = BLUE; c.fill = YEL; c.border = BOX
    if fmt: c.number_format = fmt
    if note: c.comment = Comment(note, "YAY")

def f(c, v, fmt=None, font=BLK):
    c.value = v; c.font = font; c.border = BOX
    if fmt: c.number_format = fmt

# ---------------------------------------------------------------- Oku Beni
ws = wb.active; ws.title = "Oku Beni"
ws.column_dimensions["A"].width = 110
lines = [
    ("HAKEDİŞ ŞABLONU — Birim fiyatlı kamu yapım işi (YAY Mühendislik)", H1),
    ("ÖRNEK VERİDİR: İş adı, pozlar, birim fiyatlar, miktarlar ve endeks sayıları uydurmadır. Gerçek işte hepsi sözleşmeden, ataşmandan ve TÜİK/EPDK'dan alınır.", Font(name=F, bold=True, color="C00000")),
    ("", BLK),
    ("Renkler: SARI zemin + MAVİ yazı = elle girilen hücre. Siyah = formül (dokunma). Yeşil = başka sayfadan çekilen değer.", BOLD),
    ("", BLK),
    ("AKIŞ (her ay sadece 1. ve 2. adım yapılır):", BOLD),
    ("1) Parametreler!C4 'Hazırlanan hakediş no' değerini bir artır (ör. 3 → 4).", BLK),
    ("2) Metraj sayfasına bu ay yapılan imalatın ölçülerini yeni satırlar olarak ekle (Hakediş No sütununa bu ayın numarası). Eski satırlara dokunma.", BLK),
    ("   Fiyat farkı uygulanan işte: Fiyat Farkı sayfasında bu hakedişin satırına uygulama ayının güncel endekslerini gir.", BLK),
    ("3) Gerisi kendiliğinden akar: Metraj (ataşman) → Yeşil Defter (poz bazında miktarlar) → Yapılan İşler (tutarlar) → Fiyat Farkı → Hakediş Raporu (icmal + kesintiler + net ödeme).", BLK),
    ("", BLK),
    ("SAYFALAR:", BOLD),
    ("Parametreler — iş bilgisi, oranlar, fiyat farkı katsayıları, temel endeksler.", BLK),
    ("Pozlar — sözleşmeye ekli birim fiyat teklif cetveli (poz no, tanım, birim, sözleşme miktarı, birim fiyat).", BLK),
    ("Metraj — ölçü satırları (ataşman karşılığı). Miktar = Benzer × En × Boy × Yükseklik/Birim ağırlık; boş bırakılan çarpan hesaba girmez. Düşülecek kısım için Benzer'i eksi yaz.", BLK),
    ("Yeşil Defter — her pozun hakediş hakediş miktarları, kümülatif, önceki ve bu ayki miktarı. Sözleşme miktarı aşılırsa kırmızı yanar (iş artışı kontrolü).", BLK),
    ("Yapılan İşler — kümülatif / önceki / bu ay tutarları (sözleşme birim fiyatlarıyla).", BLK),
    ("Fiyat Farkı — F = An × B × (Pn − 1); avans mahsubu An'den düşülür (Pn<1 ise düşülmez).", BLK),
    ("Hakediş Raporu — yapılan iş + fiyat farkı, önceki hakediş, KDV, kesintiler, net ödenecek tutar.", BLK),
    ("Götürü Bedel — ayrı örnek: anahtar teslim götürü bedel işte hakediş metrajla değil, iş gruplarının ilerleme yüzdeleriyle hesaplanır.", BLK),
    ("", BLK),
    ("DAYANAK (KİK'in güncel mevzuat paketinden okundu, 30.07.2025 RG 32971 değişiklikleri işlenmiş metin):", BOLD),
    ("• Yapım İşleri Genel Şartnamesi md. 28 (ataşman/röleve defterleri, 10 gün itiraz), md. 39 (hakediş: ayın ilk 5 iş günü; KDV eklenir, kesintiler düşülür; 30 gün onay + 30 gün tahakkuk + 15 gün ödeme), md. 40 (kesin hesap).", BLK),
    ("• Yapım İşleri Tip Sözleşmesi md. 10.2.1 (fiyat farkının %6'sı ek kesin teminat, hakedişten kesilebilir), dipnot 33 / md. 30 (her hakedişte yapılan işin %3'ü kesin hesap / geçici kabul noksanı teminatı, Pn ile güncellenir).", BLK),
    ("• Yapım İşlerinde Uygulanacak Fiyat Farkına İlişkin Esaslar md. 5–6 (formül, B=0,90, avans mahsubu, endeksler).", BLK),
    ("", BLK),
    ("TEYİT EDİLMEDİ: Gelir vergisi stopajı, damga vergisi ve KDV tevkifatı oranları bu şablonda varsayılan değerdir; resmi kaynaktan doğrulanmadı. Her işte idarenin muhasebesine veya mali müşavire sor, Parametreler'de düzelt.", Font(name=F, bold=True, color="C00000")),
    ("Bu şablon hesap yardımcısıdır; resmi hakediş, idarenin kabul ettiği formatta ve kontrol teşkilatının imzasıyla düzenlenir.", BLK),
]
for i, (t, fnt) in enumerate(lines, 1):
    c = ws.cell(row=i, column=1, value=t); c.font = fnt
    c.alignment = Alignment(wrap_text=True, vertical="top")

# ---------------------------------------------------------------- Parametreler
P = wb.create_sheet("Parametreler")
P.column_dimensions["A"].width = 4; P.column_dimensions["B"].width = 52
P.column_dimensions["C"].width = 22; P.column_dimensions["D"].width = 70
P["B1"] = "PARAMETRELER"; P["B1"].font = H1
rows = [
    # key, label, value, fmt, note
    ("isadi", "İşin adı", "ÖRNEK — X İlçesi 16 Derslikli Okul, Alüminyum ve Mekanik İşleri", None, "Örnek."),
    ("idare", "İdare", "ÖRNEK İdare", None, None),
    ("hakno", "Hazırlanan hakediş no", 3, "0", "Her ay 1 artır. 1–12 arası."),
    ("ihale", "İhale tarihi", "2025-10-15", None, "Temel endeks ayı = ihale tarihinin ayı (FF Esasları md.4-ı)."),
    ("kdv", "KDV oranı", 0.20, PCT, "Yapım işinde genel oran; işin özelliğine göre teyit et."),
    ("tevk", "KDV tevkifat oranı (yapım işleri)", 0.4, PCT, "VARSAYIM — 4/10 olarak biliniyor, DOĞRULANMADI. İdare muhasebesine sor."),
    ("stopaj", "Gelir/kurumlar vergisi stopajı (yıllara sari inşaat)", 0.05, PCT, "VARSAYIM — DOĞRULANMADI. Oran Cumhurbaşkanı Kararıyla değişebiliyor; güncelini mali müşavire sor."),
    ("damga", "Damga vergisi oranı", 0.00948, '0.000%', "VARSAYIM (binde 9,48) — DOĞRULANMADI."),
    ("kesin", "Kesin hesap / geçici kabul noksanı kesintisi", 0.03, PCT, "Tip Sözleşme dipnot 33 (md. 30): yapılan iş tutarının %3'ü; teminat mektubu verilirse kesilmez."),
    ("mektup", "%3 için teminat mektubu verildi mi? (1=evet, 0=hayır)", 0, "0", "1 ise %3 nakden kesilmez."),
    ("ff", "Fiyat farkı uygulanıyor mu? (1=evet, 0=hayır)", 1, "0", "Sözleşmesi 365 günü aşan işte zorunlu (FF Esasları md.6/1)."),
    ("B", "B sabit katsayısı", 0.90, "0.00", "FF Esasları md.5/2-c: B = 0,90."),
    ("ekt", "Ek kesin teminat oranı (fiyat farkı üzerinden)", 0.06, PCT, "Tip Sözleşme md.10.2.1."),
    ("ektkes", "Ek kesin teminat hakedişten kesilsin mi? (1/0)", 1, "0", "Mektupla verilirse 0 yap."),
    ("avans", "Verilen avans tutarı", 0, TL, "Sözleşme md.13'e bakılır. Yoksa 0."),
    ("avoran", "Avans mahsup oranı (hakediş tutarına göre)", 0, PCT, "Sözleşme / idari şartnamedeki mahsup esasına göre gir."),
]
NAMES = {}
r = 3
for key, lab, val, fmt, note in rows:
    P.cell(row=r, column=2, value=lab).font = BLK
    inp(P.cell(row=r, column=3), val, fmt, note)
    if note: P.cell(row=r, column=4, value=note).font = Font(name=F, italic=True, color="595959")
    NAMES[key] = f"Parametreler!$C${r}"
    r += 1
dv = DataValidation(type="whole", operator="between", formula1="1", formula2=str(NHAK))
P.add_data_validation(dv); dv.add(NAMES["hakno"].split("!")[1].replace("$", ""))

r += 1
P.cell(row=r, column=2, value="FİYAT FARKI KATSAYILARI VE TEMEL ENDEKSLER").font = BOLD; r += 1
for i, t in enumerate(["", "Girdi", "Katsayı (ihale dokümanından)", "Temel endeks (o) — ihale ayı"], 1):
    c = P.cell(row=r, column=i, value=t if t else None)
    if t: c.font = HDR; c.fill = HFILL
P.column_dimensions["D"].width = 70
r += 1
FFK = [
    ("a", "İşçilik (TÜFE Genel)", 0.30, 3100.00),
    ("b1", "Metalik olmayan mineral ürünler (ÜFE 23...)", 0.10, 4200.00),
    ("b2", "Demir-çelik / ana metaller (ÜFE 24...) — alüminyum burada", 0.30, 3900.00),
    ("b3", "Akaryakıt (EPDK satış fiyatı, TL/lt)", 0.05, 52.40),
    ("b4", "Diğer katı/sıvı yakıtlar (ÜFE 19...)", 0.00, 3500.00),
    ("b5", "Ağaç ve mantar ürünleri (ÜFE 16...)", 0.00, 3300.00),
    ("b6", "Diğer malzemeler (ihale dokümanındaki endeks)", 0.20, 3600.00),
    ("c", "Makine-ekipman amortismanı (ÜFE 28...)", 0.05, 3400.00),
]
FFROW0 = r
for k, lab, kat, end in FFK:
    P.cell(row=r, column=1, value=k).font = BOLD
    P.cell(row=r, column=2, value=lab).font = BLK
    inp(P.cell(row=r, column=3), kat, "0.000", "ÖRNEK katsayı. Gerçekte idari şartnameden alınır; sözleşme süresince değişmez (md.5/3).")
    inp(P.cell(row=r, column=4), end, "#,##0.00", "ÖRNEK endeks. TÜİK/EPDK'dan ihale ayının değeri.")
    r += 1
FFROW1 = r - 1
P.cell(row=r, column=2, value="Katsayılar toplamı (1,000 olmalı)").font = BOLD
f(P.cell(row=r, column=3), f"=SUM(C{FFROW0}:C{FFROW1})", "0.000")
P.cell(row=r, column=4, value=f'=IF(ROUND(C{r},6)=1,"Tamam","HATA: toplam 1 değil")').font = BOLD
KATSUM = r

# ---------------------------------------------------------------- Pozlar
PZ = wb.create_sheet("Pozlar")
hdr(PZ, 1, ["Sıra", "Poz No", "İş kaleminin tanımı", "Birim", "Sözleşme miktarı", "Birim fiyat (TL)", "Sözleşme tutarı (TL)"],
    [6, 14, 60, 8, 16, 16, 20])
pozlar = [
    ("ÖRN.ALU-01", "Isı yalıtımlı alüminyum doğrama (pencere-kapı), montaj dahil", "kg", 6500, 480.00),
    ("ÖRN.ALU-02", "Isıcam ünitesi 4+16+4 mm, takılması", "m²", 820, 1650.00),
    ("ÖRN.ALU-03", "Alüminyum kompozit panel cephe kaplaması, alt konstrüksiyon dahil", "m²", 1100, 2300.00),
    ("ÖRN.MEK-01", "PPR-C temiz su borusu Ø25 mm, fittings dahil", "m", 1400, 210.00),
    ("ÖRN.MEK-02", "Siyah çelik kalorifer borusu 1\", boyalı", "m", 1800, 390.00),
    ("ÖRN.MEK-03", "Panel radyatör 600x1000 mm tip 22, montaj dahil", "adet", 160, 5200.00),
    ("ÖRN.MEK-04", "Yangın dolabı (hortum makaralı), montaj dahil", "adet", 18, 14500.00),
]
for i in range(NPOZ):
    rr = i + 2
    f(PZ.cell(row=rr, column=1), f'=IF(B{rr}="","",ROW()-1)', "0")
    if i < len(pozlar):
        p = pozlar[i]
        inp(PZ.cell(row=rr, column=2), p[0]); inp(PZ.cell(row=rr, column=3), p[1]); inp(PZ.cell(row=rr, column=4), p[2])
        inp(PZ.cell(row=rr, column=5), p[3], QTY); inp(PZ.cell(row=rr, column=6), p[4], TL)
    else:
        for cc in range(2, 7):
            inp(PZ.cell(row=rr, column=cc), None, QTY if cc == 5 else (TL if cc == 6 else None))
    f(PZ.cell(row=rr, column=7), f'=IF(B{rr}="","",E{rr}*F{rr})', TL)
TR = NPOZ + 2
PZ.cell(row=TR, column=3, value="SÖZLEŞME BEDELİ (KDV hariç)").font = BOLD
f(PZ.cell(row=TR, column=7), f"=SUM(G2:G{NPOZ+1})", TL, BOLD)
PZ.freeze_panes = "C2"
PZ["B2"].comment = Comment("ÖRNEK pozlardır; gerçek işte sözleşmeye ekli birim fiyat teklif cetveli aynen girilir.", "YAY")

# ---------------------------------------------------------------- Metraj
M = wb.create_sheet("Metraj")
hdr(M, 1, ["Hakediş No", "Poz No", "Poz tanımı", "Mahal / açıklama (ataşman)", "Benzer", "En", "Boy", "Yükseklik / Birim ağırlık", "Miktar", "Birim", "Ataşman / kroki ref."],
    [10, 14, 40, 38, 9, 9, 9, 12, 14, 8, 16])
ornek = [
    (1, "ÖRN.ALU-01", "Zemin kat cephe pencereleri P1", 24, 1.20, 1.50, 11.50, "ATŞ-01 / P1 detay"),
    (1, "ÖRN.ALU-02", "Zemin kat P1 camları", 24, 1.10, 1.40, None, "ATŞ-01"),
    (1, "ÖRN.MEK-01", "Zemin kat ıslak hacimler kolon+branşman", 1, None, 186.5, None, "ATŞ-02 / tesisat rölevesi"),
    (1, "ÖRN.MEK-02", "Kazan dairesi ana dağıtım", 1, None, 142.0, None, "ATŞ-03"),
    (2, "ÖRN.ALU-01", "1. kat cephe pencereleri P1", 24, 1.20, 1.50, 11.50, "ATŞ-04"),
    (2, "ÖRN.ALU-01", "Giriş kapısı K1", 2, 2.40, 2.60, 14.00, "ATŞ-04 / K1 detay"),
    (2, "ÖRN.ALU-02", "1. kat P1 camları", 24, 1.10, 1.40, None, "ATŞ-04"),
    (2, "ÖRN.MEK-02", "Zemin kat radyatör hatları", 1, None, 318.0, None, "ATŞ-05"),
    (2, "ÖRN.MEK-03", "Zemin kat derslikler", 32, None, None, None, "ATŞ-05"),
    (3, "ÖRN.ALU-03", "Kuzey cephe kompozit panel", 1, 28.40, 9.60, None, "ATŞ-06 / cephe rölevesi"),
    (3, "ÖRN.ALU-03", "Kuzey cephe pencere boşlukları (düşülecek)", -24, 1.20, 1.50, None, "ATŞ-06"),
    (3, "ÖRN.MEK-03", "1. kat derslikler", 30, None, None, None, "ATŞ-07"),
    (3, "ÖRN.MEK-04", "Zemin ve 1. kat koridorlar", 6, None, None, None, "ATŞ-07"),
    (3, "ÖRN.MEK-01", "1. kat ıslak hacimler", 1, None, 172.0, None, "ATŞ-07"),
]
for i in range(NMET):
    rr = i + 2
    o = ornek[i] if i < len(ornek) else (None,) * 8
    inp(M.cell(row=rr, column=1), o[0], "0")
    inp(M.cell(row=rr, column=2), o[1])
    f(M.cell(row=rr, column=3), f'=IF(B{rr}="","",IFERROR(INDEX(Pozlar!$C$2:$C${NPOZ+1},MATCH(B{rr},Pozlar!$B$2:$B${NPOZ+1},0)),"POZ YOK!"))', None, GRN)
    inp(M.cell(row=rr, column=4), o[2])
    inp(M.cell(row=rr, column=5), o[3], "#,##0.00")
    inp(M.cell(row=rr, column=6), o[4], "#,##0.00")
    inp(M.cell(row=rr, column=7), o[5], "#,##0.00")
    inp(M.cell(row=rr, column=8), o[6], "#,##0.00")
    f(M.cell(row=rr, column=9), f'=IF(B{rr}="",0,IF(COUNT(E{rr}:H{rr})=0,0,PRODUCT(E{rr}:H{rr})))', QTY)
    f(M.cell(row=rr, column=10), f'=IF(B{rr}="","",IFERROR(INDEX(Pozlar!$D$2:$D${NPOZ+1},MATCH(B{rr},Pozlar!$B$2:$B${NPOZ+1},0)),""))', None, GRN)
    inp(M.cell(row=rr, column=11), o[7])
M["H2"].comment = Comment("Alüminyum doğramada 4. çarpan: profil birim ağırlığı (kg/m²) gibi kullanılabilir. ÖRNEK değer.", "YAY")
M.freeze_panes = "C2"
M.conditional_formatting.add(f"C2:C{NMET+1}", FormulaRule(formula=['C2="POZ YOK!"'], fill=RED))
MR = f"$2:${NMET+1}"
MB = f"Metraj!$B$2:$B${NMET+1}"; MA = f"Metraj!$A$2:$A${NMET+1}"; MI = f"Metraj!$I$2:$I${NMET+1}"

# ---------------------------------------------------------------- Yeşil Defter
Y = wb.create_sheet("Yeşil Defter")
titles = ["Poz No", "Tanım", "Birim", "Sözleşme miktarı"] + [f"Hak. {n}" for n in range(1, NHAK + 1)] + \
         ["Kümülatif (bu hak.)", "Önceki", "Bu ay", "Sözleşmeye oran"]
hdr(Y, 1, titles, [14, 40, 8, 14] + [11] * NHAK + [15, 14, 14, 12])
cK, cO, cB, cR = 5 + NHAK, 6 + NHAK, 7 + NHAK, 8 + NHAK
HN = NAMES["hakno"]
for i in range(NPOZ):
    rr = i + 2
    f(Y.cell(row=rr, column=1), f'=IF(Pozlar!B{rr}="","",Pozlar!B{rr})', None, GRN)
    f(Y.cell(row=rr, column=2), f'=IF(A{rr}="","",Pozlar!C{rr})', None, GRN)
    f(Y.cell(row=rr, column=3), f'=IF(A{rr}="","",Pozlar!D{rr})', None, GRN)
    f(Y.cell(row=rr, column=4), f'=IF(A{rr}="","",Pozlar!E{rr})', QTY, GRN)
    for n in range(1, NHAK + 1):
        f(Y.cell(row=rr, column=4 + n), f'=IF($A{rr}="",0,SUMIFS({MI},{MB},$A{rr},{MA},{n}))', QTY)
    f(Y.cell(row=rr, column=cK), f'=IF($A{rr}="",0,SUMIFS({MI},{MB},$A{rr},{MA},"<="&{HN}))', QTY)
    f(Y.cell(row=rr, column=cO), f'=IF($A{rr}="",0,SUMIFS({MI},{MB},$A{rr},{MA},"<"&{HN}))', QTY)
    f(Y.cell(row=rr, column=cB), f"={L(cK)}{rr}-{L(cO)}{rr}", QTY)
    f(Y.cell(row=rr, column=cR), f'=IF(OR($A{rr}="",N(D{rr})=0),0,{L(cK)}{rr}/D{rr})', PCT)
Y.conditional_formatting.add(f"{L(cR)}2:{L(cR)}{NPOZ+1}", FormulaRule(formula=[f"{L(cR)}2>1"], fill=RED))
Y.freeze_panes = "E2"
Y.cell(row=NPOZ + 3, column=2, value="Kırmızı = sözleşme miktarı aşıldı → iş artışı (YİGŞ md.21) ve idareye yazı gerekir.").font = Font(name=F, italic=True)

# ---------------------------------------------------------------- Yapılan İşler
YI = wb.create_sheet("Yapılan İşler")
hdr(YI, 1, ["Poz No", "Tanım", "Birim", "Birim fiyat", "Kümülatif miktar", "Kümülatif tutar", "Önceki miktar", "Önceki tutar", "Bu ay miktar", "Bu ay tutar"],
    [14, 44, 8, 14, 15, 18, 15, 18, 14, 18])
for i in range(NPOZ):
    rr = i + 2
    f(YI.cell(row=rr, column=1), f"='Yeşil Defter'!A{rr}", None, GRN)
    f(YI.cell(row=rr, column=2), f"='Yeşil Defter'!B{rr}", None, GRN)
    f(YI.cell(row=rr, column=3), f"='Yeşil Defter'!C{rr}", None, GRN)
    f(YI.cell(row=rr, column=4), f'=IF(A{rr}="",0,Pozlar!F{rr})', TL, GRN)
    f(YI.cell(row=rr, column=5), f"='Yeşil Defter'!{L(cK)}{rr}", QTY, GRN)
    f(YI.cell(row=rr, column=6), f"=E{rr}*D{rr}", TL)
    f(YI.cell(row=rr, column=7), f"='Yeşil Defter'!{L(cO)}{rr}", QTY, GRN)
    f(YI.cell(row=rr, column=8), f"=G{rr}*D{rr}", TL)
    f(YI.cell(row=rr, column=9), f"='Yeşil Defter'!{L(cB)}{rr}", QTY, GRN)
    f(YI.cell(row=rr, column=10), f"=I{rr}*D{rr}", TL)
T = NPOZ + 2
YI.cell(row=T, column=2, value="TOPLAM (sözleşme fiyatlarıyla)").font = BOLD
for col in (6, 8, 10):
    f(YI.cell(row=T, column=col), f"=SUM({L(col)}2:{L(col)}{NPOZ+1})", TL, BOLD)
YI.freeze_panes = "C2"

# ---------------------------------------------------------------- Fiyat Farkı
FF = wb.create_sheet("Fiyat Farkı")
FF["A1"] = "FİYAT FARKI — F = An × B × (Pn − 1)   (FF Esasları md.5; avans mahsubu md.6/6)"; FF["A1"].font = H1
FF["A2"] = "Güncel endeksler (n): uygulama ayının TÜİK/EPDK değerleri. Aşağıdakiler ÖRNEK sayılardır."; FF["A2"].font = Font(name=F, italic=True, color="C00000")
ecols = ["İn", "Çn", "Dn", "AYn", "Yn", "Kn", "Gn", "Mn"]
titles = ["Hak. No", "Uygulama ayı", "An brüt (bu ay iş, TL)", "Avans mahsubu (TL)"] + ecols + ["Pn", "An (FF matrahı)", "Fiyat farkı F (TL)"]
hdr(FF, 4, titles, [8, 13, 18, 16] + [10] * 8 + [10, 18, 18])
ornek_end = [
    [3150, 4260, 3950, 53.1, 3520, 3320, 3640, 3430],
    [3215, 4310, 4040, 54.0, 3560, 3350, 3690, 3460],
    [3290, 4350, 4120, 55.2, 3600, 3370, 3750, 3500],
]
ycol = {n: L(4 + n) for n in range(1, NHAK + 1)}
for n in range(1, NHAK + 1):
    rr = 4 + n
    f(FF.cell(row=rr, column=1), n, "0")
    inp(FF.cell(row=rr, column=2), ["2025-11", "2025-12", "2026-01"][n - 1] if n <= 3 else None)
    # An brüt: bu hakedişte yapılan miktar × sözleşme birim fiyatı
    f(FF.cell(row=rr, column=3), f"=SUMPRODUCT('Yeşil Defter'!{ycol[n]}2:{ycol[n]}{NPOZ+1},Pozlar!$F$2:$F${NPOZ+1})", TL)
    # avans mahsubu: min(oran × An, kalan avans)
    prev = f"SUM($D$4:D{rr-1})" if n > 1 else "0"
    f(FF.cell(row=rr, column=4), f"=MAX(0,MIN(C{rr}*{NAMES['avoran']},{NAMES['avans']}-{prev}))", TL)
    for j in range(8):
        inp(FF.cell(row=rr, column=5 + j), ornek_end[n - 1][j] if n <= 3 else None, "#,##0.00")
    # Pn
    terms = []
    for j in range(8):
        terms.append(f"Parametreler!$C${FFROW0+j}*{L(5+j)}{rr}/Parametreler!$D${FFROW0+j}")
    f(FF.cell(row=rr, column=13), f"=IF(COUNT(E{rr}:L{rr})<8,1,{'+'.join(terms)})", "0.00000")
    f(FF.cell(row=rr, column=14), f"=IF(M{rr}<1,C{rr},C{rr}-D{rr})", TL)
    f(FF.cell(row=rr, column=15), f"=IF({NAMES['ff']}=1,ROUND(N{rr}*{NAMES['B']}*(M{rr}-1),2),0)", TL)
FT = 5 + NHAK
FF.cell(row=FT, column=2, value="TOPLAM").font = BOLD
for col in (3, 4, 15):
    f(FF.cell(row=FT, column=col), f"=SUM({L(col)}5:{L(col)}{FT-1})", TL, BOLD)
FF.cell(row=FT + 2, column=1, value="Not: Endeksin 8'i de girilmeden Pn = 1 kabul edilir (fiyat farkı 0). Endeksler belli olmadan hakediş düzenlenirse FF sonra ayrıca hesaplanır (md.6/2). İş programına yüklenici kusuruyla uyulmayan aylarda düşük endeks kuralı (md.7/2) bu şablonda otomatik değildir.").font = Font(name=F, italic=True)
FF.freeze_panes = "C5"

# ---------------------------------------------------------------- Hakediş Raporu
R = wb.create_sheet("Hakediş Raporu")
R.column_dimensions["A"].width = 6; R.column_dimensions["B"].width = 62; R.column_dimensions["C"].width = 22; R.column_dimensions["D"].width = 60
R["B1"] = "HAKEDİŞ RAPORU (İCMAL) — ÖRNEK"; R["B1"].font = H1
R["B2"] = f'="İş: "&{NAMES["isadi"]}'; R["B2"].font = BOLD
R["B3"] = f'="Hakediş No: "&{HN}&"   —   İdare: "&{NAMES["idare"]}'; R["B3"].font = BOLD
FFrng_n = f"'Fiyat Farkı'!$A$5:$A${4+NHAK}"
def ffcol(c): return f"'Fiyat Farkı'!${c}$5:${c}${4+NHAK}"
items = [
    ("A", "Sözleşme fiyatlarıyla yapılan iş (kümülatif)", f"='Yapılan İşler'!F{T}", "Yapılan İşler toplamı"),
    ("B", "Fiyat farkı (kümülatif)", f'=SUMIFS({ffcol("O")},{FFrng_n},"<="&{HN})', "Fiyat Farkı sayfası"),
    ("C", "Toplam (A+B)", "=C5+C6", None),
    ("D", "Önceki hakediş toplamı", f"='Yapılan İşler'!H{T}+SUMIFS({ffcol('O')},{FFrng_n},\"<\"&{HN})", "Önceki işler + önceki fiyat farkları"),
    ("E", "Bu hakediş tutarı (C−D)", "=C7-C8", "YİGŞ md.39/4-f: bir evvelki hakediş çıkarılır"),
    ("F", "KDV", f"=ROUND(C9*{NAMES['kdv']},2)", None),
    ("G", "Tahakkuk tutarı (E+F)", "=C9+C10", None),
]
r = 5
for k, lab, fm, note in items:
    R.cell(row=r, column=1, value=k).font = BOLD
    R.cell(row=r, column=2, value=lab).font = BOLD if k in "CEG" else BLK
    f(R.cell(row=r, column=3), fm, TL, BOLD if k in "CEG" else BLK)
    if note: R.cell(row=r, column=4, value=note).font = Font(name=F, italic=True, color="595959")
    r += 1
r += 1
R.cell(row=r, column=2, value="KESİNTİLER").font = BOLD; r += 1
KS = r
pn_now = f'IFERROR(INDEX({ffcol("M")},MATCH({HN},{FFrng_n},0)),1)'
ff_now = f'IFERROR(INDEX({ffcol("O")},MATCH({HN},{FFrng_n},0)),0)'
av_now = f'IFERROR(INDEX({ffcol("D")},MATCH({HN},{FFrng_n},0)),0)'
kes = [
    ("a", "Gelir/kurumlar vergisi stopajı", f"=ROUND(C9*{NAMES['stopaj']},2)", "Oran DOĞRULANMADI — Parametreler"),
    ("b", "Damga vergisi", f"=ROUND(C9*{NAMES['damga']},2)", "Oran DOĞRULANMADI — Parametreler"),
    ("c", "KDV tevkifatı", f"=ROUND(C10*{NAMES['tevk']},2)", "Oran DOĞRULANMADI — Parametreler"),
    ("ç", "%3 kesin hesap / geçici kabul noksanı kesintisi", f"=IF({NAMES['mektup']}=1,0,ROUND('Yapılan İşler'!J{T}*{NAMES['kesin']}*IF({NAMES['ff']}=1,{pn_now},1),2))", "Tip Sözleşme md.30: bu ay yapılan iş × %3 × Pn"),
    ("d", "Ek kesin teminat (fiyat farkının %6'sı)", f"=IF({NAMES['ektkes']}=1,ROUND(MAX(0,{ff_now})*{NAMES['ekt']},2),0)", "Tip Sözleşme md.10.2.1"),
    ("e", "Avans mahsubu", f"={av_now}", "Fiyat Farkı sayfası D sütunu"),
    ("f", "Gecikme cezası", None, "Elle gir (sözleşme md.25)"),
    ("g", "İdareye borç / diğer (SGK, elektrik-su vb.)", None, "Elle gir"),
]
for k, lab, fm, note in kes:
    R.cell(row=r, column=1, value=k).font = BLK
    R.cell(row=r, column=2, value=lab).font = BLK
    if fm: f(R.cell(row=r, column=3), fm, TL)
    else: inp(R.cell(row=r, column=3), 0, TL)
    R.cell(row=r, column=4, value=note).font = Font(name=F, italic=True, color="595959")
    r += 1
R.cell(row=r, column=1, value="H").font = BOLD
R.cell(row=r, column=2, value="Kesintiler toplamı").font = BOLD
f(R.cell(row=r, column=3), f"=SUM(C{KS}:C{r-1})", TL, BOLD); HR = r; r += 2
R.cell(row=r, column=1, value="İ").font = BOLD
R.cell(row=r, column=2, value="YÜKLENİCİYE ÖDENECEK NET TUTAR (G − H)").font = Font(name=F, bold=True, size=12)
f(R.cell(row=r, column=3), f"=C11-C{HR}", TL, Font(name=F, bold=True, size=12)); r += 2
R.cell(row=r, column=2, value="Bilgi: bu ayın Pn katsayısı").font = BLK
f(R.cell(row=r, column=3), f"={pn_now}", "0.00000"); r += 1
R.cell(row=r, column=2, value="Bilgi: sözleşme bedeli / gerçekleşme oranı").font = BLK
f(R.cell(row=r, column=3), f"=IF(Pozlar!G{TR}=0,0,C5/Pozlar!G{TR})", PCT); r += 2
R.cell(row=r, column=2, value="Süreler (YİGŞ md.39/4): hakediş ayın ilk 5 iş günü düzenlenir → idare 30 gün içinde onaylar → 30 gün içinde tahakkuk → 15 gün içinde ödeme (sözleşmede farklı süre yoksa).").font = Font(name=F, italic=True)
R.cell(row=r, column=2).alignment = Alignment(wrap_text=True)
r += 2
for lab in ["Düzenleyen (yüklenici)", "Yapı denetim görevlisi / kontrol", "Onaylayan (idare)"]:
    R.cell(row=r, column=2, value=lab + ": ______________________   İmza: ________").font = BLK; r += 1

# ---------------------------------------------------------------- Götürü Bedel
G = wb.create_sheet("Götürü Bedel")
G["A1"] = "ANAHTAR TESLİM GÖTÜRÜ BEDEL — ilerleme yüzdesiyle hakediş (YİGŞ md.39/2) — ÖRNEK"; G["A1"].font = H1
G["A2"] = "Metraj hakedişe girmez; idarenin ihale dokümanında verdiği iş grubu yüzdeleri ve her iş grubunun gerçekleşme yüzdesi esas alınır. Kesin metraj/kesin hesap birim fiyatlı işteki gibi yapılmaz."; G["A2"].font = Font(name=F, italic=True)
G["B4"] = "Sözleşme bedeli (TL)"; G["B4"].font = BOLD
inp(G["C4"], 25000000, TL, "ÖRNEK")
hdr(G, 6, ["", "İş grubu (ihale dokümanından)", "Ağırlık %", "Hak.1 küm. gerçekleşme", "Hak.2 küm.", "Hak.3 küm.", "Hak.3 kümülatif tutar", "Hak.3 bu ay tutar"],
    [4, 44, 12, 16, 14, 14, 20, 20])
gg = [("Kaba inşaat", 0.35, 0.40, 0.75, 1.00), ("Alüminyum doğrama ve cephe", 0.15, 0.00, 0.20, 0.45),
      ("Mekanik tesisat", 0.20, 0.05, 0.25, 0.40), ("Elektrik tesisatı", 0.15, 0.00, 0.10, 0.25),
      ("İnce işler", 0.15, 0.00, 0.00, 0.05)]
for i, (ad, w, a, b, c) in enumerate(gg):
    rr = 7 + i
    inp(G.cell(row=rr, column=2), ad); inp(G.cell(row=rr, column=3), w, PCT)
    inp(G.cell(row=rr, column=4), a, PCT); inp(G.cell(row=rr, column=5), b, PCT); inp(G.cell(row=rr, column=6), c, PCT)
    f(G.cell(row=rr, column=7), f"=$C$4*C{rr}*F{rr}", TL)
    f(G.cell(row=rr, column=8), f"=$C$4*C{rr}*(F{rr}-E{rr})", TL)
gt = 7 + len(gg)
G.cell(row=gt, column=2, value="TOPLAM").font = BOLD
f(G.cell(row=gt, column=3), f"=SUM(C7:C{gt-1})", PCT, BOLD)
for col in (7, 8):
    f(G.cell(row=gt, column=col), f"=SUM({L(col)}7:{L(col)}{gt-1})", TL, BOLD)
G.cell(row=gt + 1, column=2, value="İşin ilerleme yüzdesi (Hak.3)").font = BLK
f(G.cell(row=gt + 1, column=3), f"=SUMPRODUCT(C7:C{gt-1},F7:F{gt-1})", PCT)
G.cell(row=gt + 3, column=2, value="Fiyat farkında An = uygulama ayında gerçekleşen ilerleme yüzdesi × sözleşme bedeli (FF Esasları md.5/2-b).").font = Font(name=F, italic=True)

for s in wb.worksheets:
    s.sheet_view.zoomScale = 90
wb.save(OUT)
print("ok")
