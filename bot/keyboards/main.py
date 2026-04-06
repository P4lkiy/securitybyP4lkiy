from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton, ReplyKeyboardMarkup, KeyboardButton
from aiogram.filters.callback_data import CallbackData

class MonitoringCallback(CallbackData, prefix="mon"):
    action: str

class EventCallback(CallbackData, prefix="evt"):
    action: str
    event_id: int = 0

def main_keyboard():
    return ReplyKeyboardMarkup(
        keyboard=[
            [
                KeyboardButton(text="🔒 Охрана"),
                KeyboardButton(text="📋 События")
            ],
            [
                KeyboardButton(text="⚙️ Настройки")
            ]
        ],
        resize_keyboard=True
    )

def monitoring_keyboard():
    return InlineKeyboardMarkup(inline_keyboard=[
        [
            InlineKeyboardButton(
                text="🔒 Активировать",
                callback_data=MonitoringCallback(action="activate").pack()
            ),
            InlineKeyboardButton(
                text="🔓 Деактивировать",
                callback_data=MonitoringCallback(action="deactivate").pack()
            )
        ],
        [
            InlineKeyboardButton(
                text="📊 Статус",
                callback_data=MonitoringCallback(action="status").pack()
            )
        ]
    ])


def events_keyboard(event_id: int):
    return InlineKeyboardMarkup(inline_keyboard=[
        [
            InlineKeyboardButton(
                text="✅ Подтвердить все",
                callback_data=EventCallback(action="confirm", event_id=event_id).pack()
            )
        ],
        [
            InlineKeyboardButton(
                text="◀️ Назад",
                callback_data=EventCallback(action="back").pack()
            )
        ]
    ])