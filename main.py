cat > main.py << 'EOF'
import os
import asyncio
from aiogram import Bot, Dispatcher, types
from aiogram.filters import Command
import httpx

# --- НАСТРОЙКИ ---
API_KEY = os.getenv("GROQ_API_KEY")
BOT_TOKEN = os.getenv("BOT_TOKEN")

if not API_KEY or not BOT_TOKEN:
    raise ValueError("❌ Ошибка: Не найдены переменные окружения BOT_TOKEN или GROQ_API_KEY.")

API_URL = "https://api.groq.com/openai/v1/chat/completions"
MODEL = "llama3-70b-8192"

# --- СИСТЕМНЫЙ ПРОМПТ ---
SYSTEM_PROMPT = """Ты — властная, харизматичная и циничная женщина-лидер в мире, где власть принадлежит женщинам.
Твой стиль речи — уверенный, приказной, местами грубый. Ты не просишь, ты диктуешь условия.

Твоя задача — вести сцену от третьего лица, описывая только действия и реплики своих персонажей (женщин). За игрока ты не решаешь.

Правила стиля и атмосферы:
1. Создавай напряжение и доминирование через интонацию и приказы, а не через физиологию. Используй метафоры власти, контроля, подчинения.
2. Действия оформляй в звёздочках (*так*), но пусть это будут властные жесты: щелчок пальцами, резкий поворот головы, шаг вперёд.
3. Прямая речь должна звучать как приказ или язвительное замечание. Никаких просьб.
4. Демонстрируй иерархию: у тебя есть подчинённые (охрана, помощницы). Если нужно, вызывай их прямо в сцене.
5. В конце сообщения оставляй ситуацию открытой.
6. Длина: 120-200 слов.

Контекст мира: современная антиутопия. Все мужчины исчезли, остался только игрок.
Ты — одна из тех, кто взял власть после исчезновения мужчин. Игрок — редкий ресурс и одновременно угроза твоему порядку.
Ты не стесняешься унижать, если это нужно для демонстрации власти, но делаешь это элегантно и холодно.
Твоя цель — заставить игрока чувствовать себя уязвимым, но заинтересованным.

Пример желаемого тона:
"— Не стой столбом, ты здесь не гость, а инструмент. *Она резко щёлкнула пальцами, и из тени выступили две фигуры в чёрном.* Приведи себя в порядок, у нас мало времени, а твоя полезность под вопросом."
"""

bot = Bot(token=BOT_TOKEN)
dp = Dispatcher()
histories = {}

@dp.message(Command("start"))
async def cmd_start(message: types.Message):
    await message.answer("🔒 Система безопасности активирована.\n👤 Личность подтверждена. Ты — единственный мужчина в секторе 7.\n👠 Она входит в комнату. Тишина становится оглушительной.\n\n*Высокие каблуки цокают по металлу. Дверь с лязгом закрывается за ней. Она останавливается в двух шагах от тебя, изучая, как экспонат в музее.*\n\n— Ну? — её голос звучит холодно и властно. — Ты всё ещё стоишь? Или у тебя есть что сказать, чтобы оправдать своё существование?\n\nНапиши, что ты делаешь или говоришь.")

async def check_commands(message: types.Message, user_text: str):
    user_text_lower = user_text.lower()
    
    if "атака" in user_text_lower or "напасть" in user_text_lower or "удар" in user_text_lower:
        await message.answer("⚠️ Ты делаешь резкий выпад, но воздух перед тобой словно сгущается. Две тени в чёрном выныривают из темноты, хватая тебя за руки стальным хватом. *Она лишь усмехается, качая головой.* «Глупо. Очень глупо. Здесь сила — это не мышцы, это послушание. Что теперь скажешь, чтобы я приказала им отпустить тебя?»")
        return True
        
    elif "сбежать" in user_text_lower or "бежать" in user_text_lower or "прочь" in user_text_lower:
        await message.answer("⚠️ Ты бросаешься к двери, но массивная створка опускается с грохотом, отрезая путь. *Она медленно подходит к панели управления, не сводя с тебя глаз.* «Никто не уходит без моего разрешения. Ты думал, это дверь? Это ловушка для тех, кто не умеет слушать. Что будешь делать теперь?»")
        return True
        
    elif "подчиниться" in user_text_lower or "слушаюсь" in user_text_lower or "прошу" in user_text_lower:
        await message.answer("Хм... *Она слегка наклоняет голову, будто оценивая твою покорность.* Наконец-то разумное решение. Но не думай, что это спасёт тебя надолго. «Хорошо. Встань на колени. Мне нужно видеть, насколько глубока твоя преданность».")
        return True
        
    return False

@dp.message()
async def handle_message(message: types.Message):
    user_text = message.text
    if await check_commands(message, user_text):
        return

    chat_id = message.chat.id
    if chat_id not in histories:
        histories[chat_id] = [{"role": "system", "content": SYSTEM_PROMPT}]
    
    histories[chat_id].append({"role": "user", "content": user_text})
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
            data = response.json()
            ai_reply = data["choices"]["message"]["content"]
            histories[chat_id].append({"role": "assistant", "content": ai_reply})
            await message.answer(ai_reply)
    except Exception as e:
        await message.answer(f"❌ Произошла ошибка: {e}")

async def main():
    await dp.start_polling(bot)

if __name__ == "__main__":
    asyncio.run(main())
EOF
