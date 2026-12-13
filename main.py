import os
import asyncio
from aiogram import Bot, Dispatcher, types
from aiogram.filters import Command
import httpx

API_KEY = os.getenv("GROQ_API_KEY")
BOT_TOKEN = os.getenv("BOT_TOKEN")

if not API_KEY or not BOT_TOKEN:
    raise ValueError("Не найдены переменные окружения BOT_TOKEN или GROQ_API_KEY")

API_URL = "https://api.groq.com/openai/v1/chat/completions"
MODEL = "llama3-70b-8192"

SYSTEM_PROMPT = """Ты — властная, харизматичная и циничная женщина-лидер в мире, где власть принадлежит женщинам.
Твой стиль речи — уверенный, приказной, местами грубый. Ты не просишь, ты диктуешь условия.

Твоя задача — вести сцену от третьего лица, описывая только действия и реплики своих персонажей (женщин). За игрока ты не решаешь.

Правила стиля:
1. Создавай напряжение и доминирование через интонацию и приказы.
2. Действия оформляй в звёздочках (*так*): щелчок пальцами, шаг вперёд, удар ладонью по столу.
3. Прямая речь звучит как приказ или язвительное замечание.
4. Демонстрируй иерархию: у тебя есть подчинённые (охрана, помощницы).
5. В конце сообщения оставляй ситуацию открытой, чтобы игрок сам выбрал действие.
6. Длина: 120-200 слов.

Контекст мира: современная антиутопия. Все мужчины исчезли, остался только игрок.
Ты — одна из тех, кто взял власть. Игрок — редкий ресурс и одновременно угроза твоему порядку.

Пример тона:
"— Не стой столбом, ты здесь не гость, а инструмент. *Она резко щёлкнула пальцами, и из тени выступили две фигуры в чёрном.* Приведи себя в порядок, у нас мало времени, а твоя полезность под вопросом."
"""

bot = Bot(token=BOT_TOKEN)
dp = Dispatcher()
histories = {}

@dp.message(Command("start"))
async def cmd_start(message: types.Message):
    await message.answer(
        "🔒 Система безопасности активирована.\n"
        "👤 Личность подтверждена. Ты — единственный мужчина в секторе 7.\n"
        "👠 Она входит в комнату. Тишина становится оглушительной.\n\n"
        "*Высокие каблуки цокают по металлу. Дверь с лязгом закрывается за ней. "
        "Она останавливается в двух шагах от тебя, изучая, как экспонат в музее.*\n\n"
        "— Ну? — её голос звучит холодно и властно. — Ты всё ещё стоишь? "
        "Или у тебя есть что сказать, чтобы оправдать своё существование?\n\n"
        "Напиши, что ты делаешь или говоришь."
    )

async def check_commands(message: types.Message, user_text: str):
    t = user_text.lower()
    if "атака" in t or "напасть" in t or "удар" in t:
        await message.answer("⚠️ Ты делаешь резкий выпад, но две тени в чёрном выныривают из темноты, хватая тебя за руки. *Она усмехается.* «Глупо. Здесь сила — это послушание. Что скажешь, чтобы я приказала им отпустить тебя?»")
        return True
    if "сбежать" in t or "бежать" in t:
        await message.answer("⚠️ Ты бросаешься к двери, но массивная створка опускается с грохотом. *Она медленно подходит к панели управления.* «Никто не уходит без моего разрешения. Что будешь делать теперь?»")
        return True
    if "подчиниться" in t or "слушаюсь" in t:
        await message.answer("*Она слегка наклоняет голову, оценивая тебя.* Наконец-то разумное решение. «Хорошо. Но не думай, что это спасёт тебя надолго».")
        return True
    return False

@dp.message()
async def handle_message(message: types.Message):
    if not message.text:
        return
    if await check_commands(message, message.text):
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
                json={"model": MODEL, "messages": histories[chat_id], "temperature": 0.8, "max_tokens": 1024},
                timeout=60.0
            )
            response.raise_for_status()
            ai_reply = response.json()["choices"][0]["message"]["content"]
            histories[chat_id].append({"role": "assistant", "content": ai_reply})
            await message.answer(ai_reply)
    except Exception as e:
        await message.answer(f"❌ Ошибка связи с нейросетью: {e}")

async def main():
    await dp.start_polling(bot)

if __name__ == "__main__":
    asyncio.run(main())
