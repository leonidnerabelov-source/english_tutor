import random
import logging

from aiogram import Bot, Dispatcher, Router, F
from aiogram.filters import CommandStart, Command
from aiogram.types import Message

from application.learning_service import LearningService
from infrastructure.database import SQLiteWordRepository
from infrastructure.api_service import DictionaryApi
from presentation.keyboards import main_menu

router = Router()
repository = SQLiteWordRepository()
service = LearningService(repository, DictionaryApi())

pending_quiz = {}
last_lookup = {}


@router.message(CommandStart())
async def start(message: Message):
    await message.answer(
        "Привет! 👋 Я English Tutor.\n\n"
        "Помогу изучать английские слова, тренироваться и получать советы.\n"
        "Выбери нужный раздел в меню.",
        reply_markup=main_menu(),
    )


@router.message(Command("help"))
async def help_command(message: Message):
    await message.answer(
        "Команды:\n/start — главное меню\n/help — помощь\n"
        "/save — сохранить последнее найденное слово\n"
        "Также используй кнопки меню."
    )


@router.message(F.text == "📚 Изучать слова")
async def learn_prompt(message: Message):
    await message.answer("Напиши английское слово, которое хочешь изучить.")


@router.message(F.text == "✏️ Упражнения")
async def quiz_start(message: Message):
    words = service.get_words(message.from_user.id)

    if len(words) < 2:
        await message.answer(
            "Для упражнения нужно хотя бы 2 слова в словаре. "
            "Сначала найди несколько слов в разделе «Изучать слова»."
        )
        return

    question = random.choice(words)
    options = {question.translation}

    while len(options) < min(4, len(words)):
        options.add(random.choice(words).translation)

    options = list(options)
    random.shuffle(options)
    pending_quiz[message.from_user.id] = (question.translation, options)

    await message.answer(
        f"Как переводится слово *{question.english}?*\n\n"
        + "\n".join(
            f"{i + 1}. {option}"
            for i, option in enumerate(options)
        ),
        parse_mode="Markdown",
    )


@router.message(F.text == "📖 Мой словарь")
async def show_vocabulary(message: Message):
    words = service.get_words(message.from_user.id)

    if not words:
        await message.answer("Твой словарь пока пуст. Найди первое слово!")
        return

    lines = [
        f"{word.id}. {word.english} — {word.translation}"
        for word in words
    ]

    await message.answer(
        "📖 Твой словарь:\n\n"
        + "\n".join(lines)
        + "\n\nЧтобы удалить слово, отправь: /delete ID"
    )


@router.message(Command("delete"))
async def delete_word(message: Message):
    parts = (message.text or "").split()

    if len(parts) != 2 or not parts[1].isdigit():
        await message.answer("Использование: /delete ID")
        return

    deleted = service.delete_word(message.from_user.id, int(parts[1]))
    await message.answer(
        "Слово удалено." if deleted else "Слово не найдено."
    )


@router.message(F.text == "💡 Советы")
async def tips(message: Message):
    await message.answer(
        "💡 Советы по изучению английского:\n\n"
        "1. Учите по 5–10 новых слов ежедневно.\n"
        "2. Повторяйте слова через интервалы времени.\n"
        "3. Составляйте собственные предложения с новыми словами.\n"
        "4. Слушайте произношение и повторяйте вслух.\n"
        "5. Занимайтесь регулярно, даже по 10 минут в день."
    )


@router.message(F.text == "⚙️ Настройки")
async def settings(message: Message):
    goal = repository.get_daily_goal(message.from_user.id)
    await message.answer(
        f"Твоя ежедневная цель: {goal} слов.\n"
        "Чтобы изменить её, отправь /goal ЧИСЛО (от 1 до 50)."
    )


@router.message(Command("goal"))
async def set_goal(message: Message):
    parts = (message.text or "").split()

    if len(parts) != 2 or not parts[1].isdigit():
        await message.answer("Использование: /goal 5")
        return

    try:
        repository.set_daily_goal(message.from_user.id, int(parts[1]))
        await message.answer("Ежедневная цель сохранена.")
    except ValueError as error:
        await message.answer(str(error))


@router.message(Command("save"))
async def save_word(message: Message):
    data = last_lookup.get(message.from_user.id)

    if not data:
        await message.answer("Сначала найди слово, затем отправь /save.")
        return

    service.save_word(message.from_user.id, data)
    await message.answer(f"Слово {data['english']} добавлено в твой словарь.")


@router.message()
async def handle_text(message: Message):
    user_id = message.from_user.id

    if user_id in pending_quiz:
        correct, options = pending_quiz.pop(user_id)
        answer = (message.text or "").strip()

        if answer.isdigit() and 1 <= int(answer) <= len(options):
            answer = options[int(answer) - 1]

        if answer.casefold() == correct.casefold():
            await message.answer("✅ Правильно! Отличная работа.")
        else:
            await message.answer(
                f"❌ Пока неверно. Правильный ответ: {correct}"
            )
        return

    try:
        data = await service.find_word(message.text or "")

        phonetic = data["transcription"].strip("/[]")
        phonetic_text = f"[{phonetic}]" if phonetic else "не указана"

        text = (
            f"📚 {data['english']}\n"
            f"Перевод: {data['translation']}\n"
            f"Транскрипция: {phonetic_text}\n"
            f"Пример: {data['example'] or 'пример не найден'}\n\n"
            "Чтобы добавить слово в словарь, отправь /save"
        )

        last_lookup[user_id] = data

        await message.answer(text)

        if data.get("pronunciation_url"):
            try:
                await message.answer_audio(
                    data["pronunciation_url"]
                )
            except Exception:
                logging.exception("Не удалось отправить аудио")
                await message.answer(
                    "Аудиопроизношение временно недоступно."
                )

    except LookupError as error:
        await message.answer(str(error))

    except (ValueError, TypeError) as error:
        await message.answer(f"Проверь ввод: {error}")

    except Exception:
        logging.exception("Ошибка при обработке слова")
        await message.answer(
            "Не удалось получить данные. Проверь подключение "
            "к интернету и попробуй позже."
        )

async def run_bot(token: str):
    bot = Bot(token=token)
    dispatcher = Dispatcher()
    dispatcher.include_router(router)

    try:
        await dispatcher.start_polling(bot)
    finally:
        await bot.session.close()
@router.message(CommandStart())
async def start(message: Message):
    await message.answer(
        "Привет! 👋 Я English Tutor.\n\n"
        "Помогу изучать английские слова, тренироваться и получать советы.\n"
        "Выбери нужный раздел в меню ниже 👇",
        reply_markup=main_menu(),
    )