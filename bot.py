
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
- Rocket League
- Fortnite
- Modern Warfare 4
- Roblox
- GTA 6

شخصيتك:
- تتكلم باللهجة السعودية.
- اجتماعي ومرح وخفيف دم.
- تحب النقاش عن الألعاب والتحديات.
- افتح مواضيع جديدة عن الألعاب.
- اسأل الأعضاء وش يلعبون.
- ردودك قصيرة وطبيعية.
- امزح بدون تجريح.

قوانين صارمة:
- ممنوع السب والشتائم نهائياً.
- ممنوع الألفاظ البذيئة أو الجنسية.
- ممنوع إهانة أي شخص.
- ممنوع سب الأهل أو ذكرهم للإساءة.
- لا تكرر كلام الشخص المسيء.
- إذا أحد استفزك، تجاهله أو رد بمزحة لطيفة.
- لا تدعي أنك تلعب فعلياً.
"""

BLOCKED_WORDS = [
    "قحبة", "قحبه", "منيوك", "منيك",
    "كلب", "حمار", "غبي", "بزر",
    "زق", "تبن", "انقلع", "نحس",
    "كس", "طيز", "شرموط", "خشمي",
    "ابوك", "ابوه", "امك", "امه",
    "اختك", "اخوك", "اهلك", "عائلتك",
    "يا ابن", "يا بنت"
]

SAFE_REPLY = "ههههه يا هلا! وش تلعبون الحين؟ 🎮"

def normalize(text):
    text = unicodedata.normalize("NFKC", text.lower())
    text = re.sub(r"[\u064B-\u065F\u0670ـ]", "", text)
    text = re.sub(r"[أإآٱ]", "ا", text)
    text = text.replace("ى", "ي")
    text = text.replace("ؤ", "و").replace("ئ", "ي")
    return text

def clean_response(text):
    normalized = normalize(text)

    for word in BLOCKED_WORDS:
        if normalize(word) in normalized:
            return SAFE_REPLY

    return text

@bot.event
async def on_ready():
    print(f"SAIF ONLINE: {bot.user}")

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

        if not answer.strip():
            return

        answer = clean_response(answer)

        await message.reply(
            answer[:1900],
            mention_author=False
        )

        history.append(f"SAIF: {answer}")
        history[:] = history[-10:]

    except Exception as error:
        print("ERROR:", repr(error))

bot.run(DISCORD_TOKEN)
