from aiogram import Router, F
from aiogram.types import Message, CallbackQuery
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from services.api import APIClient
from keyboards.main import SettingsCallback, settings_keyboard, role_keyboard, DeleteUserCallback, users_list_keyboard, broadcast_keyboard

router = Router()

class AddUserState(StatesGroup):
    waiting_for_telegram_id = State()
    waiting_for_role = State()
    waiting_for_broadcast = State()

@router.message(F.text == "⚙️ Настройки")
async def settings_menu(message: Message, state: FSMContext):
    data = await state.get_data()
    token = data.get("token")
    
    if not token:
        await message.answer("Сначала нажми /start")
        return
    api = APIClient(token=token)
    # проверяем что пользователь owner
    me = await api.get_me()
    if me.get("role") != "owner":
        await message.answer("⛔️ Только владелец системы может открыть настройки")
        return
    
    await message.answer(
        "⚙️ <b>Настройки</b>\n\nВыбери действие:",
        reply_markup=settings_keyboard()
    )

@router.callback_query(SettingsCallback.filter(F.action == "add_user"))
async def add_user(callback: CallbackQuery, state: FSMContext):
    await callback.answer()
    await callback.message.edit_text(
        "👥 Введи Telegram ID пользователя которого хочешь добавить:"
    )
    await state.set_state(AddUserState.waiting_for_telegram_id)

@router.message(AddUserState.waiting_for_telegram_id)
async def process_telegram_id(message: Message, state: FSMContext):
    data = await state.get_data()
    token = data.get("token")
    
    try:
        telegram_id = int(message.text)
    except ValueError:
        await message.answer("❌ Неверный формат. Введи числовой Telegram ID")
        return
    
    await state.update_data(new_user_telegram_id=telegram_id)
    await state.set_state(AddUserState.waiting_for_role)
    
    await message.answer("Выбери роль пользователя:", reply_markup=role_keyboard())

@router.callback_query(F.data.startswith("role_"))
async def process_role(callback: CallbackQuery, state: FSMContext):
    role = callback.data.split("_")[1]
    data = await state.get_data()
    token = data.get("token")
    telegram_id = data.get("new_user_telegram_id")
    
    api = APIClient(token=token)
    result = await api.invite_user(telegram_id=telegram_id, role=role)
    
    await callback.answer()
    if "detail" in result:
        await callback.message.edit_text(f"❌ {result['detail']}")
    else:
        await callback.message.edit_text(
            f"✅ Пользователь добавлен!\nTelegram ID: {telegram_id}\nРоль: {role}",
            reply_markup=settings_keyboard()
        )
    
    await state.set_state(None)

@router.callback_query(SettingsCallback.filter(F.action == "list_users"))
async def list_users(callback: CallbackQuery, state: FSMContext):
    data = await state.get_data()
    token = data.get("token")
    
    api = APIClient(token=token)
    users = await api.get_users()
    
    if not isinstance(users, list):
        await callback.answer("❌ Ошибка", show_alert=True)
        return
    
    text = "👥 <b>Пользователи:</b>\n\n"
    for user in users:
        text += f"• {user['name']} — {user['telegram_id']}\n"
    
    await callback.answer()
    await callback.message.edit_text(text, reply_markup=settings_keyboard())

@router.callback_query(SettingsCallback.filter(F.action == "back"))
async def settings_back(callback: CallbackQuery, state: FSMContext):
    await state.set_state(None)
    await callback.answer()
    await callback.message.delete()



@router.callback_query(SettingsCallback.filter(F.action == "delete_user"))
async def delete_user_menu(callback: CallbackQuery, state: FSMContext):
    data = await state.get_data()
    token = data.get("token")
    
    api = APIClient(token=token)
    users = await api.get_users()
    
    if not isinstance(users, list) or not users:
        await callback.answer("❌ Пользователей нет", show_alert=True)
        return
    
    await callback.answer()
    await callback.message.edit_text(
        "🗑️ Выбери пользователя для удаления:",
        reply_markup=users_list_keyboard(users)
    )

@router.callback_query(DeleteUserCallback.filter())
async def delete_user_confirm(callback: CallbackQuery, callback_data: DeleteUserCallback, state: FSMContext):
    data = await state.get_data()
    token = data.get("token")
    
    api = APIClient(token=token)
    result = await api.delete_user(user_id=callback_data.user_id)
    
    await callback.answer()
    if "detail" in result:
        await callback.message.edit_text(f"❌ {result['detail']}")
    else:
        await callback.message.edit_text(
            "✅ Пользователь удалён!",
            reply_markup=settings_keyboard()
        )

@router.callback_query(SettingsCallback.filter(F.action == "broadcast"))
async def broadcast_menu(callback: CallbackQuery, state: FSMContext):
    await callback.answer()
    await callback.message.edit_text(
        "📢 Введи текст сообщения которое получат все пользователи:",
        reply_markup=broadcast_keyboard()
    )
    await state.set_state(AddUserState.waiting_for_broadcast)

@router.message(AddUserState.waiting_for_broadcast)
async def process_broadcast(message: Message, state: FSMContext):
    data = await state.get_data()
    token = data.get("token")
    
    api = APIClient(token=token)
    result = await api.broadcast(text=message.text)
    
    if "detail" in result:
        await message.answer(f"❌ {result['detail']}")
    else:
        await message.answer(
            "✅ Сообщение отправлено всем пользователям!",
            reply_markup=settings_keyboard()
        )
    
    await state.set_state(None)