import gspread
from google.oauth2.service_account import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from configurations.config import SCOPES, subscribers
from configurations.keyboards import get_signup_inline_keyboard

competitions = []

def get_oauth_client():
    flow = InstalledAppFlow.from_client_secrets_file(
        "client_secret_1068879427645-6o8ktekv0uip8ffau8616het2g16sso7.apps.googleusercontent.com.json",
        SCOPES,
    )
    creds = flow.run_local_server(port=0)
    return gspread.authorize(creds)


def get_service_client():
    creds = Credentials.from_service_account_file("service_account.json", scopes=SCOPES)
    return gspread.authorize(creds)


async def create_sheet(name: str, bot, admin_id: int):
    """Создание таблицы через OAuth с авторизацией"""
    try:
        # Отправляем уведомление админу
        await bot.send_message(
            chat_id=admin_id,
            text="🔐 Запускаю процесс авторизации Google...\n"
            "Пожалуйста, завершите авторизацию в браузере",
        )

        # Создаем OAuth клиент - откроет браузер для авторизации
        client = get_oauth_client()

        # Ограничиваем длину названия
        short_name = name[:30]

        # Создаем таблицу
        spreadsheet = client.create(short_name)

        # Даем доступ сервисному аккаунту для записей участников
        try:
            service_creds = Credentials.from_service_account_file(
                "service_account.json", scopes=SCOPES
            )
            service_email = service_creds.service_account_email
            spreadsheet.share(service_email, perm_type="user", role="writer")
        except Exception as e:
            print(f"⚠️ Не удалось предоставить доступ сервисному аккаунту: {e}")

        # Даем публичный доступ на чтение
        try:
            spreadsheet.share(None, perm_type="anyone", role="reader")
        except Exception as e:
            print(f"⚠️ Не удалось предоставить публичный доступ: {e}")

        competitions.append(short_name)

        # Отправляем финальное сообщение админу
        await bot.send_message(
            chat_id=admin_id,
            text=f"✅ Авторизация завершена! Таблица создана.\n\n"
            f"📝 Название: {short_name}\n"
            f"🔗 Ссылка на таблицу: {spreadsheet.url}\n\n"
            f"📢 Уведомление отправлено подписчикам!",
        )

        # Рассылка подписчикам
        await send_new_competition_notification(bot, short_name)

        return spreadsheet.url

    except Exception as e:
        # Отправляем сообщение об ошибке админу
        await bot.send_message(
            chat_id=admin_id, text=f"❌ Ошибка при создании таблицы: {str(e)}"
        )
        raise Exception(f"Не удалось создать таблицу: {e}")


async def send_new_competition_notification(bot, competition_name):
    """Рассылка уведомления о новом соревновании всем подписчикам"""
    message_text = (
        f"🎉 Новое соревнование!\n\n"
        f"📝 Название: {competition_name}\n\n"
        f"Не упустите возможность принять участие! 🥋"
    )

    keyboard = get_signup_inline_keyboard()

    successful_sends = 0
    failed_sends = 0

    for user_id in subscribers:
        try:
            await bot.send_message(
                chat_id=user_id, text=message_text, reply_markup=keyboard
            )
            successful_sends += 1
        except Exception as e:
            print(f"Не удалось отправить сообщение пользователю {user_id}: {e}")
            failed_sends += 1

    print(
        f"Рассылка завершена: успешно - {successful_sends}, неудачно - {failed_sends}"
    )


def add_participant_to_sheet(sheet_name: str, participant_data: dict):
    """Добавление участника в таблицу через сервисный аккаунт"""
    client = get_service_client()

    try:
        # Пробуем найти таблицу по точному названию
        spreadsheet = client.open(sheet_name)
    except gspread.SpreadsheetNotFound:
        try:
            # Если не нашли, пробуем найти среди всех таблиц
            all_spreadsheets = client.list_spreadsheet_files()
            print(f"Доступные таблицы: {[s['name'] for s in all_spreadsheets]}")

            # Ищем таблицу с похожим названием
            for spreadsheet_info in all_spreadsheets:
                if sheet_name.lower() in spreadsheet_info["name"].lower():
                    spreadsheet = client.open_by_key(spreadsheet_info["id"])
                    print(f"✅ Найдена таблица: {spreadsheet_info['name']}")
                    break
            else:
                return (
                    False,
                    f"Таблица '{sheet_name}' не найдена. Доступные таблицы: {[s['name'] for s in all_spreadsheets]}",
                )
        except Exception as e:
            return False, f"Ошибка при поиске таблицы: {str(e)}"

    try:
        worksheet = spreadsheet.sheet1
    except:
        worksheet = spreadsheet.get_worksheet(0)

    # Упрощенные заголовки
    headers = [
        "ФИО",
        "Дата рождения",
        "Кю",
        "Номер ИКО",
        "Вес",
        "Участие",
        "Username",
        "Дата регистрации",
    ]

    # Проверяем, есть ли уже заголовки
    existing_data = worksheet.get_all_values()
    if not existing_data:
        worksheet.append_row(headers)
        print("✅ Заголовки добавлены в таблицу")

    from datetime import datetime

    registration_date = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    # Упрощенные данные
    row_data = [
        participant_data["fio"],
        participant_data["birth_date"],
        participant_data["kyu"],
        participant_data["iko_number"],
        participant_data["weight"],
        participant_data["participation_type"],
        participant_data["username"],
        registration_date,
    ]

    try:
        worksheet.append_row(row_data)
        print(f"✅ Данные добавлены в таблицу: {sheet_name}")
        return True, "Успешно записаны"
    except Exception as e:
        return False, f"Ошибка при записи данных: {str(e)}"


def get_competitions():
    return competitions


def add_subscriber(user_id: int):
    """Добавление пользователя в список подписчиков"""
    if user_id not in subscribers:
        subscribers.append(user_id)
        print(f"✅ Добавлен подписчик: {user_id}")


def get_subscribers_count():
    """Получение количества подписчиков"""
    return len(subscribers)
