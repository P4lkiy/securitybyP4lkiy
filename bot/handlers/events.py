from aiogram import Router, F
from aiogram.types import Message, CallbackQuery
from aiogram.fsm.context import FSMContext
from services.api import APIClient
from keyboards.main import EventCallback, events_keyboard, main_keyboard
from aiogram.filters import Command

router = Router()

@router.message(F.text == "📋 События")
async def events_menu(message: Message, state: FSMContext):
    await state.set_state(None) 
    data = await state.get_data()
    token = data.get("token")
    
    if not token:
        await message.answer("Сначала нажми /start")
        return
    
    api = APIClient(token=token)
    events = await api.get_events()

    if not isinstance(events, list):
        await message.answer("⛔️ Нет доступа. Нажми /start")
        await state.clear()  # очищаем токен
        return
    
    if not events:
        await message.answer(
            "📋 <b>События</b>\n\nСобытий пока нет."
        )
        return
    
    recent = events[-5:]
    
    text = "📋 <b>Последние события:</b>\n\n"
    for event in recent:
        confirmed = "✅" if event["is_confirmed"] else "❌"
        text += f"{confirmed} {event['type']} — {event['created_at'][:16]}\n"
    
    await message.answer(text, reply_markup=events_keyboard(recent[-1]["id"]))

@router.callback_query(EventCallback.filter(F.action == "confirm"))
async def confirm_event(callback: CallbackQuery, callback_data: EventCallback, state: FSMContext):
    data = await state.get_data()
    token = data.get("token")
    
    if not token:
        await callback.answer("Сначала нажми /start", show_alert=True)
        return
    
    api = APIClient(token=token)
    await api.confirm_all_events()
    
    await callback.answer("✅ Пдтверждено!")
    await callback.message.delete()

@router.message(Command("confirm"))
async def confirm_from_command(message: Message, state: FSMContext):
    data = await state.get_data()
    token = data.get("token")
    if not token:
        await message.answer("Сначала нажми /start")
        return
    api = APIClient(token=token)
    await api.confirm_all_events()
    await message.delete()

@router.callback_query(EventCallback.filter(F.action == "back"))
async def events_back(callback: CallbackQuery):
    await callback.answer()
    await callback.message.delete()