"""Compact A4 sales sheet; supplements rather than replaces the approved full PDFs."""
from pathlib import Path
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import A4
from reportlab.lib.colors import HexColor, white
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.utils import ImageReader, simpleSplit
from PIL import Image
import qrcode, io

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'exports'; OUT.mkdir(exist_ok=True)
FONT=Path('/usr/share/fonts/truetype/dejavu')
for name,file in [('Regular','DejaVuSans.ttf'),('Bold','DejaVuSans-Bold.ttf')]:
    pdfmetrics.registerFont(TTFont(name,str(FONT/file)))
W,H=A4
N='#102d42'; TEXT='#213c4e'; MUTED='#536b7a'; ACC='#175f85'; LINE='#dce6ec'; SOFT='#f0f5f8'
C=canvas.Canvas(str(OUT/'TENNILO-ClubDisplay-Kurzprofil.pdf'),pagesize=A4)
C.setTitle('TENNILO ClubDisplay | Kurzprofil BASIC / PLUS')
C.setAuthor('TENNILO')
LOGO=ROOT/'brand-assets/clubdisplay/TENNILO_ClubDisplay_Hauptlogo_Dark.png'
def rect(x,y,w,h,fill,stroke=None,r=0):
    C.setFillColor(HexColor(fill))
    C.setStrokeColor(HexColor(stroke or fill))
    if r:C.roundRect(x,H-y-h,w,h,r,fill=1,stroke=int(stroke is not None))
    else:C.rect(x,H-y-h,w,h,fill=1,stroke=int(stroke is not None))
def txt(x,y,s,size=10,bold=False,color=TEXT):
    C.setFillColor(HexColor(color));C.setFont('Bold' if bold else 'Regular',size)
    C.drawString(x,H-y-size,s)
def para(x,y,s,w,size=10,leading=15,bold=False,color=TEXT):
    font='Bold' if bold else 'Regular'
    for line in simpleSplit(s,font,size,w):
        txt(x,y,line,size,bold,color);y+=leading
    return y
def image_fit(path,x,y,w,h):
    im=Image.open(path);iw,ih=im.size;k=min(w/iw,h/ih)
    C.drawImage(ImageReader(im),x+(w-iw*k)/2,H-y-h+(h-ih*k)/2,iw*k,ih*k,mask='auto')
def logo(x,y,w,h):
    im=Image.open(LOGO);iw,ih=im.size;k=min(w/iw,h/ih)
    C.drawImage(ImageReader(im),x,H-y-h+(h-ih*k)/2,iw*k,ih*k,mask='auto')
def footer(page):
    rect(36,793,W-72,1,LINE)
    txt(36,804,'TENNILO  /  CLUBDISPLAY    ·    KURZPROFIL',8,True,MUTED)
    C.setFillColor(HexColor(MUTED));C.setFont('Regular',8)
    C.drawRightString(W-36,H-812,f'04.12.2026  /  {page} von 2')
def bullet(x,y,s,w):
    rect(x,y+5,4,4,ACC,r=2)
    return para(x+12,y,s,w-12,9.5,14)+5
def card(x,y,w,h,title,subtitle,items,fill=SOFT):
    rect(x,y,w,h,fill,LINE,9)
    txt(x+17,y+14,title,18,True,N)
    p=para(x+17,y+41,subtitle,w-34,9.5,14,True,MUTED)+12
    for s in items:p=bullet(x+17,p,s,w-34)
    assert p<=y+h-7,(title,p,y+h)

rect(0,0,W,161,N)
logo(36,20,245,65)
txt(36,92,'Dein Verein. Auf einem Display.',23,True,'#ffffff')
para(36,124,'Digitale Vereinstafel für Clubhaus, Tennishalle und Vereinsanlage.',W-72,10,14,color='#d1e6f0')
image_fit(ROOT/'public/assets/clubdisplay-demo-start.jpg',36,178,W-72,294)
txt(36,477,'TENNILO-Demo (lokaler Build) · fiktive Vereinsdaten',8,False,MUTED)
gap=14;cw=(W-72-gap)/2
card(36,501,cw,232,'BASIC','Automatische Vereinsinformationen ohne Bedienung am Display.',[
    'Vereinslogo, Farben und automatischer Infomodus',
    'Punktspiele und Ergebnisse bei kompatibler Datenquelle',
    'Vereinsnews, Termine, Sponsoren und Gastronomie',
    'Geschützter Vereinsadmin und Bildschirmprofile'])
card(36+cw+gap,501,cw,232,'PLUS','Alle BASIC-Funktionen und interaktive Dienste.',[
    'Touch-Navigation, Live-Belegung und Buchungsterminal*',
    'Mannschaftsbegrüßung und intelligente Anzeigen',
    'Spielpartnerbörse und Newsletter-/Community-Funktionen',
    'PIN-geschützter Platzwart-Modus und digitales Platzwart-Buch'])
para(36,745,'* Freigaben, kompatible Datenquellen und zulässiger Zugriff vorausgesetzt. BASIC/PLUS beschreibt den geplanten Marktstart; ClubDisplay befindet sich in der Pilotphase.',W-72,8,11,color=MUTED)
footer(1);C.showPage()

rect(0,0,W,115,N);logo(36,15,225,53)
txt(36,72,'Voraussetzungen & Einrichtung',22,True,'#ffffff')
def section(y,num,title,body):
    rect(36,y,34,32,ACC,r=5);txt(43,y+7,num,13,True,'#ffffff')
    txt(82,y,title,14,True,N)
    p=para(82,y+24,body,W-118,9.5,14,color=TEXT)
    return p
section(138,'01','Hardware und Dauerbetrieb',
    'Empfohlen: 24–43 Zoll, Full HD im Querformat, vorhandener Rechner oder Mini-PC, aktueller Browser und stabile Internetverbindung. Touchscreen für PLUS-Bedienung; Kiosk-/Autostart-Modus am Gerät einrichten.')
rect(36,226,W-72,1,LINE)
section(243,'02','Hosting und technische Infrastruktur',
    'Vereinseigener HTTPS-Webspace ist Standard. PHP ab 8.2 (8.3+ empfohlen), PDO SQLite, GD, cURL, DOM/XML, SimpleXML und JSON. Geschützter beschreibbarer Speicher, ausgehendes HTTPS, FTPS/SFTP und abgestimmter Zugriffsschutz. Betreutes Hosting optional nach Angebot.')
rect(36,353,W-72,1,LINE)
section(370,'03','Datenquellen und Buchungssystem',
    'nuLiga-Begegnungsdaten, WordPress REST/RSS, iCalendar sowie Wetterdienste nach Kompatibilität. Buchungsintegration, z. B. eBuSy im NTC-Pilot, nur mit Freigabe und geeigneter Lizenz/Schnittstelle. Keine garantierte nuLiga-API.')
rect(36,462,W-72,1,LINE)
section(479,'04','Verwaltung, Sicherheit und Datenschutz',
    'Geschützter Vereinszugang, Gerätefreigaben, Inhalte und Bildschirmprofile. Personenbezogene Buchungen, QR-/PDF-Freigaben, Berechtigungen, Aufbewahrung, Mailzustellung und Backups je Installation abstimmen. Keine pauschale DSGVO-Garantie.')
rect(36,589,W-72,157,SOFT,LINE,9)
txt(53,607,'ClubDisplay kennenlernen',18,True,N)
para(53,636,'Die öffentliche Demo ist kostenlos und ohne Registrierung verfügbar. Funktionsumfang, geplante Preise und ausführliche technische Unterlagen auf der Produktseite.',W-210,10,15)
txt(53,702,'tennilo.de/clubdisplay',11,True,ACC)
C.linkURL('https://tennilo.de/clubdisplay/',(53,H-718,270,H-701),relative=0)
qr=qrcode.make('https://tennilo.de/clubdisplay/').convert('RGB')
C.drawImage(ImageReader(qr),W-149,H-718,91,91)
para(36,755,'Kurzprofil zur Orientierung. Verbindlicher Leistungsumfang und Konditionen nach Pilotphase und schriftlichem Angebot. Hardware und Fremdlizenzen nicht enthalten.',W-72,8,11,color=MUTED)
footer(2);C.save()
print('Created 2-page ClubDisplay PDF')
