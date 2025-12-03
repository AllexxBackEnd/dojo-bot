from aiogram import types
from storage import KATA_NAMES


def get_user_keyboard():
    keyboard = [
        [types.KeyboardButton(text="Записаться на соревнование 🏆")],
        [types.KeyboardButton(text="Записаться на пробное занятие 🥋")],
        [
            types.KeyboardButton(text="Ката 💪")],
        [types.KeyboardButton(text="ℹ️ Информация")],
    ]
    return types.ReplyKeyboardMarkup(keyboard=keyboard, resize_keyboard=True)


def get_admin_keyboard():
    keyboard = [
        [types.KeyboardButton(text="Зарегистрировать соревнование 🏆")],
        [types.KeyboardButton(text="Массовая рассылка 📢")],
    ]
    return types.ReplyKeyboardMarkup(keyboard=keyboard, resize_keyboard=True)


def get_signup_inline_keyboard():
    """Инлайн кнопка для записи на соревнование"""
    keyboard = [
        [
            types.InlineKeyboardButton(
                text="📝 Записаться на соревнование",
                callback_data="signup_from_notification",
            )
        ]
    ]
    return types.InlineKeyboardMarkup(inline_keyboard=keyboard)


def get_city_keyboard():
    """Клавиатура выбора города"""
    keyboard = [
        [types.KeyboardButton(text="Гродно")],
        [types.KeyboardButton(text="Скидель")],
    ]
    return types.ReplyKeyboardMarkup(keyboard=keyboard, resize_keyboard=True)


def get_age_group_keyboard():
    """Клавиатура выбора возрастной группы"""
    keyboard = [
        [types.KeyboardButton(text="4-6 лет")],
        [types.KeyboardButton(text="6-10 лет")],
        [types.KeyboardButton(text="10+ лет и взрослые")],
        [types.KeyboardButton(text="Все возраста (8:00-9:00)")],
    ]
    return types.ReplyKeyboardMarkup(keyboard=keyboard, resize_keyboard=True)


def get_time_keyboard(city: str, age_group: str):
    """Клавиатура выбора времени в зависимости от города и возрастной группы"""
    if city == "Гродно":
        if age_group == "4-6 лет":
            times = ["18:00-19:00"]
        elif age_group == "6-10 лет":
            times = ["19:00-20:00"]
        elif age_group == "10+ лет и взрослые":
            times = ["20:00-21:00"]
        else:  # Все возраста (8:00-9:00)
            times = ["8:00-9:00"]
    else:  # Скидель
        if age_group == "4-6 лет":
            times = ["18:00-19:00"]
        elif age_group == "6-10 лет":
            times = ["19:00-20:00"]
        elif age_group == "10+ лет и взрослые":
            times = ["20:00-21:00"]
        else:  # Все возраста (8:00-9:00)
            times = ["8:00-9:00"]

    keyboard = [[types.KeyboardButton(text=time)] for time in times]
    return types.ReplyKeyboardMarkup(keyboard=keyboard, resize_keyboard=True)


def get_info_inline_keyboard():
    """Инлайн клавиатура с URL-кнопками для информации"""
    keyboard = [
        [
            types.InlineKeyboardButton(
                text="📍 Адрес зала в Гродно",
                url="https://yandex.by/maps/org/shkola_karate_igorya_markacha/104095791429/?ll=23.803136%2C53.657332&z=17.05",
            )
        ],
        [
            types.InlineKeyboardButton(
                text="📍 Адрес зала в Скидиле",
                url="https://yandex.by/maps/org/spektr/238148395053/?ll=24.251907%2C53.597177&z=17.05",
            )
        ],
        [
            types.InlineKeyboardButton(
                text="📞 Контакты", url="https://instagram.com/markach_dojo"
            )
        ],
        [
            types.InlineKeyboardButton(
                text="📱 Intagram", url="https://www.instagram.com/markachdojo/"
            )
        ],
    ]
    return types.InlineKeyboardMarkup(inline_keyboard=keyboard)


def get_kata_page_keyboard(page: int = 1):
    """Инлайн клавиатура для страницы ката"""
    kata_list = KATA_NAMES.get(page, [])
    keyboard = []

    # Добавляем кнопки ката
    for kata in kata_list:
        keyboard.append(
            [types.InlineKeyboardButton(text=f"🥋 {kata['name']}", url=kata["url"])]
        )

    # Добавляем кнопки пагинации
    pagination_buttons = []
    if page > 1:
        pagination_buttons.append(
            types.InlineKeyboardButton(
                text="⬅️ Назад", callback_data=f"kata_page_{page - 1}"
            )
        )

    if page < len(KATA_NAMES):
        pagination_buttons.append(
            types.InlineKeyboardButton(
                text="Вперед ➡️", callback_data=f"kata_page_{page + 1}"
            )
        )

    if pagination_buttons:
        keyboard.append(pagination_buttons)

    # Кнопка возврата в меню
    keyboard.append(
        [
            types.InlineKeyboardButton(
                text="🔙 Назад в меню", callback_data="kata_back_to_menu"
            )
        ]
    )

    return types.InlineKeyboardMarkup(inline_keyboard=keyboard)
