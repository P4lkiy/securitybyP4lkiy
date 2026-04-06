from aiogram import Router
from aiogram.filters import CommandStart, Command
from aiogram.types import Message
from aiogram.fsm.context import FSMContext
from services.api import APIClient
from keyboards.main import main_keyboard

router = Router()

@router.message(CommandStart())
async def cmd_start(message: Message, state: FSMContext):
    telegram_id = message.from_user.id
    name = message.from_user.full_name
    username = message.from_user.username or ""

    api = APIClient()
    result = await api.register_telegram(
        telegram_id=telegram_id,
        name=name,
        telegram_nickname=username
    )

    # API вернул ошибку — пользователь не в списке
    if "detail" in result:
        await message.answer(
            "⛔️ У тебя нет доступа к этой системе.\n"
            "Обратись к владельцу системы."
        )
        return

    token = result.get("access_token")
    if not token:
        await message.answer("Ошибка регистрации. Попробуй снова.")
        return

    await state.update_data(token=token)

    await message.answer(
        f"Привет, <b>{name}</b>!\n"
        f"Добро пожаловать в систему безопасности.\n\n"
        f"Выбери действие:",
        reply_markup=main_keyboard()
    )

@router.message(Command("menu"))
async def cmd_menu(message: Message, state: FSMContext):
    data = await state.get_data()
    token = data.get("token")
    
    if not token:
        await message.answer("Сначала нажми /start")
        return
    
    await message.answer(
        "Выбери действие:",
        reply_markup=main_keyboard()
    )