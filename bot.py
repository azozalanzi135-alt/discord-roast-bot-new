
import os
import asyncio
import discord
from google import genai

TOKEN = os.environ["DISCORD_TOKEN"]
API_KEY = os.environ["GEMINI_API_KEY"]

ai = genai.Client(api_key=API_KEY)

MODEL = "gemini-3.5-flash-lite"

PROMPT = """
أنت SAIF، بوت ديسكورد سعودي.
تكلم باللهجة السعودية العامية.
كن مرحاً وخفيف دم.
جاوب على السؤال مباشرة ولا تكرر كلامك.
تذكر سياق المحادثة.
اهتم بروكت ليق وفورتنايت ومودرن وارفير 4
وروبلوكس وقراند 6.
لا تخترع معلومات إذا ما تعرف.
ممنوع السب والشتم والإهانات.
اجعل ردودك قصيرة، بحد أقصى 3 جمل.
"""

intents = discord.Intents.default()
intents.message_content = True
bot = discord.Client(intents=intents)

histories = {}

@bot.event
async def on_ready():
    print(f"SAIF ONLINE: {bot.user}")
    await bot.change_presence(
        activity=discord.Game(name="Gaming 🎮")
    )

@bot.event
async def on_message(message):
    if message.author.bot or not message.content.strip():
        return

    key = (message.channel.id, message.author.id)

    if key not in histories:
        histories[key] = []

    histories[key].append("المستخدم: " + message.content)
    histories[key] = histories[key][-8:]

    conversation = "\n".join(histories[key])

    try:
        async with message.channel.typing():
            response = await asyncio.wait_for(
                asyncio.to_thread(
                    ai.models.generate_content,
                    model=MODEL,
                    contents=PROMPT + "\n\n" + conversation,
                    config={
                        "temperature": 0.7,
                        "max_output_tokens": 180
                    }
                ),
                timeout=20
            )

        answer = response.text

        if not answer:
            answer = "ما قدرت أجهز لك رد، جرب مرة ثانية."

        answer = answer[:1800]
        histories[key].append("SAIF: " + answer)

        await message.reply(answer, mention_author=False)

    except asyncio.TimeoutError:
        await message.reply(
            "تأخرت شوي بالرد 😂 جرب تسألني مرة ثانية.",
            mention_author=False
        )

    except Exception as e:
        print(f"ERROR: {e}")
        await message.reply(
            "واجهت مشكلة مؤقتة، حاول بعد شوي.",
            mention_author=False
        )

bot.run(TOKEN)
