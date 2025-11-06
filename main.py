import telebot
from datetime import date, timedelta

Api_bot = '8229564019:AAHiM982dDhUGcHErQZk1zqNOv83KXQGWs4'

bot = telebot.TeleBot(f'{Api_bot}')


# Главная клавиатура
keyboard = telebot.types.ReplyKeyboardMarkup(resize_keyboard=True)
btn1 = 'Заказать звонок'
btn2 = 'Заявка на прием'
btn3 = 'Вызвать врача на дом'
btn4 = 'Главное меню'
keyboard.row(btn1)
keyboard.row(btn2, btn3)
keyboard.row(btn4)

# Клавиатура выбора врачей
doctors_keyboard = telebot.types.ReplyKeyboardMarkup(resize_keyboard=True)
doc_btn1 = 'Терапевт'
doc_btn2 = 'Педиатр'
doc_btn3 = 'Хирург'
doc_btn4 = 'Кардиолог'
doc_btn5 = 'Невролог'
doc_btn6 = 'Гинеколог'
doc_btn7 = 'Уролог'
doc_btn8 = 'Офтальмолог'
doc_btn9 = 'Отоларинголог'
doc_btn10 = 'Дерматолог'
doc_btn11 = 'Стоматолог'
doc_btn12 = 'Главное меню'
doctors_list = [value for name, value in globals().items() if name.startswith('doc_btn')]

doctors_keyboard.row(doc_btn1, doc_btn2)
doctors_keyboard.row(doc_btn3, doc_btn4)
doctors_keyboard.row(doc_btn5, doc_btn6)
doctors_keyboard.row(doc_btn7, doc_btn8)
doctors_keyboard.row(doc_btn9, doc_btn10)
doctors_keyboard.row(doc_btn11)
doctors_keyboard.row(doc_btn12)

# Клавиатура для подтверждения записи
confirm_keyboard = telebot.types.ReplyKeyboardMarkup(resize_keyboard=True)
confirm_btn1 = '✅ Отправить'
confirm_btn2 = '❌ Отменить'
confirm_keyboard.row(confirm_btn1, confirm_btn2)

# Клавиатура навигации по календарю
calendar_nav_keyboard = telebot.types.ReplyKeyboardMarkup(resize_keyboard=True)
nav_btn1 = '⬅️ Предыдущая неделя'
nav_btn2 = '➡️ Следующая неделя'
nav_btn3 = '📅 Текущая неделя'
nav_btn4 = '↩️ Назад к врачам'
nav_btn5 = 'Главное меню'
calendar_nav_keyboard.row(nav_btn1, nav_btn2)
calendar_nav_keyboard.row(nav_btn3)
calendar_nav_keyboard.row(nav_btn4, nav_btn5)

# Состояния для отслеживания текущего действия пользователя
user_states = {}
user_data = {}  # Для хранения временных данных пользователя

# Время приема (можно расширить)
time_slots = [
    '09:00', '10:00', '11:00', '12:00',
    '14:00', '15:00', '16:00', '17:00', '18:00'
]

def generate_calendar(week_offset=0):
    """Генерирует календарь на неделю с указанным смещением"""
    today = date.today()
    start_of_week = today - timedelta(days=today.weekday()) + timedelta(weeks=week_offset)

    calendar_days = []

    # Создаем клавиатуру для дней недели
    calendar_keyboard = telebot.types.ReplyKeyboardMarkup(resize_keyboard=True, row_width=3)

    # Добавляем дни недели
    for i in range(7):
        current_day = start_of_week + timedelta(days=i)
        day_name = get_weekday_name(current_day.weekday())
        date_str = current_day.strftime('%d.%m.%Y')

        # Проверяем, не прошедшая ли это дата
        if current_day >= today:
            btn_text = f"{day_name} {current_day.day}"
            calendar_days.append(btn_text)
        else:
            btn_text = f"❌ {day_name} {current_day.day}"

        calendar_keyboard.add(btn_text)

    # Добавляем кнопки навигации
    calendar_keyboard.row('⬅️ Предыдущая неделя', '➡️ Следующая неделя')
    calendar_keyboard.row('📅 Текущая неделя')
    calendar_keyboard.row('↩️ Назад к врачам', 'Главное меню')

    # Формируем текст с информацией о неделе
    week_info = f"📅 Неделя с {start_of_week.strftime('%d.%m.%Y')} по {(start_of_week + timedelta(days=6)).strftime('%d.%m.%Y')}"

    return calendar_keyboard, week_info, start_of_week

def get_weekday_name(weekday):
    """Возвращает русское название дня недели"""
    days = ['Пн', 'Вт', 'Ср', 'Чт', 'Пт', 'Сб', 'Вс']
    return days[weekday]

def generate_time_keyboard():
    """Генерирует клавиатуру с временными слотами"""
    time_keyboard = telebot.types.ReplyKeyboardMarkup(resize_keyboard=True, row_width=3)

    for time_slot in time_slots:
        time_keyboard.add(f'🕐 {time_slot}')

    time_keyboard.row('↩️ Выбрать другой день')
    time_keyboard.row('Главное меню')

    return time_keyboard

@bot.message_handler(commands=['start'])
def dialog(message):
    user_states[message.chat.id] = None  # Сбрасываем состояние
    bot.send_message(
        message.chat.id,
        f'Здравствуйте, {message.from_user.first_name}! \nВас приветствует клиника Есо-Мед!\nВыберите интересующую услугу',
        reply_markup=keyboard
    )

@bot.message_handler(content_types=['text'])
def handle_messages(message):
    chat_id = message.chat.id
    text = message.text

    # Если пользователь в главном меню или выбрал "Главное меню"
    if text == 'Главное меню':
        user_states[chat_id] = None
        user_data.pop(chat_id, None)  # Очищаем временные данные
        bot.send_message(chat_id, "Главное меню:", reply_markup=keyboard)
        return

    # Обработка кнопок главного меню
    if text == 'Заказать звонок':
        user_states[chat_id] = 'waiting_phone'
        bot.send_message(chat_id, "Укажите свой номер телефона:")

    elif text == 'Заявка на прием':
        user_states[chat_id] = 'choosing_doctor'
        show_doctors_list(chat_id)

    elif text == 'Вызвать врача на дом':
        user_states[chat_id] = 'waiting_home_visit'
        bot.send_message(chat_id, "Для вызова врача на дом укажите ваш адрес:")

    # Обработка выбора врача
    elif text in doctors_list:
        if user_states.get(chat_id) == 'choosing_doctor':
            user_states[chat_id] = 'choosing_date'
            user_data[chat_id] = {'doctor': text}
            # Показываем календарь на текущую неделю
            user_data[chat_id]['week_offset'] = 0
            show_calendar(chat_id)

    # Навигация по календарю
    elif text in ['⬅️ Предыдущая неделя', '➡️ Следующая неделя', '📅 Текущая неделя']:
        if user_states.get(chat_id) == 'choosing_date':
            current_offset = user_data[chat_id].get('week_offset', 0)

            if text == '⬅️ Предыдущая неделя':
                current_offset -= 1
            elif text == '➡️ Следующая неделя':
                current_offset += 1
            else:  # Текущая неделя
                current_offset = 0

            user_data[chat_id]['week_offset'] = current_offset
            show_calendar(chat_id)

    # Возврат к выбору врача
    elif text == '↩️ Назад к врачам':
        if user_states.get(chat_id) in ['choosing_date', 'choosing_time']:
            user_states[chat_id] = 'choosing_doctor'
            user_data[chat_id].pop('week_offset', None)
            user_data[chat_id].pop('selected_date', None)
            show_doctors_list(chat_id)

    # Возврат к выбору дня
    elif text == '↩️ Выбрать другой день':
        if user_states.get(chat_id) == 'choosing_time':
            user_states[chat_id] = 'choosing_date'
            user_data[chat_id].pop('selected_date', None)
            show_calendar(chat_id)

    # Обработка выбора дня
    elif any(day_name in text for day_name in ['Пн', 'Вт', 'Ср', 'Чт', 'Пт', 'Сб', 'Вс']):
        if user_states.get(chat_id) == 'choosing_date' and '❌' not in text:
            # Извлекаем номер дня из текста
            day_number = int(''.join(filter(str.isdigit, text)))
            week_offset = user_data[chat_id].get('week_offset', 0)

            # Вычисляем выбранную дату
            today = date.today()
            start_of_week = today - timedelta(days=today.weekday()) + timedelta(weeks=week_offset)
            day_index = ['Пн', 'Вт', 'Ср', 'Чт', 'Пт', 'Сб', 'Вс'].index(text[:2])
            selected_date = start_of_week + timedelta(days=day_index)

            # Проверяем, что дата не в прошлом
            if selected_date >= today:
                user_data[chat_id]['selected_date'] = selected_date
                user_states[chat_id] = 'choosing_time'
                show_time_slots(chat_id)
            else:
                bot.send_message(chat_id, "❌ Нельзя выбрать прошедшую дату. Выберите другой день.")

    # Обработка выбора времени
    elif text.startswith('🕐 '):
        if user_states.get(chat_id) == 'choosing_time':
            time_slot = text.replace('🕐 ', '')
            if time_slot in time_slots:
                user_data[chat_id]['time'] = time_slot
                user_states[chat_id] = 'waiting_phone_for_appointment'
                bot.send_message(
                    chat_id,
                    f"Отлично! Вы выбрали:\n\n👨‍⚕️ Врач: {user_data[chat_id]['doctor']}\n📅 Дата: {user_data[chat_id]['selected_date'].strftime('%d.%m.%Y')}\n🕐 Время: {time_slot}\n\nТеперь укажите ваш номер телефона для завершения записи:"
                )

    # Обработка подтверждения записи
    elif text == '✅ Отправить':
        if chat_id in user_data and all(k in user_data[chat_id] for k in ['doctor', 'selected_date', 'time', 'phone']):
            doctor = user_data[chat_id]['doctor']
            appointment_date = user_data[chat_id]['selected_date'].strftime('%d.%m.%Y')
            time_slot = user_data[chat_id]['time']
            phone = user_data[chat_id]['phone']

            bot.send_message(
                chat_id,
                f"✅ Заявка отправлена!\n\n👨‍⚕️ Врач: {doctor}\n📅 Дата: {appointment_date}\n🕐 Время: {time_slot}\n📞 Телефон: {phone}\n\nМы с Вами свяжемся для подтверждения!",
                reply_markup=keyboard
            )
            # Очищаем данные
            user_states[chat_id] = None
            user_data.pop(chat_id, None)
        else:
            bot.send_message(chat_id, "Ошибка при подтверждении записи. Пожалуйста, начните заново.", reply_markup=keyboard)

    elif text == '❌ Отменить':
        user_states[chat_id] = None
        user_data.pop(chat_id, None)
        bot.send_message(chat_id, "Запись отменена.", reply_markup=keyboard)

    # Обработка введенных данных в зависимости от состояния
    elif chat_id in user_states:
        state = user_states[chat_id]

        if state == 'waiting_phone':
            if validate_phone(text):
                bot.send_message(chat_id, f"Спасибо! Ваш номер {text} принят. Свяжемся с вами в ближайшее время!", reply_markup=keyboard)
                user_states[chat_id] = None
            else:
                bot.send_message(chat_id, "Пожалуйста, введите корректный номер телефона:")

        elif state == 'waiting_phone_for_appointment':
            if validate_phone(text):
                user_data[chat_id]['phone'] = text
                name = message.from_user.first_name
                doctor = user_data[chat_id]['doctor']
                appointment_date = user_data[chat_id]['selected_date'].strftime('%d.%m.%Y')
                time_slot = user_data[chat_id]['time']

                bot.send_message(
                    chat_id,
                    f"Проверьте данные для записи:\n\n👨‍⚕️ Врач: {doctor}\n📅 Дата: {appointment_date}\n🕐 Время: {time_slot}\n📞 Телефон: {text}\n\nОтправляем заявку?",
                    reply_markup=confirm_keyboard
                )
                user_states[chat_id] = 'confirming_appointment'
            else:
                bot.send_message(chat_id, "Пожалуйста, введите корректный номер телефона:")

        elif state == 'waiting_home_visit':
            bot.send_message(chat_id, f"Заявка на вызов врача по адресу {text} принята! Свяжемся с вами для уточнения деталей.", reply_markup=keyboard)
            user_states[chat_id] = None

        else:
            bot.send_message(chat_id, "Пожалуйста, выберите действие из меню:", reply_markup=keyboard)

    else:
        bot.send_message(chat_id, "Пожалуйста, выберите действие из меню:", reply_markup=keyboard)

def show_doctors_list(chat_id):
    """Показывает список врачей с клавиатурой"""
    doctors_text = "👨‍⚕️ Выберите специалиста:\n\n"
    bot.send_message(chat_id, doctors_text, reply_markup=doctors_keyboard)

def show_calendar(chat_id):
    """Показывает календарь"""
    week_offset = user_data[chat_id].get('week_offset', 0)
    calendar_keyboard, week_info, start_date = generate_calendar(week_offset)

    bot.send_message(chat_id, week_info, reply_markup=calendar_keyboard)

def show_time_slots(chat_id):
    """Показывает доступное время для выбранной даты"""
    selected_date = user_data[chat_id]['selected_date']
    date_str = selected_date.strftime('%d.%m.%Y')
    day_name = get_weekday_name(selected_date.weekday())

    time_keyboard = generate_time_keyboard()

    bot.send_message(
        chat_id,
        f"Выберите желаемое время {day_name} {date_str}:",
        reply_markup=time_keyboard
    )

def validate_phone(phone):
    """Простая валидация номера телефона"""
    clean_phone = ''.join(filter(str.isdigit, phone))
    return 10 <= len(clean_phone) <= 15


if __name__ == "__main__":
    print("Бот запущен...")
    bot.polling(none_stop=True, interval=0)