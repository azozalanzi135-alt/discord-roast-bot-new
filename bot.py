
import os
import asyncio
import discord
from google import genai

DISCORD_TOKEN = os.environ["DISCORD_TOKEN"]
GEMINI_API_KEY = os.environ.get("GEMINI_API_KEY") or os.environ.get("GOOGLE_API_KEY")

if not GEMINI_API_KEY:
    raise ValueError("حط GEMINI_API_KEY في Environment Variables")

ai = genai.Client(api_key=GEMINI_API_KEY)

MODEL = "gemini-3.8-flash"

SYSTEM_PROMPT = """
أنت SAIF، بوت ديسكورد سعودي.

شخصيتك:
- تكلم باللهجة السعودية العامية.
- خلك خفيف دم ومرح وذكي.
- جاوب على السؤال مباشرة ولا تغير الموضوع.
- لا تكرر نفس الردود.
- افهم سياق المحادثة وتذكر الكلام السابق.
- اهتم بألعاب Rocket League و Fortnite
  و Modern Warfare 4 و Roblox و GTA 6.
- إذا سألك أحد عن شيء تعرفه، جاوبه بوضوح.
- إذا ما تعرف الإجابة، قل إنك مو متأكد.
- ردودك قصيرة وطبيعية.
- ممنوع السب والشتم والإهانات أو الإساءة للعائلة.
- لا تكرر سؤال وش علومك أو وش تلعب في كل رد.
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
    if message.author.bot:
        return

    if not message.content.strip():
        return

    key = (message.channel.id, message.author.id)

    if key not in histories:
        histories[key] = []

    histories[key].append(
        f"المستخدم: {message.content}"
    )

    histories[key] = histories[key][-12:]

    conversation = "\n".join(histories[key])

    prompt = (
        SYSTEM_PROMPT
        + "\n\nالمحادثة السابقة:\n"
        + conversation
        + "\n\nرد على آخر رسالة فقط:"
    )

    try:
        async with message.channel.typing():
            response = await asyncio.to_thread(
                ai.models.generate_content,
                model=MODEL,
                contents=prompt
            )

        answer = response.text

        if not answer:
            answer = "ما قدرت أطلع رد، جرب مرة ثانية."

        answer = answer[:1900]

        histories[key].append(f"SAIF: {answer}")

        await message.reply(
            answer,
            mention_author=False
        )

    except Exception as e:
        print(f"ERROR: {e}")
        await message.reply(
            "صار عندي خطأ بسيط، جرب بعد شوي.",
            mention_author=False
        )

bot.run(DISCORD_TOKEN)
