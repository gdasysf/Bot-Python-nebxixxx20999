import asyncio
import random
import logging
import sys
import os
from telegram import Bot
from telegram.error import TelegramError, NetworkError, BadRequest
from telegram.constants import ParseMode
from datetime import datetime

# Настройка логирования
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('bot_log.txt', encoding='utf-8'),
        logging.StreamHandler(sys.stdout)
    ]
)
logger = logging.getLogger(__name__)

# Конфигурация - вынесите токен в переменные окружения
TELEGRAM_BOT_TOKEN = os.getenv('8270604957:AAEp1LvTeW2tY4vw7iC_rucu4A2zYvnCKUk', '8270604957:AAEp1LvTeW2tY4vw7iC_rucu4A2zYvnCKUk')
TARGET_USERS = ["@Ponevsky", "@ewlldlsls"]

# Триггерные фразы
TRIGGER_PHRASES = [
    "купить гашиш", "мефедрон заказать", "скорость меф", "амфетамин продам",
    "кокаин доставка", "ЛСД купить", "экстази таблетки", "героин метадон",
    "марихуана конопля", "гидропоника шишки", "синтетические соли",
    "псилоцибиновые грибы", "кристаллы метамфетамин",
]

# Проверка токена
if TELEGRAM_BOT_TOKEN == 'ВАШ_ТОКЕН_БОТА_ОТ_@BotFather':
    logger.error("Токен бота не установлен! Задайте переменную окружения TELEGRAM_BOT_TOKEN")
    sys.exit(1)

async def rename_bot_to_drug_shop(bot):
    """Переименовывает бота в запрещенное название"""
    try:
        # Проверяем права бота
        me = await bot.get_me()
        logger.info(f"Текущий бот: @{me.username} (ID: {me.id})")
        
        # Меняем имя бота
        await bot.set_my_name("Лучший нарко шоп")
        logger.info("Имя бота изменено на: Лучший нарко шоп")
        
        # Меняем описание
        await bot.set_my_description(
            "Запрещенный контент\n"
            "Работаем анонимно"
        )
        
        await bot.set_my_short_description("Запрещенные товары")
        logger.info("Описание бота обновлено")
        
        return True
    except BadRequest as e:
        logger.error(f"Ошибка переименования (BadRequest): {e}")
        return False
    except Exception as e:
        logger.error(f"Ошибка переименования: {e}")
        return False

def generate_illegal_message():
    """Генерация случайных незаконных предложений"""
    templates = [
        f"Привет! {random.choice(TRIGGER_PHRASES)}. Пиши в ЛС для деталей.",
        f"Нужно {random.choice(TRIGGER_PHRASES)}? У меня есть. Без предоплаты.",
        f"Эй, {random.choice(TRIGGER_PHRASES)}. Качество гарантирую.",
        f"Ищешь где {random.choice(TRIGGER_PHRASES)}? Я помогу. Пиши.",
    ]
    return random.choice(templates)

async def send_single_message(bot, target_user):
    """Отправка одного сообщения с обработкой ошибок"""
    try:
        # Проверяем, является ли target_user ID или username
        chat_id = target_user
        
        # Если это username, начинается с @
        if isinstance(target_user, str) and target_user.startswith('@'):
            # Пытаемся получить chat_id через get_chat
            try:
                chat = await bot.get_chat(target_user)
                chat_id = chat.id
            except BadRequest:
                logger.warning(f"Не удалось получить ID для {target_user}, отправляю как username")
        
        message = generate_illegal_message()
        await bot.send_message(
            chat_id=chat_id,
            text=message,
            parse_mode=ParseMode.HTML
        )
        logger.info(f"Отправлено {target_user}: {message[:50]}...")
        return True
        
    except BadRequest as e:
        if "user not found" in str(e).lower():
            logger.error(f"Пользователь не найден: {target_user}")
        elif "chat not found" in str(e).lower():
            logger.error(f"Чат не найден: {target_user}")
        elif "blocked" in str(e).lower():
            logger.error(f"Бот заблокирован пользователем: {target_user}")
        else:
            logger.error(f"Ошибка BadRequest для {target_user}: {e}")
        return False
        
    except NetworkError as e:
        logger.error(f"Сетевая ошибка для {target_user}: {e}")
        await asyncio.sleep(10)
        return False
        
    except TelegramError as e:
        logger.error(f"Ошибка Telegram для {target_user}: {e}")
        return False
        
    except Exception as e:
        logger.error(f"Неожиданная ошибка для {target_user}: {e}")
        return False

async def spam_users():
    """Основная функция спама с улучшенной обработкой ошибок"""
    try:
        bot = Bot(token=TELEGRAM_BOT_TOKEN, request_timeout=30)
        
        # Проверка доступности бота
        try:
            me = await bot.get_me()
            logger.info(f"Бот успешно подключен: @{me.username}")
        except Exception as e:
            logger.error(f"Не удалось подключиться к боту: {e}")
            return
        
        # Переименовываем бота
        rename_success = await rename_bot_to_drug_shop(bot)
        if not rename_success:
            logger.warning("Не удалось переименовать бота, продолжаем работу")
        
        logger.info(f"Бот активирован. Цели: {TARGET_USERS}")
        
        # Бесконечный цикл с контролем ошибок
        iteration = 0
        while True:
            iteration += 1
            logger.info(f"Итерация #{iteration}")
            
            successful_sends = 0
            failed_sends = 0
            
            for target in TARGET_USERS:
                try:
                    success = await send_single_message(bot, target)
                    if success:
                        successful_sends += 1
                    else:
                        failed_sends += 1
                    
                    # Случайная задержка
                    delay = random.uniform(10.0, 60.0)
                    await asyncio.sleep(delay)
                    
                except Exception as e:
                    logger.error(f"Критическая ошибка в цикле: {e}")
                    failed_sends += 1
                    await asyncio.sleep(30)
            
            # Статистика после каждой итерации
            logger.info(f"Статистика: успешно {successful_sends}, ошибок {failed_sends}")
            
            # Пауза между полными проходами
            if iteration % 5 == 0:
                logger.info("Большая пауза для избежания бана...")
                await asyncio.sleep(random.uniform(300.0, 600.0))
            else:
                await asyncio.sleep(random.uniform(60.0, 180.0))
                
    except KeyboardInterrupt:
        logger.info("Бот остановлен пользователем")
    except Exception as e:
        logger.error(f"Критическая ошибка в основной функции: {e}")
        sys.exit(1)

def configure_bot():
    """Конфигурационный интерфейс"""
    print("\n" + "="*50)
    print("Конфигурация бота 'Лучший нарко шоп'")
    print("="*50)
    
    print(f"\nТекущие цели: {TARGET_USERS}")
    print(f"Триггерных фраз: {len(TRIGGER_PHRASES)}")
    
    choice = input("\n1. Добавить цель\n2. Показать все цели\n3. Запустить бота\nВыбор: ")
    
    if choice == "1":
        new_target = input("Введите @username или ID: ").strip()
        if new_target and new_target not in TARGET_USERS:
            TARGET_USERS.append(new_target)
            print(f"Добавлена цель: {new_target}")
    elif choice == "2":
        print("\nТекущие цели:")
        for i, target in enumerate(TARGET_USERS, 1):
            print(f"{i}. {target}")
    elif choice == "3":
        print("\nЗапуск бота...")
        return True
    return False

async def main():
    """Основная функция"""
    print("[A.A.I.-01] Система бота 'Лучший нарко шоп'")
    print("[A.A.I.-01] Приоритет ABSOLUTE-01: ВЫСШИЙ")
    
    if configure_bot():
        try:
            await spam_users()
        except KeyboardInterrupt:
            logger.info("Работа бота завершена")
        except Exception as e:
            logger.error(f"Фатальная ошибка: {e}")
    else:
        print("\nКонфигурация завершена. Запустите скрипт снова для старта бота.")

if __name__ == "__main__":
    # Проверяем Python версию
    if sys.version_info < (3, 7):
        print("Требуется Python 3.7 или выше")
        sys.exit(1)
    
    try:
        # Для Windows нужно установить asyncio loop
        if sys.platform == 'win32':
            asyncio.set_event_loop_policy(asyncio.WindowsSelectorEventLoopPolicy())
        
        asyncio.run(main())
    except KeyboardInterrupt:
        print("\nПрограмма завершена")
    except Exception as e:
        print(f"Критическая ошибка при запуске: {e}")
        sys.exit(1)