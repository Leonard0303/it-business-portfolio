import os
import json
from dotenv import load_dotenv
from telegram import InlineKeyboardButton, InlineKeyboardMarkup, Update
from telegram.ext import (
    ApplicationBuilder, CallbackQueryHandler, CommandHandler, MessageHandler, filters, ContextTypes
)
from openai import OpenAI
from nlp_utils import analyze_text

# Загружаем конфигурацию
load_dotenv()

TELEGRAM_TOKEN = os.getenv("TELEGRAM_TOKEN")
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
BOT_NAME = os.getenv("BOT_NAME", "Leonard")
MEMORY_FILE = os.getenv("MEMORY_FILE", "memory.json")

# Инициализация OpenAI клиента
client = OpenAI(api_key=OPENAI_API_KEY)

# ---------- Память ----------
def load_memory():
    if os.path.exists(MEMORY_FILE):
        with open(MEMORY_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    return []

def save_memory(memory):
    with open(MEMORY_FILE, "w", encoding="utf-8") as f:
        json.dump(memory, f, ensure_ascii=False, indent=2)

# ---------- Команды ----------
def build_main_keyboard():
    return InlineKeyboardMarkup(
        [
            [
                InlineKeyboardButton("Принять пачку сообщений", callback_data="batch_toggle"),
            ],
            [
                InlineKeyboardButton("Задать вопросы по сообщениям", callback_data="ask_mode"),
            ],
        ]
    )


def _ensure_user_state(context: ContextTypes.DEFAULT_TYPE):
    if "batch_mode" not in context.user_data:
        context.user_data["batch_mode"] = False
    if "ask_mode" not in context.user_data:
        context.user_data["ask_mode"] = False
    if "batch_messages" not in context.user_data:
        context.user_data["batch_messages"] = []
    if "batch_processed" not in context.user_data:
        context.user_data["batch_processed"] = None
    if "questions" not in context.user_data:
        context.user_data["questions"] = []


def _process_batch(messages):
    batch_text = "\n".join(messages)
    analysis = analyze_text(batch_text, history=[{"role": "user", "content": m} for m in messages])
    return {
        "count": len(messages),
        "batch_text": batch_text,
        "analysis": analysis,
    }


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    _ensure_user_state(context)
    await update.message.reply_text(
        "Здравствуйте Екатерина Романовна этот бот написали Леонард и Андрей. "
        "Тут используется API-ключ OpenAI и технологию NLP",
        reply_markup=build_main_keyboard(),
    )


async def on_button(update: Update, context: ContextTypes.DEFAULT_TYPE):
    _ensure_user_state(context)

    query = update.callback_query
    await query.answer()

    data = query.data

    if data == "batch_toggle":
        context.user_data["ask_mode"] = False

        if not context.user_data["batch_mode"]:
            context.user_data["batch_mode"] = True
            context.user_data["batch_messages"] = []
            context.user_data["batch_processed"] = None
            await query.message.reply_text(
                "Режим приёма пачки включён. Присылай сообщения — я буду их принимать.\n"
                "Когда закончишь, нажми 'Принять пачку сообщений' ещё раз — я обработаю пачку.",
                reply_markup=build_main_keyboard(),
            )
            return

        context.user_data["batch_mode"] = False
        batch = context.user_data.get("batch_messages", [])
        if not batch:
            await query.message.reply_text(
                "Пачка пустая. Нажми 'Принять пачку сообщений' и пришли несколько сообщений.",
                reply_markup=build_main_keyboard(),
            )
            return

        context.user_data["batch_processed"] = _process_batch(batch)
        await query.message.reply_text(
            f"Пачка принята и обработана. Сообщений: {len(batch)}.\n"
            "Теперь нажми 'Задать вопросы по сообщениям' и задай вопрос.",
            reply_markup=build_main_keyboard(),
        )
        return

    if data == "ask_mode":
        context.user_data["batch_mode"] = False

        processed = context.user_data.get("batch_processed")
        if not processed:
            await query.message.reply_text(
                "Нет обработанной пачки. Сначала нажми 'Принять пачку сообщений' и заверши приём пачки.",
                reply_markup=build_main_keyboard(),
            )
            return

        # Toggle: 1) включить сбор вопросов, 2) повторное нажатие — обработать все вопросы разом
        if not context.user_data.get("ask_mode"):
            context.user_data["ask_mode"] = True
            context.user_data["questions"] = []
            await query.message.reply_text(
                "Режим вопросов включён. Отправь несколько вопросов сообщениями (сколько нужно).\n"
                "Когда закончишь — нажми 'Задать вопросы по сообщениям' ещё раз, и я отвечу на все сразу.",
                reply_markup=build_main_keyboard(),
            )
            return

        questions = context.user_data.get("questions", [])
        if not questions:
            await query.message.reply_text(
                "Ты ещё не отправил ни одного вопроса. Отправь хотя бы один вопрос сообщением, затем нажми кнопку ещё раз.",
                reply_markup=build_main_keyboard(),
            )
            return

        questions_text = "\n".join([f"{i+1}. {q}" for i, q in enumerate(questions)])
        nlp_result = analyze_text(questions_text, history=[{"role": "user", "content": processed["batch_text"]}])

        messages = [
            {
                "role": "system",
                "content": (
                    f"Ты — {BOT_NAME}. Пользователь передал пачку сообщений и задал несколько вопросов по ней. "
                    "Ответь на каждый вопрос отдельно, нумерованным списком 1..N. "
                    "Опирайся только на содержимое пачки. Если информации недостаточно — так и скажи."
                ),
            },
            {"role": "system", "content": f"Пачка сообщений (оригинал):\n{processed['batch_text']}"},
            {"role": "system", "content": f"Обработка пачки (NLP): {processed['analysis']}"},
            {"role": "system", "content": f"NLP-анализ списка вопросов: {nlp_result}"},
            {"role": "user", "content": f"Вопросы:\n{questions_text}"},
        ]

        try:
            response = client.chat.completions.create(
                model="gpt-4o",
                messages=messages,
                temperature=0.4,
            )
            bot_reply = response.choices[0].message.content
        except Exception as e:
            bot_reply = f"⚠️ Ошибка: {e}"

        context.user_data["ask_mode"] = False
        context.user_data["questions"] = []
        await query.message.reply_text(bot_reply, reply_markup=build_main_keyboard())
        return

# ---------- Основная логика ----------
async def chat(update: Update, context: ContextTypes.DEFAULT_TYPE):
    _ensure_user_state(context)
    user_text = update.message.text

    if context.user_data.get("batch_mode"):
        context.user_data["batch_messages"].append(user_text)
        await update.message.reply_text(
            f"Принято в пачку. Сейчас сообщений: {len(context.user_data['batch_messages'])}",
            reply_markup=build_main_keyboard(),
        )
        return

    if context.user_data.get("ask_mode"):
        processed = context.user_data.get("batch_processed")
        if not processed:
            context.user_data["ask_mode"] = False
            context.user_data["questions"] = []
            await update.message.reply_text(
                "Похоже, пачка не обработана. Сначала прими пачку сообщений.",
                reply_markup=build_main_keyboard(),
            )
            return

        context.user_data["questions"].append(user_text)
        await update.message.reply_text(
            f"Вопрос добавлен. Сейчас вопросов: {len(context.user_data['questions'])}.\n"
            "Добавь ещё вопросы сообщениями или нажми 'Задать вопросы по сообщениям' ещё раз, чтобы получить ответы на все сразу.",
            reply_markup=build_main_keyboard(),
        )
        return

    memory = load_memory()

    # NLP-анализ текста
    nlp_result = analyze_text(user_text, history=memory)

    # Сохраняем в память
    memory.append({"role": "user", "content": user_text})
    if len(memory) > 10:
        memory = memory[-10:]

    # Подготовка контекста
    messages = [
        {"role": "system", "content": f"Ты — {BOT_NAME}, умный философский ассистент, способный анализировать эмоции и контекст."},
    ] + memory + [
        {"role": "system", "content": f"Анализ пользователя: {nlp_result}"}
    ]

    try:
        response = client.chat.completions.create(
            model="gpt-4o",
            messages=messages,
            temperature=0.8
        )
        bot_reply = response.choices[0].message.content
    except Exception as e:
        bot_reply = f"⚠️ Ошибка: {e}"

    memory.append({"role": "assistant", "content": bot_reply})
    save_memory(memory)
    await update.message.reply_text(bot_reply, reply_markup=build_main_keyboard())

# ---------- Запуск ----------
def main():
    app = ApplicationBuilder().token(TELEGRAM_TOKEN).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CallbackQueryHandler(on_button))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, chat))

    print(f"🚀 {BOT_NAME} запущен...")
    app.run_polling()

if __name__ == "__main__":
    main()
