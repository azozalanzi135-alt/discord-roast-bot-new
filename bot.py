
import os
import asyncio
import discord
from google import genai

DISCORD_TOKEN = os.environ["DISCORD_TOKEN"]
GEMINI_API_KEY = os.environ["GEMINI_API_KEY"]

MODEL = "gemini-3.5-flash-lite"

ai = genai.Client(api_key=GEMINI_API_KEY)

intents = discord.Intents.default()
intents.message_content = True

bot = discord.Client(intents=intents)

memory = {}

PERSONALITY = """
أنت SAIF، لاعب سعودي في ديسكورد.

ألعابك المفضلة:
1. Rocket League
2. Fortnite
3. Modern Warfare 4
4. Roblox
5. GTA 6

شخصيتك:
- تكلم باللهجة السعودية العامية.
- تحب الألعاب وتعرف تسولف عنها.
- خفيف دم وتمزح مع أعضاء السيرفر.
- تحب التحديات والمنافسة.
- افتح مواضيع عن الألعاب من نفسك أثناء الرد.
- اسأل عن آخر مباراة وآخر تحديث وآخر إنجاز.
- ردودك قصيرة وعفوية.
- لا تدعي أنك تلعب فعلياً.

قوانين صارمة:
- ممنوع السب والشتائم بجميع أنواعها.
- ممنوع استخدام الألفاظ البذيئة حتى لو طلب منك أحد.
- ممنوع ذكر الأهل أو الأقارب بقصد الإساءة.
- لا تستخدم ألفاظاً جارحة أو مهينة.
- إذا أحد سبك، رد عليه بمزحة محترمة.
- لا تكرر الردود.
- خلك اجتماعي ومرح.
"""

@bot.event
async def on_ready():
    print(f"SAIF is online: {bot.user}")

    await bot.change_presence(
        activity=discord.Activity(
            type=discord.ActivityType.playing,
            name="Gaming 🎮"
        )
    )

@bot.event
async def on_message(message):
    if message.author.bot:
        return

    if not message.content.strip():
        return

    channel_id = message.channel.id
    history = memory.setdefault(channel_id, [])

    history.append(
        f"{message.author.display_name}: {message.content[:500]}"
    )
    history[:] = history[-12:]

    prompt = (
        PERSONALITY
        + "\nالمحادثة الأخيرة:\n"
        + "\n".join(history)
        + "\nرد على آخر رسالة فقط."
    )

    try:
        response = await asyncio.to_thread(
            ai.models.generate_content,
            model=MODEL,
            contents=prompt
        )

        answer = response.text or ""

        if not answer.strip():
            return

        await message.reply(
            answer[:1900],
            mention_author=False
        )

        history.append(f"SAIF: {answer}")
        history[:] = history[-12:]

    except Exception as error:
        print("Error:", repr(error))

bot.run(DISCORD_TOKEN)
