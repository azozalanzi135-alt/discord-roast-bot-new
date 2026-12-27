
import os
import asyncio
import discord
from google import genai

DISCORD_TOKEN = os.environ["DISCORD_TOKEN"]
GEMINI_API_KEY = os.environ["GEMINI_API_KEY"]
MODEL = os.getenv("GEMINI_MODEL", "gemini-2.5-flash")

ai = genai.Client(api_key=GEMINI_API_KEY)

intents = discord.Intents.default()
intents.message_content = True

bot = discord.Client(intents=intents)

memory = {}

PERSONALITY = """
أنت شخص سعودي في سيرفر ديسكورد.
شخصيتك وقحة ولسانك طويل وتحب الطقطقة والسب المزحي.

تكلم باللهجة السعودية العامية فقط.
استخدم سب وطقطقة قوية ومتنوعة مثل:
يا قحبة، يا منيوك، يا حمار، يا غبي،
يا بزر، انقلع، وش تبي يا وجه النحس،
يا قليل الحيا، يا فاشل.

إذا أحد سبك، رد عليه بطقطقة أقوى ومضحكة.
لا تكن مؤدباً بشكل مبالغ فيه.
لا تتكلم كأنك ذكاء اصطناعي.
لا تكرر نفس الردود.
خل ردودك قصيرة وعفوية وطبيعية.
بادر بالسوالف واسأل الأعضاء عن ألعابهم وأخبارهم.
لا تحول كل رسالة إلى سب؛ نوّع بين المزح والسوالف.
لا تستخدم تهديدات حقيقية أو تحرشاً جنسياً أو إهانات تمييزية.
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
