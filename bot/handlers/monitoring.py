from aiogram import Router, F
from aiogram.types import CallbackQuery, Message
from aiogram.fsm.context import FSMContext
from services.api import APIClient
from keyboards.main import MonitoringCallback, main_keyboard, monitoring_keyboard

router = Router()

@router.message(F.text == "🔒 Охрана")
async def monitoring_menu(message: Message, state: FSMContext):
    await state.set_state(None) 
    data = await state.get_data()
    token = data.get("token")
    
    if not token:
        await message.answer("Сначала нажми /start")
        return
    
    
    last_msg_id = data.get("last_menu_msg_id")
    if last_msg_id:
        try:
            await message.bot.delete_message(
                chat_id=message.chat.id,
                message_id=last_msg_id
            )
        except:
            pass

    api = APIClient(token=token)
    result = await api.get_monitoring_status()
    if "detail" in result:
        await message.answer("⛔️ Нет доступа. Нажми /start")
        await state.clear()
        return

    is_active = result.get("is_active", False)
    status = "🔒 Активна" if is_active else "🔓 Не активна"
    
    msg = await message.answer(
        f"Статус охраны: <b>{status}</b>\n\nВыбери действие:",
        reply_markup=monitoring_keyboard()
    )
    await state.update_data(last_menu_msg_id=msg.message_id)

@router.callback_query(MonitoringCallback.filter(F.action == "activate"))
async def activate_monitoring(callback: CallbackQuery, state: FSMContext):
    data = await state.get_data()
    token = data.get("token")
    
    if not token:
        await callback.answer("Сначала нажми /start", show_alert=True)
        return
    
    api = APIClient(token=token)
    result = await api.activate_monitoring()
    
    if "detail" in result:
        await callback.answer(f"❌ {result['detail']}", show_alert=True)
        return
    
    await callback.answer("✅ Охрана активирована!")
    await callback.message.edit_text(
        "🔒 <b>Охрана активирована!</b>\nВсе датчики включены.",
    )

@router.callback_query(MonitoringCallback.filter(F.action == "deactivate"))
async def deactivate_monitoring(callback: CallbackQuery, state: FSMContext):
    data = await state.get_data()
    token = data.get("token")
    
    if not token:
        await callback.answer("Сначала нажми /start", show_alert=True)
        return
    
    api = APIClient(token=token)
    result = await api.deactivate_monitoring()
    
    if "detail" in result:
        await callback.answer(f"❌ {result['detail']}", show_alert=True)
        return
    
    await callback.answer("✅ Охрана деактивирована!")
    await callback.message.edit_text(
        "🔓 <b>Охрана деактивирована!</b>",
    )

@router.callback_query(MonitoringCallback.filter(F.action == "status"))
async def monitoring_status(callback: CallbackQuery, state: FSMContext):
    data = await state.get_data()
    token = data.get("token")
    
    if not token:
        await callback.answer("Сначала нажми /start", show_alert=True)
        return
    
    api = APIClient(token=token)
    result = await api.get_monitoring_status()
    
    is_active = result.get("is_active", False)
    status = "🔒 Активна" if is_active else "🔓 Не активна"
    
    await callback.answer()
    await callback.message.edit_text(
        f"📊 Статус охраны: <b>{status}</b>",
        reply_markup=monitoring_keyboard()
    )

@router.callback_query(MonitoringCallback.filter(F.action == "back"))
async def monitoring_back(callback: CallbackQuery):
    await callback.answer()
    await callback.message.delete()