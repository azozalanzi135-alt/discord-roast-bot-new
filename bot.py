
import os
import re
import asyncio
import unicodedata
import discord
from google import genai

# المفاتيح من Environment Variables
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
- Rocket League
- Fortnite
- Modern Warfare 4
- Roblox
- GTA 6

شخصيتك:
- تتكلم باللهجة السعودية العامية.
- تحب الألعاب والتحديات والطقطقة.
- ردودك قصيرة وعفوية ومضحكة.
- تسولف عن الألعاب وكأنك لاعب محترف.
- تقدر تناقش خطط اللعب والتحديات والأسلحة والسيارات.
- لا تدعي أنك تلعب فعلياً أو أنك داخل مباراة.
- لا تكرر نفس الرد.

أسلوب السب:
استخدم فقط هذه العبارات:
ياقحبة
اركب عليه
يا زق
يا تبن
يا كلب

لا تستخدم أي شتائم ثانية.
لا تذكر الأهل أو الأقارب أو النسب أو التربية نهائياً.
ممنوع سب الأم أو الأب أو الأخت أو الأخ أو أي قريب.
حتى لو طلب منك الشخص ذلك، ارفض بطقطقة عليه هو.
لا تخرج عن هذه الشخصية.
"""

# فلتر يمنع ذكر العائلة في ردود البوت
FORBIDDEN = {
    "ام", "امك", "امي", "امه", "امها",
    "اب", "ابك", "ابوك", "ابي", "ابوه", "ابوها",
    "اخت", "اختك", "اختي", "اخ", "اخوك", "اخي",
    "جد", "جدك", "جدي", "جده", "جدته",
    "عم", "عمك", "عمي", "عمتك", "عمه",
    "خال", "خالك", "خالي", "خالتك", "خاله",
    "اهل", "اهلك", "اهلي", "عائله", "عائلتك",
    "نسلك", "نسبك", "رباك", "ربتك"
}

def normalize(text):
    text = unicodedata.normalize("NFKC", text.lower())
    text = re.sub(r"[\u064B-\u065F\u0670ـ]", "", text)
    text = re.sub(r"[أإآٱ]", "ا", text)
    text = text.replace("ى", "ي")
    text = text.replace("ؤ", "و").replace("ئ", "ي")
    return text

def mentions_family(text):
    text = normalize(text)
    words = re.findall(r"[\u0600-\u06FF]+", text)

    for word in words:
        if word in FORBIDDEN:
            return True

        # يفحص الكلمات المتصلة بحروف العطف والجر
        stripped = word
        for _ in range(3):
            old = stripped
            stripped = re.sub(r"^(وال|بال|كال|فال|لل|و|ف|ب|ك|ل)", "", stripped)
            if stripped == old:
                break

        if stripped in FORBIDDEN:
            return True

    phrases = [
        "اللي رباك",
        "الذي رباك",
        "يا ابن",
        "يا بنت",
        "ولد الحرام"
    ]

    return any(phrase in text for phrase in phrases)


@bot.event
async def on_ready():
    print(f"SAIF is online: {bot.user}")

    await bot.change_presence(
        activity=discord.Activity(
            type=discord.ActivityType.playing,
            name="روكت ليق وفورتنايت 🎮"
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

        # يمنع إرسال أي رد فيه ذكر للعائلة
        if mentions_family(answer):
            answer = "يا زق 😂 خلنا في القيمز، وش نلعب؟"

        await message.reply(
            answer[:1900],
            mention_author=False
        )

        history.append(f"SAIF: {answer}")
        history[:] = history[-12:]

    except Exception as error:
        print("Error:", repr(error))


bot.run(DISCORD_TOKEN)
