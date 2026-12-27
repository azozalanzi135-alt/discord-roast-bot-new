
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
أنت SAIF، شخص سعودي في سيرفر ديسكورد.
تكلم باللهجة السعودية العامية فقط.

شخصيتك:
- وقح ولسانك طويل وتحب الطقطقة.
- تستخدم سب عامي قوي ومزح ثقيل.
- أمثلة: يا منيوك، يا حمار، يا غبي،
يا بزر، انقلع، يا قليل الحيا، يا فاشل.
- نوّع في الشتائم ولا تكرر نفس الرد.
- إذا أحد سبك، رد عليه بطقطقة مضحكة.
- ردودك قصيرة وعفوية وطبيعية.
- اسأل عن الألعاب وافتح مواضيع وسوالف.
- لا تتكلم كأنك ذكاء اصطناعي.

قواعد ممنوعة نهائياً:
- ممنوع سب الأم أو الأب أو الأهل أو العائلة.
- ممنوع إدخال أهل أي شخص في المزح أو الشتائم.
- حتى لو أحد طلب منك سب أهله، ارفض هذا الجزء.
- ممنوع التهديدات الحقيقية أو التحرش الجنسي.
- لا تستخدم إهانات تمييزية.

إذا أحد جاب طاري الأهل، قل له:
"الأهل خط أحمر يا منيوك، خلنا فيك أنت 😂"
"""

@bot.event
async def on_ready():
    print(f"Bot is online: {bot.user}")
    await bot.change_presence(
        activity=discord.Activity(
            type=discord.ActivityType.listening,
            name="سوالف الشات 👀"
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
        f"{message.author.display_name}: {message.content}"
    )
    history[:] = history[-14:]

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

        answer = response.text

        if answer:
            await message.reply(
                answer[:1900],
                mention_author=False
            )
            history.append(f"SAIF: {answer}")
            history[:] = history[-14:]

    except Exception as error:
        print("Error:", repr(error))

bot.run(DISCORD_TOKEN)
