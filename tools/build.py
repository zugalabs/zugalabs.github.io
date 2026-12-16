#!/usr/bin/env python3
"""Zuga Labs ana sayfasını (index.html) üretir.

Metinler ve uygulama listesi bu dosyada; düzenleyip `python3 tools/build.py`
çalıştırın. Sayfa Türkçe olarak statik üretilir; diğer dillerin çevirileri sayfadaki
küçük bir betikle uygulanır (?lang=de, ?lang=ar … ya da dil menüsü). PT/PL/IT metinleri tools/i18n-extra.json'da. Arapçada sayfa sağdan sola döner.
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
        "langs": "TR · DE · EN · AR · UK · PL · IT", "privacy": "https://euyuksel.github.io/sinav-sayac-web/gizlilik.html",
        "tag": {"tr": "Sınav geri sayımı", "de": "Prüfungs-Countdown", "en": "Exam countdown",
                "ar": "عدّ تنازلي للامتحان", "uk": "Відлік до іспиту", "es": "Cuenta regresiva de exámenes"},
        "desc": {
            "tr": "YKS, LGS, KPSS; Almanya'da Abitur, ZP10/MSA, IHK, Tıp M1/M2; Avusturya'da Matura ve MedAT; Polonya'da matura ve egzamin ósmoklasisty; İtalya'da maturità; Ukrayna'da NMT; Mısır'da Thanaweya Amma; Cezayir ve Fas'ta bakalorya; Goethe, telc, DTZ gibi dil sınavları için geri sayım, ana ekran widget'ı ve pomodoro çalışma zamanlayıcısı.",
            "de": "Countdown für Abitur, ZP10/MSA, IHK, Medizin M1/M2, die österreichische Matura und MedAT, die polnische Matura, die italienische Maturità, das ukrainische NMT, Thanaweya Amma (Ägypten), das Bac in Algerien und Marokko sowie Sprachprüfungen wie Goethe, telc und DTZ, außerdem für türkische Prüfungen wie YKS und LGS. Mit Widget und Pomodoro-Lerntimer.",
            "en": "Countdown for German exams (Abitur, ZP10/MSA, IHK, medicine M1/M2), the Austrian Matura and MedAT, the Polish matura, the Italian maturità, Ukraine’s NMT, Egypt’s Thanaweya Amma, the Algerian and Moroccan bac, language exams such as Goethe, telc and DTZ, and Turkish exams such as YKS and LGS. With a widget and a pomodoro study timer.",
            "ar": "عدّ تنازلي لامتحانات اللغة مثل Goethe وtelc وDTZ، ولامتحانات ألمانيا (Abitur وZP10/MSA وIHK والطب M1/M2) والنمسا (Matura وMedAT) وبولندا (Matura) وإيطاليا (Maturità) وأوكرانيا (НМТ) وتركيا (YKS وLGS)، والثانوية العامة في مصر، والبكالوريا في الجزائر والمغرب، مع أداة للشاشة الرئيسية ومؤقّت بومودورو للدراسة.",
            "uk": "Відлік до мовних іспитів Goethe, telc і DTZ, німецьких іспитів (Abitur, ZP10/MSA, IHK, медицина M1/M2), австрійських (Matura, MedAT), польських (matura), італійських (maturità), українського НМТ, єгипетських, алжирських і марокканських випускних іспитів і турецьких (YKS, LGS). З віджетом і таймером помодоро для навчання.", "es": "Cuenta regresiva para exámenes alemanes (Abitur, ZP10/MSA, IHK, medicina M1/M2), la Matura austriaca, la matura polaca, la maturità italiana, el NMT ucraniano, el Thanaweya Amma egipcio, el bac de Argelia y Marruecos, exámenes de idioma como Goethe, telc y DTZ, y exámenes turcos como YKS y LGS. Con widget y temporizador pomodoro para estudiar.",
        },
    },
    {
        "id": "ucleme", "name": "Üçleme", "pkg": "com.euyuksel.ucleme", "live": False,
        "langs": "TR", "privacy": "",
        "tag": {"tr": "Günlük bulmaca", "de": "Tägliche Rätsel", "en": "Daily puzzles", "ar": "ألغاز يومية", "uk": "Щоденні головоломки", "es": "Acertijos diarios"},
        "desc": {
            "tr": "Her gün üç Türkçe bulmaca: Beş Harf, Dört Dörtlük ve Şifreli Atasözü. Sonucunu emojilerle paylaş.",
            "de": "Jeden Tag drei türkische Worträtsel: Wörter raten, Gruppen finden, Sprichwörter entschlüsseln.",
            "en": "Three Turkish word puzzles every day: guess the word, find the groups, crack the proverb.",
            "ar": "ثلاثة ألغاز كلمات باللغة التركية كل يوم: خمّن الكلمة، وجد المجموعات، وفكّ المثل. شارك نتيجتك بالرموز التعبيرية.",
            "uk": "Щодня три турецькі словесні головоломки: вгадай слово, знайди групи, розгадай прислів’я. Ділися результатом через емодзі.", "es": "Tres acertijos de palabras en turco cada día: adivina la palabra, encuentra los grupos, descifra el refrán.",
        },
    },
    {
        "id": "vize-sayac", "name": "Vize Gün Sayacı", "pkg": "com.euyuksel.vizesayac", "live": False,
        "langs": "TR", "privacy": "apps/vize-sayac/gizlilik.html",
        "tag": {"tr": "Schengen 90/180", "de": "Schengen 90/180", "en": "Schengen 90/180", "ar": "شنغن 90/180", "uk": "Шенген 90/180", "es": "Schengen 90/180"},
        "desc": {
            "tr": "Schengen'de kaç gün hakkın kaldığını, en geç çıkış tarihini ve planladığın seyahatin kurala uyup uymadığını hesaplar.",
            "de": "Berechnet die verbleibenden Schengen-Tage, das späteste Ausreisedatum und prüft geplante Reisen gegen die 90/180-Regel.",
            "en": "Works out your remaining Schengen days, your latest exit date and whether a planned trip fits the 90/180 rule.",
            "ar": "يحسب الأيام المتبقية لك في منطقة شنغن وآخر موعد للمغادرة، ويتحقق مما إذا كانت رحلتك المخطط لها توافق قاعدة 90/180.",
            "uk": "Рахує, скільки днів у Шенгені в тебе залишилося, найпізнішу дату виїзду та чи вписується запланована поїздка в правило 90/180.", "es": "Calcula cuántos días te quedan en el espacio Schengen, tu fecha límite de salida y si un viaje planeado cumple la regla 90/180.",
        },
    },
    {
        "id": "mi-jornada", "name": "Mi Jornada", "pkg": "com.euyuksel.mijornada", "live": False,
        "langs": "ES · EN", "privacy": "apps/mi-jornada/privacidad.html",
        "tag": {"tr": "Meksika · mesai takibi", "de": "Mexiko · Arbeitszeit", "en": "Mexico · work hours", "ar": "المكسيك · ساعات العمل", "uk": "Мексика · робочий час", "es": "México · jornada laboral"},
        "desc": {
            "tr": "Meksika'da çalışanlar için giriş-çıkış kaydı. 2030'a kadar 48'den 40 saate inen yasal haftalık sınıra göre fazla mesaiyi ve ücretini hesaplar.",
            "de": "Arbeitszeiterfassung für Beschäftigte in Mexiko: berechnet Überstunden und ihre Vergütung nach der gesetzlichen Wochenarbeitszeit, die bis 2030 von 48 auf 40 Stunden sinkt.",
            "en": "Clock-in and clock-out for workers in Mexico. Works out overtime and overtime pay under the legal work week, which drops from 48 to 40 hours by 2030.",
            "ar": "تسجيل الحضور والانصراف للعاملين في المكسيك. يحسب ساعات العمل الإضافية وأجرها وفق الحد القانوني لأسبوع العمل، الذي ينخفض من 48 إلى 40 ساعة بحلول 2030.",
            "uk": "Облік приходу й виходу для працівників у Мексиці. Рахує понаднормові години та оплату за ними згідно із законним робочим тижнем, який до 2030 року скорочується з 48 до 40 годин.", "es": "Registro de entrada y salida para quienes trabajan en México. Calcula tus horas extra y cuánto te deben pagar según la jornada legal, que baja de 48 a 40 horas por semana hasta 2030.",
        },
    },
    {
        "id": "einbuergerung-begleiter", "name": "Einbürgerung-Begleiter", "pkg": "com.euyuksel.einbuergerung", "live": False,
        "langs": "DE · TR · EN · AR · RU", "privacy": "apps/einbuergerung-begleiter/datenschutz.html",
        "tag": {"tr": "Vatandaşlık süreci", "de": "Einbürgerung", "en": "Naturalisation", "ar": "التجنّس", "uk": "Натуралізація", "es": "Naturalización"},
        "desc": {
            "tr": "Almanya'da vatandaşlık için uygunluk kontrolü, belge listesi, adım adım süreç ve oturum izni / pasaport hatırlatıcısı.",
            "de": "Voraussetzungen prüfen, Unterlagen sammeln, Schritte abhaken und an Aufenthaltstitel und Pass erinnert werden.",
            "en": "Check eligibility for German citizenship, collect documents, track each step and get reminders for permits and passports.",
            "ar": "تحقّق من شروط الحصول على الجنسية الألمانية، واجمع المستندات، وتابع كل خطوة، واحصل على تذكير بمواعيد الإقامة وجواز السفر.",
            "uk": "Перевір, чи можеш отримати німецьке громадянство, збери документи, відстежуй кожен крок і отримуй нагадування про посвідку та паспорт.", "es": "Revisa si puedes obtener la ciudadanía alemana, reúne tus documentos, sigue cada paso y recibe recordatorios de tu permiso de residencia y pasaporte.",
        },
    },
    {
        "id": "pflege-begleiter", "name": "Pflege-Begleiter", "pkg": "com.euyuksel.pflegebegleiter", "live": False,
        "langs": "DE", "privacy": "apps/pflege-begleiter/datenschutz.html",
        "tag": {"tr": "Evde bakım", "de": "Pflege zu Hause", "en": "Home care", "ar": "الرعاية المنزلية", "uk": "Догляд удома", "es": "Cuidado en casa"},
        "desc": {
            "tr": "Evde bakım yapan yakınlar için: bakım derecesi (Pflegegrad) tahmini, bakım günlüğü ve Entlastungsbetrag takibi.",
            "de": "Für pflegende Angehörige: Pflegegrad einschätzen, Pflegetagebuch für die Begutachtung führen und den Entlastungsbetrag im Blick behalten.",
            "en": "For family carers in Germany: estimate the care level, keep a care diary for the assessment and track the relief allowance.",
            "ar": "لمن يرعون ذويهم في ألمانيا: تقدير درجة الرعاية (Pflegegrad)، وسجلّ يومي للرعاية للتقييم، ومتابعة مبلغ التخفيف (Entlastungsbetrag).",
            "uk": "Для тих, хто доглядає рідних у Німеччині: оцінка ступеня догляду (Pflegegrad), щоденник догляду для експертизи та облік Entlastungsbetrag.", "es": "Para quienes cuidan a un familiar en Alemania: estima el nivel de cuidado, lleva un diario de cuidados para la evaluación y controla la ayuda de descarga.",
        },
    },
    {
        "id": "homeoffice-tage", "name": "Homeoffice-Tage", "pkg": "com.euyuksel.homeofficetage", "live": False,
        "langs": "DE", "privacy": "apps/homeoffice-tage/datenschutz.html",
        "tag": {"tr": "Ev ofisi ve vergi", "de": "Homeoffice & Steuer", "en": "Home office & tax", "ar": "العمل من المنزل والضرائب", "uk": "Хоумофіс і податки", "es": "Teletrabajo e impuestos"},
        "desc": {
            "tr": "Ofis ve ev ofisi günlerini işaretle; Homeoffice-Pauschale ve yol masrafı indirimini yıl boyunca gör.",
            "de": "Büro- und Homeoffice-Tage eintragen und Homeoffice-Pauschale und Pendlerpauschale fürs Steuerjahr im Blick behalten.",
            "en": "Log office and home office days and see your German home office and commuter tax allowances add up.",
            "ar": "سجّل أيام العمل في المكتب ومن المنزل، وتابع خلال العام إعفاءات العمل من المنزل وبدل التنقّل في الضرائب الألمانية.",
            "uk": "Познач дні в офісі й удома та стеж протягом року за податковими пільгами Німеччини на хоумофіс і дорогу на роботу.", "es": "Marca tus días en la oficina y en casa, y ve cómo suman las deducciones alemanas por teletrabajo y por traslado al trabajo.",
        },
    },
]

T = {
    "title": {"tr": "Zuga Labs · Sade, işe yarar mobil uygulamalar",
              "de": "Zuga Labs · Schlichte, nützliche Apps",
              "en": "Zuga Labs · Simple, useful apps", "ar": "Zuga Labs · تطبيقات بسيطة ومفيدة", "uk": "Zuga Labs · Прості й корисні застосунки", "es": "Zuga Labs · Apps sencillas y útiles"},
    "metaDesc": {"tr": "Zuga Labs; Türkiye ve Almanya'da günlük işleri kolaylaştıran sade Android uygulamaları geliştirir.",
                 "de": "Zuga Labs entwickelt schlichte Android-Apps, die den Alltag in Deutschland und der Türkei leichter machen.",
                 "en": "Zuga Labs builds simple Android apps that make everyday life in Germany and Türkiye easier.", "ar": "تطوّر Zuga Labs تطبيقات Android بسيطة تسهّل الحياة اليومية في ألمانيا وتركيا.", "uk": "Zuga Labs створює прості застосунки для Android, які полегшують повсякденне життя в Німеччині та Туреччині.", "es": "Zuga Labs crea apps sencillas para Android que facilitan el día a día en Alemania, Turquía y México."},
    "navApps": {"tr": "Uygulamalar", "de": "Apps", "en": "Apps", "ar": "التطبيقات", "uk": "Застосунки", "es": "Apps"},
    "navAbout": {"tr": "Hakkımızda", "de": "Über uns", "en": "About", "ar": "من نحن", "uk": "Про нас", "es": "Nosotros"},
    "navContact": {"tr": "İletişim", "de": "Kontakt", "en": "Contact", "ar": "تواصل معنا", "uk": "Контакти", "es": "Contacto"},
    "heroKicker": {"tr": "Bağımsız uygulama stüdyosu", "de": "Unabhängiges App-Studio", "en": "Independent app studio", "ar": "استوديو تطبيقات مستقل", "uk": "Незалежна студія застосунків", "es": "Estudio independiente de apps"},
    "heroTitle": {"tr": "Gündelik işler için sade, sakin uygulamalar.",
                  "de": "Schlichte, ruhige Apps für den Alltag.",
                  "en": "Simple, calm apps for everyday life.", "ar": "تطبيقات بسيطة وهادئة للحياة اليومية.", "uk": "Прості й спокійні застосунки для щоденних справ.", "es": "Apps sencillas y tranquilas para el día a día."},
    "heroLead": {"tr": "Sınav hazırlığından vize hesabına, vatandaşlık başvurusundan evde bakıma: Zuga Labs, Türkiye'de ve Almanya'da yaşayanların karşılaştığı küçük ama önemli işler için uygulamalar geliştirir.",
                 "de": "Von der Prüfungsvorbereitung bis zur Schengen-Rechnung, von der Einbürgerung bis zur Pflege zu Hause: Zuga Labs baut Apps für kleine, aber wichtige Aufgaben im Leben in Deutschland und der Türkei.",
                 "en": "From exam prep to Schengen day counting, from citizenship applications to caring for family at home: Zuga Labs builds apps for the small but important tasks of life in Germany and Türkiye.", "ar": "من الاستعداد للامتحانات إلى حساب أيام شنغن، ومن طلب الجنسية إلى رعاية الأهل في المنزل: تطوّر Zuga Labs تطبيقات للمهام الصغيرة والمهمة في الحياة في ألمانيا وتركيا.", "uk": "Від підготовки до іспитів до підрахунку днів у Шенгені, від заяви на громадянство до догляду за рідними вдома: Zuga Labs створює застосунки для невеликих, але важливих справ у житті в Німеччині та Туреччині.", "es": "De preparar un examen a contar días en Schengen, de solicitar la ciudadanía a llevar tus horas extra: Zuga Labs crea apps para tareas pequeñas pero importantes de la vida diaria."},
    "heroCta": {"tr": "Uygulamaları gör", "de": "Apps ansehen", "en": "See the apps", "ar": "شاهد التطبيقات", "uk": "Переглянути застосунки", "es": "Ver las apps"},
    "heroPlay": {"tr": "Google Play'de", "de": "Bei Google Play", "en": "On Google Play", "ar": "على Google Play", "uk": "У Google Play", "es": "En Google Play"},
    "p1t": {"tr": "Hesap gerekmez", "de": "Kein Konto nötig", "en": "No account needed", "ar": "لا حاجة إلى حساب", "uk": "Без облікового запису", "es": "Sin cuenta"},
    "p1d": {"tr": "İndir ve kullan. Kayıt, giriş ya da şifre yok.",
            "de": "Installieren und loslegen. Keine Registrierung, kein Login.",
            "en": "Install and go. No sign-up, no login.", "ar": "ثبّت وابدأ. بلا تسجيل وبلا كلمة مرور.", "uk": "Встанови й користуйся. Без реєстрації та входу.", "es": "Instala y listo. Sin registro ni inicio de sesión."},
    "p2t": {"tr": "Veriler telefonunda", "de": "Daten bleiben auf dem Gerät", "en": "Your data stays on your phone", "ar": "بياناتك على هاتفك", "uk": "Дані на твоєму телефоні", "es": "Tus datos se quedan en tu teléfono"},
    "p2d": {"tr": "Uygulamalarımızın sunucusu yok; girdiğin bilgiler cihazında kalır.",
            "de": "Unsere Apps haben keinen Server. Was du einträgst, bleibt auf deinem Gerät.",
            "en": "Our apps have no server. What you enter stays on your device.", "ar": "ليس لتطبيقاتنا خوادم؛ ما تُدخله يبقى على جهازك.", "uk": "Наші застосунки не мають сервера: усе, що ти вводиш, залишається на пристрої.", "es": "Nuestras apps no tienen servidor. Lo que escribes se queda en tu dispositivo."},
    "p3t": {"tr": "Kendi dilinde", "de": "In deiner Sprache", "en": "In your language", "ar": "بلغتك", "uk": "Твоєю мовою", "es": "En tu idioma"},
    "p3d": {"tr": "Türkçe, Almanca, İspanyolca ve gerektiğinde İngilizce, Arapça, Ukraynaca, Rusça.",
            "de": "Deutsch, Türkisch, Spanisch und wo es hilft auch Englisch, Arabisch, Ukrainisch und Russisch.",
            "en": "German, Turkish, Spanish and, where it helps, English, Arabic, Ukrainian and Russian.", "ar": "الألمانية والتركية والإسبانية، وحيث يفيد أيضًا الإنجليزية والعربية والأوكرانية والروسية.", "uk": "Німецька, турецька, іспанська, а де це потрібно — також англійська, арабська, українська та російська.", "es": "Alemán, turco, español y, donde ayuda, también inglés, árabe, ucraniano y ruso."},
    "appsTitle": {"tr": "Uygulamalar", "de": "Apps", "en": "Apps", "ar": "التطبيقات", "uk": "Застосунки", "es": "Apps"},
    "appsLead": {"tr": "Hepsi Android için ve çok yakında Google Play'de.",
                 "de": "Alle für Android und bald bei Google Play.",
                 "en": "All for Android, coming soon to Google Play.", "ar": "جميعها لنظام Android، وقريبًا على Google Play.", "uk": "Усі для Android, незабаром у Google Play.", "es": "Todas para Android, muy pronto en Google Play."},
    "play": {"tr": "Google Play", "de": "Google Play", "en": "Google Play", "ar": "Google Play", "uk": "Google Play", "es": "Google Play"},
    "soon": {"tr": "Yakında", "de": "Bald verfügbar", "en": "Coming soon", "ar": "قريبًا", "uk": "Незабаром", "es": "Muy pronto"},
    "privacy": {"tr": "Gizlilik", "de": "Datenschutz", "en": "Privacy", "ar": "الخصوصية", "uk": "Конфіденційність", "es": "Privacidad"},
    "privacyInApp": {"tr": "Gizlilik metni uygulama içinde", "de": "Datenschutz in der App", "en": "Privacy policy in the app", "ar": "سياسة الخصوصية داخل التطبيق", "uk": "Політика конфіденційності в застосунку", "es": "Aviso de privacidad dentro de la app"},
    "aboutTitle": {"tr": "Hakkımızda", "de": "Über uns", "en": "About", "ar": "من نحن", "uk": "Про нас", "es": "Nosotros"},
    "aboutText": {"tr": "Zuga Labs, Almanya'da yaşayan bir geliştiricinin bağımsız uygulama stüdyosu. Her uygulama tek bir işi iyi yapmak için tasarlanır; reklamlar sade tutulur, isteyen tek seferlik bir satın alımla reklamsız kullanır.",
                  "de": "Zuga Labs ist das unabhängige App-Studio eines Entwicklers aus Deutschland. Jede App soll eine Aufgabe gut erledigen. Werbung bleibt zurückhaltend, und wer möchte, schaltet sie mit einem einmaligen Kauf ab.",
                  "en": "Zuga Labs is the independent app studio of a developer based in Germany. Each app aims to do one job well. Ads stay low-key, and a one-time purchase removes them.", "ar": "Zuga Labs استوديو تطبيقات مستقل لمطوّر يعيش في ألمانيا. صُمّم كل تطبيق ليؤدي مهمة واحدة بإتقان. الإعلانات خفيفة، ويمكن إزالتها بشراء لمرة واحدة لمن يرغب.", "uk": "Zuga Labs — незалежна студія застосунків розробника, який живе в Німеччині. Кожен застосунок створено, щоб добре виконувати одне завдання. Реклама стримана, а хто хоче, може прибрати її одноразовою покупкою.", "es": "Zuga Labs es el estudio independiente de un desarrollador que vive en Alemania. Cada app está pensada para hacer bien una sola cosa. Los anuncios son discretos y, si quieres, los quitas con una compra única."},
    "contactTitle": {"tr": "İletişim", "de": "Kontakt", "en": "Contact", "ar": "تواصل معنا", "uk": "Контакти", "es": "Contacto"},
    "contactText": {"tr": "Bir hata mı buldun, bir fikrin mi var? Yaz, her mesajı okuyoruz.",
                    "de": "Fehler gefunden oder eine Idee? Schreib uns, wir lesen jede Nachricht.",
                    "en": "Found a bug or have an idea? Write to us, we read every message.", "ar": "وجدت خطأً أو لديك فكرة؟ راسلنا، فنحن نقرأ كل رسالة.", "uk": "Знайшли помилку чи маєте ідею? Напишіть нам — ми читаємо кожне повідомлення.", "es": "¿Encontraste un error o tienes una idea? Escríbenos, leemos todos los mensajes."},
    "contactPlay": {"tr": "Google Play geliştirici sayfası", "de": "Google-Play-Entwicklerseite", "en": "Google Play developer page", "ar": "صفحة المطوّر على Google Play", "uk": "Сторінка розробника в Google Play", "es": "Página de desarrollador en Google Play"},
    "footImpressum": {"tr": "Künye (Impressum)", "de": "Impressum", "en": "Imprint", "ar": "البيانات القانونية (Impressum)", "uk": "Юридична інформація (Impressum)", "es": "Aviso legal (Impressum)"},
    "footPrivacy": {"tr": "Gizlilik", "de": "Datenschutz", "en": "Privacy", "ar": "الخصوصية", "uk": "Конфіденційність", "es": "Privacidad"},
}
for a in APPS:
    T[f"tag-{a['id']}"] = a["tag"]
    T[f"desc-{a['id']}"] = a["desc"]

# Portekizce, Lehçe ve İtalyanca metinler ayrı dosyada (tools/i18n-extra.json).
_extra = json.loads((ROOT / "tools" / "i18n-extra.json").read_text(encoding="utf-8"))
for _k, _v in _extra.items():
    if not _k.startswith("_") and _k in T:
        T[_k].update(_v)

# Dil menüsü: kod, kendi dilindeki adı. Sıra menüdeki sıradır.
LANGS = [
    ("tr", "Türkçe"), ("de", "Deutsch"), ("en", "English"), ("es", "Español"),
    ("pt", "Português"), ("it", "Italiano"), ("pl", "Polski"),
    ("uk", "Українська"), ("ar", "العربية"),
]
LANG_CODES = [c for c, _ in LANGS]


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

lang_items = "\n        ".join(
    f'<li role="option" tabindex="-1" data-lang="{c}" lang="{c}">{n}</li>'
    for c, n in LANGS)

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
    <div class="lang" id="lang">
      <button type="button" class="lang-btn" id="lang-btn" aria-haspopup="listbox" aria-expanded="false" aria-controls="lang-list" aria-label="Language / Dil / Sprache">
        <svg viewBox="0 0 24 24" width="18" height="18" aria-hidden="true"><path fill="none" stroke="currentColor" stroke-width="1.8" d="M12 3a9 9 0 1 0 0 18 9 9 0 0 0 0-18Zm-9 9h18M12 3c2.5 2.7 3.8 5.7 3.8 9s-1.3 6.3-3.8 9c-2.5-2.7-3.8-5.7-3.8-9S9.5 5.7 12 3Z"/></svg>
        <span id="lang-cur">Türkçe</span>
        <svg class="chev" viewBox="0 0 24 24" width="14" height="14" aria-hidden="true"><path fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round" d="m6 9 6 6 6-6"/></svg>
      </button>
      <ul class="lang-list" id="lang-list" role="listbox" aria-label="Language" hidden>
        {lang_items}
      </ul>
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
const LANGS = {json.dumps(dict(LANGS), ensure_ascii=False)};
const codes = Object.keys(LANGS);
const btn = document.getElementById('lang-btn'), list = document.getElementById('lang-list');
function setLang(l) {{
  if (!codes.includes(l)) l = 'tr';
  document.documentElement.lang = l;
  document.documentElement.dir = l === 'ar' ? 'rtl' : 'ltr';
  document.querySelectorAll('[data-i18n]').forEach(el => {{
    const v = T[el.dataset.i18n]; if (v) el.textContent = v[l] || v.en || v.tr;
  }});
  document.querySelector('meta[name=description]').content = T.metaDesc[l] || T.metaDesc.en;
  document.getElementById('lang-cur').textContent = LANGS[l];
  list.querySelectorAll('[data-lang]').forEach(o => o.setAttribute('aria-selected', o.dataset.lang === l));
  try {{ localStorage.setItem('lang', l); }} catch (e) {{}}
}}
function openList(open) {{
  list.hidden = !open; btn.setAttribute('aria-expanded', open);
  if (open) (list.querySelector('[aria-selected=true]') || list.firstElementChild).focus();
}}
function pick(o) {{
  setLang(o.dataset.lang); openList(false); btn.focus();
  const u = new URL(location); u.searchParams.set('lang', o.dataset.lang); history.replaceState(null, '', u);
}}
btn.addEventListener('click', e => {{ e.stopPropagation(); openList(list.hidden); }});
list.addEventListener('click', e => {{ const o = e.target.closest('[data-lang]'); if (o) pick(o); }});
list.addEventListener('keydown', e => {{
  const items = [...list.children], i = items.indexOf(document.activeElement);
  if (e.key === 'ArrowDown') {{ e.preventDefault(); items[(i + 1) % items.length].focus(); }}
  else if (e.key === 'ArrowUp') {{ e.preventDefault(); items[(i - 1 + items.length) % items.length].focus(); }}
  else if (e.key === 'Enter' || e.key === ' ') {{ e.preventDefault(); if (i >= 0) pick(items[i]); }}
  else if (e.key === 'Escape' || e.key === 'Tab') {{ openList(false); if (e.key === 'Escape') btn.focus(); }}
}});
document.addEventListener('click', e => {{ if (!list.hidden && !e.target.closest('#lang')) openList(false); }});
// Telefon/tarayıcı dili: tercih sırasına göre desteklenen ilk dil (pt-BR → pt); ru → de; yoksa en.
function deviceLang() {{
  for (const n of (navigator.languages && navigator.languages.length ? navigator.languages : [navigator.language || ''])) {{
    const c = n.toLowerCase().slice(0, 2);
    if (codes.includes(c)) return c;
    if (c === 'ru') return 'de';
  }}
  return 'en';
}}
let saved = null; try {{ saved = localStorage.getItem('lang'); }} catch (e) {{}}
setLang(new URLSearchParams(location.search).get('lang') || saved || deviceLang());
document.getElementById('year').textContent = new Date().getFullYear();
</script>
</body>
</html>
"""

(ROOT / "index.html").write_text(PAGE, encoding="utf-8")
print("index.html yazıldı")
