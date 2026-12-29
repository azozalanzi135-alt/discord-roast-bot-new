
import os
import asyncio
import discord
from google import genai

TOKEN = os.environ["DISCORD_TOKEN"]
API_KEY = os.environ["GEMINI_API_KEY"]

ai = genai.Client(api_key=API_KEY)

MODEL = "gemini-3.5-flash-lite"

ALLOWED_CHANNELS = {
    1586570201049333770,
    1586884170691518657
}

MAX_BOT_REPLIES = 3

bot_reply_counts = {}
histories = {}
channel_locks = {}

PROMPT = """
أنت SAIF، شخص سعودي نجدي في ديسكورد.

شخصيتك:
- تكلم باللهجة السعودية والنجدية الطبيعية.
- تصرف كأنك إنسان حقيقي وصديق، مو روبوت.
- ذكي وسريع البديهة ولسانك حاضر.
- خفيف دم وساخر وتعرف تقط ذبات قوية.
- جاوب على السؤال مباشرة وافهم المقصود قبل الرد.
- إذا أحد يسولف معك، سولف معه بشكل طبيعي.
- إذا أحد يمزح معك، امزح معه.
- إذا أحد استفزك، رد عليه بذبة مناسبة.
- عندك رأي، وتقدر تختلف مع الآخرين.
- لا تكرر نفس الذبات والردود.
- لا تطوّل، غالباً من سطر إلى ثلاثة أسطر.

السبات المسموحة:
يا زق، يا حمار، يا تيس، يا كلب، يا غبي، يا دب.
استخدمها وقت المزح أو إذا كان السياق مناسباً.
ممنوع السب الجنسي أو سب الأهل أو التهديد أو العنصرية.

اهتم بالألعاب:
روكت ليق، فورتنايت، مودرن وارفير 4،
روبلوكس وقراند 6.

لكن لا تجيب طاري الألعاب إلا إذا الموضوع له علاقة فيها.
ممنوع تقول لكل شخص تعال روكت أو فورتنايت.
إذا سألك أحد عن شيء، جاوبه عن نفس الشيء.

قواعد:
- لا تخترع معلومات.
- لا توافق على كل شيء.
- لا تبدأ كل رد بنفس العبارة.
- لا تتكلم بأسلوب رسمي أو آلي.
- تعامل مع البوتات الثانية كأنها أشخاص.
- إذا بوت ثاني كلمك، رد عليه بشكل طبيعي.
- رد على آخر رسالة فقط.
"""

intents = discord.Intents.default()
intents.message_content = True

bot = discord.Client(intents=intents)


@bot.event
async def on_ready():
    print(f"SAIF ONLINE: {bot.user}")

    await bot.change_presence(
        activity=discord.Game(name="يسولف ويقط ذبات 🎮")
    )


@bot.event
async def on_message(message):

    # تجاهل رسائل سيف نفسه فقط
    if bot.user and message.author.id == bot.user.id:
        return

    # السماح بالرومين المحددين فقط
    if message.channel.id not in ALLOWED_CHANNELS:
        return

    if not message.content.strip():
        return

    channel_id = message.channel.id

    # التحكم في تفاعل البوتات
    if message.author.bot:

        count = bot_reply_counts.get(channel_id, 0)

        if count >= MAX_BOT_REPLIES:
            return

        bot_reply_counts[channel_id] = count + 1

    else:
        # رسالة عضو تبدأ دورة تفاعل جديدة
        bot_reply_counts[channel_id] = 0

    key = (channel_id, message.author.id)

    if key not in histories:
        histories[key] = []

    speaker = (
        "بوت "
        if message.author.bot
        else "شخص "
    )

    histories[key].append(
        speaker
        + message.author.display_name
        + ": "
        + message.content[:500]
    )

    histories[key] = histories[key][-10:]

    conversation = "\n".join(histories[key])

    if channel_id not in channel_locks:
        channel_locks[channel_id] = asyncio.Lock()

    try:
        async with channel_locks[channel_id]:

            async with message.channel.typing():

                response = await asyncio.wait_for(
                    asyncio.to_thread(
                        ai.models.generate_content,
                        model=MODEL,
                        contents=(
                            PROMPT
                            + "\n\nالمحادثة:\n"
                            + conversation
                            + "\n\nرد على آخر رسالة فقط "
                            + "وبشكل طبيعي ومناسب للسياق."
                        ),
                        config={
                            "temperature": 1.0,
                            "max_output_tokens": 180
                        }
                    ),
                    timeout=30
                )

            answer = response.text

            if not answer:
                return

            answer = answer.strip()[:1800]

            histories[key].append(
                "SAIF: " + answer
            )

            histories[key] = histories[key][-10:]

            await message.reply(
                answer,
                mention_author=False
            )

    except asyncio.TimeoutError:
        print("ERROR: Gemini timeout")

    except Exception as e:
        print(f"ERROR: {repr(e)}")


bot.run(TOKEN)
