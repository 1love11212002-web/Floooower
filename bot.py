import logging
import sqlite3
import asyncio
from datetime import datetime
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup, KeyboardButton, ReplyKeyboardMarkup
from telegram.ext import (
    Application, CommandHandler, MessageHandler,
    CallbackQueryHandler, ConversationHandler,
    filters, ContextTypes,
)

BOT_TOKEN  = "8990322954:AAFLQmvmloR6CCrtSncggl1oJ6VRJrW3UAc"
ADMIN_ID   = 7232808408
OFERTA_URL = "https://telegra.ph/PUBLICHNAYA-OFERTA-G%D2%AEL-BAZARY-05-17"

CITY_CHANNELS = {
    "Алматы":  "@reflowers_kz",
    "Астана":  "@reflowers_kzastana",
    "Шымкент": "@reflowers_kzshym",
}

logging.basicConfig(level=logging.INFO)

LANG, PHONE, MENU, CITY, DESC, REGION, DISTRICT, FRESHNESS, COMMENT, PRICE, CONTACT, PHOTO, CONFIRM = range(13)

T = {
    "kz": {
        "choose_lang":    "🌸 Тілді таңда / Выбери язык:",
        "ask_phone": (
            "Өтініш, нөміріңізді растау үшін жіберіңіз.\n\n"
            "Нөмір басқа пайдаланушыларға көрінбейді.\n"
            "Ол тіркеу үшін ғана қолданылады және арна әкімшілігіне қолжетімді.\n\n"
            "Хабарландыру бере отырып, сіз\n"
            "<a href='{oferta}'>Публичной офертамен</a> келісесіз."
        ),
        "btn_phone":      "📱 Нөмірді жіберу",
        "welcome": (
            "Нөміріңіз расталды! 🎉\n\n"
            "Гүл Базарыға қош келдіңіз 💐\n\n"
            "Мұнда сіз букетіңізді сатуға қоя аласыз.\n"
            "Бағалауға және жарнаманы орналастыруға көмектесеміз.\n\n"
            "Басты мәзір 👇"
        ),
        "btn_sell":       "👉 БУКЕТ САТУ 🌸",
        "btn_delete":     "Жарнаманы жою 🗑",
        "btn_complain":   "Баға туралы шағым 🎰",
        "btn_back":       "◀️ Артқа",
        "ask_city":       "🏙 Қаланы таңдаңыз:",
        "ask_desc":       "📝 Букетіңіздің атауын жазыңыз:\n\nМысалы: Қызғалдақтар шоғыры",
        "ask_region":     "📍 Аймақты көрсетіңіз:\n\nМысалы: Алматы",
        "ask_district":   "🏘 Ауданды көрсетіңіз:\n\nМысалы: Бостандық",
        "ask_freshness":  "🌿 Гүлдің жаңалығы?\n\nМысалы: Бүгін, Кеше",
        "ask_comment":    "💬 Пікір (қосымша мәлімет):\n\nМысалы: Туған күнге арнап алынды",
        "ask_price":      "💰 Бағасын жазыңыз:\n\nМысалы: 5000 тг",
        "ask_contact":    "📞 Байланыс:\n\n@username немесе телефон нөмірі",
        "ask_photo":      "📸 Букеттің фотосын жіберіңіз!",
        "photo_only":     "Фото жіберіңіз!",
        "preview_header": "👁 Алдын ала қарау:\n\n",
        "preview_footer": "\n\nКаналға осылай жарияланады. Растайсыз ба?",
        "btn_confirm":    "✅ Жариялау",
        "btn_cancel":     "❌ Болдырмау",
        "on_moderation":  "⏳ Сіздің жарнамаңыз модерацияда!\n\n30 минут ішінде жарияланады.",
        "approved":       "🎉 Сіздің жарнамаңыз жарияланды!\n\nСатылып кетсе төмендегі батырманы басыңыз.",
        "rejected":       "❌ Сіздің жарнамаңыз қабылданбады.\n\nСұрақтар болса әкімшіге хабарласыңыз.",
        "btn_sold":       "✅ САТЫЛДЫ деп белгілеу",
        "sold_success":   "✅ Жарнама жаңартылды — САТЫЛДЫ!",
        "sold_error":     "Жаңарту мүмкін болмады.",
        "sold_wrong":     "Бұл батырма тек сатушыға арналған!",
        "no_ads":         "Белсенді хабарландыруыңыз жоқ.",
        "cancelled":      "Болдырылмады.",
        "delete_msg":     "Жою функциясы әзірге жұмыс істемейді. Әкімшіге хабарласыңыз.",
        "complain_msg":   "Шағым қабылданды. Әкімші сізбен хабарласады.",
        "post_title":     "🌷 {desc}",
        "lbl_region":     "Аймақ",
        "lbl_district":   "Аудан",
        "lbl_freshness":  "Жаңалығы",
        "lbl_comment":    "Пікір",
        "lbl_price":      "Бағасы",
        "lbl_contact":    "Байланыс",
        "status_sold":    "САТЫЛДЫ",
        "currency":       "тг",
    },
    "ru": {
        "choose_lang":    "🌸 Тілді таңда / Выбери язык:",
        "ask_phone": (
            "Пожалуйста, отправьте свой номер телефона для подтверждения.\n\n"
            "Номер не будет виден другим пользователям.\n"
            "Он используется только для регистрации и доступен администрации канала.\n\n"
            "Размещая объявление, вы соглашаетесь с\n"
            "<a href='{oferta}'>Публичной офертой Гүл Базары</a>"
        ),
        "btn_phone":      "📱 Отправить номер",
        "welcome": (
            "Ваш номер одобрен! 🎉\n\n"
            "Добро пожаловать в Гүл Базары 💐\n\n"
            "Здесь вы можете выставить букет на продажу.\n"
            "Мы поможем с оценкой и публикацией объявления.\n\n"
            "Главное меню 👇"
        ),
        "btn_sell":       "👉 ПРОДАТЬ БУКЕТ 🌸",
        "btn_delete":     "Удалить объявление 🗑",
        "btn_complain":   "Пожаловаться на цену 🎰",
        "btn_back":       "◀️ Назад",
        "ask_city":       "🏙 Выберите город:",
        "ask_desc":       "📝 Напишите название букета:\n\nНапример: Букет из роз",
        "ask_region":     "📍 Укажите регион:\n\nНапример: Алматы",
        "ask_district":   "🏘 Укажите район:\n\nНапример: Бостандыкский",
        "ask_freshness":  "🌿 Свежесть цветов?\n\nНапример: Сегодня, Вчера",
        "ask_comment":    "💬 Комментарий (доп. информация):\n\nНапример: Куплен на день рождения",
        "ask_price":      "💰 Укажите цену:\n\nНапример: 5000 тг",
        "ask_contact":    "📞 Контакт для связи:\n\n@username или номер телефона",
        "ask_photo":      "📸 Отправьте фото букета!",
        "photo_only":     "Отправьте фото!",
        "preview_header": "👁 Предварительный просмотр:\n\n",
        "preview_footer": "\n\nТак будет выглядеть в канале. Публикуем?",
        "btn_confirm":    "✅ Опубликовать",
        "btn_cancel":     "❌ Отмена",
        "on_moderation":  "⏳ Ваше объявление отправлено на модерацию!\n\nВ течение 30 минут будет опубликовано.",
        "approved":       "🎉 Ваше объявление опубликовано!\n\nКогда продадите — нажмите кнопку ниже.",
        "rejected":       "❌ Ваше объявление отклонено.\n\nПо вопросам обращайтесь к администратору.",
        "btn_sold":       "✅ Отметить как ПРОДАНО",
        "sold_success":   "✅ Объявление обновлено — ПРОДАНО!",
        "sold_error":     "Не удалось обновить.",
        "sold_wrong":     "Эта кнопка только для продавца!",
        "no_ads":         "У вас нет активных объявлений.",
        "cancelled":      "Отменено.",
        "delete_msg":     "Функция удаления пока недоступна. Обратитесь к администратору.",
        "complain_msg":   "Жалоба принята. Администратор свяжется с вами.",
        "post_title":     "🌷 {desc}",
        "lbl_region":     "Регион",
        "lbl_district":   "Район",
        "lbl_freshness":  "Свежесть",
        "lbl_comment":    "Комментарий",
        "lbl_price":      "Цена",
        "lbl_contact":    "Контакты",
        "status_sold":    "ПРОДАНО",
        "currency":       "тг",
    },
}


def main_menu_keyboard(lang):
    return ReplyKeyboardMarkup([
        [KeyboardButton(T[lang]["btn_sell"])],
        [KeyboardButton(T[lang]["btn_delete"])],
        [KeyboardButton(T[lang]["btn_complain"])],
    ], resize_keyboard=True)


def back_keyboard(lang):
    return ReplyKeyboardMarkup(
        [[KeyboardButton(T[lang]["btn_back"])]],
        resize_keyboard=True,
    )


def build_caption(lang, desc, region, district, freshness, comment, price, contact, sold=False, sold_time=""):
    d = T[lang]
    contact_line = f"{d['lbl_contact']}: {contact}" if not sold else ""
    sold_line = f"\n\n<b>{d['status_sold']}{sold_time}!</b>" if sold else ""
    return (
        f"{d['post_title'].format(desc=desc)}\n\n"
        f"{d['lbl_region']}: {region}\n"
        f"{d['lbl_district']}: {district}\n"
        f"{d['lbl_freshness']}: {freshness}\n"
        f"{d['lbl_comment']}: {comment}\n\n"
        f"{d['lbl_price']}: {price} {d['currency']}\n"
        f"{contact_line}"
        f"{sold_line}"
    )


# ── БД ──────────────────────────────────────────────

def init_db():
    conn = sqlite3.connect("flowers.db")
    conn.execute("""CREATE TABLE IF NOT EXISTS users (
        user_id INTEGER PRIMARY KEY, username TEXT, phone TEXT, lang TEXT,
        registered_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    )""")
    conn.execute("""CREATE TABLE IF NOT EXISTS posts (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id INTEGER, lang TEXT,
        description TEXT, region TEXT, district TEXT,
        freshness TEXT, comment TEXT, price TEXT, contact TEXT,
        photo_id TEXT, message_id INTEGER,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        status TEXT DEFAULT 'pending'
    )""")
    conn.commit()
    conn.close()


def is_registered(user_id):
    conn = sqlite3.connect("flowers.db")
    c = conn.cursor()
    c.execute("SELECT phone FROM users WHERE user_id=?", (user_id,))
    row = c.fetchone()
    conn.close()
    return row is not None


def save_user(user_id, username, phone, lang):
    conn = sqlite3.connect("flowers.db")
    conn.execute("INSERT OR REPLACE INTO users (user_id,username,phone,lang) VALUES (?,?,?,?)",
                 (user_id, username, phone, lang))
    conn.commit()
    conn.close()


def get_user_lang(user_id):
    conn = sqlite3.connect("flowers.db")
    c = conn.cursor()
    c.execute("SELECT lang FROM users WHERE user_id=?", (user_id,))
    row = c.fetchone()
    conn.close()
    return row[0] if row else "ru"


def save_post(user_id, lang, city, desc, region, district, freshness, comment, price, contact, photo_id):
    conn = sqlite3.connect("flowers.db")
    cursor = conn.cursor()
    # Add city column if not exists
    try:
        cursor.execute("ALTER TABLE posts ADD COLUMN city TEXT DEFAULT 'Алматы'")
        conn.commit()
    except:
        pass
    cursor.execute("""INSERT INTO posts
        (user_id,lang,city,description,region,district,freshness,comment,price,contact,photo_id)
        VALUES (?,?,?,?,?,?,?,?,?,?,?)""",
        (user_id, lang, city, desc, region, district, freshness, comment, price, contact, photo_id))
    post_id = cursor.lastrowid
    conn.commit()
    conn.close()
    return post_id


def get_post(post_id):
    conn = sqlite3.connect("flowers.db")
    c = conn.cursor()
    c.execute("SELECT * FROM posts WHERE id=?", (post_id,))
    row = c.fetchone()
    conn.close()
    return row


def update_post_message(post_id, message_id):
    conn = sqlite3.connect("flowers.db")
    conn.execute("UPDATE posts SET message_id=?, status='active' WHERE id=?", (message_id, post_id))
    conn.commit()
    conn.close()


def reject_post(post_id):
    conn = sqlite3.connect("flowers.db")
    conn.execute("UPDATE posts SET status='rejected' WHERE id=?", (post_id,))
    conn.commit()
    conn.close()


def get_active_post(user_id):
    conn = sqlite3.connect("flowers.db")
    c = conn.cursor()
    try:
        c.execute("""SELECT id,message_id,description,region,district,freshness,comment,price,contact,lang,created_at,city
            FROM posts WHERE user_id=? AND status='active' ORDER BY id DESC LIMIT 1""", (user_id,))
    except:
        c.execute("""SELECT id,message_id,description,region,district,freshness,comment,price,contact,lang,created_at
            FROM posts WHERE user_id=? AND status='active' ORDER BY id DESC LIMIT 1""", (user_id,))
    row = c.fetchone()
    conn.close()
    return row


def set_sold(post_id):
    conn = sqlite3.connect("flowers.db")
    conn.execute("UPDATE posts SET status='sold' WHERE id=?", (post_id,))
    conn.commit()
    conn.close()


# ── ХЕНДЛЕРЫ ────────────────────────────────────────

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    if is_registered(user_id):
        lang = get_user_lang(user_id)
        context.user_data["lang"] = lang
        await update.message.reply_text(T[lang]["welcome"], reply_markup=main_menu_keyboard(lang))
        return MENU
    keyboard = [[
        InlineKeyboardButton("🇰🇿 Қазақша", callback_data="lang_kz"),
        InlineKeyboardButton("🇷🇺 Русский",  callback_data="lang_ru"),
    ]]
    await update.message.reply_text("🌸 Тілді таңда / Выбери язык:", reply_markup=InlineKeyboardMarkup(keyboard))
    return LANG


async def choose_lang(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    lang = query.data.split("_")[1]
    context.user_data["lang"] = lang
    text = T[lang]["ask_phone"].format(oferta=OFERTA_URL)
    keyboard = ReplyKeyboardMarkup(
        [[KeyboardButton(T[lang]["btn_phone"], request_contact=True)]],
        resize_keyboard=True, one_time_keyboard=True,
    )
    await query.message.reply_text(text, reply_markup=keyboard, parse_mode="HTML")
    return PHONE


async def get_phone(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not update.message.contact:
        await update.message.reply_text("Кнопканы бас / Нажми кнопку!")
        return PHONE
    lang = context.user_data.get("lang", "ru")
    phone = update.message.contact.phone_number
    user = update.effective_user
    save_user(user.id, user.username or user.first_name, phone, lang)
    await update.message.reply_text(T[lang]["welcome"], reply_markup=main_menu_keyboard(lang), parse_mode="HTML")
    return MENU


async def menu_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    lang = context.user_data.get("lang", get_user_lang(update.effective_user.id))
    context.user_data["lang"] = lang
    text = update.message.text
    if text == T[lang]["btn_sell"]:
        keyboard = ReplyKeyboardMarkup([
            [KeyboardButton("🏙 Алматы")],
            [KeyboardButton("🏙 Астана")],
            [KeyboardButton("🏙 Шымкент")],
            [KeyboardButton(T[lang]["btn_back"])],
        ], resize_keyboard=True)
        await update.message.reply_text(T[lang]["ask_city"], reply_markup=keyboard)
        return CITY
    elif text == T[lang]["btn_delete"]:
        await update.message.reply_text(T[lang]["delete_msg"], reply_markup=main_menu_keyboard(lang))
    elif text == T[lang]["btn_complain"]:
        await update.message.reply_text(T[lang]["complain_msg"], reply_markup=main_menu_keyboard(lang))
    return MENU




async def get_city(update: Update, context: ContextTypes.DEFAULT_TYPE):
    lang = context.user_data.get("lang", "ru")
    text = update.message.text
    if text == T[lang]["btn_back"]:
        await update.message.reply_text(T[lang]["welcome"], reply_markup=main_menu_keyboard(lang))
        return MENU
    city_name = text.replace("🏙 ", "").strip()
    if city_name not in CITY_CHANNELS:
        keyboard = ReplyKeyboardMarkup([
            [KeyboardButton("🏙 Алматы")],
            [KeyboardButton("🏙 Астана")],
            [KeyboardButton("🏙 Шымкент")],
            [KeyboardButton(T[lang]["btn_back"])],
        ], resize_keyboard=True)
        await update.message.reply_text(T[lang]["ask_city"], reply_markup=keyboard)
        return CITY
    context.user_data["city"] = city_name
    await update.message.reply_text(T[lang]["ask_desc"], reply_markup=back_keyboard(lang))
    return DESC

async def get_desc(update: Update, context: ContextTypes.DEFAULT_TYPE):
    lang = context.user_data.get("lang", "ru")
    if update.message.text == T[lang]["btn_back"]:
        keyboard = ReplyKeyboardMarkup([
            [KeyboardButton("🏙 Алматы")],
            [KeyboardButton("🏙 Астана")],
            [KeyboardButton("🏙 Шымкент")],
            [KeyboardButton(T[lang]["btn_back"])],
        ], resize_keyboard=True)
        await update.message.reply_text(T[lang]["ask_city"], reply_markup=keyboard)
        return CITY
    context.user_data["desc"] = update.message.text
    await update.message.reply_text(T[lang]["ask_region"], reply_markup=back_keyboard(lang))
    return REGION


async def get_region(update: Update, context: ContextTypes.DEFAULT_TYPE):
    lang = context.user_data.get("lang", "ru")
    if update.message.text == T[lang]["btn_back"]:
        await update.message.reply_text(T[lang]["ask_desc"], reply_markup=back_keyboard(lang))
        return DESC
    context.user_data["region"] = update.message.text
    await update.message.reply_text(T[lang]["ask_district"], reply_markup=back_keyboard(lang))
    return DISTRICT


async def get_district(update: Update, context: ContextTypes.DEFAULT_TYPE):
    lang = context.user_data.get("lang", "ru")
    if update.message.text == T[lang]["btn_back"]:
        await update.message.reply_text(T[lang]["ask_region"], reply_markup=back_keyboard(lang))
        return REGION
    context.user_data["district"] = update.message.text
    await update.message.reply_text(T[lang]["ask_freshness"], reply_markup=back_keyboard(lang))
    return FRESHNESS


async def get_freshness(update: Update, context: ContextTypes.DEFAULT_TYPE):
    lang = context.user_data.get("lang", "ru")
    if update.message.text == T[lang]["btn_back"]:
        await update.message.reply_text(T[lang]["ask_district"], reply_markup=back_keyboard(lang))
        return DISTRICT
    context.user_data["freshness"] = update.message.text
    await update.message.reply_text(T[lang]["ask_comment"], reply_markup=back_keyboard(lang))
    return COMMENT


async def get_comment(update: Update, context: ContextTypes.DEFAULT_TYPE):
    lang = context.user_data.get("lang", "ru")
    if update.message.text == T[lang]["btn_back"]:
        await update.message.reply_text(T[lang]["ask_freshness"], reply_markup=back_keyboard(lang))
        return FRESHNESS
    context.user_data["comment"] = update.message.text
    await update.message.reply_text(T[lang]["ask_price"], reply_markup=back_keyboard(lang))
    return PRICE


async def get_price(update: Update, context: ContextTypes.DEFAULT_TYPE):
    lang = context.user_data.get("lang", "ru")
    if update.message.text == T[lang]["btn_back"]:
        await update.message.reply_text(T[lang]["ask_comment"], reply_markup=back_keyboard(lang))
        return COMMENT
    context.user_data["price"] = update.message.text
    await update.message.reply_text(T[lang]["ask_contact"], reply_markup=back_keyboard(lang))
    return CONTACT


async def get_contact(update: Update, context: ContextTypes.DEFAULT_TYPE):
    lang = context.user_data.get("lang", "ru")
    if update.message.text == T[lang]["btn_back"]:
        await update.message.reply_text(T[lang]["ask_price"], reply_markup=back_keyboard(lang))
        return PRICE
    context.user_data["contact"] = update.message.text
    await update.message.reply_text(T[lang]["ask_photo"], reply_markup=back_keyboard(lang))
    return PHOTO


async def get_photo(update: Update, context: ContextTypes.DEFAULT_TYPE):
    lang = context.user_data.get("lang", "ru")
    if update.message.text and update.message.text == T[lang]["btn_back"]:
        await update.message.reply_text(T[lang]["ask_contact"], reply_markup=back_keyboard(lang))
        return CONTACT
    if not update.message.photo:
        await update.message.reply_text(T[lang]["photo_only"])
        return PHOTO
    photo_id = update.message.photo[-1].file_id
    context.user_data["photo_id"] = photo_id
    caption = build_caption(
        lang,
        context.user_data["desc"],
        context.user_data["region"],
        context.user_data["district"],
        context.user_data["freshness"],
        context.user_data["comment"],
        context.user_data["price"],
        context.user_data["contact"],
    )
    preview = T[lang]["preview_header"] + caption + T[lang]["preview_footer"]
    keyboard = [[
        InlineKeyboardButton(T[lang]["btn_confirm"], callback_data="confirm_post"),
        InlineKeyboardButton(T[lang]["btn_cancel"],  callback_data="cancel_post"),
    ]]
    await update.message.reply_photo(photo=photo_id, caption=preview, parse_mode="HTML",
                                     reply_markup=InlineKeyboardMarkup(keyboard))
    return CONFIRM


async def confirm_post(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    user = query.from_user
    lang = context.user_data.get("lang", "ru")

    desc      = context.user_data["desc"]
    region    = context.user_data["region"]
    district  = context.user_data["district"]
    freshness = context.user_data["freshness"]
    comment   = context.user_data["comment"]
    price     = context.user_data["price"]
    contact   = context.user_data["contact"]
    photo_id  = context.user_data["photo_id"]

    # Сохраняем пост в БД со статусом pending
    city = context.user_data.get("city", "Алматы")
    post_id = save_post(user.id, lang, city, desc, region, district, freshness, comment, price, contact, photo_id)

    # Сообщение пользователю
    await query.message.reply_text(T[lang]["on_moderation"], reply_markup=main_menu_keyboard(lang))

    # Отправляем админу на проверку
    caption = build_caption(lang, desc, region, district, freshness, comment, price, contact)
    admin_text = (
        f"📬 <b>Новое объявление на модерации!</b>\n"
        f"👤 Пользователь: @{user.username or user.first_name} (ID: {user.id})\n"
        f"🆔 Пост ID: {post_id}\n\n"
        f"{caption}"
    )
    admin_keyboard = [[
        InlineKeyboardButton("✅ Одобрить", callback_data=f"approve_{post_id}_{user.id}"),
        InlineKeyboardButton("❌ Отклонить", callback_data=f"reject_{post_id}_{user.id}"),
    ]]
    await context.bot.send_photo(
        chat_id=ADMIN_ID,
        photo=photo_id,
        caption=admin_text,
        parse_mode="HTML",
        reply_markup=InlineKeyboardMarkup(admin_keyboard),
    )

    for key in ["desc","region","district","freshness","comment","price","contact","photo_id"]:
        context.user_data.pop(key, None)
    return MENU


async def cancel_post(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    lang = context.user_data.get("lang", "ru")
    await query.message.reply_text(T[lang]["cancelled"], reply_markup=main_menu_keyboard(lang))
    return MENU


async def admin_approve(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    if query.from_user.id != ADMIN_ID:
        await query.answer("Только для администратора!", show_alert=True)
        return
    await query.answer()

    parts = query.data.split("_")
    post_id   = int(parts[1])
    seller_id = int(parts[2])

    # Достаём данные поста
    row = get_post(post_id)
    if not row:
        await query.message.reply_text("Пост не найден!")
        return

    # Безопасно достаём поля по индексу
    lang      = row[2]
    desc      = row[3]
    region    = row[4]
    district  = row[5]
    freshness = row[6]
    comment   = row[7]
    price     = row[8]
    contact   = row[9]
    photo_id  = row[10]
    status    = row[13] if len(row) > 13 else row[-1]
    # Город - может быть в разных позициях, ищем через отдельный запрос
    conn_tmp = sqlite3.connect("flowers.db")
    c_tmp = conn_tmp.cursor()
    try:
        c_tmp.execute("SELECT city FROM posts WHERE id=?", (post_id,))
        city_row = c_tmp.fetchone()
        city = city_row[0] if city_row and city_row[0] else "Алматы"
    except:
        city = "Алматы"
    conn_tmp.close()
    channel_to_post = CITY_CHANNELS.get(city, "@reflowers_kz")

    if status != "pending":
        await query.message.reply_text("Этот пост уже обработан.")
        return

    caption = build_caption(lang, desc, region, district, freshness, comment, price, contact)

    # Публикуем в канал
    try:
        msg = await context.bot.send_photo(
            chat_id=channel_to_post,
            photo=photo_id,
            caption=caption,
            parse_mode="HTML",
        )
        update_post_message(post_id, msg.message_id)
    except Exception as e:
        logging.error(f"Publish error: {e}")
        await query.message.reply_text(f"Ошибка публикации: {e}")
        return

    # Обновляем сообщение у админа
    try:
        await query.edit_message_caption(
            caption=f"✅ <b>ОДОБРЕНО и опубликовано</b>",
            parse_mode="HTML",
        )
    except Exception as e:
        logging.error(f"Edit caption error: {e}")
        await query.message.reply_text("✅ Одобрено и опубликовано!")

    # Уведомляем продавца
    seller_lang = get_user_lang(seller_id)
    sold_keyboard = [[InlineKeyboardButton(T[seller_lang]["btn_sold"], callback_data=f"sold_{seller_id}")]]
    await context.bot.send_message(
        chat_id=seller_id,
        text=T[seller_lang]["approved"],
        reply_markup=InlineKeyboardMarkup(sold_keyboard),
    )


async def admin_reject(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    if query.from_user.id != ADMIN_ID:
        await query.answer("Только для администратора!", show_alert=True)
        return
    await query.answer()

    parts = query.data.split("_")
    post_id   = int(parts[1])
    seller_id = int(parts[2])

    row = get_post(post_id)
    if not row:
        await query.message.reply_text("Пост не найден!")
        return

    status = row[13]

    if status != "pending":
        await query.message.reply_text("Этот пост уже обработан.")
        return

    reject_post(post_id)

    try:
        await query.edit_message_caption("❌ <b>ОТКЛОНЕНО</b>", parse_mode="HTML")
    except Exception as e:
        logging.error(f"Edit caption error: {e}")
        await query.message.reply_text("❌ Отклонено.")

    seller_lang = get_user_lang(seller_id)
    await context.bot.send_message(chat_id=seller_id, text=T[seller_lang]["rejected"])


async def mark_sold(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    seller_id = int(query.data.split("_")[1])
    if query.from_user.id != seller_id:
        await query.answer(T["ru"]["sold_wrong"], show_alert=True)
        return
    await query.answer()
    lang = get_user_lang(seller_id)
    row = get_active_post(seller_id)
    if not row:
        await query.message.reply_text(T[lang]["no_ads"])
        return
    if len(row) >= 12:
        post_id, message_id, desc, region, district, freshness, comment, price, contact, post_lang, created_at, city = row[0], row[1], row[2], row[3], row[4], row[5], row[6], row[7], row[8], row[9], row[10], row[11] if len(row) > 11 else "Алматы"
    else:
        post_id, message_id, desc, region, district, freshness, comment, price, contact, post_lang, created_at = row
        city = "Алматы"
    channel_to_use = CITY_CHANNELS.get(city, "@reflowers_kz")
    try:
        created = datetime.fromisoformat(created_at)
        diff = datetime.now() - created
        mins = int(diff.total_seconds() // 60)
        if mins < 60:
            sold_time = f" за {mins} минут" if post_lang == "ru" else f" {mins} минутта"
        elif mins < 1440:
            hrs = mins // 60
            sold_time = f" за {hrs} ч" if post_lang == "ru" else f" {hrs} сағатта"
        else:
            days = mins // 1440
            sold_time = f" за {days} дн" if post_lang == "ru" else f" {days} күнде"
    except:
        sold_time = ""

    new_caption = build_caption(post_lang, desc, region, district, freshness, comment, price, contact, sold=True, sold_time=sold_time)
    try:
        await context.bot.edit_message_caption(
            chat_id=channel_to_use, message_id=message_id,
            caption=new_caption, parse_mode="HTML",
        )
        set_sold(post_id)
        await query.message.reply_text(T[post_lang]["sold_success"])
    except Exception as e:
        logging.error(e)
        await query.message.reply_text(T[post_lang]["sold_error"])


async def run():
    init_db()
    app = Application.builder().token(BOT_TOKEN).build()

    conv = ConversationHandler(
        entry_points=[CommandHandler("start", start)],
        states={
            LANG:      [CallbackQueryHandler(choose_lang, pattern="^lang_")],
            PHONE:     [MessageHandler(filters.CONTACT, get_phone)],
            MENU:      [MessageHandler(filters.TEXT & ~filters.COMMAND, menu_handler)],
            CITY:      [MessageHandler(filters.TEXT & ~filters.COMMAND, get_city)],
            DESC:      [MessageHandler(filters.TEXT & ~filters.COMMAND, get_desc)],
            REGION:    [MessageHandler(filters.TEXT & ~filters.COMMAND, get_region)],
            DISTRICT:  [MessageHandler(filters.TEXT & ~filters.COMMAND, get_district)],
            FRESHNESS: [MessageHandler(filters.TEXT & ~filters.COMMAND, get_freshness)],
            COMMENT:   [MessageHandler(filters.TEXT & ~filters.COMMAND, get_comment)],
            PRICE:     [MessageHandler(filters.TEXT & ~filters.COMMAND, get_price)],
            CONTACT:   [MessageHandler(filters.TEXT & ~filters.COMMAND, get_contact)],
            PHOTO: [
                MessageHandler(filters.PHOTO, get_photo),
                MessageHandler(filters.TEXT & ~filters.COMMAND, get_photo),
            ],
            CONFIRM: [
                CallbackQueryHandler(confirm_post, pattern="^confirm_post$"),
                CallbackQueryHandler(cancel_post,  pattern="^cancel_post$"),
            ],
        },
        fallbacks=[CommandHandler("start", start)],
    )

    app.add_handler(conv)
    app.add_handler(CallbackQueryHandler(admin_approve, pattern="^approve_"))
    app.add_handler(CallbackQueryHandler(admin_reject,  pattern="^reject_"))
    app.add_handler(CallbackQueryHandler(mark_sold,     pattern="^sold_"))

    print("Bot started!")
    await app.initialize()
    await app.start()
    await app.updater.start_polling(drop_pending_updates=True)
    await asyncio.Event().wait()


if __name__ == "__main__":
    asyncio.run(run())
