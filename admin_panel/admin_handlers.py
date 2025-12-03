from aiogram import types, F
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from configurations.config import ADMIN_IDS
from configurations.google_sheets import create_sheet, send_new_competition_notification
from configurations.google_sheets import subscribers  # Импортируем список подписчиков


class CompetitionRegistration(StatesGroup):
    waiting_for_name = State()


class MassMailingStates(StatesGroup):
    waiting_for_message = State()
    waiting_for_confirmation = State()


def is_admin(user_id: int) -> bool:
    return user_id in ADMIN_IDS


async def register_competition(message: types.Message, state: FSMContext):
    if not is_admin(message.from_user.id):
        await message.answer("У вас нет прав для выполнения этой команды")
        return

    await state.set_state(CompetitionRegistration.waiting_for_name)
    await message.answer("Введите название соревнования:")


async def process_competition_name(message: types.Message, state: FSMContext, bot):
    try:
        sheet_name = message.text
        # Передаем admin_id (ID пользователя, который создает соревнование)
        admin_id = message.from_user.id
        url = await create_sheet(sheet_name, bot, admin_id)
        await message.answer(f"✅ Таблица для соревнования '{sheet_name}' создана!\n\nСсылка на таблицу была отправлена вам в чат.")
    except Exception as e:
        await message.answer(f"❌ Ошибка при создании таблицы: {str(e)}")
    finally:
        await state.clear()


async def mass_mailing(message: types.Message, state: FSMContext):
    """Обработчик кнопки Массовая рассылка"""
    if not is_admin(message.from_user.id):
        await message.answer("У вас нет прав для выполнения этой команды")
        return

    subscribers_count = len(subscribers)
    if subscribers_count == 0:
        await message.answer("❌ Нет подписчиков для рассылки")
        return

    await state.set_state(MassMailingStates.waiting_for_message)
    await message.answer(
        f"📢 Начинаем массовую рассылку\n"
        f"👥 Количество подписчиков: {subscribers_count}\n\n"
        f"Введите сообщение для рассылки:",
        reply_markup=types.ReplyKeyboardRemove(),
    )


async def process_mailing_message(message: types.Message, state: FSMContext):
    """Обработчик ввода сообщения для рассылки"""
    mailing_text = message.text
    subscribers_count = len(subscribers)

    await state.update_data(mailing_text=mailing_text)
    await state.set_state(MassMailingStates.waiting_for_confirmation)

    # Создаем клавиатуру для подтверждения
    keyboard = types.ReplyKeyboardMarkup(
        keyboard=[
            [types.KeyboardButton(text="✅ Да, отправить")],
            [types.KeyboardButton(text="❌ Нет, отменить")],
        ],
        resize_keyboard=True,
    )

    await message.answer(
        f"📋 Предпросмотр сообщения:\n\n"
        f"{mailing_text}\n\n"
        f"👥 Будет отправлено: {subscribers_count} подписчикам\n\n"
        f"Подтверждаете отправку?",
        reply_markup=keyboard,
    )


async def process_mailing_confirmation(message: types.Message, state: FSMContext, bot):
    """Обработчик подтверждения рассылки"""
    if message.text == "✅ Да, отправить":
        data = await state.get_data()
        mailing_text = data["mailing_text"]
        subscribers_count = len(subscribers)

        # Отправляем сообщение всем подписчикам
        successful_sends = 0
        failed_sends = 0

        await message.answer(
            "🔄 Начинаю рассылку...", reply_markup=types.ReplyKeyboardRemove()
        )

        for user_id in subscribers:
            try:
                await bot.send_message(chat_id=user_id, text=mailing_text)
                successful_sends += 1

                # Небольшая задержка чтобы не превысить лимиты Telegram
                await asyncio.sleep(0.1)

            except Exception as e:
                print(f"Не удалось отправить сообщение пользователю {user_id}: {e}")
                failed_sends += 1

        # Возвращаем админскую клавиатуру
        from configurations.keyboards import get_admin_keyboard

        await message.answer(
            f"✅ Рассылка завершена!\n\n"
            f"📊 Статистика:\n"
            f"✅ Успешно: {successful_sends}\n"
            f"❌ Неудачно: {failed_sends}\n"
            f"👥 Всего: {subscribers_count}",
            reply_markup=get_admin_keyboard(),
        )

    elif message.text == "❌ Нет, отменить":
        from configurations.keyboards import get_admin_keyboard

        await message.answer("❌ Рассылка отменена", reply_markup=get_admin_keyboard())
    else:
        await message.answer("Пожалуйста, выберите вариант из кнопок:")
        return

    await state.clear()
