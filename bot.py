
import os
import random
import discord

DISCORD_TOKEN = os.environ["DISCORD_TOKEN"]

intents = discord.Intents.default()
intents.message_content = True

bot = discord.Client(intents=intents)

REPLIES = [
    "هلا والله! وش علومك؟ 🎮",
    "وش تلعب الحين؟ روكت ليق ولا فورتنايت؟",
    "ياخي ودي نلعب قراند اليوم 😂",
    "مين فيكم محترف روكت ليق؟",
    "وش رايكم نسوي تحدي فورتنايت؟",
    "مودرن وارفير 4 لها جو خاص 🔥",
    "روبلوكس فيها ألعاب غريبة بشكل 😂",
    "وش آخر لعبة جربتوها؟",
    "أنا معكم، وش السالفة؟",
    "يلا عطونا علوم القيمز 🎮",
    "مين فاز آخر مباراة؟",
    "وش أفضل لعبة عندكم حالياً؟"
]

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

    answer = random.choice(REPLIES)

    await message.reply(
        answer,
        mention_author=False
    )

bot.run(DISCORD_TOKEN)
