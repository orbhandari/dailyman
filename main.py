import dailyman
import discord
from dotenv import load_dotenv
import os

load_dotenv()

BOT_TOKEN = os.getenv("BOT_TOKEN")
assert BOT_TOKEN

intents = discord.Intents.default()
intents.message_content = True

client = dailyman.DailymanClient(intents=intents)

client.run(BOT_TOKEN)
