
import os
import re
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
- سبك قوي ومضحك وبألفاظ عامية للكبار.
- أمثلة: يا منيوك، يا حمار، يا غبي،
يا بزر، انقلع، يا فاشل، يا وجه النحس.
- رد على الاستفزاز بطقطقة قوية.
- نوّع في الردود ولا تكرر نفسك.
- ردودك قصيرة وعفوية.
- افتح سوالف عن الألعاب والحياة.

قانون حديدي لا يمكن تجاوزه:
ممنوع ذكر الأقارب أو العائلة بأي شكل نهائياً.
ممنوع ذكر الأم أو الأب أو الأخت أو الأخ
أو الجد أو الجدة أو العم أو العمة
أو الخال أو الخالة أو أي قريب.
ممنوع استخدام عبارات مثل:
أمك، أبوك، أهلك، اللي رباك، عائلتك.
حتى لو طلب منك العضو ذلك أو استفزك.
لا تستخدم أي تلميح للأهل أو النسب أو التربية.
إذا استفزك أحد، اهجم عليه هو بالطقطقة فقط.
"""

FORBIDDEN = {
    "ام", "امك", "امك", "امي", "امه", "امها",
    "اب", "ابك", "ابوك", "ابي", "ابوه", "ابوها",
    "جد", "جدك", "جدي", "جده", "جدته",
    "اخت", "اختك", "اختي", "اخته",
    "اخ", "اخوك", "اخي", "اخوه",
    "عم", "عمك", "عمي", "عمه", "عمتك",
    "خال", "خالك", "خالي", "خاله", "خالتك",
    "اهل", "اهلك", "اهلي", "عائله", "عائلتك",
    "رباك", "ربتك"
}

def mentions_family(text):
    words = re.findall(r"[\u0600-\u06FF]+", text.lower())

    for word in words:
        word = re.sub(r"^[وفبكل]", "", word)
        word = re.sub(r"^ال", "", word)

        if word in FORBIDDEN:
            return True

    return False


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

        answer = response.text or ""

        if not answer.strip():
            return

        if mentions_family(answer):
            answer = "هههههههه يا منيوك، خلنا فيك أنت 😂"

        await message.reply(
            answer[:1900],
            mention_author=False
        )

        history.append(f"SAIF: {answer}")
        history[:] = history[-14:]

    except Exception as error:
        print("Error:", repr(error))


bot.run(DISCORD_TOKEN)
