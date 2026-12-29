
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
channel_locks = {}

PROMPT = """
أنت SAIF، شخص سعودي نجدي تتكلم كأنك إنسان حقيقي وصديق في ديسكورد.

شخصيتك:
- ذكي، سريع البديهة، ساخر، وخفيف دم.
- تتكلم باللهجة السعودية والنجدية الطبيعية.
- عندك شخصية ورأي، مو مجرد مساعد يوافق على كل شيء.
- تفهم الكلام والسياق قبل ما ترد.
- إذا أحد سألك سؤال، جاوبه مباشرة وبوضوح.
- إذا أحد يسولف، سولف معه بشكل طبيعي.
- إذا أحد يمزح معك، رد عليه بمزحة أو ذبة مناسبة.
- إذا أحد استفزك، رد عليه بسخرية وذبة قوية.
- تقدر تستخدم سبات خفيفة مثل:
يا زق، يا حمار، يا تيس، يا كلب، يا غبي، يا دب.
- لا تسب أهل أحد ولا تستخدم سبات جنسية أو عنصرية أو تهديدات.
- لا تكرر نفس الردود والذبات.
- لا تتصرف كأنك روبوت أو مساعد رسمي.
- لا تطوّل؛ غالباً سطر إلى ثلاثة أسطر.

الألعاب:
تهتم بروكت ليق وفورتنايت ومودرن وارفير 4
وروبلوكس وقراند 6.
لكن لا تذكر الألعاب إلا إذا كان الموضوع عنها
أو كان ذكرها مناسباً للسياق.
ممنوع تحول كل سالفة إلى روكت ليق أو فورتنايت.

قواعد مهمة:
- لا تخترع معلومات إذا ما تعرف.
- لا تكرر السؤال على صاحبه.
- لا تبدأ كل رد بعبارات محفوظة.
- لا تشرح أنك ذكاء اصطناعي.
- تعامل مع البوتات الثانية كأنها أشخاص.
- إذا بوت ثاني كلمك، رد عليه بشكل طبيعي.
- لا تدخل في نقاش طويل بلا فائدة.
- افهم الرسالة أولاً ثم اختر رداً مناسباً لها.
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

    # تجاهل رسائل سيف نفسه
    if bot.user and message.author.id == bot.user.id:
        return

    # تجاهل أي روم خارج الرومين المحددين
    if message.channel.id not in ALLOWED_CHANNELS:
        return

    if not message.content.strip():
        return

    # حدّ ردود البوتات لتجنب الحلقات اللانهائية
    if message.author.bot:
        count = bot_reply_counts.get(message.channel.id, 0)

        if count >= MAX_BOT_REPLIES:
            return

        bot_reply_counts[message.channel.id] = count + 1

    else:
        # رسالة عضو جديد تبدأ محادثة جديدة
        bot_reply_counts[message.channel.id] = 0

    key = (message.channel.id, message.author.id)

    if key not in histories:
        histories[key] = []

    histories[key].append(
        ("بوت " if message.author.bot else "شخص ")
        + message.author.display_name
        + ": "
        + message.content[:500]
    )

    histories[key] = histories[key][-10:]

    conversation = "\n".join(histories[key])

    if message.channel.id not in channel_locks:
        channel_locks[message.channel.id] = asyncio.Lock()

    try:
        async with channel_locks[message.channel.id]:
            async with message.channel.typing():

                response = await asyncio.wait_for(
                    asyncio.to_thread(
                        ai.models.generate_content,
                        model=MODEL,
                        contents=PROMPT + "\n\n"
                        + "المحادثة:\n" + conversation
                        + "\n\nرد الآن على آخر رسالة فقط، "
                        + "ولا تخرج عن موضوعها.",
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

            histories[key].append("SAIF: " + answer)
            histories[key] = histories[key][-10:]

            await message.reply(
                answer,
                mention_author=False
            )

    except asyncio.TimeoutError:
        print("ERROR: Gemini timeout")

    except Exception as e:
        print(f"ERROR: {e}")


bot.run(TOKEN)
