from pathlib import Path
import tempfile
import fitz
from reportlab.pdfgen import canvas
from reportlab.lib.colors import HexColor
from reportlab.lib.pagesizes import A4
from reportlab.lib.utils import ImageReader, simpleSplit

root=Path(__file__).resolve().parents[1]
assets=root/'public/assets'
W,H=A4
navy='#102b40'; teal='#087d83'; dark='#142d3e'; muted='#466070'
def page(out):
    c=canvas.Canvas(str(out),pagesize=A4)
    def text(x,y,t,size=10,bold=False,color=dark):
        c.setFillColor(HexColor(color));c.setFont('Helvetica-Bold' if bold else 'Helvetica',size);c.drawString(x,y,t)
    c.setFillColor(HexColor(navy));c.rect(0,H-122,W,122,fill=1,stroke=0)
    logo=assets/'clubdisplay.png'
    if logo.exists():
        im=ImageReader(str(logo));iw,ih=im.getSize();w=250;h=w*ih/iw
        c.drawImage(im,36,H-42-h,width=w,height=h,mask='auto')
    text(36,H-104,'PLUS / FUNKTIONSERGÄNZUNG / 29.11.2026',10,True,'#a5e5e5')
    text(36,H-157,'Platzwart & Anlagenpflege',24,True)
    text(36,H-180,'Nur in PLUS. BASIC bleibt die automatische Infotafel.',11,True,teal)
    sections=[
      ('01  Geschützter Platzwart-/Adminbereich','Eigener Vollbildbereich mit PIN für Platzwart und Admin. Feste Navigation, manuelles Beenden und automatische Rückkehr in den Infomodus nach fünf Minuten.'),
      ('02  Buchungen auf einen Blick','Laufende Buchungen und nächste bekannte Buchung je Außen- und Hallenplatz. Chronologische Gesamtübersicht ohne Scrollen. Buchungszeiten und zulässige Buchungsdaten gut sichtbar.'),
      ('03  Anwesenheit & Protokoll','Laufende Buchungen als nicht anwesend markieren oder korrigieren. Geschütztes Protokoll mit Platz, Zeit und Status; monatlicher E-Mail-Bericht an eine zuständige Vereinsfunktion. Keine automatische Sanktion.'),
      ('04  Platzsperren','Sperrung im regulären externen Buchungsterminal, zum Beispiel eBuSy. Anbieterfreigabe und entsprechende Berechtigung bleiben Voraussetzung.'),
      ('05  Digitales Platzwart-Buch','Meldung ohne Anmeldung: Ort wählen, Schadenskategorien und Beschreibung ergänzen, Stellen auf der Platzskizze mit Finger oder Maus markieren. Name freiwillig. Offene Aufgaben bleiben bis zum Abhaken sichtbar; erledigte Meldungen werden archiviert.')
    ]
    y=H-209
    for title,body in sections:
        lines=simpleSplit(body,'Helvetica',10.5,W-102)
        height=30+14*len(lines)+9
        c.setFillColor(HexColor('#f0f5f6'));c.roundRect(36,y-height,W-72,height,7,fill=1,stroke=0)
        text(49,y-19,title,12,True,teal)
        for k,line in enumerate(lines):text(49,y-36-14*k,line,10.5)
        y-=height+8
    for line in simpleSplit('Stand: NTC-Pilot und öffentliche PLUS-Demo. Demo nutzt fiktive Daten und lokalen Browserspeicher. Live-Daten, E-Mail, Aufbewahrung und Rechte sind vereinsbezogen einzurichten; verwaltete Kundendisplays werden separat erweitert.', 'Helvetica',9,W-72):
        text(36,y-10,line,9,False,muted);y-=12
    assert y>48,y
    text(36,30,'TENNILO ClubDisplay  /  Ergänzung zu BASIC / PLUS',9,True,teal)
    text(W-153,30,'tennilo.de/clubdisplay/',9,False,muted)
    c.save()

with tempfile.TemporaryDirectory() as tmp:
    annex=Path(tmp)/'caretaker.pdf'
    page(annex)
    for name,expected in [('tennilo-clubdisplay-produktdatenblatt-basic-plus.pdf',7),('tennilo-clubdisplay-funktionsuebersicht.pdf',3)]:
        src=assets/name
        with fitz.open(src) as old,fitz.open(annex) as add:
            assert len(old)==expected,(name,len(old))
            check=add[0].get_text()
            for word in ('Platzwart-/Adminbereich','Digitales Platzwart-Buch','Nur in PLUS','fünf Minuten','Platzsperren'):
                assert word in check,word
            assert len(add)==1
            old.insert_pdf(add)
            target=Path(tmp)/name
            old.save(target,garbage=4,deflate=True)
        with fitz.open(target) as final:
            assert len(final)==expected+1
            assert 'Platzwart & Anlagenpflege' in final[-1].get_text()
            assert final[-1].get_pixmap(matrix=fitz.Matrix(1,1)).width>500
        src.write_bytes(target.read_bytes())
        print(name,':',expected+1,'Seiten inklusive PLUS-Platzwart-Ergänzung')
