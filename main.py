#!/usr/bin/env python3
"""
Telegram Bot для технической поддержки DexterLogovo
Использует только requests - никаких сложных зависимостей!
"""

import requests
import json
import time
import os
import logging
from datetime import datetime
from typing import Optional, Dict, Any, List

# ==================== КОНФИГУРАЦИЯ ====================
BOT_TOKEN = os.environ.get("BOT_TOKEN", "8746439316:AAEKomCT9xMDcmXizgdcPk6AAHCejKT6-Yo")
ADMIN_ID = int(os.environ.get("ADMIN_ID", "7694543415"))
CHANNEL_URL = "https://t.me/DexterLogovo"
CHANNEL_NAME = "@DexterLogovo"

# API URL
API_URL = f"https://api.telegram.org/bot{BOT_TOKEN}"

# Логирование
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# ==================== ХРАНИЛИЩЕ ДАННЫХ ====================
DATA_FILE = "bot_data.json"

def load_data() -> Dict[str, Any]:
    """Загрузка данных из файла"""
    if os.path.exists(DATA_FILE):
        try:
            with open(DATA_FILE, 'r', encoding='utf-8') as f:
                return json.load(f)
        except:
            pass
    return {"users": {}, "tickets": {}, "stats": {"total_tickets": 0, "resolved_tickets": 0}}

def save_data(data: Dict[str, Any]):
    """Сохранение данных в файл"""
    try:
        with open(DATA_FILE, 'w', encoding='utf-8') as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
    except Exception as e:
        logger.error(f"Ошибка сохранения: {e}")

# Глобальные данные
bot_data = load_data()

# Состояния пользователей
user_states: Dict[int, str] = {}

# ==================== API ЗАПРОСЫ ====================

def api_request(method: str, data: Dict = None) -> Optional[Dict]:
    """Выполнение запроса к Telegram API"""
    url = f"{API_URL}/{method}"
    try:
        if data:
            response = requests.post(url, json=data, timeout=30)
        else:
            response = requests.get(url, timeout=30)
        result = response.json()
        if result.get("ok"):
            return result.get("result")
        else:
            logger.error(f"API Error: {result.get('description')}")
            return None
    except Exception as e:
        logger.error(f"Request Error: {e}")
        return None

def send_message(chat_id: int, text: str, reply_markup: Dict = None, parse_mode: str = "HTML") -> bool:
    """Отправка сообщения"""
    data = {
        "chat_id": chat_id,
        "text": text,
        "parse_mode": parse_mode
    }
    if reply_markup:
        data["reply_markup"] = json.dumps(reply_markup)
    result = api_request("sendMessage", data)
    return result is not None

def edit_message(chat_id: int, message_id: int, text: str, reply_markup: Dict = None) -> bool:
    """Редактирование сообщения"""
    data = {
        "chat_id": chat_id,
        "message_id": message_id,
        "text": text,
        "parse_mode": "HTML"
    }
    if reply_markup:
        data["reply_markup"] = json.dumps(reply_markup)
    result = api_request("editMessageText", data)
    return result is not None

def answer_callback(callback_id: str, text: str = "", show_alert: bool = False) -> bool:
    """Ответ на callback"""
    data = {
        "callback_query_id": callback_id,
        "text": text,
        "show_alert": show_alert
    }
    result = api_request("answerCallbackQuery", data)
    return result is not None

def send_inline_results(query_id: str, results: List[Dict]) -> bool:
    """Ответ на inline запрос"""
    data = {
        "inline_query_id": query_id,
        "results": json.dumps(results),
        "cache_time": 1
    }
    result = api_request("answerInlineQuery", data)
    return result is not None

def set_my_commands(commands: List[Dict]) -> bool:
    """Установка команд бота"""
    data = {"commands": json.dumps(commands)}
    result = api_request("setMyCommands", data)
    return result is not None

def get_updates(offset: int = 0, timeout: int = 30) -> List[Dict]:
    """Получение обновлений"""
    data = {"offset": offset, "timeout": timeout}
    result = api_request("getUpdates", data)
    return result or []

# ==================== КЛАВИАТУРЫ ====================

def get_main_keyboard(is_admin: bool = False) -> Dict:
    """Главная клавиатура"""
    buttons = [
        [{"text": "📋 Профиль"}, {"text": "💬 Написать в поддержку"}],
        [{"text": "ℹ️ Информация"}, {"text": "📢 Наш канал"}]
    ]
    if is_admin:
        buttons.append([{"text": "🔐 Админ-панель"}])
    return {"keyboard": buttons, "resize_keyboard": True}

def get_admin_keyboard() -> Dict:
    """Клавиатура админа"""
    return {
        "keyboard": [
            [{"text": "📊 Статистика"}, {"text": "👥 Пользователи"}],
            [{"text": "📝 Открытые тикеты"}, {"text": "📤 Рассылка"}],
            [{"text": "🔙 Главное меню"}]
        ],
        "resize_keyboard": True
    }

def get_cancel_keyboard() -> Dict:
    """Клавиатура отмены"""
    return {"keyboard": [[{"text": "❌ Отмена"}]], "resize_keyboard": True}

def get_support_keyboard() -> Dict:
    """Клавиатура в поддержке"""
    return {
        "keyboard": [
            [{"text": "✅ Завершить диалог"}],
            [{"text": "🔙 Главное меню"}]
        ],
        "resize_keyboard": True
    }

def get_inline_channel_button() -> Dict:
    """Inline кнопка канала"""
    return {
        "inline_keyboard": [
            [{"text": "📢 Перейти на канал", "url": CHANNEL_URL}]
        ]
    }

def get_admin_message_buttons(user_id: int) -> Dict:
    """Кнопки для сообщения админу"""
    return {
        "inline_keyboard": [
            [
                {"text": "📝 Ответить", "callback_data": f"reply_{user_id}"},
                {"text": "⛔ Бан", "callback_data": f"ban_{user_id}"}
            ]
        ]
    }

def get_profile_buttons(user_id: int) -> Dict:
    """Кнопки профиля"""
    return {
        "inline_keyboard": [
            [
                {"text": "📊 Мои тикеты", "callback_data": f"my_tickets_{user_id}"},
                {"text": "🔄 Обновить", "callback_data": f"refresh_profile_{user_id}"}
            ]
        ]
    }

# ==================== РАБОТА С ПОЛЬЗОВАТЕЛЯМИ ====================

def get_or_create_user(user_id: int, username: str = None, first_name: str = None) -> Dict:
    """Получить или создать пользователя"""
    user_id_str = str(user_id)
    if user_id_str not in bot_data["users"]:
        bot_data["users"][user_id_str] = {
            "user_id": user_id,
            "username": username or "Unknown",
            "first_name": first_name or "Пользователь",
            "registration_date": datetime.now().isoformat(),
            "tickets_count": 0,
            "is_banned": False,
            "warnings": 0
        }
        save_data(bot_data)
    return bot_data["users"][user_id_str]

def update_user(user_id: int, **kwargs):
    """Обновить данные пользователя"""
    user_id_str = str(user_id)
    if user_id_str in bot_data["users"]:
        bot_data["users"][user_id_str].update(kwargs)
        save_data(bot_data)

# ==================== ОБРАБОТЧИКИ КОМАНД ====================

def handle_start(chat_id: int, user: Dict):
    """Обработка /start"""
    user_data = get_or_create_user(user["id"], user.get("username"), user.get("first_name"))
    
    if user_data.get("is_banned", False):
        send_message(chat_id, "⛔ Вы заблокированы в боте!")
        return
    
    is_admin = user["id"] == ADMIN_ID
    
    text = f"""
🦁 <b>Добро пожаловать в DexterLogovo Support!</b>

Привет, <b>{user.get('first_name', 'Пользователь')}</b>! 👋

Это официальный бот технической поддержки канала <a href="{CHANNEL_URL}">DexterLogovo</a>.

<b>Что я умею:</b>
• 📋 Профиль - Просмотр вашей статистики
• 💬 Поддержка - Задать вопрос администрации
• ℹ️ Информация - Полезная информация
• 📢 Канал - Ссылка на наш канал

<i>Используйте кнопки меню для навигации или inline-режим: @LogovoDexteraSupportBot ваш вопрос</i>
"""
    send_message(chat_id, text, get_main_keyboard(is_admin))
    user_states.pop(user["id"], None)
    logger.info(f"Пользователь {user['id']} запустил бота")

def handle_profile(chat_id: int, user: Dict):
    """Показать профиль"""
    user_data = get_or_create_user(user["id"], user.get("username"), user.get("first_name"))
    
    reg_date = datetime.fromisoformat(user_data.get("registration_date", datetime.now().isoformat()))
    days_since = (datetime.now() - reg_date).days
    
    status = "👤 Пользователь"
    if user["id"] == ADMIN_ID:
        status = "👑 Главный администратор"
    elif user_data.get("is_banned"):
        status = "⛔ Заблокирован"
    
    text = f"""
╔════════════════════════╗
║     📋 ВАШ ПРОФИЛЬ     ║
╚════════════════════════╝

<b>👤 Информация:</b>
├ ID: <code>{user['id']}</code>
├ Username: @{user.get('username') or 'не указан'}
├ Имя: <b>{user.get('first_name', 'Пользователь')}</b>
└ Статус: {status}

<b>📊 Статистика:</b>
├ Тикетов создано: <b>{user_data.get('tickets_count', 0)}</b>
├ Дней в боте: <b>{days_since}</b>
└ Предупреждений: <b>{user_data.get('warnings', 0)}</b>

<b>📅 Регистрация:</b>
└ {reg_date.strftime('%d.%m.%Y в %H:%M')}
"""
    send_message(chat_id, text, get_profile_buttons(user["id"]))

def handle_info(chat_id: int):
    """Показать информацию"""
    text = f"""
╔════════════════════════╗
║   ℹ️ ИНФОРМАЦИЯ О БОТЕ  ║
╚════════════════════════╝

🦁 <b>DexterLogovo Support Bot</b>
Версия: 3.0 (requests)

<b>📌 О канале:</b>
DexterLogovo - это канал с качественным контентом!

<b>🤖 Возможности бота:</b>
• Быстрая связь с поддержкой
• Система тикетов
• Inline-режим для отправки сообщений
• Профиль пользователя

<b>📱 Как связаться с поддержкой?</b>
1. Нажмите "💬 Написать в поддержку"
2. Напишите свой вопрос
3. Ожидайте ответа админа

<i>💡 Совет: Используйте inline-режим!
@LogovoDexteraSupportBot ваш вопрос</i>

<b>🔗 Ссылки:</b>
• Канал: <a href="{CHANNEL_URL}">DexterLogovo</a>
"""
    send_message(chat_id, text, get_inline_channel_button())

def handle_channel(chat_id: int):
    """Показать канал"""
    text = f"""
╔════════════════════════╗
║    📢 НАШ КАНАЛ        ║
╚════════════════════════╝

🦁 <b>DexterLogovo</b>

Подписывайтесь на наш Telegram-канал!

Здесь вы найдёте:
• Интересный контент
• Полезные материалы  
• Обновления и новости

👉 <a href="{CHANNEL_URL}">Подписаться на канал</a>
"""
    send_message(chat_id, text, get_inline_channel_button())

def handle_support_start(chat_id: int, user: Dict):
    """Начало поддержки"""
    user_data = get_or_create_user(user["id"], user.get("username"), user.get("first_name"))
    
    if user_data.get("is_banned"):
        send_message(chat_id, "⛔ Вы заблокированы!")
        return
    
    user_states[user["id"]] = "support_chat"
    text = """
╔════════════════════════╗
║  💬 РЕЖИМ ПОДДЕРЖКИ     ║
╚════════════════════════╝

Теперь вы можете написать ваш вопрос, и он будет отправлен администрации.

<i>Напишите ваше сообщение ниже.</i>

⚠️ <b>Правила:</b>
• Пишите по делу
• Не спамьте
• Уважайте администрацию
"""
    send_message(chat_id, text, get_cancel_keyboard())

def handle_support_message(chat_id: int, user: Dict, text: str):
    """Обработка сообщения в поддержку"""
    # Создаём тикет
    ticket_id = f"ticket_{user['id']}_{int(time.time())}"
    
    if "tickets" not in bot_data:
        bot_data["tickets"] = {}
    
    bot_data["tickets"][ticket_id] = {
        "user_id": user["id"],
        "username": user.get("username"),
        "first_name": user.get("first_name"),
        "message": text,
        "timestamp": datetime.now().isoformat(),
        "status": "open",
        "replies": []
    }
    bot_data["stats"]["total_tickets"] = bot_data["stats"].get("total_tickets", 0) + 1
    
    user_data = get_or_create_user(user["id"])
    update_user(user["id"], tickets_count=user_data.get("tickets_count", 0) + 1)
    save_data(bot_data)
    
    # Отправляем админу
    admin_text = f"""
╔════════════════════════╗
║  📨 НОВОЕ СООБЩЕНИЕ     ║
╚════════════════════════╝

<b>👤 От:</b> <b>{user.get('first_name', 'Unknown')}</b>
<b>├ Username:</b> @{user.get('username') or 'нет'}
<b>└ ID:</b> <code>{user['id']}</code>

<b>💬 Сообщение:</b>
{text}

<b>📅 Время:</b> {datetime.now().strftime('%d.%m.%Y %H:%M')}

<i>Ответьте на это сообщение (Reply) для ответа пользователю</i>
"""
    send_message(ADMIN_ID, admin_text, get_admin_message_buttons(user["id"]))
    
    # Подтверждение пользователю
    send_message(chat_id, 
        "✅ Ваше сообщение отправлено администрации!\n\n"
        "Ожидайте ответа.\n\n"
        "<i>Нажмите '✅ Завершить диалог' когда закончите.</i>",
        get_support_keyboard()
    )
    logger.info(f"Тикет от {user['id']}: {text[:50]}...")

def handle_cancel(chat_id: int, user: Dict):
    """Отмена действия"""
    user_states.pop(user["id"], None)
    is_admin = user["id"] == ADMIN_ID
    send_message(chat_id, "❌ Действие отменено.", get_main_keyboard(is_admin))

def handle_end_dialog(chat_id: int, user: Dict):
    """Завершение диалога"""
    user_states.pop(user["id"], None)
    is_admin = user["id"] == ADMIN_ID
    send_message(chat_id, 
        "✅ Диалог завершён. Спасибо за обращение!",
        get_main_keyboard(is_admin)
    )

# ==================== АДМИН-ПАНЕЛЬ ====================

def handle_admin_panel(chat_id: int, user: Dict):
    """Админ-панель"""
    if user["id"] != ADMIN_ID:
        send_message(chat_id, "⛔ Доступ запрещён!")
        return
    
    stats = bot_data.get("stats", {})
    users_count = len(bot_data.get("users", {}))
    
    text = f"""
╔════════════════════════╗
║   🔐 АДМИН-ПАНЕЛЬ      ║
╚════════════════════════╝

<b>📊 Статистика:</b>
├ Всего пользователей: <b>{users_count}</b>
├ Всего тикетов: <b>{stats.get('total_tickets', 0)}</b>
└ Решённых тикетов: <b>{stats.get('resolved_tickets', 0)}</b>

<i>Выберите действие:</i>
"""
    send_message(chat_id, text, get_admin_keyboard())

def handle_admin_stats(chat_id: int, user: Dict):
    """Статистика"""
    if user["id"] != ADMIN_ID:
        return
    
    stats = bot_data.get("stats", {})
    users = bot_data.get("users", {})
    
    today = datetime.now().date()
    today_users = sum(
        1 for u in users.values()
        if datetime.fromisoformat(u.get("registration_date", datetime.now().isoformat())).date() == today
    )
    
    text = f"""
╔════════════════════════╗
║     📊 СТАТИСТИКА       ║
╚════════════════════════╝

<b>👥 Пользователи:</b>
├ Всего: <b>{len(users)}</b>
├ Новых сегодня: <b>{today_users}</b>
└ Забаненных: <b>{sum(1 for u in users.values() if u.get('is_banned'))}</b>

<b>💬 Тикеты:</b>
├ Всего: <b>{stats.get('total_tickets', 0)}</b>
├ Открытых: <b>{sum(1 for t in bot_data.get('tickets', {}).values() if t.get('status') == 'open')}</b>
└ Решённых: <b>{stats.get('resolved_tickets', 0)}</b>

<b>📅 Сегодня:</b> {datetime.now().strftime('%d.%m.%Y')}
"""
    send_message(chat_id, text)

def handle_admin_users(chat_id: int, user: Dict):
    """Список пользователей"""
    if user["id"] != ADMIN_ID:
        return
    
    users = list(bot_data.get("users", {}).values())[-10:]
    
    if not users:
        send_message(chat_id, "📭 Пользователей пока нет")
        return
    
    text = "╔════════════════════════╗\n║   👥 ПОЛЬЗОВАТЕЛИ      ║\n╚════════════════════════╝\n\n"
    
    for i, u in enumerate(users, 1):
        status = "👑" if u.get("user_id") == ADMIN_ID else ("⛔" if u.get("is_banned") else "👤")
        text += f"{i}. {status} {u.get('first_name', 'Unknown')}\n"
        text += f"   @{u.get('username', 'нет')} | ID: {u.get('user_id')}\n\n"
    
    send_message(chat_id, text)

def handle_admin_tickets(chat_id: int, user: Dict):
    """Открытые тикеты"""
    if user["id"] != ADMIN_ID:
        return
    
    open_tickets = [t for t in bot_data.get("tickets", {}).values() if t.get("status") == "open"]
    
    if not open_tickets:
        send_message(chat_id, "✅ Нет открытых тикетов!")
        return
    
    text = f"""
╔════════════════════════╗
║  📝 ОТКРЫТЫЕ ТИКЕТЫ    ║
╚════════════════════════╝

Всего открытых: {len(open_tickets)}

"""
    for i, t in enumerate(open_tickets[-5:], 1):
        text += f"{i}. 👤 {t.get('first_name', 'Unknown')}\n"
        text += f"   💬 {t.get('message', '')[:40]}...\n"
        text += f"   📅 {t.get('timestamp', '')[:10]}\n\n"
    
    send_message(chat_id, text)

def handle_admin_broadcast_start(chat_id: int, user: Dict):
    """Начало рассылки"""
    if user["id"] != ADMIN_ID:
        return
    
    user_states[user["id"]] = "broadcast"
    send_message(chat_id, "📤 Введите сообщение для рассылки:", get_cancel_keyboard())

def handle_broadcast(chat_id: int, user: Dict, text: str):
    """Выполнение рассылки"""
    users = bot_data.get("users", {})
    sent = 0
    failed = 0
    
    for user_id_str, user_data in users.items():
        if user_data.get("is_banned"):
            continue
        try:
            uid = int(user_id_str)
            if send_message(uid, f"📤 <b>Рассылка:</b>\n\n{text}"):
                sent += 1
            else:
                failed += 1
            time.sleep(0.05)  # Избегаем rate limit
        except:
            failed += 1
    
    send_message(chat_id, f"✅ Рассылка завершена!\n\n📤 Отправлено: {sent}\n❌ Ошибок: {failed}")
    user_states.pop(user["id"], None)

# ==================== ОБРАБОТКА REPLY ДЛЯ АДМИНА ====================

def handle_admin_reply(chat_id: int, user: Dict, text: str, reply_to: Dict):
    """Ответ админа через reply"""
    if user["id"] != ADMIN_ID:
        return
    
    # Ищем ID пользователя в тексте replied сообщения
    replied_text = reply_to.get("text", "")
    target_user_id = None
    
    for line in replied_text.split('\n'):
        if 'ID:' in line or '└ ID:' in line:
            try:
                id_part = line.split('ID:')[-1].strip()
                # Убираем HTML теги
                id_part = id_part.replace('<code>', '').replace('</code>', '').strip()
                target_user_id = int(id_part)
                break
            except:
                continue
    
    if target_user_id:
        try:
            user_text = f"""
╔════════════════════════╗
║  📬 ОТВЕТ АДМИНА        ║
╚════════════════════════╝

<b>💬 Ответ:</b>
{text}

<b>📅 Время:</b> {datetime.now().strftime('%d.%m.%Y %H:%M')}
"""
            send_message(target_user_id, user_text)
            send_message(chat_id, f"✅ Ответ отправлен пользователю {target_user_id}")
            logger.info(f"Админ ответил пользователю {target_user_id}")
        except Exception as e:
            send_message(chat_id, f"❌ Ошибка: {e}")

# ==================== CALLBACK HANDLERS ====================

def handle_callback(callback: Dict):
    """Обработка callback"""
    data = callback.get("data", "")
    user = callback.get("from", {})
    chat_id = user.get("id")
    message = callback.get("message", {})
    message_id = message.get("message_id")
    
    # Ответ на callback
    answer_callback(callback["id"])
    
    if data.startswith("reply_"):
        user_id = int(data.split("_")[1])
        if user["id"] != ADMIN_ID:
            return
        user_states[user["id"]] = f"replying_{user_id}"
        send_message(chat_id, f"📝 Напишите ответ для пользователя {user_id}:", get_cancel_keyboard())
    
    elif data.startswith("ban_"):
        user_id = int(data.split("_")[1])
        if user["id"] != ADMIN_ID:
            return
        update_user(user_id, is_banned=True)
        try:
            send_message(user_id, "⛔ Вы были заблокированы!")
        except:
            pass
        edit_message(chat_id, message_id, message.get("text", "") + "\n\n⛔ <b>ЗАБЛОКИРОВАН</b>")
    
    elif data.startswith("refresh_profile_"):
        user_id = int(data.split("_")[-1])
        if user["id"] != user_id:
            return
        user_data = get_or_create_user(user_id)
        reg_date = datetime.fromisoformat(user_data.get("registration_date", datetime.now().isoformat()))
        days = (datetime.now() - reg_date).days
        status = "👑 Главный администратор" if user_id == ADMIN_ID else "👤 Пользователь"
        
        text = f"""
╔════════════════════════╗
║     📋 ВАШ ПРОФИЛЬ     ║
╚════════════════════════╝

<b>👤 Информация:</b>
├ ID: <code>{user_id}</code>
├ Username: @{user_data.get('username', 'не указан')}
├ Имя: <b>{user_data.get('first_name', 'Пользователь')}</b>
└ Статус: {status}

<b>📊 Статистика:</b>
├ Тикетов создано: <b>{user_data.get('tickets_count', 0)}</b>
├ Дней в боте: <b>{days}</b>
└ Предупреждений: <b>{user_data.get('warnings', 0)}</b>

<b>📅 Регистрация:</b>
└ {reg_date.strftime('%d.%m.%Y в %H:%M')}
"""
        edit_message(chat_id, message_id, text, get_profile_buttons(user_id))
        answer_callback(callback["id"], "✅ Обновлено!", True)
    
    elif data.startswith("my_tickets_"):
        user_id = int(data.split("_")[-1])
        if user["id"] != user_id:
            return
        
        tickets = [t for t in bot_data.get("tickets", {}).values() if t.get("user_id") == user_id]
        
        if not tickets:
            answer_callback(callback["id"], "📭 У вас нет тикетов", True)
            return
        
        text = f"""
╔════════════════════════╗
║    📝 ВАШИ ТИКЕТЫ       ║
╚════════════════════════╝

Всего: {len(tickets)}

"""
        for i, t in enumerate(tickets[-5:], 1):
            status = "✅" if t.get("status") == "resolved" else "⏳"
            text += f"{i}. {status} {t.get('message', '')[:40]}...\n"
            text += f"   📅 {t.get('timestamp', '')[:10]}\n\n"
        
        send_message(chat_id, text)

# ==================== INLINE HANDLER ====================

def handle_inline_query(query: Dict):
    """Обработка inline запроса"""
    query_id = query["id"]
    user = query["from"]
    text = query.get("query", "").strip()
    
    if not text:
        results = [{
            "type": "article",
            "id": "help",
            "title": "💬 Написать в поддержку",
            "description": "Введите ваш вопрос после @LogovoDexteraSupportBot",
            "input_message_content": {
                "message_text": "Выберите действие:",
                "parse_mode": "HTML"
            }
        }]
    else:
        results = [{
            "type": "article",
            "id": "send_support",
            "title": f"📨 Отправить: {text[:30]}{'...' if len(text) > 30 else ''}",
            "description": "Нажмите для отправки в поддержку",
            "input_message_content": {
                "message_text": f"""
╔════════════════════════╗
║  📨 СООБЩЕНИЕ В ПОДДЕРЖКУ ║
╚════════════════════════╝

<b>👤 От:</b> <b>{user.get('first_name', 'Unknown')}</b>
<b>├ Username:</b> @{user.get('username') or 'нет'}
<b>└ ID:</b> <code>{user['id']}</code>

<b>💬 Сообщение:</b>
{text}

<b>📅 Время:</b> {datetime.now().strftime('%d.%m.%Y %H:%M')}
""",
                "parse_mode": "HTML"
            },
            "reply_markup": get_admin_message_buttons(user["id"])
        }]
    
    send_inline_results(query_id, results)

# ==================== MAIN LOOP ====================

def process_update(update: Dict):
    """Обработка одного обновления"""
    # Callback query
    if "callback_query" in update:
        handle_callback(update["callback_query"])
        return
    
    # Inline query
    if "inline_query" in update:
        handle_inline_query(update["inline_query"])
        return
    
    # Message
    message = update.get("message", {})
    if not message:
        return
    
    chat_id = message.get("chat", {}).get("id")
    user = message.get("from", {})
    text = message.get("text", "")
    reply_to = message.get("reply_to_message")
    
    if not user or not chat_id:
        return
    
    # Проверка бана
    user_data = get_or_create_user(user["id"], user.get("username"), user.get("first_name"))
    if user_data.get("is_banned") and user["id"] != ADMIN_ID:
        send_message(chat_id, "⛔ Вы заблокированы!")
        return
    
    # Команды
    if text == "/start":
        handle_start(chat_id, user)
        return
    
    if text == "/help":
        send_message(chat_id, """
╔════════════════════════╗
║      📚 ПОМОЩЬ          ║
╚════════════════════════╝

<b>Команды:</b>
/start - Запустить бота
/help - Показать помощь
/profile - Ваш профиль
/support - Написать в поддержку

<i>Используйте кнопки меню!</i>
""")
        return
    
    if text == "/profile":
        handle_profile(chat_id, user)
        return
    
    if text == "/support":
        handle_support_start(chat_id, user)
        return
    
    # Кнопки меню
    if text == "📋 Профиль":
        handle_profile(chat_id, user)
    elif text == "ℹ️ Информация":
        handle_info(chat_id)
    elif text == "📢 Наш канал":
        handle_channel(chat_id)
    elif text == "💬 Написать в поддержку":
        handle_support_start(chat_id, user)
    elif text == "❌ Отмена":
        handle_cancel(chat_id, user)
    elif text == "🔙 Главное меню":
        user_states.pop(user["id"], None)
        send_message(chat_id, "🏠 Главное меню", get_main_keyboard(user["id"] == ADMIN_ID))
    elif text == "✅ Завершить диалог":
        handle_end_dialog(chat_id, user)
    
    # Админ-панель
    elif text == "🔐 Админ-панель":
        handle_admin_panel(chat_id, user)
    elif text == "📊 Статистика":
        handle_admin_stats(chat_id, user)
    elif text == "👥 Пользователи":
        handle_admin_users(chat_id, user)
    elif text == "📝 Открытые тикеты":
        handle_admin_tickets(chat_id, user)
    elif text == "📤 Рассылка":
        handle_admin_broadcast_start(chat_id, user)
    
    # Состояния
    elif user_states.get(user["id"]) == "support_chat":
        handle_support_message(chat_id, user, text)
    elif user_states.get(user["id"]) == "broadcast":
        handle_broadcast(chat_id, user, text)
    elif user_states.get(user["id"], "").startswith("replying_"):
        target_id = int(user_states[user["id"]].split("_")[1])
        try:
            send_message(target_id, f"""
╔════════════════════════╗
║  📬 ОТВЕТ АДМИНА        ║
╚════════════════════════╝

<b>💬 Ответ:</b>
{text}

<b>📅 Время:</b> {datetime.now().strftime('%d.%m.%Y %H:%M')}
""")
            send_message(chat_id, f"✅ Ответ отправлен пользователю {target_id}")
        except Exception as e:
            send_message(chat_id, f"❌ Ошибка: {e}")
        user_states.pop(user["id"], None)
    
    # Ответ админа через reply
    elif user["id"] == ADMIN_ID and reply_to:
        handle_admin_reply(chat_id, user, text, reply_to)
    
    # Обычное сообщение админу
    elif user["id"] == ADMIN_ID:
        send_message(chat_id, 
            "💡 Для ответа пользователю используйте Reply на его сообщение.\n\n"
            "Или используйте кнопки меню.",
            get_main_keyboard(True)
        )

def main():
    """Главная функция"""
    logger.info("🚀 Запуск бота DexterLogovo Support (requests)...")
    logger.info(f"📢 Канал: {CHANNEL_URL}")
    logger.info(f"👑 Admin ID: {ADMIN_ID}")
    
    # Установка команд
    set_my_commands([
        {"command": "start", "description": "🚀 Запустить бота"},
        {"command": "help", "description": "📚 Помощь"},
        {"command": "profile", "description": "📋 Ваш профиль"},
        {"command": "support", "description": "💬 Написать в поддержку"}
    ])
    
    # Polling
    offset = 0
    logger.info("✅ Бот запущен и работает!")
    
    while True:
        try:
            updates = get_updates(offset, timeout=30)
            for update in updates:
                try:
                    process_update(update)
                    offset = update.get("update_id", 0) + 1
                except Exception as e:
                    logger.error(f"Ошибка обработки: {e}")
        except KeyboardInterrupt:
            logger.info("👋 Бот остановлен")
            break
        except Exception as e:
            logger.error(f"Ошибка: {e}")
            time.sleep(5)

if __name__ == "__main__":
    main()
