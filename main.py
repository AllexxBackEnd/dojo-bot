import asyncio
import os
import logging
from aiogram import Bot, Dispatcher, types, F
from aiogram.filters import Command
from aiogram.fsm.context import FSMContext
from aiogram.fsm.storage.memory import MemoryStorage

from configurations.config import API_TOKEN, ADMIN_IDS
from configurations.keyboards import get_user_keyboard, get_admin_keyboard
from configurations.google_sheets import (
    get_competitions,
    add_subscriber,
    get_subscribers_count,
)

from user_panel.user_handlers import (
    # Обработчики соревнований
    process_kata_back_to_menu,
    process_kata_page_selection,
    show_kata_menu,
    signup_competition,
    process_competition_selection,
    process_fio,
    process_birth_date,
    process_kyu,
    process_iko_number,
    process_weight,
    process_participation_type,
    # Обработчики пробных занятий
    signup_trial_lesson,
    process_trial_city,
    process_trial_age_group,
    process_trial_time,
    process_trial_fio,
    process_trial_phone,
    # Инлайн кнопки
    signup_from_notification,
    # Состояния
    SignupStates,
    TrialLessonStates,
)

from admin_panel.admin_handlers import (
    register_competition,
    process_competition_name,
    mass_mailing,
    process_mailing_message,
    process_mailing_confirmation,
    CompetitionRegistration,
    MassMailingStates,
    is_admin,
)


# Настройка логирования
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Инициализация бота и диспетчера
bot = Bot(token=API_TOKEN)
storage = MemoryStorage()
dp = Dispatcher(storage=storage)


# ==================== ОБРАБОТЧИКИ КОМАНД ====================


@dp.message(Command("start"))
async def command_start(message: types.Message):
    import asyncio


import os
import logging
from aiogram import Bot, Dispatcher, types, F
from aiogram.filters import Command
from aiogram.fsm.context import FSMContext
from aiogram.fsm.storage.memory import MemoryStorage

from configurations.config import API_TOKEN, ADMIN_IDS
from configurations.keyboards import get_user_keyboard, get_admin_keyboard
from configurations.google_sheets import (
    get_competitions,
    add_subscriber,
    get_subscribers_count,
)

from user_panel.user_handlers import (
    # Обработчики соревнований
    process_kata_back_to_menu,
    process_kata_page_selection,
    show_kata_menu,
    signup_competition,
    process_competition_selection,
    process_fio,
    process_birth_date,
    process_kyu,
    process_iko_number,
    process_weight,
    process_participation_type,
    # Обработчики пробных занятий
    signup_trial_lesson,
    process_trial_city,
    process_trial_age_group,
    process_trial_time,
    process_trial_fio,
    process_trial_phone,
    # Инлайн кнопки
    signup_from_notification,
    # Состояния
    SignupStates,
    TrialLessonStates,
)

from admin_panel.admin_handlers import (
    register_competition,
    process_competition_name,
    mass_mailing,
    process_mailing_message,
    process_mailing_confirmation,
    CompetitionRegistration,
    MassMailingStates,
    is_admin,
)


# Настройка логирования
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Инициализация бота и диспетчера
bot = Bot(token=API_TOKEN)
storage = MemoryStorage()
dp = Dispatcher(storage=storage)


# ==================== ОБРАБОТЧИКИ КОМАНД ====================


@dp.message(Command("start"))
async def command_start(message: types.Message):
    """
    Обработчик команды /start.

    Приветствует пользователя и определяет его роль (админ или обычный пользователь).
    Добавляет пользователя в базу подписчиков и отображает соответствующую клавиатуру.

    Args:
        message (types.Message): Входящее сообщение от пользователя с командой /start.
    """
    user_id = message.from_user.id
    name = message.from_user.first_name
    add_subscriber(user_id)

    if is_admin(user_id):
        keyboard = get_admin_keyboard()
        await message.answer(
            f"Добро пожаловать, {name}!\n",
            reply_markup=keyboard,
        )
    else:
        keyboard = get_user_keyboard()
        await message.answer_photo(
            photo="https://i.postimg.cc/KvxxqtD6/IMG-1645.jpg",
            caption=f"🥋 Привет, {name}! \n\n"
            "Добро пожаловать в официальный бот школы карате «Markach Dojo»"
            "Гродно! 🏯\n\n"
            "Здесь мы не просто учимся ударам. Мы воспитываем характер,"
            " закаляем "
            "дух и становимся сильнее каждый день! \n\n"
            "Готов встать на татами? Выбери действие ниже 👇",
            reply_markup=keyboard,
        )


# ==================== ОБРАБОТЧИКИ ИНЛАЙН КНОПОК ====================


@dp.callback_query(F.data == "signup_from_notification")
async def signup_from_notification_handler(
    callback: types.CallbackQuery, state: FSMContext
):
    """
    Обработчик нажатия на инлайн-кнопку "Записаться" из уведомления о соревновании.

    Передаёт управление в соответствующий обработчик из модуля пользовательских функций.

    Args:
        callback (types.CallbackQuery): Объект колбэка от нажатия кнопки.
        state (FSMContext): Контекст конечного автомата для управления состояниями.
    """
    await signup_from_notification(callback, state)


# ==================== ОБРАБОТЧИКИ ПОЛЬЗОВАТЕЛЬСКОГО МЕНЮ ====================


@dp.message(F.text == "ℹ️ Информация")
async def information_handler(message: types.Message):
    """
    Обработчик нажатия кнопки "Информация".

    Отображает справочную информацию о школе карате.

    Args:
        message (types.Message): Сообщение с текстом "ℹ️ Информация".
    """
    from user_panel.user_handlers import show_information

    await show_information(message)


@dp.message(F.text == "Записаться на соревнование 🏆")
async def user_signup_competition(message: types.Message, state: FSMContext):
    """
    Обработчик нажатия кнопки "Записаться на соревнование".

    Запускает процесс регистрации пользователя на соревнование.

    Args:
        message (types.Message): Сообщение с текстом кнопки.
        state (FSMContext): Контекст состояния для пошагового ввода данных.
    """
    await signup_competition(message, state)


@dp.message(F.text == "Записаться на пробное занятие 🥋")
async def user_signup_trial_lesson(message: types.Message, state: FSMContext):
    """
    Обработчик нажатия кнопки "Записаться на пробное занятие".

    Инициирует процесс записи на пробное занятие.

    Args:
        message (types.Message): Сообщение с текстом кнопки.
        state (FSMContext): Контекст состояния для сбора данных пользователя.
    """
    await signup_trial_lesson(message, state)


# ==================== ОБРАБОТЧИКИ АДМИНИСТРАТОРСКОГО МЕНЮ ====================


@dp.message(MassMailingStates.waiting_for_message)
async def mailing_message_handler(message: types.Message, state: FSMContext):
    """
    Обработчик ввода текста для массовой рассылки.

    Сохраняет введённое сообщение и переходит к этапу подтверждения.

    Args:
        message (types.Message): Сообщение с текстом рассылки.
        state (FSMContext): Контекст состояния процесса рассылки.
    """
    await process_mailing_message(message, state)


@dp.message(MassMailingStates.waiting_for_confirmation)
async def mailing_confirmation_handler(message: types.Message, state: FSMContext):
    """
    Обработчик подтверждения отправки массовой рассылки.

    Обрабатывает ответ пользователя (да/нет) и запускает рассылку при подтверждении.

    Args:
        message (types.Message): Сообщение с подтверждением.
        state (FSMContext): Контекст состояния.
    """
    await process_mailing_confirmation(message, state, bot)


@dp.message(F.text == "Зарегистрировать соревнование 🏆")
async def admin_register_competition(message: types.Message, state: FSMContext):
    """
    Обработчик кнопки "Зарегистрировать соревнование".

    Начинает процесс регистрации нового соревнования через админ-панель.

    Args:
        message (types.Message): Сообщение от администратора.
        state (FSMContext): Контекст состояния для регистрации соревнования.
    """
    await register_competition(message, state)


@dp.message(F.text == "Массовая рассылка 📢")
async def admin_mass_mailing(message: types.Message, state: FSMContext):
    """
    Обработчик кнопки "Массовая рассылка".

    Запускает процесс создания и отправки массового уведомления всем подписчикам.

    Args:
        message (types.Message): Сообщение от администратора.
        state (FSMContext): Контекст состояния для рассылки.
    """
    await mass_mailing(message, state)


@dp.message(F.text == "Ката 💪")
async def kata_handler(message: types.Message):
    """
    Обработчик кнопки "Ката".

    Открывает меню с информацией о ката (формах карате).

    Args:
        message (types.Message): Сообщение с текстом "Ката 💪".
    """
    await show_kata_menu(message)


@dp.callback_query(F.data.startswith("kata_page_"))
async def kata_page_handler(callback: types.CallbackQuery):
    """
    Обработчик переключения страниц в меню ката.

    Загружает и отображает соответствующую страницу с описанием ката.

    Args:
        callback (types.CallbackQuery): Колбэк с запросом смены страницы.
    """
    await process_kata_page_selection(callback)


@dp.callback_query(F.data == "kata_back_to_menu")
async def kata_back_handler(callback: types.CallbackQuery):
    """
    Обработчик кнопки "Назад в меню" из раздела ката.

    Возвращает пользователя в главное меню.

    Args:
        callback (types.CallbackQuery): Колбэк от нажатия кнопки.
    """
    await process_kata_back_to_menu(callback)


# ==================== ОБРАБОТЧИКИ РЕГИСТРАЦИИ НА СОРЕВНОВАНИЕ ====================


@dp.callback_query(SignupStates.waiting_for_competition, F.data.startswith("comp_"))
async def competition_selection_handler(
    callback: types.CallbackQuery, state: FSMContext
):
    """
    Обработчик выбора соревнования из списка.

    Сохраняет выбранное соревнование и переходит к вводу ФИО участника.

    Args:
        callback (types.CallbackQuery): Колбэк с идентификатором соревнования.
        state (FSMContext): Контекст состояния регистрации.
    """
    await process_competition_selection(callback, state)


@dp.message(SignupStates.waiting_for_fio)
async def fio_handler(message: types.Message, state: FSMContext):
    """
    Обработчик ввода ФИО участника.

    Сохраняет ФИО и запрашивает дату рождения.

    Args:
        message (types.Message): Сообщение с ФИО.
        state (FSMContext): Контекст состояния.
    """
    await process_fio(message, state)


@dp.message(SignupStates.waiting_for_birth_date)
async def birth_date_handler(message: types.Message, state: FSMContext):
    """
    Обработчик ввода даты рождения участника.

    Проверяет формат и сохраняет дату рождения.

    Args:
        message (types.Message): Сообщение с датой рождения.
        state (FSMContext): Контекст состояния.
    """
    await process_birth_date(message, state)


@dp.message(SignupStates.waiting_for_kyu)
async def kyu_handler(message: types.Message, state: FSMContext):
    """
    Обработчик ввода кю участника.

    Принимает текущий уровень (кю) и сохраняет его.

    Args:
        message (types.Message): Сообщение с уровнем кю.
        state (FSMContext): Контекст состояния.
    """
    await process_kyu(message, state)


@dp.message(SignupStates.waiting_for_iko_number)
async def iko_number_handler(message: types.Message, state: FSMContext):
    """
    Обработчик ввода номера ИКО (международной лицензии).

    Сохраняет номер и запрашивает вес участника.

    Args:
        message (types.Message): Сообщение с номером ИКО.
        state (FSMContext): Контекст состояния.
    """
    await process_iko_number(message, state)


@dp.message(SignupStates.waiting_for_weight)
async def weight_handler(message: types.Message, state: FSMContext):
    """
    Обработчик ввода веса участника.

    Сохраняет вес и переходит к выбору типа участия (личное/командное).

    Args:
        message (types.Message): Сообщение с весом.
        state (FSMContext): Контекст состояния.
    """
    await process_weight(message, state)


@dp.callback_query(
    SignupStates.waiting_for_participation_type, F.data.startswith("part_")
)
async def participation_type_handler(callback: types.CallbackQuery, state: FSMContext):
    """
    Обработчик выбора типа участия (личное или командное).

    Сохраняет выбор и завершает регистрацию.

    Args:
        callback (types.CallbackQuery): Колбэк с типом участия.
        state (FSMContext): Контекст состояния.
    """
    await process_participation_type(callback, state)


# ==================== ОБРАБОТЧИКИ АДМИНИСТРАТИВНЫХ ДЕЙСТВИЙ ==================


@dp.message(CompetitionRegistration.waiting_for_name)
async def competition_name_handler(message: types.Message, state: FSMContext):
    """
    Обработчик ввода названия нового соревнования.

    Сохраняет название и переходит к следующему шагу регистрации.

    Args:
        message (types.Message): Сообщение с названием соревнования.
        state (FSMContext): Контекст состояния регистрации соревнования.
    """
    await process_competition_name(message, state, bot)


# ==================== ОБРАБОТЧИК НЕИЗВЕСТНЫХ СООБЩЕНИЙ ====================


@dp.message(TrialLessonStates.waiting_for_city)
async def trial_city_handler(message: types.Message, state: FSMContext):
    """
    Обработчик выбора города для пробного занятия.

    Сохраняет город и переходит к выбору возрастной группы.

    Args:
        message (types.Message): Сообщение с названием города.
        state (FSMContext): Контекст состояния записи на пробное занятие.
    """
    await process_trial_city(message, state)


@dp.message(TrialLessonStates.waiting_for_age_group)
async def trial_age_group_handler(message: types.Message, state: FSMContext):
    """
    Обработчик выбора возрастной группы для пробного занятия.

    Сохраняет возрастную группу и запрашивает удобное время.

    Args:
        message (types.Message): Сообщение с возрастной группой.
        state (FSMContext): Контекст состояния.
    """
    await process_trial_age_group(message, state)


@dp.message(TrialLessonStates.waiting_for_time)
async def trial_time_handler(message: types.Message, state: FSMContext):
    """
    Обработчик выбора времени для пробного занятия.

    Сохраняет время и переходит к вводу ФИО.

    Args:
        message (types.Message): Сообщение с выбранным временем.
        state (FSMContext): Контекст состояния.
    """
    await process_trial_time(message, state)


@dp.message(TrialLessonStates.waiting_for_fio)
async def trial_fio_handler(message: types.Message, state: FSMContext):
    """
    Обработчик ввода ФИО для записи на пробное занятие.

    Сохраняет ФИО и запрашивает номер телефона.

    Args:
        message (types.Message): Сообщение с ФИО.
        state (FSMContext): Контекст состояния.
    """
    await process_trial_fio(message, state)


@dp.message(TrialLessonStates.waiting_for_phone)
async def trial_phone_handler(message: types.Message, state: FSMContext):
    """
    Обработчик ввода номера телефона для пробного занятия.

    Сохраняет контакт и завершает запись.

    Args:
        message (types.Message): Сообщение с номером телефона.
        state (FSMContext): Контекст состояния.
    """
    await process_trial_phone(message, state, bot)


@dp.message()
async def unknown_message_handler(message: types.Message):
    """
    Обработчик всех неизвестных сообщений.

    Отвечает пользователю, что нужно использовать кнопки для навигации.

    Args:
        message (types.Message): Любое сообщение, не совпадающее с ожидаемыми.
    """
    await message.answer("Используйте кнопки для навигации")


# ==================== ФУНКЦИИ ЗАПУСКА И ОСТАНОВКИ ====================


async def main():
    """
    Основная асинхронная функция для запуска бота.

    Инициирует polling, обрабатывает входящие обновления и логирует ошибки.
    Закрывает сессию бота при завершении.
    """
    try:
        logger.info("Запуск бота...")
        await dp.start_polling(bot, allowed_updates=dp.resolve_used_update_types())

    except Exception as e:
        logger.error(f"Критическая ошибка: {e}")
    finally:
        await bot.session.close()


def check_required_files():
    """
    Проверяет наличие всех необходимых файлов перед запуском бота.

    Проверяет существование ключевых модулей и файлов конфигурации.
    Логирует отсутствующие файлы и возвращает статус проверки.

    Returns:
        bool: True, если все необходимые файлы существуют, иначе False.
    """
    required_files = [
        "configurations/config.py",
        "configurations/keyboards.py",
        "configurations/google_sheets.py",
        "user_panel/user_handlers.py",
        "admin_panel/admin_handlers.py",
    ]

    missing_files = []

    for file in required_files:
        if not os.path.exists(file):
            missing_files.append(file)

    if missing_files:
        logger.error("❌ Отсутствуют необходимые файлы:")
        for file in missing_files:
            logger.error(f"   - {file}")
        return False

    return True


if __name__ == "__main__":
    # Проверка файлов перед запуском
    if not check_required_files():
        exit(1)

    # Запуск асинхронной функции main
    asyncio.run(main())

    """Обработчик команды /start."""
    user_id = message.from_user.id
    name = message.from_user.first_name
    add_subscriber(user_id)

    if is_admin(user_id):
        keyboard = get_admin_keyboard()
        await message.answer(
            f"Добро пожаловать, {name}!\n",
            reply_markup=keyboard,
        )
    else:
        keyboard = get_user_keyboard()
        await message.answer_photo(
            photo="https://i.postimg.cc/KvxxqtD6/IMG-1645.jpg",
            caption=f"🥋 Привет, {name}! \n\n"
            "Добро пожаловать в официальный бот школы карате «Markach Dojo»"
            "Гродно! 🏯\n\n"
            "Здесь мы не просто учимся ударам. Мы воспитываем характер,"
            " закаляем "
            "дух и становимся сильнее каждый день! \n\n"
            "Готов встать на татами? Выбери действие ниже 👇",
            reply_markup=keyboard,
        )


# ==================== ОБРАБОТЧИКИ ИНЛАЙН КНОПОК ====================


@dp.callback_query(F.data == "signup_from_notification")
async def signup_from_notification_handler(
    callback: types.CallbackQuery, state: FSMContext
):
    """Обработчик инлайн кнопки из уведомления о новом соревновании"""
    await signup_from_notification(callback, state)


# ==================== ОБРАБОТЧИКИ ПОЛЬЗОВАТЕЛЬСКОГО МЕНЮ ====================


@dp.message(F.text == "ℹ️ Информация")
async def information_handler(message: types.Message):
    """Обработчик кнопки Информация"""
    from user_panel.user_handlers import show_information

    await show_information(message)


@dp.message(F.text == "Записаться на соревнование 🏆")
async def user_signup_competition(message: types.Message, state: FSMContext):
    """Обработчик кнопки Записаться на соревнование."""
    await signup_competition(message, state)


@dp.message(F.text == "Записаться на пробное занятие 🥋")
async def user_signup_trial_lesson(message: types.Message, state: FSMContext):
    """Обработчик кнопки Записаться на пробное занятие."""
    await signup_trial_lesson(message, state)


# ==================== ОБРАБОТЧИКИ АДМИНИСТРАТОРСКОГО МЕНЮ ====================
# ==================== ОБРАБОТЧИКИ МАССОВОЙ РАССЫЛКИ ====================


@dp.message(MassMailingStates.waiting_for_message)
async def mailing_message_handler(message: types.Message, state: FSMContext):
    """Обработчик ввода сообщения для рассылки."""
    await process_mailing_message(message, state)


@dp.message(MassMailingStates.waiting_for_confirmation)
async def mailing_confirmation_handler(message: types.Message, state: FSMContext):
    """Обработчик подтверждения рассылки."""
    await process_mailing_confirmation(message, state, bot)


@dp.message(F.text == "Зарегистрировать соревнование 🏆")
async def admin_register_competition(message: types.Message, state: FSMContext):
    """Обработчик кнопки Зарегистрировать соревнование."""
    await register_competition(message, state)


@dp.message(F.text == "Массовая рассылка 📢")
async def admin_mass_mailing(message: types.Message, state: FSMContext):
    """Обработчик кнопки Массовая рассылка."""
    await mass_mailing(message, state)


@dp.message(F.text == "Ката 💪")
async def kata_handler(message: types.Message):
    """Обработчик кнопки Ката"""
    await show_kata_menu(message)


@dp.callback_query(F.data.startswith("kata_page_"))
async def kata_page_handler(callback: types.CallbackQuery):
    """Обработчик переключения страниц ката"""
    await process_kata_page_selection(callback)


@dp.callback_query(F.data == "kata_back_to_menu")
async def kata_back_handler(callback: types.CallbackQuery):
    """Обработчик возврата в меню из ката"""
    await process_kata_back_to_menu(callback)


# ==================== ОБРАБОТЧИКИ РЕГИСТРАЦИИ НА СОРЕВНОВАНИЕ ====================


@dp.callback_query(SignupStates.waiting_for_competition, F.data.startswith("comp_"))
async def competition_selection_handler(
    callback: types.CallbackQuery, state: FSMContext
):
    """Обработчик выбора соревнования."""
    await process_competition_selection(callback, state)


@dp.message(SignupStates.waiting_for_fio)
async def fio_handler(message: types.Message, state: FSMContext):
    """Обработчик ввода ФИО."""
    await process_fio(message, state)


@dp.message(SignupStates.waiting_for_birth_date)
async def birth_date_handler(message: types.Message, state: FSMContext):
    """Обработчик ввода даты рождения."""
    await process_birth_date(message, state)


@dp.message(SignupStates.waiting_for_kyu)
async def kyu_handler(message: types.Message, state: FSMContext):
    """Обработчик ввода Кю."""
    await process_kyu(message, state)


@dp.message(SignupStates.waiting_for_iko_number)
async def iko_number_handler(message: types.Message, state: FSMContext):
    """Обработчик ввода номера ИКО."""
    await process_iko_number(message, state)


@dp.message(SignupStates.waiting_for_weight)
async def weight_handler(message: types.Message, state: FSMContext):
    """Обработчик ввода веса."""
    await process_weight(message, state)


@dp.callback_query(
    SignupStates.waiting_for_participation_type, F.data.startswith("part_")
)
async def participation_type_handler(callback: types.CallbackQuery, state: FSMContext):
    """Обработчик выбора типа участия."""
    await process_participation_type(callback, state)


# ==================== ОБРАБОТЧИКИ АДМИНИСТРАТИВНЫХ ДЕЙСТВИЙ ==================


@dp.message(CompetitionRegistration.waiting_for_name)
async def competition_name_handler(message: types.Message, state: FSMContext):
    """Обработчик ввода названия соревнования."""
    await process_competition_name(message, state, bot)


# ==================== ОБРАБОТЧИК НЕИЗВЕСТНЫХ СООБЩЕНИЙ ====================


@dp.message(TrialLessonStates.waiting_for_city)
async def trial_city_handler(message: types.Message, state: FSMContext):
    """Обработчик выбора города для пробного занятия."""
    await process_trial_city(message, state)


@dp.message(TrialLessonStates.waiting_for_age_group)
async def trial_age_group_handler(message: types.Message, state: FSMContext):
    """Обработчик выбора возрастной группы для пробного занятия."""
    await process_trial_age_group(message, state)


@dp.message(TrialLessonStates.waiting_for_time)
async def trial_time_handler(message: types.Message, state: FSMContext):
    """Обработчик выбора времени для пробного занятия."""
    await process_trial_time(message, state)


@dp.message(TrialLessonStates.waiting_for_fio)
async def trial_fio_handler(message: types.Message, state: FSMContext):
    """Обработчик ввода ФИО для пробного занятия."""
    await process_trial_fio(message, state)


@dp.message(TrialLessonStates.waiting_for_phone)
async def trial_phone_handler(message: types.Message, state: FSMContext):
    """Обработчик ввода телефона для пробного занятия."""
    await process_trial_phone(message, state, bot)


@dp.message()
async def unknown_message_handler(message: types.Message):
    """Обработчик неизвестных сообщений."""
    await message.answer("Используйте кнопки для навигации")


# ==================== ФУНКЦИИ ЗАПУСКА И ОСТАНОВКИ ====================


async def main():
    """
    Основная функция запуска бота.
    Запускает поллинг с разрешенными типами обновлений.
    """
    try:
        logger.info("Запуск бота...")
        await dp.start_polling(bot, allowed_updates=dp.resolve_used_update_types())

    except Exception as e:
        logger.error(f"Критическая ошибка: {e}")
    finally:
        await bot.session.close()


def check_required_files():
    """
    Проверяет наличие всех необходимых файлов перед запуском бота.

    Returns:
        bool: True если все файлы присутствуют, False в противном случае
    """
    required_files = [
        "configurations/config.py",
        "configurations/keyboards.py",
        "configurations/google_sheets.py",
        "user_panel/user_handlers.py",
        "admin_panel/admin_handlers.py",
    ]

    missing_files = []

    for file in required_files:
        if not os.path.exists(file):
            missing_files.append(file)

    if missing_files:
        logger.error("❌ Отсутствуют необходимые файлы:")
        for file in missing_files:
            logger.error(f"   - {file}")
        return False

    return True


if __name__ == "__main__":
    # Проверка файлов перед запуском
    if not check_required_files():
        exit(1)

    # Запуск асинхронной функции main
    asyncio.run(main())
