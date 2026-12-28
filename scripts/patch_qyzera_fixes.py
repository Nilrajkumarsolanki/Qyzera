# -*- coding: utf-8 -*-
import json, io, glob, re

def load(p): return json.load(open(p, encoding='utf-8'))
def dump(p, d): json.dump(d, open(p, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)

LANGS = ['ar','bn','de','es','fr','gu','hi','id','it','ja','ko','nl','pl','pt','ru','th','tr','vi','zh']

# ---------- 1. toolui_trans.json: Custom:/Clear fixes + QR UPI/WhatsApp labels ----------
tui = load('scripts/toolui_trans.json')
custom_fix = {'hi':'कस्टम:','de':'Benutzerdefiniert:','es':'Personalizado:','fr':'Personnalisé:','it':'Personalizzato:','ru':'Свой размер:','ko':'사용자 지정:','zh':'自定义:','vi':'Tùy chỉnh:','id':'Kustom:','pl':'Niestandardowy:','tr':'Özel:'}
clear_fix = {'hi':'साफ़ करें','de':'Zurücksetzen','es':'Borrar','fr':'Effacer','it':'Cancella','pt':'Limpar','ru':'Очистить','ko':'지우기','th':'ล้าง','vi':'Xóa','id':'Bersihkan','nl':'Wissen','pl':'Wyczyść','tr':'Temizle','bn':'মুছে ফেলুন','ar':'مسح'}
qr_labels = {
 'UPI Payment': {'hi':'UPI पेमेंट','bn':'UPI পেমেন্ট','gu':'UPI પેમેન્ટ','de':'UPI-Zahlung','es':'Pago UPI','fr':'Paiement UPI','id':'Pembayaran UPI','it':'Pagamento UPI','ja':'UPI 送金','ko':'UPI 결제','nl':'UPI-betaling','pl':'Płatność UPI','pt':'Pagamento UPI','ru':'Платёж UPI','th':'ชำระเงินด้วย UPI','tr':'UPI Ödemesi','vi':'Thanh toán UPI','zh':'UPI 付款','ar':'دفع عبر UPI'},
 'Payee name': {'hi':'प्राप्तकर्ता का नाम','bn':'প্রাপকের নাম','gu':'લેનારનું નામ','de':'Empfängername','es':'Nombre del beneficiario','fr':'Nom du bénéficiaire','id':'Nama penerima','it':'Nome del beneficiario','ja':'受取人の名前','ko':'받는 사람 이름','nl':'Naam ontvanger','pl':'Nazwa odbiorcy','pt':'Nome do beneficiário','ru':'Имя получателя','th':'ชื่อผู้รับเงิน','tr':'Alıcının adı','vi':'Tên người nhận','zh':'收款人姓名','ar':'اسم المستفيد'},
 'Amount (₹)': {'hi':'रकम (₹)','bn':'পরিমাণ (₹)','gu':'રકમ (₹)','de':'Betrag (₹)','es':'Importe (₹)','fr':'Montant (₹)','id':'Jumlah (₹)','it':'Importo (₹)','ja':'金額 (₹)','ko':'금액 (₹)','nl':'Bedrag (₹)','pl':'Kwota (₹)','pt':'Valor (₹)','ru':'Сумма (₹)','th':'จำนวนเงิน (₹)','tr':'Tutar (₹)','vi':'Số tiền (₹)','zh':'金额 (₹)','ar':'المبلغ (₹)'},
 'Note (optional)': {'hi':'नोट (वैकल्पिक)','bn':'নোট (ঐচ্ছিক)','gu':'નોંધ (વૈકલ્પિક)','de':'Notiz (optional)','es':'Nota (opcional)','fr':'Note (facultatif)','id':'Catatan (opsional)','it':'Nota (facoltativa)','ja':'メモ (任意)','ko':'메모 (선택)','nl':'Notitie (optioneel)','pl':'Notatka (opcjonalnie)','pt':'Nota (opcional)','ru':'Примечание (необязательно)','th':'โน้ต (ไม่บังคับ)','tr':'Not (isteğe bağlı)','vi':'Ghi chú (tùy chọn)','zh':'备注（可选）','ar':'ملاحظة (اختياري)'},
 'WhatsApp number': {'hi':'व्हाट्सएप नंबर','bn':'হোয়াটসঅ্যাপ নম্বর','gu':'વોટ્સએપ નંબર','de':'WhatsApp-Nummer','es':'Número de WhatsApp','fr':'Numéro WhatsApp','id':'Nomor WhatsApp','it':'Numero WhatsApp','ja':'WhatsApp番号','ko':'WhatsApp 번호','nl':'WhatsApp-nummer','pl':'Numer WhatsApp','pt':'Número de WhatsApp','ru':'Номер WhatsApp','th':'หมายเลข WhatsApp','tr':'WhatsApp numarası','vi':'Số WhatsApp','zh':'WhatsApp 号码','ar':'رقم واتساب'},
 'Message (optional)': {'hi':'मैसेज (वैकल्पिक)','bn':'মেসেজ (ঐচ্ছিক)','gu':'સંદેશ (વૈકલ્પિક)','de':'Nachricht (optional)','es':'Mensaje (opcional)','fr':'Message (facultatif)','id':'Pesan (opsional)','it':'Messaggio (facoltativo)','ja':'メッセージ (任意)','ko':'메시지 (선택)','nl':'Bericht (optioneel)','pl':'Wiadomość (opcjonalnie)','pt':'Mensagem (opcional)','ru':'Сообщение (необязательно)','th':'ข้อความ (ไม่บังคับ)','tr':'Mesaj (isteğe bağlı)','vi':'Tin nhắn (tùy chọn)','zh':'消息（可选）','ar':'رسالة (اختياري)'},
}
n_custom=n_clear=n_qr=0
for l in LANGS:
    d = tui[l]
    if l in custom_fix and d.get('Custom:') != custom_fix[l]: d['Custom:'] = custom_fix[l]; n_custom+=1
    if l in clear_fix and d.get('Clear') != clear_fix[l]: d['Clear'] = clear_fix[l]; n_clear+=1
    for en, tr in qr_labels.items():
        if d.get(en) != tr: d[en] = tr; n_qr+=1
dump('scripts/toolui_trans.json', tui)
print('toolui: custom fixed', n_custom, '| clear fixed', n_clear, '| qr labels set', n_qr)

# ---------- 2. js_trans.json: Saved!/Merged! per lang ----------
js = load('scripts/js_trans.json')
saved = {'hi':'सेव हो गया!','bn':'সেভ হয়েছে!','gu':'સેવ થયું!','de':'Gespeichert!','es':'¡Guardado!','fr':'Enregistré !','id':'Tersimpan!','it':'Salvato!','ja':'保存しました！','ko':'저장됨!','nl':'Opgeslagen!','pl':'Zapisano!','pt':'Salvo!','ru':'Сохранено!','th':'บันทึกแล้ว!','tr':'Kaydedildi!','vi':'Đã lưu!','zh':'已保存！','ar':'تم الحفظ!'}
merged = {'hi':'मर्ज हो गया!','bn':'মার্জ হয়েছে!','gu':'મર્જ થયું!','de':'Zusammengeführt!','es':'¡Fusionado!','fr':'Fusionné !','id':'Digabung!','it':'Unito!','ja':'結合しました！','ko':'병합됨!','nl':'Samengevoegd!','pl':'Połączono!','pt':'Mesclado!','ru':'Объединено!','th':'รวมแล้ว!','tr':'Birleştirildi!','vi':'Đã gộp!','zh':'已合并！','ar':'تم الدمج!'}
ns=nm=0
for l in LANGS:
    if js[l].get('Saved!') != saved[l]: js[l]['Saved!'] = saved[l]; ns+=1
    if js[l].get('Merged!') != merged[l]: js[l]['Merged!'] = merged[l]; nm+=1
dump('scripts/js_trans.json', js)
print('js_trans: Saved! set', ns, '| Merged! set', nm)

# ---------- 3. tr_*.json: faq_mobile_q (15 dup langs), qr sub+desc (19), gu titles ----------
faq_new = {
 'ar':'هل تعمل موقع QYZERA كاملاً على هاتفي؟','bn':'QYZERA-র পুরো ওয়েবসাইট কি আমার ফোনে কাজ করে?',
 'de':'Funktioniert die gesamte QYZERA-Website auch auf meinem Handy?','es':'¿Funciona todo el sitio web de QYZERA en mi móvil?',
 'fr':'Tout le site QYZERA fonctionne-t-il aussi sur mon téléphone ?','id':'Apakah seluruh situs web QYZERA berjalan di ponsel saya?',
 'it':'Tutto il sito QYZERA funziona anche sul mio telefono?','ja':'QYZERAのサイト全体はスマホでも使えますか?',
 'nl':'Werkt de hele QYZERA-website ook op mijn telefoon?','pt':'O site inteiro do QYZERA funciona no meu telemóvel?',
 'ru':'Работает ли весь сайт QYZERA на моём телефоне?','th':'เว็บไซต์ QYZERA ทั้งหมดใช้ได้บนโทรศัพท์ของฉันไหม?',
 'tr':'QYZERA web sitesinin tamamı telefonumda çalışır mı?','vi':'Toàn bộ website QYZERA có chạy trên điện thoại của tôi không?',
 'zh':'QYZERA 整个网站在手机上也能用吗?',
}
qr_sub = {
 'hi':'लिंक, टेक्स्ट, वाईफ़ाई, फ़ोन नंबर, UPI पेमेंट या व्हाट्सएप चैट के लिए हमेशा चलने वाला QR कोड बनाएं। मुफ़्त, हाई-रेज़ोल्यूशन PNG और SVG डाउनलोड, कोई एक्सपायरी नहीं, कोई वॉटरमार्क नहीं, कोई साइन-अप नहीं।',
 'bn':'লিংক, টেক্সট, ওয়াই-ফাই, ফোন নম্বর, UPI পেমেন্ট বা WhatsApp চ্যাটের জন্য স্থায়ী QR কোড তৈরি করুন। ফ্রি, উচ্চ-রেজোলিউশন PNG ও SVG ডাউনলোড, কোনো মেয়াদ নেই, কোনো ওয়াটারমার্ক নেই, কোনো সাইন-আপ নেই।',
 'gu':'લિંક, ટેક્સ્ટ, વાઈ-ફાઈ, ફોન નંબર, UPI પેમેન્ટ અથવા WhatsApp ચેટ માટે કાયમી QR કોડ બનાવો. મફત, હાઈ-રેઝોલ્યુશન PNG અને SVG ડાઉનલોડ, કોઈ સમાપ્તિ નહીં, કોઈ વોટરમાર્ક નહીં, કોઈ સાઈન-અપ નહીં.',
 'de':'Erstellen Sie einen dauerhaften QR-Code für Link, Text, WLAN, Telefonnummer, UPI-Zahlung oder WhatsApp-Chat. Kostenlos, hochauflösender PNG- und SVG-Download, kein Ablauf, kein Wasserzeichen, keine Registrierung.',
 'es':'Crea un código QR permanente para un enlace, texto, Wi-Fi, número de teléfono, pago UPI o chat de WhatsApp. Gratis, descarga en PNG y SVG de alta resolución, sin caducidad, sin marca de agua, sin registro.',
 'fr':'Créez un QR code permanent pour un lien, du texte, le Wi-Fi, un numéro de téléphone, un paiement UPI ou une discussion WhatsApp. Gratuit, téléchargement PNG et SVG en haute résolution, sans expiration, sans filigrane, sans inscription.',
 'id':'Buat kode QR permanen untuk tautan, teks, Wi-Fi, nomor telepon, pembayaran UPI, atau obrolan WhatsApp. Gratis, unduhan PNG dan SVG resolusi tinggi, tanpa masa berlaku, tanpa tanda air, tanpa pendaftaran.',
 'it':'Crea un codice QR permanente per un link, testo, Wi-Fi, numero di telefono, pagamento UPI o chat WhatsApp. Gratuito, download PNG e SVG in alta risoluzione, senza scadenza, senza filigrana, senza registrazione.',
 'ja':'リンク、テキスト、Wi-Fi、電話番号、UPI送金、WhatsAppチャット用の永久QRコードを作成。無料、高解像度のPNG・SVGダウンロード、期限切れなし、透かしなし、登録不要。',
 'ko':'링크, 텍스트, Wi-Fi, 전화번호, UPI 결제 또는 WhatsApp 채팅용 영구 QR 코드를 만드세요. 무료, 고해상도 PNG 및 SVG 다운로드, 만료 없음, 워터마크 없음, 가입 없음.',
 'nl':'Maak een permanente QR-code voor een link, tekst, wifi, telefoonnummer, UPI-betaling of WhatsApp-chat. Gratis, hoogwaardige PNG- en SVG-download, geen vervaldatum, geen watermerk, geen registratie.',
 'pl':'Utwórz trwały kod QR dla linku, tekstu, Wi-Fi, numeru telefonu, płatności UPI lub czatu WhatsApp. Za darmo, pobieranie PNG i SVG w wysokiej rozdzielczości, bez wygasania, bez znaku wodnego, bez rejestracji.',
 'pt':'Crie um código QR permanente para link, texto, Wi-Fi, número de telefone, pagamento UPI ou conversa no WhatsApp. Grátis, download em PNG e SVG de alta resolução, sem expiração, sem marca-dágua, sem registo.',
 'ru':'Создайте постоянный QR-код для ссылки, текста, Wi-Fi, номера телефона, платежа UPI или чата WhatsApp. Бесплатно, скачивание в PNG и SVG высокого разрешения, без срока действия, без водяных знаков, без регистрации.',
 'th':'สร้าง QR code แบบถาวรสำหรับลิงก์ ข้อความ Wi-Fi เบอร์โทร การชำระเงิน UPI หรือแชท WhatsApp ฟรี ดาวน์โหลด PNG และ SVG ความละเอียดสูง ไม่มีวันหมดอายุ ไม่มีลายน้ำ ไม่ต้องสมัครสมาชิก',
 'tr':'Bağlantı, metin, Wi-Fi, telefon numarası, UPI ödemesi veya WhatsApp sohbeti için kalıcı QR kodu oluşturun. Ücretsiz, yüksek çözünürlüklü PNG ve SVG indirme, son kullanma yok, filigran yok, kayıt yok.',
 'vi':'Tạo mã QR vĩnh viễn cho liên kết, văn bản, Wi-Fi, số điện thoại, thanh toán UPI hoặc trò chuyện WhatsApp. Miễn phí, tải xuống PNG và SVG độ phân giải cao, không hết hạn, không mờ chữ, không cần đăng ký.',
 'zh':'为链接、文本、Wi-Fi、电话号码、UPI 付款或 WhatsApp 聊天生成永久二维码。免费下载高分辨率 PNG 和 SVG，不过期，无水印，无需注册。',
 'ar':'أنشئ رمز QR دائمًا لرابط أو نص أو شبكة Wi-Fi أو رقم هاتف أو دفع UPI أو محادثة WhatsApp. مجاني، تنزيل PNG و SVG عالي الدقة، بدون انتهاء صلاحية، بدون علامة مائية، بدون تسجيل.',
}
qr_desc = {
 'hi':'लिंक, टेक्स्ट, वाईफ़ाई, फ़ोन नंबर, UPI पेमेंट और व्हाट्सएप चैट के लिए QR कोड बनाएं। मुफ़्त QR कोड जेनरेटर, PNG और SVG डाउनलोड, कोई एक्सपायरी नहीं, कोई वॉटरमार्क नहीं, कोई साइन-अप नहीं।',
 'bn':'লিংক, টেক্সট, ওয়াই-ফাই, ফোন নম্বর, UPI পেমেন্ট এবং WhatsApp চ্যাটের জন্য QR কোড তৈরি করুন। ফ্রি QR কোড জেনারেটর, PNG ও SVG ডাউনলোড, কোনো মেয়াদ নেই, কোনো ওয়াটারমার্ক নেই, কোনো সাইন-আপ নেই।',
 'gu':'લિંક, ટેક્સ્ટ, વાઈ-ફાઈ, ફોન નંબર, UPI પેમેન્ટ અને WhatsApp ચેટ માટે QR કોડ બનાવો. મફત QR કોડ જનરેટર, PNG અને SVG ડાઉનલોડ, કોઈ સમાપ્તિ નહીં, કોઈ વોટરમાર્ક નહીં, કોઈ સાઈન-અપ નહીં.',
 'de':'QR-Codes für Links, Text, WLAN, Telefonnummern, UPI-Zahlungen und WhatsApp-Chats erstellen. Kostenloser QR-Code-Generator mit PNG- und SVG-Download, kein Ablauf, kein Wasserzeichen, keine Registrierung.',
 'es':'Crea códigos QR para enlaces, texto, Wi-Fi, números de teléfono, pagos UPI y chats de WhatsApp. Generador de códigos QR gratuito con descarga PNG y SVG, sin caducidad, sin marca de agua, sin registro.',
 'fr':'Créez des QR codes pour liens, texte, Wi-Fi, numéros de téléphone, paiements UPI et discussions WhatsApp. Générateur de QR code gratuit avec téléchargement PNG et SVG, sans expiration, sans filigrane, sans inscription.',
 'id':'Buat kode QR untuk tautan, teks, Wi-Fi, nomor telepon, pembayaran UPI, dan obrolan WhatsApp. Generator kode QR gratis dengan unduhan PNG dan SVG, tanpa masa berlaku, tanpa tanda air, tanpa pendaftaran.',
 'it':'Crea codici QR per link, testo, Wi-Fi, numeri di telefono, pagamenti UPI e chat WhatsApp. Generatore di codici QR gratuito con download PNG e SVG, senza scadenza, senza filigrana, senza registrazione.',
 'ja':'リンク、テキスト、Wi-Fi、電話番号、UPI送金、WhatsAppチャットのQRコードを作成。無料のQRコードジェネレーター、PNG・SVGダウンロード、期限切れなし、透かしなし、登録不要。',
 'ko':'링크, 텍스트, Wi-Fi, 전화번호, UPI 결제, WhatsApp 채팅용 QR 코드를 만드세요. 무료 QR 코드 생성기, PNG 및 SVG 다운로드, 만료 없음, 워터마크 없음, 가입 없음.',
 'nl':'Maak QR-codes voor links, tekst, wifi, telefoonnummers, UPI-betalingen en WhatsApp-chats. Gratis QR-codegenerator met PNG- en SVG-download, geen vervaldatum, geen watermerk, geen registratie.',
 'pl':'Twórz kody QR dla linków, tekstu, Wi-Fi, numerów telefonu, płatności UPI i czatów WhatsApp. Darmowy generator kodów QR z pobieraniem PNG i SVG, bez wygasania, bez znaku wodnego, bez rejestracji.',
 'pt':'Crie códigos QR para links, texto, Wi-Fi, números de telefone, pagamentos UPI e conversas no WhatsApp. Gerador de código QR gratuito com download PNG e SVG, sem expiração, sem marca-dágua, sem registo.',
 'ru':'Создавайте QR-коды для ссылок, текста, Wi-Fi, номеров телефона, платежей UPI и чатов WhatsApp. Бесплатный генератор QR-кодов со скачиванием PNG и SVG, без срока действия, без водяных знаков, без регистрации.',
 'th':'สร้าง QR code สำหรับลิงก์ ข้อความ Wi-Fi เบอร์โทร การชำระเงิน UPI และแชท WhatsApp เครื่องมือสร้าง QR code ฟรี ดาวน์โหลด PNG และ SVG ไม่มีวันหมดอายุ ไม่มีลายน้ำ ไม่ต้องสมัครสมาชิก',
 'tr':'Bağlantılar, metin, Wi-Fi, telefon numaraları, UPI ödemeleri ve WhatsApp sohbetleri için QR kodları oluşturun. Ücretsiz QR kod oluşturucu, PNG ve SVG indirme, son kullanma yok, filigran yok, kayıt yok.',
 'vi':'Tạo mã QR cho liên kết, văn bản, Wi-Fi, số điện thoại, thanh toán UPI và trò chuyện WhatsApp. Trình tạo mã QR miễn phí với tải xuống PNG và SVG, không hết hạn, không mờ chữ, không cần đăng ký.',
 'zh':'为链接、文本、Wi-Fi、电话号码、UPI 付款和 WhatsApp 聊天创建二维码。免费二维码生成器，支持 PNG 和 SVG 下载，不过期，无水印，无需注册。',
 'ar':'أنشئ رموز QR للروابط والنصوص وشبكات Wi-Fi وأرقام الهواتف ومدفوعات UPI ومحادثات WhatsApp. مولد رموز QR مجاني مع تنزيل PNG و SVG، بدون انتهاء صلاحية، بدون علامة مائية، بدون تسجيل.',
}
gu_titles = {
 'jpg-to-pdf':'JPG ને PDF માં બદલો — મફત, અપલોડ નહીં, વોટરમાર્ક નહીં | QYZERA',
 'pdf-to-jpg':'PDF ને JPG માં બદલો — મફત, અપલોડ નહીં, વોટરમાર્ક નહીં | QYZERA',
 'compress-pdf':'PDF કોમ્પ્રેસ કરો — મફત, અપલોડ નહીં, વોટરમાર્ક નહીં | QYZERA',
 'compress-image':'ઈમેજ કોમ્પ્રેસ કરો — મફત, અપલોડ નહીં, વોટરમાર્ક નહીં | QYZERA',
 'merge-pdf':'PDF મર્જ કરો — મફત, અપલોડ નહીં, વોટરમાર્ક નહીં | QYZERA',
 'edit-pdf':'PDF એડિટ કરો — મફત, અપલોડ નહીં, વોટરમાર્ક નહીં | QYZERA',
 'passport-photo':'પાસપોર્ટ ફોટો બનાવો — મફત, અપલોડ નહીં, વોટરમાર્ક નહીં | QYZERA',
 'convert-images':'ઈમેજ કન્વર્ટ કરો — મફત, અપલોડ નહીં, વોટરમાર્ક નહીં | QYZERA',
 'resume-builder':'રિઝ્યુમે બિલ્ડર — મફત, અપલોડ નહીં, વોટરમાર્ક નહીં | QYZERA',
 'qr-generator':'QR કોડ બનાવો — મફત, અપલોડ નહીં, વોટરમાર્ક નહીં | QYZERA',
 'invoice-generator':'ઈનવોઇસ બનાવો — મફત, અપલોડ નહીં, વોટરમાર્ક નહીં | QYZERA',
}
n_faq=n_sub=n_desc=n_tit=0
for f in sorted(glob.glob('scripts/tr_*.json')):
    l = f.split('_')[1].split('.')[0]
    d = load(f)
    if l in faq_new and d.get('faq_mobile_q') != faq_new[l]:
        d['faq_mobile_q'] = faq_new[l]; n_faq+=1
    if l in qr_sub and d['tools']['qr-generator'].get('sub') != qr_sub[l]:
        d['tools']['qr-generator']['sub'] = qr_sub[l]; n_sub+=1
    if l in qr_desc and d['tools']['qr-generator'].get('desc') != qr_desc[l]:
        d['tools']['qr-generator']['desc'] = qr_desc[l]; n_desc+=1
    if l == 'gu':
        for t, v in gu_titles.items():
            if d['tools'][t].get('title') != v: d['tools'][t]['title'] = v; n_tit+=1
    dump(f, d)
print('tr: faq_mobile_q updated', n_faq, '| qr sub', n_sub, '| qr desc', n_desc, '| gu titles', n_tit)

# ---------- 4. en_content.json: sub/desc/faq for qr ----------
enc = load('scripts/en_content.json')
OLD_SUB = 'Make a permanent QR code for a link, text, Wi-Fi or phone number. Free, high-resolution PNG and SVG download, no expiry, no watermark, no sign-up.'
NEW_SUB = 'Make a permanent QR code for a link, text, Wi-Fi, phone number, UPI payment or WhatsApp chat. Free, high-resolution PNG and SVG download, no expiry, no watermark, no sign-up.'
OLD_DESC = 'Create QR codes for links, text, Wi-Fi and phone numbers. Free QR code generator with PNG and SVG download, no expiry, no watermark, no sign-up.'
NEW_DESC = 'Create QR codes for links, text, Wi-Fi, phone numbers, UPI payments and WhatsApp chats. Free QR code generator with PNG and SVG download, no expiry, no watermark, no sign-up.'
OLD_FAQ = 'A website link, plain text, Wi-Fi network details (so guests can join without typing the password), or a phone number for a one-tap call.'
NEW_FAQ = 'A website link, plain text, Wi-Fi network details (so guests can join without typing the password), a phone number for a one-tap call, a UPI payment ID, or a WhatsApp chat link.'

def walk(o):
    if isinstance(o, dict):
        for k, v in o.items(): o[k] = walk(v)
        return o
    if isinstance(o, list): return [walk(v) for v in o]
    if isinstance(o, str):
        return o.replace(OLD_SUB, NEW_SUB).replace(OLD_DESC, NEW_DESC).replace(OLD_FAQ, NEW_FAQ)
    return o
before = json.dumps(enc, ensure_ascii=False)
enc = walk(enc)
dump('scripts/en_content.json', enc)
after = json.dumps(enc, ensure_ascii=False)
print('en_content: subs', after.count(NEW_SUB)-before.count(NEW_SUB), 'descs', after.count(NEW_DESC)-before.count(NEW_DESC), 'faq', after.count(NEW_FAQ)-before.count(NEW_FAQ))

# ---------- 5. EN qr-generator page ----------
p = 'tools/qr-generator/index.html'
s = open(p, encoding='utf-8').read()
c0 = s
s = s.replace(OLD_SUB, NEW_SUB).replace(OLD_DESC, NEW_DESC).replace(OLD_FAQ, NEW_FAQ)
anchor = '<button id="mPhone" type="button">Phone</button>'
assert anchor in s, 'button anchor missing'
s = s.replace(anchor, anchor + '\n        <button id="mUpi" type="button">UPI Payment</button>\n        <button id="mWhatsapp" type="button">WhatsApp</button>')
ph_block = '''      <div id="pPhone" class="qr-mode">
        <div class="field" style="max-width:480px"><label>Phone number</label><input type="tel" id="phoneNum" placeholder="+1 555 000 1234"></div>
      </div>'''
assert ph_block in s, 'pPhone block missing: ' + repr(s[s.find('pPhone')-40:s.find('pPhone')+260])
new_panels = '''      <div id="pUpi" class="qr-mode">
        <div class="wifi-fields" style="max-width:480px">
          <div class="field full"><label>UPI ID</label><input type="text" id="upiId" placeholder="name@bank"></div>
          <div class="field"><label>Payee name</label><input type="text" id="upiName" placeholder="Ravi Kumar"></div>
          <div class="field"><label>Amount (₹)</label><input type="number" id="upiAmt" min="1" step="0.01" placeholder="499"></div>
        </div>
        <div class="field" style="max-width:480px"><label>Note (optional)</label><input type="text" id="upiNote" placeholder="Order 12"></div>
      </div>
      <div id="pWhatsapp" class="qr-mode">
        <div class="field" style="max-width:480px"><label>WhatsApp number</label><input type="tel" id="waNum" placeholder="919876543210"></div>
        <div class="field" style="max-width:480px"><label>Message (optional)</label><textarea id="waMsg" rows="3" placeholder="Hi! I saw your QR code."></textarea></div>
      </div>'''
s = s.replace(ph_block, ph_block + '\n' + new_panels)
old_modes = "var MODES = ['Link', 'Text', 'Wifi', 'Phone'];"
assert old_modes in s, 'MODES missing'
s = s.replace(old_modes, "var MODES = ['Link', 'Text', 'Wifi', 'Phone', 'Upi', 'Whatsapp'];")
phone_case = "      case 'Phone': {\n        var n = document.getElementById('phoneNum').value.trim();\n        return n ? ('tel:' + n) : null;\n      }"
assert phone_case in s, 'phone case missing'
new_cases = phone_case + '''
      case 'Upi': {
        var vpa = document.getElementById('upiId').value.trim();
        if (!vpa || vpa.indexOf('@') < 0) return null;
        var nm = document.getElementById('upiName').value.trim();
        var am = document.getElementById('upiAmt').value.trim();
        var note = document.getElementById('upiNote').value.trim();
        var u = 'upi://pay?pa=' + encodeURIComponent(vpa) + '&pn=' + encodeURIComponent(nm || 'QYZERA') + '&cu=INR';
        if (am && !isNaN(parseFloat(am))) u += '&am=' + am;
        if (note) u += '&tn=' + encodeURIComponent(note);
        return u;
      }
      case 'Whatsapp': {
        var num = document.getElementById('waNum').value.replace(/[^0-9]/g, '');
        if (!num || num.length < 8) return null;
        var msg = document.getElementById('waMsg').value;
        return 'https://wa.me/' + num + (msg ? ('?text=' + encodeURIComponent(msg)) : '');
      }'''
s = s.replace(phone_case, new_cases)
open(p, 'w', encoding='utf-8').write(s)
print('qr EN page: buttons+panels+MODES+payload ok, changed chars:', len(c0)-len(s))

# ---------- 6. gen_langs.py: JSWORDS invoice words ----------
g = open('scripts/gen_langs.py', encoding='utf-8').read()
assert 'JSWORDS' not in g, 'JSWORDS already present'
jswords = '''
JSWORDS = {
  'hi': {'<span>Subtotal</span>': '<span>उप-योग</span>', '<span>Total</span>': '<span>कुल</span>', '<span>Tax (': '<span>कर ('},
  'bn': {'<span>Subtotal</span>': '<span>উপমোট</span>', '<span>Total</span>': '<span>মোট</span>', '<span>Tax (': '<span>কর ('},
  'gu': {'<span>Subtotal</span>': '<span>ઉપકુલ</span>', '<span>Total</span>': '<span>કુલ</span>', '<span>Tax (': '<span>કર ('},
  'de': {'<span>Subtotal</span>': '<span>Zwischensumme</span>', '<span>Total</span>': '<span>Gesamt</span>', '<span>Tax (': '<span>Steuer ('},
  'es': {'<span>Subtotal</span>': '<span>Subtotal</span>', '<span>Total</span>': '<span>Total</span>', '<span>Tax (': '<span>Impuesto ('},
  'fr': {'<span>Subtotal</span>': '<span>Sous-total</span>', '<span>Total</span>': '<span>Total</span>', '<span>Tax (': '<span>Taxe ('},
  'id': {'<span>Subtotal</span>': '<span>Subtotal</span>', '<span>Total</span>': '<span>Total</span>', '<span>Tax (': '<span>Pajak ('},
  'it': {'<span>Subtotal</span>': '<span>Subtotale</span>', '<span>Total</span>': '<span>Totale</span>', '<span>Tax (': '<span>Imposta ('},
  'ja': {'<span>Subtotal</span>': '<span>小計</span>', '<span>Total</span>': '<span>合計</span>', '<span>Tax (': '<span>税 ('},
  'ko': {'<span>Subtotal</span>': '<span>소계</span>', '<span>Total</span>': '<span>합계</span>', '<span>Tax (': '<span>세금 ('},
  'nl': {'<span>Subtotal</span>': '<span>Subtotaal</span>', '<span>Total</span>': '<span>Totaal</span>', '<span>Tax (': '<span>Belasting ('},
  'pl': {'<span>Subtotal</span>': '<span>Suma częściowa</span>', '<span>Total</span>': '<span>Razem</span>', '<span>Tax (': '<span>Podatek ('},
  'pt': {'<span>Subtotal</span>': '<span>Subtotal</span>', '<span>Total</span>': '<span>Total</span>', '<span>Tax (': '<span>Imposto ('},
  'ru': {'<span>Subtotal</span>': '<span>Подытог</span>', '<span>Total</span>': '<span>Итого</span>', '<span>Tax (': '<span>Налог ('},
  'th': {'<span>Subtotal</span>': '<span>ยอดรวมย่อย</span>', '<span>Total</span>': '<span>รวมทั้งหมด</span>', '<span>Tax (': '<span>ภาษี ('},
  'tr': {'<span>Subtotal</span>': '<span>Ara toplam</span>', '<span>Total</span>': '<span>Toplam</span>', '<span>Tax (': '<span>Vergi ('},
  'vi': {'<span>Subtotal</span>': '<span>Tạm tính</span>', '<span>Total</span>': '<span>Tổng cộng</span>', '<span>Tax (': '<span>Thuế ('},
  'zh': {'<span>Subtotal</span>': '<span>小计</span>', '<span>Total</span>': '<span>总计</span>', '<span>Tax (': '<span>税 ('},
  'ar': {'<span>Subtotal</span>': '<span>المجموع الفرعي</span>', '<span>Total</span>': '<span>الإجمالي</span>', '<span>Tax (': '<span>الضريبة ('},
}

'''
anchor_js = 'def apply_js(t, lang):'
assert g.count(anchor_js) == 1
g = g.replace(anchor_js, jswords + anchor_js)
loop_anchor = '        seg = apply_grammar_fixes(seg)'
assert g.count(loop_anchor) == 1, 'loop anchor count ' + str(g.count(loop_anchor))
g = g.replace(loop_anchor, '        for _s2, _d2 in JSWORDS.get(lang, {}).items():\n            seg = seg.replace(_s2, _d2)\n' + loop_anchor)
open('scripts/gen_langs.py', 'w', encoding='utf-8').write(g)
import py_compile
py_compile.compile('scripts/gen_langs.py', doraise=True)
print('gen_langs.py: JSWORDS added, compiles OK')
