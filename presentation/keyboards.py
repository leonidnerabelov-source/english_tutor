from aiogram.types import ReplyKeyboardMarkup, KeyboardButton


def main_menu() -> ReplyKeyboardMarkup:
    return ReplyKeyboardMarkup(
        keyboard=[
            [KeyboardButton(text="📚 Изучать слова"),
             KeyboardButton(text="✏️ Упражнения")],
            [KeyboardButton(text="📖 Мой словарь"),
             KeyboardButton(text="💡 Советы")],
            [KeyboardButton(text="⚙️ Настройки")],
        ],
        resize_keyboard=True,
    )
