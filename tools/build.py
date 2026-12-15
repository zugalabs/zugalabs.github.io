#!/usr/bin/env python3
"""Zuga Labs ana sayfasını (index.html) üretir.

Metinler ve uygulama listesi bu dosyada; düzenleyip `python3 tools/build.py`
çalıştırın. Sayfa Türkçe olarak statik üretilir; DE/EN çevirileri sayfadaki
küçük bir betikle uygulanır (?lang=de / ?lang=en ya da dil düğmeleri).
"""
import html
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

# Google Play geliştirici sayfası (geliştirici adı "Zuga Labs").
PLAY_DEV = "https://play.google.com/store/apps/developer?id=Zuga+Labs"
# Play'de herkese açık en az bir uygulama olunca True yapın (yoksa sayfa 404 verir).
PLAY_DEV_LIVE = False
# İletişim e-postası. Boşsa iletişim kutusunda yalnızca Play bağlantısı görünür.
CONTACT_EMAIL = "zugalabs@gmail.com"

# live=True olan uygulamalarda "Google Play" düğmesi, diğerlerinde "Yakında" görünür.
APPS = [
    {
        "id": "sinav-sayac", "name": "Sınava Kaç Gün", "pkg": "com.euyuksel.sinavsayac", "live": False,
        "langs": "TR", "privacy": "https://euyuksel.github.io/sinav-sayac-web/gizlilik.html",
        "tag": {"tr": "Sınav geri sayımı", "de": "Prüfungs-Countdown", "en": "Exam countdown"},
        "desc": {
            "tr": "YKS, LGS, KPSS ve daha fazlası için geri sayım, ana ekran widget'ı ve pomodoro çalışma zamanlayıcısı.",
            "de": "Countdown für türkische Prüfungen wie YKS, LGS und KPSS, mit Homescreen-Widget und Pomodoro-Lerntimer.",
            "en": "Countdown for Turkish exams such as YKS, LGS and KPSS, with a home screen widget and a pomodoro study timer.",
        },
    },
    {
        "id": "ucleme", "name": "Üçleme", "pkg": "com.euyuksel.ucleme", "live": False,
        "langs": "TR", "privacy": "",
        "tag": {"tr": "Günlük bulmaca", "de": "Tägliche Rätsel", "en": "Daily puzzles"},
        "desc": {
            "tr": "Her gün üç Türkçe bulmaca: Beş Harf, Dört Dörtlük ve Şifreli Atasözü. Sonucunu emojilerle paylaş.",
            "de": "Jeden Tag drei türkische Worträtsel: Wörter raten, Gruppen finden, Sprichwörter entschlüsseln.",
            "en": "Three Turkish word puzzles every day: guess the word, find the groups, crack the proverb.",
        },
    },
    {
        "id": "vize-sayac", "name": "Vize Gün Sayacı", "pkg": "com.euyuksel.vizesayac", "live": False,
        "langs": "TR", "privacy": "apps/vize-sayac/gizlilik.html",
        "tag": {"tr": "Schengen 90/180", "de": "Schengen 90/180", "en": "Schengen 90/180"},
        "desc": {
            "tr": "Schengen'de kaç gün hakkın kaldığını, en geç çıkış tarihini ve planladığın seyahatin kurala uyup uymadığını hesaplar.",
            "de": "Berechnet die verbleibenden Schengen-Tage, das späteste Ausreisedatum und prüft geplante Reisen gegen die 90/180-Regel.",
            "en": "Works out your remaining Schengen days, your latest exit date and whether a planned trip fits the 90/180 rule.",
        },
    },
    {
        "id": "mi-jornada", "name": "Mi Jornada", "pkg": "com.euyuksel.mijornada", "live": False,
        "langs": "ES", "privacy": "apps/mi-jornada/privacidad.html",
        "tag": {"tr": "Meksika · mesai takibi", "de": "Mexiko · Arbeitszeit", "en": "Mexico · work hours"},
        "desc": {
            "tr": "Meksika'da çalışanlar için giriş-çıkış kaydı. 2027–2030 arasında 48'den 40 saate inen yasal haftalık sınıra göre fazla mesaiyi ve ücretini hesaplar.",
            "de": "Arbeitszeiterfassung für Beschäftigte in Mexiko: berechnet Überstunden und ihre Vergütung nach der gesetzlichen Wochenarbeitszeit, die bis 2030 von 48 auf 40 Stunden sinkt.",
            "en": "Clock-in and clock-out for workers in Mexico. Works out overtime and overtime pay under the legal work week, which drops from 48 to 40 hours by 2030.",
        },
    },
    {
        "id": "einbuergerung-begleiter", "name": "Einbürgerung-Begleiter", "pkg": "com.euyuksel.einbuergerung", "live": False,
        "langs": "DE · TR · EN · AR · RU", "privacy": "apps/einbuergerung-begleiter/datenschutz.html",
        "tag": {"tr": "Vatandaşlık süreci", "de": "Einbürgerung", "en": "Naturalisation"},
        "desc": {
            "tr": "Almanya'da vatandaşlık için uygunluk kontrolü, belge listesi, adım adım süreç ve oturum izni / pasaport hatırlatıcısı.",
            "de": "Voraussetzungen prüfen, Unterlagen sammeln, Schritte abhaken und an Aufenthaltstitel und Pass erinnert werden.",
            "en": "Check eligibility for German citizenship, collect documents, track each step and get reminders for permits and passports.",
        },
    },
    {
        "id": "pflege-begleiter", "name": "Pflege-Begleiter", "pkg": "com.euyuksel.pflegebegleiter", "live": False,
        "langs": "DE", "privacy": "apps/pflege-begleiter/datenschutz.html",
        "tag": {"tr": "Evde bakım", "de": "Pflege zu Hause", "en": "Home care"},
        "desc": {
            "tr": "Evde bakım yapan yakınlar için: bakım derecesi (Pflegegrad) tahmini, bakım günlüğü ve Entlastungsbetrag takibi.",
            "de": "Für pflegende Angehörige: Pflegegrad einschätzen, Pflegetagebuch für die Begutachtung führen und den Entlastungsbetrag im Blick behalten.",
            "en": "For family carers in Germany: estimate the care level, keep a care diary for the assessment and track the relief allowance.",
        },
    },
    {
        "id": "homeoffice-tage", "name": "Homeoffice-Tage", "pkg": "com.euyuksel.homeofficetage", "live": False,
        "langs": "DE", "privacy": "apps/homeoffice-tage/datenschutz.html",
        "tag": {"tr": "Ev ofisi ve vergi", "de": "Homeoffice & Steuer", "en": "Home office & tax"},
        "desc": {
            "tr": "Ofis ve ev ofisi günlerini işaretle; Homeoffice-Pauschale ve yol masrafı indirimini yıl boyunca gör.",
            "de": "Büro- und Homeoffice-Tage eintragen und Homeoffice-Pauschale und Pendlerpauschale fürs Steuerjahr im Blick behalten.",
            "en": "Log office and home office days and see your German home office and commuter tax allowances add up.",
        },
    },
    {
        "id": "abi-countdown", "name": "Abi Countdown", "pkg": "com.euyuksel.abicountdown", "live": False,
        "langs": "DE", "privacy": "apps/abi-countdown/datenschutz.html",
        "tag": {"tr": "Abitur geri sayımı", "de": "Abi-Countdown", "en": "Abitur countdown"},
        "desc": {
            "tr": "Almanya'daki Abitur ve IHK sınavları için eyalete göre geri sayım ve çalışma takibi.",
            "de": "Countdown zu Abitur- und IHK-Prüfungen nach Bundesland, mit Lerntimer und Widget.",
            "en": "Countdown to Abitur and IHK exams by German state, with a study timer and widget.",
        },
    },
]

T = {
    "title": {"tr": "Zuga Labs · Sade, işe yarar mobil uygulamalar",
              "de": "Zuga Labs · Schlichte, nützliche Apps",
              "en": "Zuga Labs · Simple, useful apps"},
    "metaDesc": {"tr": "Zuga Labs; Türkiye ve Almanya'da günlük işleri kolaylaştıran sade Android uygulamaları geliştirir.",
                 "de": "Zuga Labs entwickelt schlichte Android-Apps, die den Alltag in Deutschland und der Türkei leichter machen.",
                 "en": "Zuga Labs builds simple Android apps that make everyday life in Germany and Türkiye easier."},
    "navApps": {"tr": "Uygulamalar", "de": "Apps", "en": "Apps"},
    "navAbout": {"tr": "Hakkımızda", "de": "Über uns", "en": "About"},
    "navContact": {"tr": "İletişim", "de": "Kontakt", "en": "Contact"},
    "heroKicker": {"tr": "Bağımsız uygulama stüdyosu", "de": "Unabhängiges App-Studio", "en": "Independent app studio"},
    "heroTitle": {"tr": "Gündelik işler için sade, sakin uygulamalar.",
                  "de": "Schlichte, ruhige Apps für den Alltag.",
                  "en": "Simple, calm apps for everyday life."},
    "heroLead": {"tr": "Sınav hazırlığından vize hesabına, vatandaşlık başvurusundan evde bakıma: Zuga Labs, Türkiye'de ve Almanya'da yaşayanların karşılaştığı küçük ama önemli işler için uygulamalar geliştirir.",
                 "de": "Von der Prüfungsvorbereitung bis zur Schengen-Rechnung, von der Einbürgerung bis zur Pflege zu Hause: Zuga Labs baut Apps für kleine, aber wichtige Aufgaben im Leben in Deutschland und der Türkei.",
                 "en": "From exam prep to Schengen day counting, from citizenship applications to caring for family at home: Zuga Labs builds apps for the small but important tasks of life in Germany and Türkiye."},
    "heroCta": {"tr": "Uygulamaları gör", "de": "Apps ansehen", "en": "See the apps"},
    "heroPlay": {"tr": "Google Play'de", "de": "Bei Google Play", "en": "On Google Play"},
    "p1t": {"tr": "Hesap gerekmez", "de": "Kein Konto nötig", "en": "No account needed"},
    "p1d": {"tr": "İndir ve kullan. Kayıt, giriş ya da şifre yok.",
            "de": "Installieren und loslegen. Keine Registrierung, kein Login.",
            "en": "Install and go. No sign-up, no login."},
    "p2t": {"tr": "Veriler telefonunda", "de": "Daten bleiben auf dem Gerät", "en": "Your data stays on your phone"},
    "p2d": {"tr": "Uygulamalarımızın sunucusu yok; girdiğin bilgiler cihazında kalır.",
            "de": "Unsere Apps haben keinen Server. Was du einträgst, bleibt auf deinem Gerät.",
            "en": "Our apps have no server. What you enter stays on your device."},
    "p3t": {"tr": "Kendi dilinde", "de": "In deiner Sprache", "en": "In your language"},
    "p3d": {"tr": "Türkçe, Almanca, İspanyolca ve gerektiğinde İngilizce, Arapça, Rusça.",
            "de": "Deutsch, Türkisch, Spanisch und wo es hilft auch Englisch, Arabisch und Russisch.",
            "en": "German, Turkish, Spanish and, where it helps, English, Arabic and Russian."},
    "appsTitle": {"tr": "Uygulamalar", "de": "Apps", "en": "Apps"},
    "appsLead": {"tr": "Hepsi Android için ve çok yakında Google Play'de.",
                 "de": "Alle für Android und bald bei Google Play.",
                 "en": "All for Android, coming soon to Google Play."},
    "play": {"tr": "Google Play", "de": "Google Play", "en": "Google Play"},
    "soon": {"tr": "Yakında", "de": "Bald verfügbar", "en": "Coming soon"},
    "privacy": {"tr": "Gizlilik", "de": "Datenschutz", "en": "Privacy"},
    "privacyInApp": {"tr": "Gizlilik metni uygulama içinde", "de": "Datenschutz in der App", "en": "Privacy policy in the app"},
    "aboutTitle": {"tr": "Hakkımızda", "de": "Über uns", "en": "About"},
    "aboutText": {"tr": "Zuga Labs, Almanya'da yaşayan bir geliştiricinin bağımsız uygulama stüdyosu. Her uygulama tek bir işi iyi yapmak için tasarlanır; reklamlar sade tutulur, isteyen tek seferlik bir satın alımla reklamsız kullanır.",
                  "de": "Zuga Labs ist das unabhängige App-Studio eines Entwicklers aus Deutschland. Jede App soll eine Aufgabe gut erledigen. Werbung bleibt zurückhaltend, und wer möchte, schaltet sie mit einem einmaligen Kauf ab.",
                  "en": "Zuga Labs is the independent app studio of a developer based in Germany. Each app aims to do one job well. Ads stay low-key, and a one-time purchase removes them."},
    "contactTitle": {"tr": "İletişim", "de": "Kontakt", "en": "Contact"},
    "contactText": {"tr": "Bir hata mı buldun, bir fikrin mi var? Yaz, her mesajı okuyoruz.",
                    "de": "Fehler gefunden oder eine Idee? Schreib uns, wir lesen jede Nachricht.",
                    "en": "Found a bug or have an idea? Write to us, we read every message."},
    "contactPlay": {"tr": "Google Play geliştirici sayfası", "de": "Google-Play-Entwicklerseite", "en": "Google Play developer page"},
    "footImpressum": {"tr": "Künye (Impressum)", "de": "Impressum", "en": "Imprint"},
    "footPrivacy": {"tr": "Gizlilik", "de": "Datenschutz", "en": "Privacy"},
}
for a in APPS:
    T[f"tag-{a['id']}"] = a["tag"]
    T[f"desc-{a['id']}"] = a["desc"]


def t(key, tag="span", attrs=""):
    return f'<{tag} data-i18n="{key}"{attrs}>{html.escape(T[key]["tr"])}</{tag}>'


def app_card(a):
    icon = f"img/apps/{a['id']}-icon.png"
    shot = f"img/apps/{a['id']}.webp"
    if a["live"]:
        store = (f'<a class="btn btn-play" href="https://play.google.com/store/apps/details?id={a["pkg"]}" '
                 f'rel="noopener">{PLAY_SVG}{t("play")}</a>')
    else:
        store = f'<span class="btn btn-soon">{t("soon")}</span>'
    if a["privacy"]:
        priv = f'<a class="link" href="{a["privacy"]}">{t("privacy")}</a>'
    else:
        priv = f'<span class="muted small">{t("privacyInApp")}</span>'
    return f"""
      <article class="app" id="{a['id']}">
        <div class="app-shot"><img src="{shot}" alt="{html.escape(a['name'])}" loading="lazy" width="400"></div>
        <div class="app-body">
          <div class="app-head">
            <img class="app-icon" src="{icon}" alt="" width="56" height="56">
            <div>
              <h3>{html.escape(a['name'])}</h3>
              <p class="app-tag">{t(f"tag-{a['id']}")} · <span class="langs">{a['langs']}</span></p>
            </div>
          </div>
          {t(f"desc-{a['id']}", "p", ' class="app-desc"')}
          <div class="app-actions">{store}{priv}</div>
        </div>
      </article>"""


PLAY_SVG = ('<svg viewBox="0 0 24 24" aria-hidden="true" width="18" height="18">'
            '<path fill="currentColor" d="M4 2.6v18.8c0 .5.5.8 1 .6l16.4-9.4c.5-.3.5-.9 0-1.2L5 2c-.5-.2-1 .1-1 .6Z"/></svg>')

LOGO = """<svg class="logo" viewBox="0 0 48 48" aria-hidden="true">
  <rect width="48" height="48" rx="13" fill="var(--sea)"/>
  <path d="M8 20c4 0 4-3 8-3s4 3 8 3 4-3 8-3 4 3 8 3" fill="none" stroke="#fff" stroke-width="3.2" stroke-linecap="round"/>
  <path d="M8 28c4 0 4-3 8-3s4 3 8 3 4-3 8-3 4 3 8 3" fill="none" stroke="#9fe3df" stroke-width="3.2" stroke-linecap="round"/>
  <path d="M8 36c4 0 4-3 8-3s4 3 8 3 4-3 8-3 4 3 8 3" fill="none" stroke="#ffb26b" stroke-width="3.2" stroke-linecap="round"/>
</svg>"""

contact_mail = (f'<a class="btn btn-primary" href="mailto:{CONTACT_EMAIL}">{html.escape(CONTACT_EMAIL)}</a>'
                if CONTACT_EMAIL else "")

play_hero = (f'<a class="btn btn-ghost" href="{PLAY_DEV}" rel="noopener">{PLAY_SVG}{t("heroPlay")}</a>'
             if PLAY_DEV_LIVE else "")
play_contact = (f'<a class="btn btn-ghost" href="{PLAY_DEV}" rel="noopener">{PLAY_SVG}{t("contactPlay")}</a>'
                if PLAY_DEV_LIVE else "")

PAGE = f"""<!DOCTYPE html>
<html lang="tr">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title data-i18n="title">{html.escape(T['title']['tr'])}</title>
<meta name="description" content="{html.escape(T['metaDesc']['tr'])}">
<meta property="og:title" content="Zuga Labs">
<meta property="og:description" content="{html.escape(T['metaDesc']['tr'])}">
<meta property="og:type" content="website">
<meta name="theme-color" content="#0b5f6b">
<link rel="icon" href="favicon.svg" type="image/svg+xml">
<link rel="stylesheet" href="style.css">
</head>
<body>
<header class="top">
  <div class="wrap top-in">
    <a class="brand" href="./">{LOGO}<span>Zuga Labs</span></a>
    <nav class="nav">
      <a href="#apps">{t("navApps")}</a>
      <a href="#about">{t("navAbout")}</a>
      <a href="#contact">{t("navContact")}</a>
    </nav>
    <div class="lang" role="group" aria-label="Language">
      <button type="button" data-lang="tr">TR</button><button type="button" data-lang="de">DE</button><button type="button" data-lang="en">EN</button>
    </div>
  </div>
</header>

<main>
  <section class="hero">
    <div class="wrap hero-in">
      <div class="hero-text">
        {t("heroKicker", "p", ' class="kicker"')}
        {t("heroTitle", "h1")}
        {t("heroLead", "p", ' class="lead"')}
        <div class="hero-cta">
          <a class="btn btn-primary" href="#apps">{t("heroCta")}</a>
          {play_hero}
        </div>
      </div>
      <div class="hero-phones" aria-hidden="true">
        <img src="img/apps/vize-sayac.webp" alt="" class="ph ph-1">
        <img src="img/apps/ucleme.webp" alt="" class="ph ph-2">
        <img src="img/apps/einbuergerung-begleiter.webp" alt="" class="ph ph-3">
      </div>
    </div>
    <svg class="waves" viewBox="0 0 1440 120" preserveAspectRatio="none" aria-hidden="true">
      <path d="M0 60c120 30 240 30 360 0s240-30 360 0 240 30 360 0 240-30 360 0v60H0Z" fill="var(--bg)" opacity=".5"/>
      <path d="M0 80c120 25 240 25 360 0s240-25 360 0 240 25 360 0 240-25 360 0v40H0Z" fill="var(--bg)"/>
    </svg>
  </section>

  <section class="wrap principles">
    <div class="pr"><span class="pr-ico">🔓</span>{t("p1t", "h3")}{t("p1d", "p")}</div>
    <div class="pr"><span class="pr-ico">📱</span>{t("p2t", "h3")}{t("p2d", "p")}</div>
    <div class="pr"><span class="pr-ico">🌍</span>{t("p3t", "h3")}{t("p3d", "p")}</div>
  </section>

  <section class="wrap" id="apps">
    {t("appsTitle", "h2")}
    {t("appsLead", "p", ' class="section-lead"')}
    <div class="apps">{''.join(app_card(a) for a in APPS)}
    </div>
  </section>

  <section class="wrap about" id="about">
    {t("aboutTitle", "h2")}
    {t("aboutText", "p")}
  </section>

  <section class="wrap" id="contact">
    <div class="contact">
      <div>
        {t("contactTitle", "h2")}
        {t("contactText", "p")}
      </div>
      <div class="contact-actions">
        {contact_mail}
        {play_contact}
      </div>
    </div>
  </section>
</main>

<footer class="foot">
  <div class="wrap foot-in">
    <span>© <span id="year">2026</span> Zuga Labs</span>
    <nav>
      <a href="impressum.html" rel="nofollow">{t("footImpressum")}</a>
      <a href="datenschutz.html">{t("footPrivacy")}</a>
    </nav>
  </div>
</footer>

<script>
const T = {json.dumps(T, ensure_ascii=False)};
function setLang(l) {{
  if (!['tr','de','en'].includes(l)) l = 'tr';
  document.documentElement.lang = l;
  document.querySelectorAll('[data-i18n]').forEach(el => {{
    const v = T[el.dataset.i18n]; if (v) el.textContent = v[l];
  }});
  document.querySelector('meta[name=description]').content = T.metaDesc[l];
  document.querySelectorAll('[data-lang]').forEach(b => b.setAttribute('aria-pressed', b.dataset.lang === l));
  try {{ localStorage.setItem('lang', l); }} catch (e) {{}}
}}
document.querySelectorAll('[data-lang]').forEach(b => b.addEventListener('click', () => {{
  setLang(b.dataset.lang);
  const u = new URL(location); u.searchParams.set('lang', b.dataset.lang); history.replaceState(null, '', u);
}}));
let saved = null; try {{ saved = localStorage.getItem('lang'); }} catch (e) {{}}
const nav = (navigator.language || '').slice(0, 2);
setLang(new URLSearchParams(location.search).get('lang') || saved || (['de','en','tr'].includes(nav) ? nav : (nav === 'ar' || nav === 'ru' ? 'de' : 'en')));
document.getElementById('year').textContent = new Date().getFullYear();
</script>
</body>
</html>
"""

(ROOT / "index.html").write_text(PAGE, encoding="utf-8")
print("index.html yazıldı")
