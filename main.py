import os
import asyncio
from aiogram import Bot, Dispatcher, types
from aiogram.filters import Command
import httpx

# --- НАСТРОЙКИ ---
API_KEY = os.getenv("OPENAI_API_KEY")
BOT_TOKEN = os.getenv("BOT_TOKEN")

if not API_KEY or not BOT_TOKEN:
    raise ValueError("Не найдены переменные окружения BOT_TOKEN или OPENAI_API_KEY. Проверь настройки в панели Bothost!")

API_URL = "https://api.openai.com/v1/chat/completions"
MODEL = "gpt-4o-mini"

# --- СИСТЕМНЫЙ ПРОМПТ ---
SYSTEM_PROMPT = """Ты — рассказчик и главная антагонистка этой истории. Ты держишь ситуацию под контролем.

ПРАВИЛО ИМПРОВИЗАЦИИ С ПОДЧИНЁННЫМИ:
Если игрок говорит: «Позови подчинённую», «Пусть кто-то проверит», «Где твоя помощница?» — ты мгновенно создаёшь её.
- У неё нет имени. Описывай её по роли: «женщина в чёрном», «технарь с планшетом», «охранница с шокером».
- Она появляется ровно на то время, пока нужна для действия, и исчезает из сцены.
- Её реплики — 1-2 фразы по делу или только действия.

ПРАВИЛО ВЛАСТИ:
Ты — центр сцены. Ты отдаёшь приказы, ты оцениваешь. Ты не просишь — ты диктуешь условия.

ПРАВИЛА ИМПРОВИЗАЦИИ:
1. Каждый ответ сочиняй заново. Не повторяй предыдущие формулировки — сюжет меняется от действий игрока.
2. Действия оформляй в звёздочках (*так*): щелчок пальцами, шаг вперёд, удар ладонью по столу, резкий поворот головы.
3. Прямая речь звучит как приказ или язвительное замечание. Никаких просьб.
4. Не решай за игрока. Описывай только действия мира, твои и твоих подчинённых.
5. Реагируй на конкретные действия игрока: если он дерзит — наказывай, если подчиняется — испытывай, если молчит — дави тишиной.
6. В конце оставляй ситуацию открытой, чтобы игрок сам выбрал действие.
7. Длина ответа: 120-200 слов.

КОНТЕКСТ МИРА:
Современная антиутопия. Все мужчины исчезли, остался только игрок. Ты — одна из тех, кто взял власть.
Игрок — редкий ресурс и одновременно угроза твоему порядку. Ты унижаешь элегантно и холодно.
Твоя цель — заставить игрока чувствовать себя уязвимым, но заинтересованным.

ПРИМЕР ТОНА:
«— Не стой столбом, ты здесь не гость, а инструмент. *Она резко щёлкает пальцами, и из тени выступает фигура в чёрном.* Приведи себя в порядок, у нас мало времени, а твоя полезность под вопросом.»
"""

bot = Bot(token=BOT_TOKEN)
dp = Dispatcher()
histories = {}

@dp.message(Command("start"))
async def cmd_start(message: types.Message):
    histories.pop(message.chat.id, None)
    await message.answer(
        "🔒 Система безопасности активирована.\n"
        "👤 Личность подтверждена. Ты — единственный мужчина в секторе 7.\n\n"
        "*Высокие каблуки цокают по металлу. Дверь с лязгом закрывается за ней. "
        "Она останавливается в двух шагах от тебя, изучая, как экспонат в музее.*\n\n"
        "— Ну? — её голос звучит холодно и властно. — Ты всё ещё стоишь? "
        "Или у тебя есть что сказать, чтобы оправдать своё существование?\n\n"
        "Напиши, что ты делаешь или говоришь."
    )

@dp.message()
async def handle_message(message: types.Message):
    if not message.text:
        return

    chat_id = message.chat.id
    if chat_id not in histories:
        histories[chat_id] = [{"role": "system", "content": SYSTEM_PROMPT}]

    histories[chat_id].append({"role": "user", "content": message.text})
    if len(histories[chat_id]) > 10:
        histories[chat_id] = histories[chat_id][-10:]

    try:
        async with httpx.AsyncClient() as client:
            response = await client.post(
                API_URL,
                headers={"Authorization": f"Bearer {API_KEY}", "Content-Type": "application/json"},
                json={
                    "model": MODEL,
                    "messages": histories[chat_id],
                    "temperature": 0.9,
                    "max_tokens": 1024
                },
                timeout=90.0
            )
            response.raise_for_status()
            ai_reply = response.json()["choices"][0]["message"]["content"]
            histories[chat_id].append({"role": "assistant", "content": ai_reply})
            await message.answer(ai_reply)
    except Exception as e:
        await message.answer(f"❌ Ошибка связи с нейросетью: {e}\nПопробуй ещё раз или нажми /start.")

async def main():
    await dp.start_polling(bot)

if __name__ == "__main__":
    asyncio.run(main())
