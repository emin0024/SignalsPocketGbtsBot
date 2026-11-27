# SignalsPocketGbtsBot — düzəldilmiş başlanğıc versiyası

## Bu versiyada düzəldilənlər
- İstifadəçi seçimləri artıq yalnız RAM-da qalmır: SQLite bazasında saxlanılır və bot yenidən başladıqda bərpa olunur.
- Dil, bazar, aktiv, müddət və izləmə seçimləri saxlanılır.
- Status mesajlarında sətirsonu formatı düzəldilib.
- İstifadəçi son aktivini və ya son müddətini təsadüfən silə bilmir.
- Callback məlumatları yoxlanılır; etibarsız seçimlər qəbul edilmir.
- `/help` əmri və ümumi xəta qeydi əlavə edilib.
- Statistik mesaj seçilmiş dilə uyğun göstərilir.
- Tokenin olmaması və ya nümunə tokenin istifadə olunması başlanğıcda aydın xəta verir.
- Forex müddət siyahısı praktik interval seçimlərinə uyğunlaşdırılıb.

## Vacib məhdudiyyət — hələ real siqnal botu deyil
Bu layihə hazırda Telegram menyusu və istifadəçi parametrlərini idarə edir. **Forex və OTC qiymət axını, CALL/PUT siqnal strategiyası, siqnalın nəticə yoxlaması və statistik hesabat hələ qoşulmayıb.** Buna görə bot qəsdən real siqnal uydurmur və hazırda siqnal göndərmir.

Forex üçün broker/məlumat provayderindən etibarlı bazar məlumatı lazımdır. OTC qiymətləri isə platformaya məxsus ola bilər; Pocket Option OTC ilə uyğun, qanuni və etibarlı məlumat axını təsdiqlənmədən OTC siqnalı istehsal etmək olmaz.

## Lokal quraşdırma
Python 3.11 və ya daha yeni versiya tövsiyə olunur.

1. Layihə qovluğunda terminal aç.
2. Asılılıqları quraşdır:
   `pip install -r requirements.txt`
3. `.env.example` faylının surətini `.env` adı ilə yarat.
4. `.env` daxilində `TELEGRAM_BOT_TOKEN` sətrinə BotFather tokenini yaz.
5. İşə sal:
   `python bot.py`
6. Telegram-da botuna `/start` göndər.

## Məlumatların saxlanması
Standart olaraq SQLite faylı `data/bot.sqlite3` yolunda yaradılır. Hostinqdə disk müvəqqətidirsə, yenidən yerləşdirmə və ya restart zamanı məlumat itə bilər. Davamlı disk (persistent disk) qoşulmalı və `BOT_DATABASE_PATH` həmin diskin yazıla bilən yoluna yönəldilməlidir.

## Hostinq qeydi
Bot Telegram long-polling istifadə edir; buna görə onu HTTP web server kimi deyil, **background worker** kimi işlədən hostinq seçilməlidir. `Procfile` worker əmrini göstərir. Render-in adi Free Web Service rejimi bu polling botu üçün uyğun deyil; Render konfiqurasiyası bu paketdən çıxarılıb ki, yanlış web-service deploy təlimatı verilməsin. Pulsuz hostinqin 24/7 işləməsinə zəmanət yoxdur.

## Təhlükəsizlik
- `.env` faylını və tokeni GitHub-a yükləmə.
- Tokeni heç kimlə paylaşma.
- Token açıqlanarsa BotFather-dan dərhal yenilə.
- Bot tokenini mənə də göndərmə.

## Növbəti texniki mərhələ
1. Botu Telegram-da sınaqdan keçirmək.
2. Seçilən Forex məlumat provayderini müəyyənləşdirmək və API girişini qoşmaq.
3. Strategiya, risk filtrləri və siqnalın geriyə-test qaydasını müəyyən etmək.
4. OTC mənbəyinin etibarlılığını ayrıca təsdiqləmək.
5. Yalnız bundan sonra siqnal yaratma və nəticə/statistika modulunu əlavə etmək.
