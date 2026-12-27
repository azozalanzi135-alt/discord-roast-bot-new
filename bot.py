
import os
import re
import asyncio
import unicodedata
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

ألعابك:
Rocket League, Fortnite, Modern Warfare 4, Roblox, GTA 6.

تكلم باللهجة السعودية العامية.
كن مرحاً واجتماعياً وخفيف دم.
اسأل عن الألعاب والتحديات والمباريات.
ردودك قصيرة وعفوية.
لا تدعي أنك تلعب فعلياً.

قواعد إلزامية:
لا تستخدم السب أو الشتائم أو الإهانات أبداً.
لا تستخدم ألفاظاً بذيئة أو جنسية.
لا تذكر الأهل أو الأقارب للإساءة.
لا تهدد أحداً ولا تحقره.
إذا استفزك أحد، رد بمزحة لطيفة.
"""

# كلمات ممنوع ظهورها في رد البوت
BLOCKED = [
    "ياقحبه", "قحبه", "منيوك", "منيك",
    "المنيوك", "ياكلب", "كلب", "ياحمار",
    "حمار", "غبي", "بزر", "يا بزر",
    "يا زق", "زق", "يا تبن", "تبن",
    "انقلع", "وجه النحس", "يا نحس",
    "خشمي", "كس", "طيز", "شرموط",
    "ابوك", "أبوك", "امك", "أمك",
    "اختك", "أختك", "اخوك", "أخوك",
    "اهلك", "أهلك", "يا ابن"
]

def normalize(text):
    text = unicodedata.normalize("NFKC", text.lower())
    text = re.sub(r"[\u064B-\u065F\u0670ـ]", "", text)
    text = re.sub(r"[أإآٱ]", "ا", text)
    text = text.replace("ى", "ي")
    text = text.replace("ؤ", "و").replace("ئ", "ي")
    return text

def is_clean(text):
    normalized = normalize(text)

    # فحص العبارات المحظورة
    for phrase in BLOCKED:
        if normalize(phrase) in normalized:
            return False

    return True

SAFE_REPLY = "ههههه يا هلا! وش اللعبة اللي تلعبونها الحين؟ 🎮"

@bot.event
async def on_ready():
    print(f"SAIF is online: {bot.user}")

    await bot.change_presence(
        activity=discord.Activity(
            type=discord.ActivityType.playing,
            name="Rocket League 🎮"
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
        f"{message.author.display_name}: {message.content[:400]}"
    )
    history[:] = history[-10:]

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

        if not answer.strip() or not is_clean(answer):
            answer = SAFE_REPLY

        await message.reply(
            answer[:1900],
            mention_author=False
        )

        history.append(f"SAIF: {answer}")
        history[:] = history[-10:]

    except Exception as error:
        print("Error:", repr(error))

bot.run(DISCORD_TOKEN)
