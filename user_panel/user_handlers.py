from aiogram import types, F
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton
from configurations.google_sheets import (
    add_participant_to_sheet,
    get_competitions,
    add_subscriber,
)
from storage import KATA_NAMES
from configurations.keyboards import get_kata_page_keyboard
from configurations.keyboards import (
    get_city_keyboard,
    get_age_group_keyboard,
    get_time_keyboard,
    get_user_keyboard,
)
from configurations.config import ADMIN_IDS


class SignupStates(StatesGroup):
    waiting_for_competition = State()
    waiting_for_fio = State()
    waiting_for_birth_date = State()
    waiting_for_kyu = State()
    waiting_for_iko_number = State()
    waiting_for_weight = State()
    waiting_for_participation_type = State()


class TrialLessonStates(StatesGroup):
    waiting_for_city = State()
    waiting_for_age_group = State()
    waiting_for_time = State()
    waiting_for_fio = State()
    waiting_for_phone = State()


# ==================== ОБРАБОТЧИКИ СОРЕВНОВАНИЙ (УПРОЩЕННЫЕ) ====================


async def signup_from_notification(callback: types.CallbackQuery, state: FSMContext):
    """Обработчик инлайн кнопки из уведомления"""
    await callback.answer()
    await signup_competition(callback.message, state)


async def signup_competition(message: types.Message, state: FSMContext):
    """Обработчик начала регистрации на соревнование"""
    competitions = get_competitions()
    if not competitions:
        await message.answer("На данный момент нет доступных соревнований")
        return

    keyboard = InlineKeyboardMarkup(inline_keyboard=[])
    for i, comp in enumerate(competitions):
        keyboard.inline_keyboard.append(
            [InlineKeyboardButton(text=comp, callback_data=f"comp_{i}")]
        )

    await state.set_state(SignupStates.waiting_for_competition)
    await message.answer("Выберите соревнование:", reply_markup=keyboard)


async def process_competition_selection(
    callback: types.CallbackQuery, state: FSMContext
):
    """Обработчик выбора соревнования"""
    comp_index = int(callback.data.replace("comp_", ""))
    competitions = get_competitions()
    comp_name = competitions[comp_index]

    await state.update_data(competition_name=comp_name)
    await state.set_state(SignupStates.waiting_for_fio)
    await callback.message.answer(f"Вы выбрали: {comp_name}\nВведите ваше ФИО:")


async def process_fio(message: types.Message, state: FSMContext):
    """Обработчик ввода ФИО"""
    await state.update_data(fio=message.text)
    await state.set_state(SignupStates.waiting_for_birth_date)
    await message.answer("Введите вашу дату рождения (формат: ДД.ММ.ГГГГ):")


async def process_birth_date(message: types.Message, state: FSMContext):
    """Обработчик ввода даты рождения"""
    await state.update_data(birth_date=message.text)
    await state.set_state(SignupStates.waiting_for_kyu)
    await message.answer("Введите ваш Кю:")


async def process_kyu(message: types.Message, state: FSMContext):
    """Обработчик ввода Кю"""
    await state.update_data(kyu=message.text)
    await state.set_state(SignupStates.waiting_for_iko_number)
    await message.answer("Введите ваш номер ИКО:")


async def process_iko_number(message: types.Message, state: FSMContext):
    """Обработчик ввода номера ИКО"""
    await state.update_data(iko_number=message.text)
    await state.set_state(SignupStates.waiting_for_weight)
    await message.answer("Введите ваш вес (кг):")


async def process_weight(message: types.Message, state: FSMContext):
    """Обработчик ввода веса"""
    await state.update_data(weight=message.text)
    await state.set_state(SignupStates.waiting_for_participation_type)

    keyboard = InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text="Ката", callback_data="part_ката")],
            [InlineKeyboardButton(text="Кумите", callback_data="part_кумите")],
            [InlineKeyboardButton(text="Кумите и ката", callback_data="part_оба")],
        ]
    )
    await message.answer("Выберите тип участия:", reply_markup=keyboard)


async def process_participation_type(callback: types.CallbackQuery, state: FSMContext):
    """Обработчик выбора типа участия и завершение регистрации"""
    participation_type_code = callback.data.replace("part_", "")
    participation_types = {"ката": "Ката", "кумите": "Кумите", "оба": "Кумите и ката"}
    participation_type = participation_types.get(participation_type_code, "Ката")

    await state.update_data(participation_type=participation_type)

    # Получаем все данные и завершаем регистрацию
    data = await state.get_data()

    participant_data = {
        "fio": data["fio"],
        "birth_date": data["birth_date"],
        "kyu": data["kyu"],
        "iko_number": data["iko_number"],
        "weight": data["weight"],
        "participation_type": participation_type,
        "username": callback.from_user.username or "",
    }

    success, result_message = add_participant_to_sheet(
        data["competition_name"], participant_data
    )

    if success:
        await callback.message.answer(
            f"✅ Вы успешно записаны на соревнование!\n\n"
            f"🏆 Соревнование: {data['competition_name']}\n"
            f"👤 ФИО: {data['fio']}\n"
            f"📅 Дата рождения: {data['birth_date']}\n"
            f"🥋 Кю: {data['kyu']}\n"
            f"🔢 Номер ИКО: {data['iko_number']}\n"
            f"⚖️ Вес: {data['weight']} кг\n"
            f"🎯 Участие: {participation_type}\n\n"
            f"Желаем удачи! 🥋"
        )
    else:
        await callback.message.answer(f"❌ Ошибка при записи: {result_message}")

    await state.clear()


# ==================== ОБРАБОТЧИКИ ПРОБНОГО ЗАНЯТИЯ ====================


async def signup_trial_lesson(message: types.Message, state: FSMContext):
    """Обработчик начала записи на пробное занятие"""
    await state.set_state(TrialLessonStates.waiting_for_city)
    keyboard = get_city_keyboard()
    await message.answer(
        "Выберите город, в котором хотите записаться на пробное занятие:",
        reply_markup=keyboard,
    )


async def process_trial_city(message: types.Message, state: FSMContext):
    """Обработчик выбора города для пробного занятия"""
    if message.text not in ["Гродно", "Скидель"]:
        await message.answer("Пожалуйста, выберите город из предложенных вариантов:")
        return

    await state.update_data(city=message.text)
    await state.set_state(TrialLessonStates.waiting_for_age_group)
    keyboard = get_age_group_keyboard()

    city_info = ""
    if message.text == "Гродно":
        city_info = "\n\n🏢 Адрес зала можно узнать по кнопке 'Информация'"
    else:  # Скидель
        city_info = "\n\n🏢 Адрес зала можно узнать по кнопке 'Информация'"

    await message.answer(
        f"Вы выбрали: {message.text}\nТеперь выберите возрастную группу:{city_info}",
        reply_markup=keyboard,
    )


async def process_trial_age_group(message: types.Message, state: FSMContext):
    """Обработчик выбора возрастной группы"""
    valid_age_groups = [
        "4-6 лет",
        "6-10 лет",
        "10+ лет и взрослые",
        "Все возраста (8:00-9:00)",
    ]
    if message.text not in valid_age_groups:
        await message.answer(
            "Пожалуйста, выберите возрастную группу из предложенных вариантов:"
        )
        return

    await state.update_data(age_group=message.text)
    await state.set_state(TrialLessonStates.waiting_for_time)

    data = await state.get_data()
    city = data["city"]
    age_group = data["age_group"]

    keyboard = get_time_keyboard(city, age_group)

    # Определяем дни занятий в зависимости от города
    days = "понедельник, среда, пятница" if city == "Гродно" else "вторник, четверг"

    await message.answer(
        f"Город: {city}\n"
        f"Возрастная группа: {age_group}\n\n"
        f"📅 Занятия проходят по: {days}\n"
        f"Выберите удобное время:",
        reply_markup=keyboard,
    )


async def process_trial_time(message: types.Message, state: FSMContext):
    """Обработчик выбора времени"""
    await state.update_data(time=message.text)
    await state.set_state(TrialLessonStates.waiting_for_fio)
    await message.answer(
        "Введите ФИО (для ребенка - ФИО ребенка, для взрослого - ваше ФИО):",
        reply_markup=types.ReplyKeyboardRemove(),
    )


async def process_trial_fio(message: types.Message, state: FSMContext):
    """Обработчик ввода ФИО для пробного занятия"""
    await state.update_data(fio=message.text)
    await state.set_state(TrialLessonStates.waiting_for_phone)
    await message.answer("Введите ваш номер телефона для связи:")


async def process_trial_phone(message: types.Message, state: FSMContext, bot):
    """Обработчик ввода телефона и отправка заявки администратору"""
    data = await state.get_data()

    # Формируем заявку с HTML разметкой
    application_text = (
        "📋 <b>Новая заявка на пробное занятие!</b>\n\n"
        f"🏙️ <b>Город:</b> {data['city']}\n"
        f"👤 <b>Возрастная группа:</b> {data['age_group']}\n"
        f"⏰ <b>Время:</b> {data['time']}\n"
        f"📝 <b>ФИО:</b> {data['fio']}\n"
        f"📞 <b>Телефон:</b> {message.text}\n"
        f"👤 <b>Username:</b> @{message.from_user.username if message.from_user.username else 'не указан'}\n"
        f"🆔 <b>User ID:</b> {message.from_user.id}"
    )

    # Отправляем заявку всем администраторам
    for admin_id in ADMIN_IDS:
        try:
            await bot.send_message(
                chat_id=admin_id, text=application_text, parse_mode="HTML"
            )
        except Exception as e:
            print(f"Не удалось отправить заявку администратору {admin_id}: {e}")

    # Подтверждаем пользователю
    await message.answer(
        f"✅ Ваша заявка на пробное занятие принята!\n\n"
        f"🏙️ Город: {data['city']}\n"
        f"👤 Возрастная группа: {data['age_group']}\n"
        f"⏰ Время: {data['time']}\n"
        f"📝 ФИО: {data['fio']}\n"
        f"📞 Телефон: {message.text}\n\n"
        f"🏢 Адрес зала можно узнать по кнопке 'Информация'\n\n"
        f"С вами свяжутся для подтверждения записи! 📞",
        reply_markup=get_user_keyboard(),
    )

    await state.clear()


from configurations.keyboards import get_info_inline_keyboard


async def show_information(message: types.Message):
    """Обработчик кнопки Информация"""
    info_text = (
        "👇 Выберите нужный раздел:"
    )

    keyboard = get_info_inline_keyboard()
    await message.answer(info_text, reply_markup=keyboard, parse_mode="Markdown")


async def show_kata_menu(message: types.Message):
    """Показать меню ката (первая страница)"""
    kata_text = (
        "🥋 *База ката*\n\n"
        "Здесь вы можете изучить технику выполнения различных ката. "
        "Выберите ката для просмотра видео-урока.\n\n"
        f"📄 Страница 1 из {len(KATA_NAMES)}"
    )

    keyboard = get_kata_page_keyboard(page=1)
    await message.answer(kata_text, reply_markup=keyboard, parse_mode="Markdown")


async def process_kata_page_selection(callback: types.CallbackQuery):
    """Обработчик переключения страниц ката"""
    page = int(callback.data.replace("kata_page_", ""))

    kata_text = (
        f"🥋 *База ката*\n\n"
        f"Страница {page} из {len(KATA_NAMES)}\n"
        f"Выберите ката для изучения:"
    )

    keyboard = get_kata_page_keyboard(page=page)
    await callback.message.edit_text(
        kata_text, reply_markup=keyboard, parse_mode="Markdown"
    )
    await callback.answer()


async def process_kata_back_to_menu(callback: types.CallbackQuery):
    """Обработчик возврата в главное меню из ката"""
    await callback.message.delete()
    await callback.answer("Возврат в меню")
