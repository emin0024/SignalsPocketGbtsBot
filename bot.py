import json
import logging
import os
import sqlite3
from pathlib import Path
from typing import Any

from dotenv import load_dotenv
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import (
    Application,
    CallbackQueryHandler,
    CommandHandler,
    ContextTypes,
)

load_dotenv()
TOKEN = os.getenv("TELEGRAM_BOT_TOKEN", "").strip()
DB_PATH = Path(os.getenv("BOT_DATABASE_PATH", "data/bot.sqlite3"))

logging.basicConfig(
    format="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
    level=os.getenv("LOG_LEVEL", "INFO").upper(),
)
log = logging.getLogger("signals-pocket")

LANGS = {
    "az": {
        "welcome": "Salam! SignalsPocketGbtsBot-a xoş gəlmisən.",
        "menu": "Əsas menyu", "signals": "📡 Siqnal izləməsi",
        "assets": "💱 Aktivlər", "timeframes": "⏱ Müddətlər",
        "market": "🌐 Bazar", "language": "🌍 Dil",
        "stats": "📊 Statistika", "status": "⚙️ Seçimlərin",
        "help": "ℹ️ Yardım", "saved": "Seçim yadda saxlanıldı.",
        "watch_on": "İzləmə aktivdir. Real və təsdiqlənmiş məlumat mənbəyi qoşulmadan siqnal göndərilməyəcək.",
        "watch_off": "İzləmə dayandırıldı.",
        "choose_asset": "İzləmək istədiyin aktivləri seç:",
        "choose_tf": "İzləmək istədiyin müddətləri seç:",
        "choose_market": "Bazar seç:", "choose_lang": "Dil seç:",
        "no_signal": "Hələlik təsdiqlənmiş siqnal yoxdur. Saxta siqnal göndərilmir.",
        "status_text": "Bazar: {market}\nAktivlər: {assets}\nMüddətlər: {tfs}\nİzləmə: {watch}",
        "help_text": "Bu bot hazırda seçimləri saxlayan prototipdir. Real CALL/PUT siqnalları üçün ayrıca etibarlı məlumat və strategiya mənbəyi qoşulmalıdır. Bot avtomatik əməliyyat açmır. Tokenini heç kimlə paylaşma.",
        "stats_text": "Statistika real siqnal mənbəyi və nəticələrin qeydiyyatı qoşulduqdan sonra aktiv olacaq.",
        "select_one_asset": "Ən azı bir aktiv seçilməlidir.",
        "select_one_tf": "Ən azı bir müddət seçilməlidir.",
        "unknown": "Bu seçim tanınmadı. Menyudan yenidən seçim et.",
    },
    "tr": {
        "welcome": "Merhaba! SignalsPocketGbtsBot'a hoş geldin.",
        "menu": "Ana menü", "signals": "📡 Sinyal takibi",
        "assets": "💱 Varlıklar", "timeframes": "⏱ Süreler",
        "market": "🌐 Piyasa", "language": "🌍 Dil",
        "stats": "📊 İstatistik", "status": "⚙️ Seçimlerin",
        "help": "ℹ️ Yardım", "saved": "Seçim kaydedildi.",
        "watch_on": "Takip etkin. Gerçek ve doğrulanmış veri kaynağı bağlanmadan sinyal gönderilmeyecek.",
        "watch_off": "Takip durduruldu.",
        "choose_asset": "Takip etmek istediğin varlıkları seç:",
        "choose_tf": "Takip etmek istediğin zaman dilimlerini seç:",
        "choose_market": "Piyasa seç:", "choose_lang": "Dil seç:",
        "no_signal": "Şimdilik doğrulanmış sinyal yok. Sahte sinyal gönderilmiyor.",
        "status_text": "Piyasa: {market}\nVarlıklar: {assets}\nSüreler: {tfs}\nTakip: {watch}",
        "help_text": "Bu bot şu anda tercihleri saklayan bir prototiptir. Gerçek CALL/PUT sinyalleri için güvenilir veri kaynağı ve strateji ayrıca bağlanmalıdır. Bot otomatik işlem açmaz. Tokenini kimseyle paylaşma.",
        "stats_text": "İstatistikler, gerçek sinyal kaynağı ve sonuç kayıt sistemi bağlandıktan sonra etkin olacak.",
        "select_one_asset": "En az bir varlık seçmelisin.",
        "select_one_tf": "En az bir zaman dilimi seçmelisin.",
        "unknown": "Bu seçim tanınmadı. Lütfen menüden tekrar seçim yap.",
    },
    "ru": {
        "welcome": "Привет! Добро пожаловать в SignalsPocketGbtsBot.",
        "menu": "Главное меню", "signals": "📡 Сигналы",
        "assets": "💱 Активы", "timeframes": "⏱ Интервалы",
        "market": "🌐 Рынок", "language": "🌍 Язык",
        "stats": "📊 Статистика", "status": "⚙️ Ваши настройки",
        "help": "ℹ️ Помощь", "saved": "Настройки сохранены.",
        "watch_on": "Наблюдение включено. Сигналы не будут отправляться без проверенного источника данных.",
        "watch_off": "Наблюдение остановлено.",
        "choose_asset": "Выберите активы:", "choose_tf": "Выберите интервалы:",
        "choose_market": "Выберите рынок:", "choose_lang": "Выберите язык:",
        "no_signal": "Пока нет подтверждённого сигнала. Ложные сигналы не отправляются.",
        "status_text": "Рынок: {market}\nАктивы: {assets}\nИнтервалы: {tfs}\nНаблюдение: {watch}",
        "help_text": "Сейчас бот сохраняет настройки. Для реальных сигналов CALL/PUT нужны надёжный источник данных и стратегия. Бот не открывает сделки. Не передавайте токен.",
        "stats_text": "Статистика станет доступна после подключения источника сигналов и учёта результатов.",
        "select_one_asset": "Выберите хотя бы один актив.",
        "select_one_tf": "Выберите хотя бы один интервал.",
        "unknown": "Неизвестный выбор. Повторите действие через меню.",
    },
    "en": {
        "welcome": "Welcome to SignalsPocketGbtsBot.",
        "menu": "Main menu", "signals": "📡 Signal monitoring",
        "assets": "💱 Assets", "timeframes": "⏱ Timeframes",
        "market": "🌐 Market", "language": "🌍 Language",
        "stats": "📊 Statistics", "status": "⚙️ Your settings",
        "help": "ℹ️ Help", "saved": "Selection saved.",
        "watch_on": "Monitoring enabled. No signals will be sent until a verified live data source is connected.",
        "watch_off": "Monitoring stopped.",
        "choose_asset": "Choose assets to monitor:", "choose_tf": "Choose timeframes:",
        "choose_market": "Choose a market:", "choose_lang": "Choose a language:",
        "no_signal": "No confirmed signal yet. No fabricated signals are sent.",
        "status_text": "Market: {market}\nAssets: {assets}\nTimeframes: {tfs}\nMonitoring: {watch}",
        "help_text": "This bot currently stores preferences only. Real CALL/PUT signals require a reliable data feed and a strategy. The bot does not place trades. Never share your token.",
        "stats_text": "Statistics will be available after a live signal source and outcome tracking are connected.",
        "select_one_asset": "Select at least one asset.",
        "select_one_tf": "Select at least one timeframe.",
        "unknown": "Unknown selection. Please choose again from the menu.",
    },
}

ASSETS = ["EUR/USD", "GBP/USD", "USD/JPY", "AUD/USD", "USD/CAD", "XAU/USD"]
TIMEFRAMES = ["1m", "5m", "15m", "30m", "1h", "4h"]
MARKETS = {"forex": "Forex", "otc": "OTC", "both": "Forex + OTC"}
LANGUAGE_NAMES = {
    "az": "🇦🇿 Azərbaycan dili",
    "tr": "🇹🇷 Türkçe",
    "ru": "🇷🇺 Русский",
    "en": "🇬🇧 English",
}
DEFAULT_STATE = {
    "lang": "az",
    "market": "both",
    "assets": ["EUR/USD"],
    "tfs": ["1m"],
    "watch": False,
}


def _connect() -> sqlite3.Connection:
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    conn.execute(
        """CREATE TABLE IF NOT EXISTS user_preferences (
            user_id INTEGER PRIMARY KEY,
            state_json TEXT NOT NULL
        )"""
    )
    return conn


def load_state(user_id: int) -> dict[str, Any]:
    with _connect() as conn:
        row = conn.execute(
            "SELECT state_json FROM user_preferences WHERE user_id = ?",
            (user_id,),
        ).fetchone()
    state = DEFAULT_STATE.copy()
    if row:
        try:
            saved = json.loads(row[0])
            if isinstance(saved, dict):
                state.update(saved)
        except (TypeError, json.JSONDecodeError):
            log.warning("Invalid saved preferences for user %s; using defaults", user_id)

    # Validate persisted values in case the database was manually edited/old.
    if state.get("lang") not in LANGS:
        state["lang"] = "az"
    if state.get("market") not in MARKETS:
        state["market"] = "both"
    state["assets"] = [x for x in state.get("assets", []) if x in ASSETS] or ["EUR/USD"]
    state["tfs"] = [x for x in state.get("tfs", []) if x in TIMEFRAMES] or ["1m"]
    state["watch"] = bool(state.get("watch", False))
    return state


def save_state(user_id: int, state: dict[str, Any]) -> None:
    payload = json.dumps(state, ensure_ascii=False)
    with _connect() as conn:
        conn.execute(
            """INSERT INTO user_preferences(user_id, state_json)
               VALUES(?, ?)
               ON CONFLICT(user_id) DO UPDATE SET state_json = excluded.state_json""",
            (user_id, payload),
        )


def tr(state: dict[str, Any], key: str) -> str:
    return LANGS[state["lang"]][key]


def main_keyboard(state: dict[str, Any]) -> InlineKeyboardMarkup:
    lang = LANGS[state["lang"]]
    rows = [
        [InlineKeyboardButton(lang["signals"], callback_data="signals")],
        [
            InlineKeyboardButton(lang["assets"], callback_data="assets"),
            InlineKeyboardButton(lang["timeframes"], callback_data="tfs"),
        ],
        [
            InlineKeyboardButton(lang["market"], callback_data="market"),
            InlineKeyboardButton(lang["status"], callback_data="status"),
        ],
        [
            InlineKeyboardButton(lang["stats"], callback_data="stats"),
            InlineKeyboardButton(lang["language"], callback_data="language"),
        ],
        [InlineKeyboardButton(lang["help"], callback_data="help")],
    ]
    return InlineKeyboardMarkup(rows)


def selection_keyboard(items: list[str], selected: list[str], prefix: str) -> InlineKeyboardMarkup:
    rows = [
        [InlineKeyboardButton(("✅ " if item in selected else "▫️ ") + item,
                              callback_data=f"{prefix}:{item}")]
        for item in items
    ]
    rows.extend([
        [InlineKeyboardButton("💾 Save", callback_data="save")],
        [InlineKeyboardButton("⬅️", callback_data="home")],
    ])
    return InlineKeyboardMarkup(rows)


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    user_id = update.effective_user.id
    state = load_state(user_id)
    await update.message.reply_text(
        tr(state, "welcome") + "\n\n" + tr(state, "menu"),
        reply_markup=main_keyboard(state),
    )


async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    state = load_state(update.effective_user.id)
    await update.message.reply_text(tr(state, "help_text"))


async def menu_callback(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    query = update.callback_query
    user_id = query.from_user.id
    state = load_state(user_id)
    data = query.data or ""

    # Answer callback queries exactly once; Telegram ignores a second answer.
    if data.startswith("asset:") and data.partition(":")[2] in state["assets"] and len(state["assets"]) == 1:
        await query.answer(tr(state, "select_one_asset"), show_alert=True)
        return
    if data.startswith("tf:") and data.partition(":")[2] in state["tfs"] and len(state["tfs"]) == 1:
        await query.answer(tr(state, "select_one_tf"), show_alert=True)
        return
    await query.answer()

    if data == "home":
        await query.edit_message_text(tr(state, "menu"), reply_markup=main_keyboard(state))
        return

    if data == "assets":
        await query.edit_message_text(
            tr(state, "choose_asset"),
            reply_markup=selection_keyboard(ASSETS, state["assets"], "asset"),
        )
        return

    if data.startswith("asset:"):
        asset = data.partition(":")[2]
        if asset not in ASSETS:
            await query.edit_message_text(tr(state, "unknown"), reply_markup=main_keyboard(state))
            return
        if asset in state["assets"]:
            state["assets"].remove(asset)
        else:
            state["assets"].append(asset)
        save_state(user_id, state)
        await query.edit_message_reply_markup(
            reply_markup=selection_keyboard(ASSETS, state["assets"], "asset")
        )
        return

    if data == "tfs":
        await query.edit_message_text(
            tr(state, "choose_tf"),
            reply_markup=selection_keyboard(TIMEFRAMES, state["tfs"], "tf"),
        )
        return

    if data.startswith("tf:"):
        timeframe = data.partition(":")[2]
        if timeframe not in TIMEFRAMES:
            await query.edit_message_text(tr(state, "unknown"), reply_markup=main_keyboard(state))
            return
        if timeframe in state["tfs"]:
            state["tfs"].remove(timeframe)
        else:
            state["tfs"].append(timeframe)
        save_state(user_id, state)
        await query.edit_message_reply_markup(
            reply_markup=selection_keyboard(TIMEFRAMES, state["tfs"], "tf")
        )
        return

    if data == "market":
        rows = [[InlineKeyboardButton(value, callback_data=f"market:{key}")]
                for key, value in MARKETS.items()]
        rows.append([InlineKeyboardButton("⬅️", callback_data="home")])
        await query.edit_message_text(tr(state, "choose_market"),
                                      reply_markup=InlineKeyboardMarkup(rows))
        return

    if data.startswith("market:"):
        market = data.partition(":")[2]
        if market not in MARKETS:
            await query.edit_message_text(tr(state, "unknown"), reply_markup=main_keyboard(state))
            return
        state["market"] = market
        save_state(user_id, state)
        await query.edit_message_text(tr(state, "saved"), reply_markup=main_keyboard(state))
        return

    if data == "language":
        rows = [[InlineKeyboardButton(name, callback_data=f"lang:{code}")]
                for code, name in LANGUAGE_NAMES.items()]
        rows.append([InlineKeyboardButton("⬅️", callback_data="home")])
        await query.edit_message_text(tr(state, "choose_lang"),
                                      reply_markup=InlineKeyboardMarkup(rows))
        return

    if data.startswith("lang:"):
        language = data.partition(":")[2]
        if language not in LANGS:
            await query.edit_message_text(tr(state, "unknown"), reply_markup=main_keyboard(state))
            return
        state["lang"] = language
        save_state(user_id, state)
        await query.edit_message_text(tr(state, "saved"), reply_markup=main_keyboard(state))
        return

    if data == "signals":
        state["watch"] = not state["watch"]
        save_state(user_id, state)
        await query.edit_message_text(
            tr(state, "watch_on" if state["watch"] else "watch_off"),
            reply_markup=main_keyboard(state),
        )
        return

    if data == "status":
        message = tr(state, "status_text").format(
            market=MARKETS[state["market"]],
            assets=", ".join(state["assets"]),
            tfs=", ".join(state["tfs"]),
            watch="ON" if state["watch"] else "OFF",
        )
        await query.edit_message_text(message, reply_markup=main_keyboard(state))
        return

    if data == "stats":
        await query.edit_message_text(tr(state, "stats_text"), reply_markup=main_keyboard(state))
        return

    if data == "help":
        await query.edit_message_text(tr(state, "help_text"), reply_markup=main_keyboard(state))
        return

    if data == "save":
        save_state(user_id, state)
        await query.edit_message_text(tr(state, "saved"), reply_markup=main_keyboard(state))
        return

    await query.edit_message_text(tr(state, "unknown"), reply_markup=main_keyboard(state))


async def error_handler(update: object, context: ContextTypes.DEFAULT_TYPE) -> None:
    log.exception("Unhandled Telegram update error", exc_info=context.error)


def main() -> None:
    if not TOKEN or TOKEN == "PASTE_YOUR_BOT_TOKEN_HERE":
        raise RuntimeError(
            "TELEGRAM_BOT_TOKEN is missing. Add your BotFather token to the environment."
        )
    # Create/check the database before starting polling.
    with _connect():
        pass
    app = Application.builder().token(TOKEN).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("help", help_command))
    app.add_handler(CallbackQueryHandler(menu_callback))
    app.add_error_handler(error_handler)
    log.info("Bot started. Preferences are stored in SQLite; live signal feed is not connected.")
    app.run_polling(allowed_updates=Update.ALL_TYPES)


if __name__ == "__main__":
    main()
