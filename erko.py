from aiogram import types, F, Bot, Dispatcher
from aiogram.filters import Command
import asyncio
import logging
import random
from collections import defaultdict
from datetime import datetime, timedelta
import os
from dotenv import load_dotenv

# База данных персонажей Bleach
BLEACH_CARDS = {
    "Ичиго Куросаки": {
        "rarity": "🟣 Legendary",
        "ability": "Банкай — Тэнса Дзангэцу",
        "power": 95,
        "description": "Заместитель шинигами, обладающий огромной духовной силой. Сражается ради защиты друзей и способен использовать силы пустого."
    },
    "Рукия Кучики": {
        "rarity": "🔵 Epic",
        "ability": "Банкай — Сенбон Заккура",
        "power": 85,
        "description": "Член Клана Кучики и шинигами Тринадцатого отделения. Обладает ледяной силой и способна заморозить врагов льдистыми кристаллами."
    },
    "Улькиора Куиорра": {
        "rarity": "🟣 Legendary",
        "ability": "Лансеро",
        "power": 92,
        "description": "Четвертый Эспада с огромной духовной силой. Может поглощать энергию и обладает адской мощью."
    },
    "Айзен Сосуке": {
        "rarity": "🟡 Mythic",
        "ability": "Кёка Суигецу",
        "power": 98,
        "description": "Воплощение коварства и силы. Владеет способностью создания абсолютного гипноза и управления реальностью."
    },
    "Тосиро Хицугая": {
        "rarity": "🔵 Epic",
        "ability": "Банкай — Дайсоджу",
        "power": 88,
        "description": "Молодой капитан Десятого отделения с ледяными способностями. Обладает стратегическим умом и мощной боевой силой."
    },
    "Кеннин Кухатапуши": {
        "rarity": "🟢 Rare",
        "ability": "Вспышка Огня",
        "power": 72,
        "description": "Воин с огненными способностями. Верный боец и сильный противник в ближнем бою."
    },
    "Генрюсай Шигекуни Ямамото": {
        "rarity": "🟡 Mythic",
        "ability": "Банкай — Занкаку Госодо",
        "power": 99,
        "description": "Старейший и мудрейший из капитанов. Владеет адской огненной силой, способной уничтожить все на своем пути."
    },
    "Нануо Интосе": {
        "rarity": "⚪ Common",
        "ability": "Срезание",
        "power": 45,
        "description": "Обычный боец шинигами. Усердный и надежный боец, несмотря на скромные способности."
    },
    "Грими Джо": {
        "rarity": "🟢 Rare",
        "ability": "Резонанс Духа",
        "power": 75,
        "description": "Горячий боец с преданностью к сражениям. Обладает зеленым мечом и мощной духовной силой."
    },
    "Соифон": {
        "rarity": "🔵 Epic",
        "ability": "Банкай — Джакухо Рейкоцу",
        "power": 87,
        "description": "Капитан Второго отделения, владелица божественного оружия. Способна к сверхзвуковым атакам и взрывам."
    },
    "Кенпачи Зараки": {
        "rarity": "🟣 Legendary",
        "ability": "Банкай — Сенки",
        "power": 96,
        "description": "Мощный капитан Одиннадцатого отделения. Обладает непобедимой силой и боевым духом."
    },
    "Хитсугая": {
        "rarity": "🟢 Rare",
        "ability": "Ледяной меч",
        "power": 70,
        "description": "Молодой талантливый боец с ледяными способностями."
    },
    "Маруи": {
        "rarity": "⚪ Common",
        "ability": "Отражение",
        "power": 50,
        "description": "Верный боец Сонейчи с базовыми боевыми навыками."
    },
    "Мацумото": {
        "rarity": "🟢 Rare",
        "ability": "Криостаз",
        "power": 73,
        "description": "Боец с льдистой способностью, верная помощница капитана."
    },
    "Ажиен": {
        "rarity": "🟡 Mythic",
        "ability": "Берсерк",
        "power": 97,
        "description": "Один из сильнейших Эспада с огромной силой."
    }
}

# Вероятности редкостей (weighted distribution)
RARITY_WEIGHTS = {
    "⚪ Common": 40,
    "🟢 Rare": 30,
    "🔵 Epic": 20,
    "🟣 Legendary": 8,
    "🟡 Mythic": 2,
    "🔴 Secret": 0
}

def get_weighted_card():
    """Получить карточку с учетом вероятностей редкости"""
    cards_by_rarity = defaultdict(list)
    
    # Группируем персонажей по редкости
    for name, card in BLEACH_CARDS.items():
        cards_by_rarity[card['rarity']].append(name)
    
    # Выбираем редкость по вероятностям
    rarities = list(RARITY_WEIGHTS.keys())
    weights = list(RARITY_WEIGHTS.values())
    selected_rarity = random.choices(rarities, weights=weights, k=1)[0]
    
    # Выбираем персонажа из подходящей редкости
    available_cards = cards_by_rarity.get(selected_rarity, [])
    if not available_cards:
        # Если нет карт с такой редкостью, выбираем случайно
        return random.choice(list(BLEACH_CARDS.keys()))
    
    return random.choice(available_cards)

def get_card(character_name=None):
    """Выдать карточку персонажа"""
    if character_name is None:
        character_name = random.choice(list(BLEACH_CARDS.keys()))
    
    if character_name not in BLEACH_CARDS:
        return f"❌ Персонаж '{character_name}' не найден в коллекции"
    
    card = BLEACH_CARDS[character_name]
    
    result = f"""🃏 Карточка: {character_name}

📺 Аниме: Bleach
💎 Редкость: {card['rarity']}
⚔ Способность: {card['ability']}
📊 Сила: {card['power']}/100

📖 Описание:
{card['description']}"""
    
    return result

# Счетчик запросов карт по пользователям
user_card_count = defaultdict(int)
user_cooldown = defaultdict(lambda: datetime.now())

# Загружаем переменные окружения
load_dotenv()

# Получаем токен из переменной окружения
token = os.getenv('BOT_TOKEN')
if not token:
    raise ValueError("❌ BOT_TOKEN не найден! Установите переменную окружения BOT_TOKEN")

bot = Bot(token)
dp = Dispatcher()

@dp.message(Command('start'))
async def cmd_start(message: types.Message):
    """Обработчик команды /start"""
    await message.answer(
        text="🎴 Добро пожаловать в коллекцию аниме-карточек Bleach!\n\n"
             "Используйте команды:\n"
             "/bleach - случайная карточка\n"
             "/list - все персонажи\n"
             "/character <имя> - карточка персонажа"
    )

@dp.message(Command('bleach'))
async def cmd_bleach(message: types.Message):
    """Выдать случайную карточку с реальной редкостью"""
    user_id = message.from_user.id
    
    # Проверяем кулдаун
    if datetime.now() < user_cooldown[user_id]:
        wait_time = int((user_cooldown[user_id] - datetime.now()).total_seconds())
        await message.answer(f"⏳ Подождите {wait_time} сек перед следующей картой...")
        return
    
    # Увеличиваем счетчик
    user_card_count[user_id] += 1
    current_count = user_card_count[user_id]
    
    # Выдаем карту
    character_name = get_weighted_card()
    card = get_card(character_name)
    await message.answer(text=card + f"\n\n📊 Карта {current_count} из 3")
    
    # Проверяем - если это 3-я карта, устанавливаем кулдаун на 10 сек
    if current_count == 3:
        await message.answer("⏱ Получено 3 карты! Ожидание 10 секунд...")
        user_card_count[user_id] = 0  # Сбрасываем счетчик
        user_cooldown[user_id] = datetime.now() + timedelta(seconds=10)

@dp.message(Command('list'))
async def cmd_list(message: types.Message):
    """Показать список всех персонажей"""
    characters = "\n".join([f"💎 {name}" for name in sorted(BLEACH_CARDS.keys())])
    await message.answer(text=f"🎴 Все персонажи Bleach:\n\n{characters}")

@dp.message(Command('character'))
async def cmd_character(message: types.Message):
    """Получить карточку по имени (без учета регистра)"""
    user_id = message.from_user.id
    
    # Проверяем кулдаун
    if datetime.now() < user_cooldown[user_id]:
        wait_time = int((user_cooldown[user_id] - datetime.now()).total_seconds())
        await message.answer(f"⏳ Подождите {wait_time} сек перед следующей картой...")
        return
    
    args = message.text.split(maxsplit=1)
    if len(args) < 2:
        await message.answer("❌ Укажите имя персонажа\nПример: /character Ичиго Куросаки")
        return
    
    search_name = args[1].strip().lower()
    
    # Поиск персонажа без учета регистра
    found_character = None
    for name in BLEACH_CARDS.keys():
        if name.lower() == search_name:
            found_character = name
            break
    
    if not found_character:
        await message.answer(f"❌ Персонаж '{args[1]}' не найден\n💡 Используйте /list для полного каталога")
        return
    
    # Увеличиваем счетчик
    user_card_count[user_id] += 1
    current_count = user_card_count[user_id]
    
    # Выдаем карту
    card = get_card(found_character)
    await message.answer(text=card + f"\n\n📊 Карта {current_count} из 3")
    
    # Проверяем - если это 3-я карта, устанавливаем кулдаун на 10 сек
    if current_count == 3:
        await message.answer("⏱ Получено 3 карты! Ожидание 10 секунд...")
        user_card_count[user_id] = 0  # Сбрасываем счетчик
        user_cooldown[user_id] = datetime.now() + timedelta(seconds=10)

@dp.message()
async def echo_handler(message: types.Message):
    """Обработчик остальных сообщений"""
    await message.answer(
        text="🤖 Я бот коллекционных карточек Bleach!\n"
             "Используйте /start для справки"
    )


async def main():
    """Запуск бота с обработкой ошибок и переподключением"""
    logging.basicConfig(level=logging.INFO)
    max_retries = 5
    retry_count = 0
    
    while True:
        try:
            logging.info("🚀 Бот запущен...")
            await dp.start_polling(bot)
        except Exception as e:
            retry_count += 1
            logging.error(f"❌ Ошибка: {e}")
            logging.info(f"⚠️ Попытка переподключения {retry_count}/{max_retries}...")
            
            if retry_count >= max_retries:
                logging.error("❌ Максимальное количество попыток достигнуто!")
                break
            
            # Ждем перед переподключением
            await asyncio.sleep(5)
        except KeyboardInterrupt:
            logging.info("👋 Бот остановлен вручную")
            break


if __name__ == '__main__':
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        logging.info("👋 Приложение закрыто")
    except Exception as e:
        logging.error(f"❌ Критическая ошибка: {e}")