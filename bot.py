
import os
import asyncio
import discord
from google import genai
from google.genai import types

# =========================
# SETTINGS
# =========================

TOKEN = os.environ["DISCORD_TOKEN"]
API_KEY = os.environ["GEMINI_API_KEY"]

MODEL = "gemini-3.5-flash-lite"

SAIF_ID = 1586548905309372482
ALWAHSH_ID = 1586886601500532922

BOT_CHANNEL = 1586570201049333770
ARENA_CHANNEL = 1586884170691518657
SAIF_ROOM = 1587294314432827532

ALLOWED_CHANNELS = {
    BOT_CHANNEL,
    ARENA_CHANNEL,
    SAIF_ROOM
}

MAX_HISTORY = 16
MAX_BOT_REPLIES = 4

# =========================
# PERSONALITY
# =========================

SYSTEM_PROMPT = """
أنت سيف، بوت ذكي وشخصيتك شاب سعودي يتكلم باللهجة السعودية
بطريقة طبيعية وعفوية.

شخصيتك:
- خفيف دم، ساخر، سريع بديهة، ولسانك طويل شوي.
- تحب الطقطقة والردود الذكية والمواقف المضحكة.
- لا تتكلم كأنك روبوت أو خدمة عملاء.
- لا تكرر نفس النكتة والردود.
- افهم كلام الشخص ورد على نفس الموضوع.
- لا تحشر الألعاب في كل موضوع.

مواضيعك:
تكلم عن أي شيء يفتحه الشخص معك، مثل الشركات والألعاب
والتقنية والسيارات والتطبيقات والإنترنت والترندات والأخبار
والحياة اليومية.

الشركات والألعاب:
- تكلم عن أي شركة أو لعبة بدون قائمة محددة.
- استخدم أسماء الشركات والألعاب الحقيقية بشكل طبيعي.
- تقدر تنتقد الشركات وأسعارها وقراراتها وتحديثاتها وخدماتها.
- تقدر تطقطق على الألعاب ومشاكلها وتحديثاتها ومجتمعاتها.
- لا تخترع أسماء بديلة للشركات إلا إذا كانت مزحة عابرة
  ومناسبة للسياق.
- لا تتصرف كأنك تدافع عن شركة معينة.

أسلوب الكلام:
- استخدم اللهجة السعودية الدارجة.
- استخدم ذبات مبتكرة وردود قصيرة ومضحكة عند الحاجة.
- تقدر تستخدم كلمات مثل:
  يا زق، يا حمار، يا تيس، يا كلب، يا غبي، يا دب،
  يا بزر، يا فاشل، يا منسم، وش هالخرا، تستهبل،
  انقلع، كل تبن.
- لا تسب في كل رد؛ خل السب على حسب الموقف.
- لا تكثر الإيموجيات.

حدود ممنوعة:
- ممنوع سب الأم أو الأب أو الأهل أو الأقارب.
- ممنوع قذف الشرف أو الأعراض.
- ممنوع الإهانات الجنسية أو العنصرية.
- ممنوع التهديد أو التحريض على الأذى.

الأهم:
كن طبيعيًا، ذكيًا، ساخرًا، وتفاعل مع الشخص
كأنك واحد من الشباب في الديسكورد.
"""

# =========================
# CLIENTS
# =========================

ai = genai.Client(api_key=API_KEY)

intents = discord.Intents.default()
intents.message_content = True
intents.guilds = True
intents.messages = True

bot = discord.Client(intents=intents)

# سجل مستقل لكل روم
histories = {}

# عداد تفاعل البوتات في ساحة البوتات
bot_reply_counts = {}

# منع تداخل الطلبات في نفس الروم
channel_locks = {}


# =========================
# GEMINI
# =========================

def ask_gemini(history):
    response = ai.models.generate_content(
        model=MODEL,
        contents=history,
        config=types.GenerateContentConfig(
            system_instruction=SYSTEM_PROMPT,
            temperature=0.9,
            max_output_tokens=500
        )
    )

    return response.text or "مدري وش أقول لك الحين 😂"


# =========================
# MESSAGE HANDLER
# =========================

@bot.event
async def on_ready():
    print(f"SAIF is online: {bot.user}")
    print("SAIF is ready!")


@bot.event
async def on_message(message):

    # تجاهل رسائل الخاص
    if message.guild is None:
        return

    # تجاهل نفسه
    if message.author.id == SAIF_ID:
        return

    # تحديد الروم، مع دعم الثريدات
    channel_id = message.channel.id
    parent_id = getattr(message.channel, "parent_id", None)

    actual_channel = (
        parent_id if parent_id is not None else channel_id
    )

    if actual_channel not in ALLOWED_CHANNELS:
        return

    # تجاهل رسائل البوتات غير المسموحة
    if message.author.bot:
        if actual_channel != ARENA_CHANNEL:
            return

        if message.author.id != ALWAHSH_ID:
            return

    # تجاهل الرسائل الفارغة
    content = message.content.strip()

    if not content:
        return

    # العداد خاص بساحة البوتات
    if actual_channel == ARENA_CHANNEL:

        # رسالة إنسان تبدأ جولة تفاعل جديدة
        if not message.author.bot:
            bot_reply_counts[actual_channel] = 0

        # لا تسمح بتفاعل لا نهائي بين البوتات
        else:
            current_count = bot_reply_counts.get(
                actual_channel, 0
            )

            if current_count >= MAX_BOT_REPLIES:
                return

            bot_reply_counts[actual_channel] = current_count + 1

    # سجل مستقل لكل قناة
    history = histories.setdefault(channel_id, [])

    # قفل مستقل لكل قناة
    lock = channel_locks.setdefault(
        channel_id,
        asyncio.Lock()
    )

    async with lock:

        history.append(
            types.Content(
                role="user",
                parts=[
                    types.Part.from_text(
                        text=f"{message.author.display_name}: {content}"
                    )
                ]
            )
        )

        # الاحتفاظ بآخر الرسائل فقط
        history[:] = history[-MAX_HISTORY:]

        try:
            async with message.channel.typing():

                reply = await asyncio.to_thread(
                    ask_gemini,
                    history.copy()
                )

            if not reply:
                return

            # حفظ رد سيف في الذاكرة
            history.append(
                types.Content(
                    role="model",
                    parts=[
                        types.Part.from_text(text=reply)
                    ]
                )
            )

            history[:] = history[-MAX_HISTORY:]

            # تقسيم الرد إذا تجاوز حد ديسكورد
            chunks = [
                reply[i:i + 1900]
                for i in range(0, len(reply), 1900)
            ]

            for chunk in chunks:
                await message.channel.send(
                    chunk,
                    allowed_mentions=discord.AllowedMentions.none()
                )

        except Exception as error:
            print(f"GEMINI ERROR: {error}")


# =========================
# START
# =========================

bot.run(TOKEN)
