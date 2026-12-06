"""Build /en/ and /tr/ pages from the Russian master public/index.html.

Run:  python3 build.py
Each Russian segment is replaced only where it stands whole: as a text node
(>…<), an attribute value ("…") or a JS string ('…'). Fails if any Cyrillic
text is left in a generated page, so a new Russian string can't slip through.
"""
import re
from pathlib import Path

SRC = Path("public/index.html")

# (ru, en, tr)
T = [
 ("Окошко", "Okoshko", "Okoshko"),
 ("Окошко — ИИ-администратор для малого бизнеса: отвечает клиентам 24/7 в MAX, Telegram и на сайте, принимает заявки и записи, собирает документы и передаёт сложные вопросы сотруднику.",
  "Okoshko is an AI administrator for small businesses in Russia: it answers clients 24/7 in MAX, Telegram and on your website, takes requests and bookings, collects documents and passes complex questions to your staff.",
  "Okoshko, Rusya'daki küçük işletmeler için yapay zekâ yöneticisi: müşterilere MAX, Telegram ve sitenizde 7/24 cevap verir, talep ve randevu alır, belge toplar, zor soruları çalışanınıza devreder."),
 ("Окошко, на главную", "Okoshko, home", "Okoshko, ana sayfa"),
 ("Разделы", "Sections", "Bölümler"),
 ("Язык", "Language", "Dil"),
 ("Демо", "Demo", "Demo"),
 ("Как работает", "How it works", "Nasıl çalışır"),
 ("Отрасли", "Industries", "Sektörler"),
 ("Тарифы", "Pricing", "Fiyatlar"),
 ("Вопросы", "FAQ", "SSS"),
 ("Стать пилотом", "Join the pilot", "Pilota katılın"),
 ("ИИ&#8209;администратор, который отвечает вашим клиентам 24/7",
  "An AI administrator that answers your clients 24/7",
  "Müşterilerinize 7/24 cevap veren yapay zekâ yöneticisi"),
 ("Окошко работает в MAX, Telegram и на вашем сайте: отвечает по вашим документам и прайсу, записывает, собирает файлы, напоминает о сроках. Сложный вопрос сразу передаёт сотруднику.",
  "Okoshko works in MAX, Telegram and on your website: it answers from your documents and price list, books appointments, collects files and reminds clients of deadlines. A complex question goes straight to your staff.",
  "Okoshko MAX'ta, Telegram'da ve sitenizde çalışır: belgelerinize ve fiyat listenize göre cevap verir, randevu alır, dosya toplar, son tarihleri hatırlatır. Zor bir soruyu hemen çalışanınıza devreder."),
 ("Попробовать демо", "Try the demo", "Demoyu deneyin"),
 ("1 день", "1 day", "1 gün"),
 ("на запуск с готовым пакетом", "to launch with a ready package", "hazır paketle kurulum"),
 ("MAX, Telegram, сайт", "MAX, Telegram, web", "MAX, Telegram, site"),
 ("каналы с первого дня", "channels from day one", "ilk günden kanallar"),
 ("от 7 900 ₽", "from 7,900 ₽", "7.900 ₽'den"),
 ("в месяц", "per month", "aylık"),
 ("Открыто круглосуточно", "Open 24/7", "7/24 açık"),
 ("О", "O", "O"),
 ("Бухгалтерская компания", "Accounting firm", "Muhasebe firması"),
 ("администратор · отвечает сразу", "administrator · replies instantly", "yönetici · anında cevap"),
 ("Выберите отрасль", "Choose an industry", "Sektör seçin"),
 ("Пример диалога. Компании, имена и цены условные.", "Sample dialogue. Companies, names and prices are fictional.", "Örnek diyalog. Şirketler, isimler ve fiyatlar örnektir."),
 # live demo
 ("Попробуйте живой демо", "Try the live demo", "Canlı demoyu deneyin"),
 ("Это настоящий ИИ-администратор. Он отвечает от имени бухгалтерской компании «СмолБизнес» и знает только то, что опубликовано на её сайте.",
  "This is a real AI administrator. It answers on behalf of SmolBiz, an accounting firm in Smolensk, and knows only what is published on its website. Write in English, Russian or Turkish.",
  "Bu gerçek bir yapay zekâ yöneticisi. Smolensk'teki SmolBiz muhasebe firması adına cevap verir ve yalnızca sitesinde yayınlananları bilir. Türkçe, Rusça veya İngilizce yazabilirsiniz."),
 ("Спросите о ценах, сроках регистрации ООО или ввозном НДС из Беларуси", "Ask about prices, how long it takes to register an LLC, or import VAT on goods from Belarus", "Fiyatları, Rusya'da şirket kurma süresini veya Belarus'tan ithalatta KDV'yi sorun"),
 ("Попросите записать вас на консультацию", "Ask to book a consultation", "Danışmanlık randevusu isteyin"),
 ("Задайте вопрос, которого нет на сайте, — бот передаст его сотруднику", "Ask something the website doesn't cover: the bot will pass it to a staff member", "Sitede olmayan bir şey sorun: bot soruyu bir çalışana devreder"),
 ("СмолБизнес", "SmolBiz", "SmolBiz"),
 ("ИИ-администратор · демо", "AI administrator · demo", "yapay zekâ yöneticisi · demo"),
 ("Здравствуйте! Я администратор компании «СмолБизнес». Подскажу по регистрации бизнеса, бухгалтерии и импорту из Беларуси. Что вас интересует?",
  "Hello! I'm the administrator of SmolBiz. I can help with registering a business in Russia, accounting, and imports from Belarus. What would you like to know?",
  "Merhaba! SmolBiz'in yöneticisiyim. Rusya'da şirket kurma, muhasebe ve Belarus'tan ithalat konularında yardımcı olabilirim. Ne öğrenmek istersiniz?"),
 ("Сколько стоит открыть ООО?", "How much does it cost to open an LLC?", "Rusya'da şirket (OOO) kurmak ne kadar?"),
 ("Как платить НДС при ввозе из Беларуси?", "How is VAT paid on imports from Belarus?", "Belarus'tan ithalatta KDV nasıl ödenir?"),
 ("Хочу на консультацию", "I'd like a consultation", "Danışmanlık almak istiyorum"),
 ("Ваш вопрос", "Your question", "Sorunuz"),
 ("Напишите вопрос…", "Type your question…", "Sorunuzu yazın…"),
 ("Отправить", "Send", "Gönder"),
 ("Демо: не вводите персональные данные. Переписка не сохраняется. В демо используется зарубежная языковая модель; в рабочей версии данные обрабатываются в России.",
  "Demo: do not enter personal data. Conversations are not stored. The demo uses a foreign language model; in the production version data is processed in Russia.",
  "Demo: kişisel veri girmeyin. Yazışmalar kaydedilmez. Demoda yabancı bir dil modeli kullanılır; gerçek sürümde veriler Rusya'da işlenir."),
 ("Живой демо скоро заработает. Пока посмотрите пример диалога выше.", "The live demo is coming soon. Meanwhile, see the sample dialogue above.", "Canlı demo yakında çalışacak. Bu arada yukarıdaki örnek diyaloğa bakın."),
 ("Слишком много сообщений подряд. Попробуйте через минуту.", "Too many messages in a row. Please try again in a minute.", "Arka arkaya çok fazla mesaj. Bir dakika sonra tekrar deneyin."),
 ("Не удалось получить ответ. Попробуйте ещё раз.", "Couldn't get a reply. Please try again.", "Cevap alınamadı. Lütfen tekrar deneyin."),
 ("Лимит демо — 8 вопросов. Чтобы продолжить, оставьте заявку на пилот.", "The demo is limited to 8 questions. To continue, apply for the pilot.", "Demo 8 soruyla sınırlı. Devam etmek için pilota başvurun."),
 ("Администратор печатает…", "The administrator is typing…", "Yönetici yazıyor…"),
 ("Диалог передан сотруднику (в демо — условно)", "Conversation passed to a staff member (simulated in the demo)", "Görüşme bir çalışana devredildi (demoda temsili)"),
 ("Нет соединения. Если вы открыли страницу не на сайте Окошко, демо здесь не работает.", "No connection. The demo only works on the Okoshko website.", "Bağlantı yok. Demo yalnızca Okoshko sitesinde çalışır."),
 # how it works
 ("Как работает Окошко", "How Okoshko works", "Okoshko nasıl çalışır"),
 ("Вы не собираете бота в конструкторе. Мы подключаем готовый пакет для вашей отрасли и наполняем его вашими данными.",
  "You don't build a bot in a constructor. We connect a ready package for your industry and fill it with your data.",
  "Bir bot kurucusunda bot tasarlamazsınız. Sektörünüze hazır bir paketi bağlar, sizin bilgilerinizle doldururuz."),
 ("Подключаем каналы", "We connect the channels", "Kanalları bağlarız"),
 ("Бот в MAX и Telegram от имени вашей компании и окно чата на сайте. Номер и аккаунт остаются вашими.",
  "A bot in MAX and Telegram under your company's name, plus a chat window on your website. The number and account stay yours.",
  "Şirketiniz adına MAX ve Telegram botu, sitenizde bir sohbet penceresi. Numara ve hesap sizde kalır."),
 ("Загружаем ваши знания", "We load your knowledge", "Bilgilerinizi yükleriz"),
 ("Прайс, услуги, частые вопросы, списки документов, график работы. Отвечает только по ним.",
  "Price list, services, FAQ, document checklists, opening hours. It answers only from these.",
  "Fiyat listesi, hizmetler, sık sorulan sorular, belge listeleri, çalışma saatleri. Yalnızca bunlara göre cevap verir."),
 ("Окошко работает", "Okoshko goes to work", "Okoshko çalışmaya başlar"),
 ("Отвечает, записывает, принимает файлы, напоминает клиентам о визитах и сроках.", "It answers, books, accepts files and reminds clients about visits and deadlines.", "Cevap verir, randevu alır, dosya kabul eder, müşterilere ziyaret ve son tarihleri hatırlatır."),
 ("Сложное — сотруднику", "Complex cases go to staff", "Zor sorular çalışana"),
 ("Если ответа нет в ваших материалах, бот не выдумывает, а передаёт диалог человеку.", "If the answer isn't in your materials, the bot doesn't make it up: it hands the conversation to a person.", "Cevap belgelerinizde yoksa bot uydurmaz, görüşmeyi bir insana devreder."),
 # industries
 ("Готовые пакеты для вашей отрасли", "Ready packages for your industry", "Sektörünüze hazır paketler"),
 ("Ядро одно: ответы, заявки, напоминания, передача сотруднику. Пакет добавляет то, что нужно именно вашему бизнесу.",
  "One core: answers, requests, reminders, handoff to staff. The package adds what your business specifically needs.",
  "Çekirdek aynı: cevaplar, talepler, hatırlatmalar, çalışana devir. Paket, işletmenizin özel ihtiyaçlarını ekler."),
 ("Бухгалтерия", "Accounting", "Muhasebe"),
 ("Собирает первичку, напоминает о сроках отчётности, отвечает о стоимости обслуживания, записывает на консультацию.",
  "Collects source documents, reminds of reporting deadlines, answers questions about fees, books consultations.",
  "Belgeleri toplar, beyanname tarihlerini hatırlatır, hizmet ücretlerini cevaplar, danışmanlık randevusu alır."),
 ("Доступно в пилоте", "Available in pilot", "Pilotta mevcut"),
 ("Клиники и салоны красоты", "Clinics and beauty salons", "Klinikler ve güzellik salonları"),
 ("Записывает на приём, подтверждает и напоминает о визите, отвечает о ценах и подготовке.", "Books appointments, confirms and reminds about visits, answers about prices and preparation.", "Randevu alır, ziyareti onaylar ve hatırlatır, fiyat ve hazırlık sorularını cevaplar."),
 ("Юристы и консалтинг", "Lawyers and consulting", "Hukuk ve danışmanlık"),
 ("Проводит первичный опрос, даёт список документов, передаёт дело юристу с кратким резюме.", "Runs an intake interview, gives the document checklist, passes the case to a lawyer with a short summary.", "Ön görüşme yapar, belge listesi verir, dosyayı kısa bir özetle avukata devreder."),
 ("Таможня и открытие бизнеса", "Customs and company setup", "Gümrük ve şirket kurulumu"),
 ("Ведёт клиента из Беларуси по шагам: регистрация, НДС при ввозе, документы.", "Guides a client from Belarus step by step: registration, import VAT, documents.", "Belarus'tan gelen müşteriyi adım adım yönlendirir: kayıt, ithalatta KDV, belgeler."),
 ("Автосервисы", "Car service centers", "Oto servisler"),
 ("Отвечает о стоимости и сроках работ, записывает на удобное время, сообщает о готовности.", "Answers about prices and turnaround, books a convenient time, notifies when the car is ready.", "İşçilik ücretini ve süresini cevaplar, uygun saate randevu verir, araç hazır olunca haber verir."),
 # why
 ("Почему Окошко, а не обычный чат-бот", "Why Okoshko and not an ordinary chatbot", "Neden sıradan bir sohbet botu değil de Okoshko"),
 ("Отвечает только по вашим данным", "Answers only from your data", "Yalnızca sizin bilgilerinizden cevap verir"),
 ("Ответ строится на ваших документах и прайсе. Нет ответа в материалах — вопрос уходит сотруднику, а не придумывается.",
  "Answers are built on your documents and price list. If the answer isn't there, the question goes to staff instead of being invented.",
  "Cevaplar belgelerinize ve fiyat listenize dayanır. Cevap yoksa soru uydurulmaz, çalışana gider."),
 ("MAX и данные в России", "MAX, with data kept in Russia", "MAX ve Rusya'da kalan veriler"),
 ("Работает в национальном мессенджере MAX. Данные хранятся в российских дата-центрах Yandex Cloud, в рамках 152-ФЗ.",
  "Works in MAX, Russia's national messenger. Data is stored in Yandex Cloud data centers in Russia, in line with Federal Law 152-FZ.",
  "Rusya'nın ulusal mesajlaşma uygulaması MAX'ta çalışır. Veriler, 152-FZ yasasına uygun olarak Yandex Cloud'un Rusya'daki veri merkezlerinde saklanır."),
 ("Запуск за день, без программиста", "Launch in a day, no programmer needed", "Bir günde kurulum, yazılımcı gerekmez"),
 ("Готовый отраслевой пакет вместо сценариев в конструкторе. Мы настраиваем, вы проверяете ответы и включаете.",
  "A ready industry package instead of constructor scripts. We set it up, you check the answers and switch it on.",
  "Bot kurucusunda senaryo yerine hazır sektör paketi. Biz kurarız, siz cevapları kontrol edip açarsınız."),
 # pricing
 ("Цены пилотного периода, с НДС. Оплата помесячно, без долгих договоров.", "Pilot-period prices, VAT included. Monthly payment, no long contracts.", "Pilot dönemi fiyatları, KDV dahil. Aylık ödeme, uzun sözleşme yok."),
 ("Старт", "Start", "Start"),
 ("/ мес", "/ mo", "/ ay"),
 ("Бот в MAX или Telegram", "Bot in MAX or Telegram", "MAX veya Telegram botu"),
 ("До 100 диалогов в месяц", "Up to 100 conversations a month", "Ayda 100 görüşmeye kadar"),
 ("До 50 документов в базе знаний", "Up to 50 documents in the knowledge base", "Bilgi tabanında 50 belgeye kadar"),
 ("Передача сотруднику", "Handoff to staff", "Çalışana devir"),
 ("Выбрать", "Choose", "Seç"),
 ("Оптимально", "Best value", "En uygun"),
 ("Бизнес", "Business", "Business"),
 ("MAX, Telegram и окно чата на сайте", "MAX, Telegram and website chat", "MAX, Telegram ve site sohbeti"),
 ("До 300 диалогов в месяц", "Up to 300 conversations a month", "Ayda 300 görüşmeye kadar"),
 ("Запись и напоминания клиентам", "Bookings and client reminders", "Randevu ve müşteri hatırlatmaları"),
 ("Приём документов и файлов", "Document and file intake", "Belge ve dosya kabulü"),
 ("Про", "Pro", "Pro"),
 ("Всё из тарифа Бизнес", "Everything in Business", "Business'taki her şey"),
 ("До 800 диалогов в месяц", "Up to 800 conversations a month", "Ayda 800 görüşmeye kadar"),
 ("Интеграция с amoCRM или Битрикс24", "amoCRM or Bitrix24 integration", "amoCRM veya Bitrix24 entegrasyonu"),
 ("Отчёты по обращениям", "Inquiry reports", "Talep raporları"),
 ("Внедрение под ключ", "Turnkey implementation", "Anahtar teslim kurulum"),
 ("Для сетей клиник, компаний с филиалами и сложными процессами. Стоимость — по оценке проекта, внедрение от 90 000 ₽, сопровождение от 35 000 ₽ в месяц.",
  "For clinic chains, companies with branches and complex processes. Priced per project: implementation from 90,000 ₽, support from 35,000 ₽ a month.",
  "Klinik zincirleri, şubeli ve karmaşık süreçli şirketler için. Fiyat projeye göre: kurulum 90.000 ₽'den, destek ayda 35.000 ₽'den başlar."),
 ("Интеграция с 1С и вашей CRM", "Integration with 1C and your CRM", "1C ve CRM'inizle entegrasyon"),
 ("Сценарии под ваши процессы", "Scenarios built around your processes", "Süreçlerinize özel senaryolar"),
 ("Несколько филиалов и отделов", "Multiple branches and departments", "Birden fazla şube ve departman"),
 ("Гарантированное время реакции (SLA)", "Guaranteed response time (SLA)", "Garantili tepki süresi (SLA)"),
 ("Обсудить проект", "Discuss a project", "Projeyi görüşelim"),
 ("Сверх лимита — 55 ₽ за диалог. Настройка и загрузка ваших материалов — 22 500 ₽ разово. Для участников пилота первый месяц бесплатно.",
  "Above the limit: 55 ₽ per conversation. Setup and loading your materials: 22,500 ₽ one-time. Pilot participants get the first month free.",
  "Limit aşımı: görüşme başına 55 ₽. Kurulum ve belgelerinizin yüklenmesi: tek seferlik 22.500 ₽. Pilot katılımcılarına ilk ay ücretsiz."),
 # faq
 ("Частые вопросы", "FAQ", "Sık sorulan sorular"),
 ("Что будет, если бот не знает ответа?", "What if the bot doesn't know the answer?", "Bot cevabı bilmezse ne olur?"),
 ("Он честно скажет, что уточнит, и передаст диалог вашему сотруднику в MAX или на почту. Клиент не получит выдуманный ответ.",
  "It will honestly say it needs to check and pass the conversation to your staff via MAX or email. The client never gets a made-up answer.",
  "Dürüstçe kontrol edeceğini söyler ve görüşmeyi MAX veya e-posta ile çalışanınıza devreder. Müşteri uydurma bir cevap almaz."),
 ("Нужен ли нам программист?", "Do we need a programmer?", "Yazılımcıya ihtiyacımız var mı?"),
 ("Нет. Мы подключаем MAX и сайт, загружаем ваши материалы и проверяем ответы вместе с вами. Вам нужно только подтвердить аккаунт компании в MAX.",
  "No. We connect MAX and your website, load your materials and check the answers with you. You only need to verify your company account in MAX.",
  "Hayır. MAX'ı ve sitenizi bağlar, belgelerinizi yükler, cevapları sizinle birlikte kontrol ederiz. Sizin yapmanız gereken tek şey MAX'ta şirket hesabınızı doğrulamak."),
 ("Где хранятся данные клиентов?", "Where is client data stored?", "Müşteri verileri nerede saklanıyor?"),
 ("В российских дата-центрах Yandex Cloud. С каждой компанией заключаем договор с поручением на обработку персональных данных.",
  "In Yandex Cloud data centers in Russia. With every company we sign a contract that includes a personal data processing agreement.",
  "Yandex Cloud'un Rusya'daki veri merkezlerinde. Her şirketle kişisel verilerin işlenmesine ilişkin bir sözleşme imzalarız."),
 ("Какие мессенджеры поддерживаются?", "Which messengers are supported?", "Hangi mesajlaşma uygulamaları destekleniyor?"),
 ("MAX, Telegram и окно чата на сайте. Клиентам из Беларуси удобнее Telegram и сайт. WhatsApp обсуждаем отдельно, с учётом ограничений, которые на него действуют в России.",
  "MAX, Telegram and a chat window on your website. Clients from Belarus usually prefer Telegram and the website. WhatsApp is discussed separately, given the restrictions it faces in Russia.",
  "MAX, Telegram ve sitenizdeki sohbet penceresi. Belaruslu müşteriler genelde Telegram'ı ve siteyi tercih eder. WhatsApp, Rusya'daki kısıtlamalar nedeniyle ayrıca görüşülür."),
 ("Как проходит пилот?", "How does the pilot work?", "Pilot nasıl işliyor?"),
 ("Первый месяц бесплатно: настраиваем пакет для вашей отрасли, вы смотрите реальные диалоги. Решение о подписке — после.",
  "The first month is free: we set up the package for your industry and you review real conversations. You decide on a subscription afterwards.",
  "İlk ay ücretsiz: sektörünüze göre paketi kurarız, siz gerçek görüşmeleri izlersiniz. Abonelik kararını sonra verirsiniz."),
 # pilot
 ("Станьте пилотной компанией", "Become a pilot company", "Pilot şirket olun"),
 ("Берём в пилот ограниченное число компаний из бухгалтерии, медицины и бьюти-сферы.", "We are taking a limited number of accounting, medical and beauty businesses into the pilot.", "Pilota muhasebe, sağlık ve güzellik sektörlerinden sınırlı sayıda şirket alıyoruz."),
 ("Первый месяц бесплатно", "First month free", "İlk ay ücretsiz"),
 ("Настройка под ваш прайс и документы", "Set up around your price list and documents", "Fiyat listenize ve belgelerinize göre kurulum"),
 ("Личная поддержка команды на запуске", "Personal support from the team at launch", "Kurulumda ekipten birebir destek"),
 ("Имя", "Name", "Ad"),
 ("Компания", "Company", "Şirket"),
 ("Отрасль", "Industry", "Sektör"),
 ("Клиника", "Clinic", "Klinik"),
 ("Салон красоты", "Beauty salon", "Güzellik salonu"),
 ("Автосервис", "Car service", "Oto servis"),
 ("Другое", "Other", "Diğer"),
 ("Тариф", "Plan", "Paket"),
 ("Пока не знаю", "Not sure yet", "Henüz bilmiyorum"),
 ("Телефон или MAX", "Phone, MAX or Telegram", "Telefon, MAX veya Telegram"),
 ("Город", "City", "Şehir"),
 ("Что хотите доверить Окошку?", "What would you like Okoshko to handle?", "Okoshko'ya hangi işi bırakmak istersiniz?"),
 ("Например: отвечать на вопросы о ценах и записывать клиентов вечером и в выходные", "For example: answer price questions and book clients in the evenings and at weekends", "Örneğin: akşamları ve hafta sonları fiyat sorularını cevaplamak ve randevu almak"),
 ("Отправить заявку", "Send application", "Başvuruyu gönder"),
 ("Заявка готова. Отправьте её письмом на", "Your application is ready. Send it by email to", "Başvurunuz hazır. E-postayla şu adrese gönderin:"),
 ("— ответим в течение рабочего дня.", "— we'll reply within one business day.", "— bir iş günü içinde cevap veririz."),
 ("Открыть письмо", "Open email", "E-postayı aç"),
 ("Скопировать текст", "Copy text", "Metni kopyala"),
 ("Скопировано", "Copied", "Kopyalandı"),
 ("Не удалось скопировать — выделите текст вручную", "Couldn't copy: please select the text manually", "Kopyalanamadı, metni elle seçin"),
 ("Заполните имя, компанию и телефон.", "Please fill in your name, company and phone.", "Lütfen ad, şirket ve telefon alanlarını doldurun."),
 ("Заявка на пилот Окошко", "Okoshko pilot application", "Okoshko pilot başvurusu"),
 ("Задача", "Task", "İhtiyaç"),
 ("Пилот Окошко: ", "Okoshko pilot: ", "Okoshko pilot: "),
 ("ИИ-администратор для малого бизнеса. Продукт SiyahKare.", "AI administrator for small businesses. A SiyahKare product.", "Küçük işletmeler için yapay zekâ yöneticisi. Bir SiyahKare ürünü."),
 ("Почта: onurmutlu@gmail.com", "Email: onurmutlu@gmail.com", "E-posta: onurmutlu@gmail.com"),
 # scripted hero dialogues
 ("Юристы", "Lawyers", "Hukuk"),
 ("Таможня", "Customs", "Gümrük"),
 ("Медицинский центр", "Medical center", "Tıp merkezi"),
 ("Юридическая фирма", "Law firm", "Hukuk bürosu"),
 ("Сопровождение ВЭД", "Foreign trade support", "Dış ticaret desteği"),
 ("Добрый вечер! Хочу открыть ИП. Какие документы нужны?", "Good evening! I want to register as a sole proprietor. What documents do I need?", "İyi akşamlar! Şahıs şirketi açmak istiyorum. Hangi belgeler gerekiyor?"),
 ("Здравствуйте! Нужны паспорт и ИНН, заявление на регистрацию подготовим мы. Записать вас на бесплатную консультацию?", "Hello! You'll need your passport and tax ID; we'll prepare the registration form. Shall I book you a free consultation?", "Merhaba! Pasaport ve vergi numarası yeterli, başvuru formunu biz hazırlarız. Sizi ücretsiz danışmanlığa yazayım mı?"),
 ("Да, завтра после обеда", "Yes, tomorrow afternoon", "Evet, yarın öğleden sonra"),
 ("Свободно завтра в 14:00 и 16:30. Записываю на 14:00?", "Tomorrow 2:00 pm and 4:30 pm are free. Shall I book 2:00 pm?", "Yarın 14:00 ve 16:30 boş. 14:00'e yazayım mı?"),
 ("Да", "Yes", "Evet"),
 ("Готово: завтра, 14:00. Утром пришлю напоминание в MAX.", "Done: tomorrow, 2:00 pm. I'll send a reminder in MAX in the morning.", "Tamam: yarın 14:00. Sabah MAX'tan hatırlatma gönderirim."),
 ("Сколько стоит приём гастроэнтеролога?", "How much is a gastroenterologist appointment?", "Gastroenteroloji muayenesi ne kadar?"),
 ("Первичный приём — 2 400 ₽. Ближайшие окна: четверг 9:30 и пятница 17:00.", "A first appointment is 2,400 ₽. Next slots: Thursday 9:30 am and Friday 5:00 pm.", "İlk muayene 2.400 ₽. En yakın boşluklar: perşembe 9:30 ve cuma 17:00."),
 ("Четверг подойдёт. Нужно что-то взять?", "Thursday works. Should I bring anything?", "Perşembe uygun. Yanımda bir şey getireyim mi?"),
 ("Паспорт и результаты прошлых анализов, если есть.", "Your passport and any previous test results.", "Pasaportunuz ve varsa önceki tahlil sonuçlarınız."),
 ("Записала вас на четверг, 9:30. Напомню накануне вечером.", "Booked you for Thursday, 9:30 am. I'll remind you the evening before.", "Sizi perşembe 9:30'a yazdım. Bir gün önce akşam hatırlatırım."),
 ("Поставщик прислал претензию на 380 тысяч. Что делать?", "A supplier sent us a claim for 380,000 ₽. What should we do?", "Bir tedarikçi 380 bin rublelik ihtarname gönderdi. Ne yapmalıyız?"),
 ("Подскажите, когда пришла претензия и есть ли у вас договор с этим поставщиком?", "When did the claim arrive, and do you have a contract with this supplier?", "İhtarname ne zaman geldi ve bu tedarikçiyle sözleşmeniz var mı?"),
 ("Неделю назад, договор есть", "A week ago, and yes, we have a contract", "Bir hafta önce, sözleşme var"),
 ("Пришлите сюда договор и претензию. Передаю вопрос юристу Анне Сергеевне — она ответит сегодня до 18:00.", "Please send the contract and the claim here. I'm passing this to our lawyer, Anna, who will reply today by 6:00 pm.", "Sözleşmeyi ve ihtarnameyi buraya gönderin. Konuyu avukatımız Anna Hanım'a iletiyorum, bugün 18:00'e kadar dönüş yapacak."),
 ("Диалог передан сотруднику", "Conversation passed to staff", "Görüşme çalışana devredildi"),
 ("Везём оборудование из Минска. Где платить НДС?", "We're bringing equipment from Minsk. Where do we pay VAT?", "Minsk'ten ekipman getiriyoruz. KDV'yi nereye ödeyeceğiz?"),
 ("При ввозе из Беларуси НДС платится не на таможне, а в налоговую: декларация и оплата до 20-го числа следующего месяца.", "For imports from Belarus, VAT is paid to the tax office, not at customs: the return and payment are due by the 20th of the following month.", "Belarus'tan ithalatta KDV gümrükte değil, vergi dairesine ödenir: beyanname ve ödeme izleyen ayın 20'sine kadar."),
 ("А документы кто подготовит?", "Who will prepare the documents?", "Belgeleri kim hazırlayacak?"),
 ("Мы: декларацию и заявление о ввозе товаров. Пришлите договор и накладную — передам специалисту.", "We will: the return and the import declaration. Send the contract and the waybill and I'll pass them to a specialist.", "Biz hazırlarız: beyanname ve ithalat bildirimi. Sözleşmeyi ve irsaliyeyi gönderin, uzmana ileteyim."),
 ("Сколько стоит заменить передние колодки на Kia Rio?", "How much to replace the front brake pads on a Kia Rio?", "Kia Rio'nun ön balatalarını değiştirmek ne kadar?"),
 ("Работа — 1 500 ₽, около часа. Колодки можно привезти свои или купить у нас.", "Labour is 1,500 ₽, about an hour. You can bring your own pads or buy them from us.", "İşçilik 1.500 ₽, yaklaşık bir saat. Balataları kendiniz getirebilir ya da bizden alabilirsiniz."),
 ("Есть время в субботу?", "Any time on Saturday?", "Cumartesi uygun saat var mı?"),
 ("В субботу свободно в 10:00 и 13:00. Записать на 10:00?", "Saturday 10:00 am and 1:00 pm are free. Book 10:00 am?", "Cumartesi 10:00 ve 13:00 boş. 10:00'a yazayım mı?"),
 ("Записал. Напомню в пятницу вечером.", "Booked. I'll remind you on Friday evening.", "Yazdım. Cuma akşamı hatırlatırım."),
]

CYR = re.compile(r"[А-Яа-яЁё]")


def build(lang, idx):
    s = SRC.read_text(encoding="utf-8")
    s = s.replace('<html lang="ru">', f'<html lang="{lang}">', 1)
    s = s.replace('data-l="ru" aria-current="page"', 'data-l="ru"')
    # longest first so a short segment never eats part of a longer one
    for row in sorted(T, key=lambda r: -len(r[0])):
        ru, out = row[0], row[idx]
        esc = re.escape(ru)
        s = re.sub(r">(\s*)" + esc + r"(\s*)<", lambda m: ">" + m.group(1) + out + m.group(2) + "<", s)
        s = s.replace(f'"{ru}"', '"' + out.replace('"', "&quot;") + '"')
        s = s.replace(f"'{ru}'", "'" + out.replace("\\", "\\\\").replace("'", "\\'") + "'")
    s = s.replace(f'data-l="{lang}"', f'data-l="{lang}" aria-current="page"')
    # anything Cyrillic left outside the design comment and the language name is an untranslated string
    body = s.split("*/", 1)[1]
    left = sorted(set(m.group(0) for m in re.finditer(r"[^<>'\"\n]*[А-Яа-яЁё][^<>'\"\n]*", body)))
    if left:
        raise SystemExit(f"{lang}: untranslated:\n" + "\n".join(left))
    out = Path("public") / lang / "index.html"
    out.parent.mkdir(exist_ok=True)
    out.write_text(s, encoding="utf-8")
    print("wrote", out)


ru = SRC.read_text(encoding="utf-8")
if 'data-l="ru" aria-current' not in ru:
    SRC.write_text(ru.replace('data-l="ru"', 'data-l="ru" aria-current="page"', 1), encoding="utf-8")
build("en", 1)
build("tr", 2)
