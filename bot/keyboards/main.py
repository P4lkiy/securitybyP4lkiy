from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton, ReplyKeyboardMarkup, KeyboardButton
from aiogram.filters.callback_data import CallbackData

class MonitoringCallback(CallbackData, prefix="mon"):
    action: str

class EventCallback(CallbackData, prefix="evt"):
    action: str
    event_id: int = 0

class SettingsCallback(CallbackData, prefix="set"):
    action: str
    user_id: int = 0

class DeleteUserCallback(CallbackData, prefix="del"):
    user_id: int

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
            ),
            InlineKeyboardButton(
                text="◀️ Назад",
                callback_data=EventCallback(action="back").pack()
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


def settings_keyboard():
    return InlineKeyboardMarkup(inline_keyboard=[
        [
            InlineKeyboardButton(
                text="👥 Добавить пользователя",
                callback_data=SettingsCallback(action="add_user").pack()
            )
        ],
        [
            InlineKeyboardButton(
                text="📋 Список пользователей",
                callback_data=SettingsCallback(action="list_users").pack()
            )
        ],
        [
            InlineKeyboardButton(
                text="🗑️ Удалить пользователя",
                callback_data=SettingsCallback(action="delete_user").pack()
            )
        ],
        [
            InlineKeyboardButton(
                text="◀️ Назад",
                callback_data=SettingsCallback(action="back").pack()
            )
        ],
        [
            InlineKeyboardButton(
                text="📢 Отправить сообщение всем",
                callback_data=SettingsCallback(action="broadcast").pack()
            )
        ],
        
    ])

def role_keyboard():
    return InlineKeyboardMarkup(inline_keyboard=[
        [
            InlineKeyboardButton(text="👤 Member", callback_data="role_member"),
            InlineKeyboardButton(text="👑 Owner", callback_data="role_owner")
        ]
    ])

def users_list_keyboard(users: list):
    buttons = []
    for user in users:
        name = f"{user['name']} ID: {user['telegram_id']}"
        buttons.append([
            InlineKeyboardButton(
                text=f"🗑️ {name}",
                callback_data=DeleteUserCallback(user_id=user['id']).pack()
            )
        ])
    buttons.append([
        InlineKeyboardButton(
            text="◀️ Назад",
            callback_data=SettingsCallback(action="back").pack()
        )
    ])
    return InlineKeyboardMarkup(inline_keyboard=buttons)

def broadcast_keyboard():
    return InlineKeyboardMarkup(inline_keyboard=[[
        InlineKeyboardButton(
            text="❌ Отмена",
            callback_data=SettingsCallback(action="back").pack()
        )
    ]])