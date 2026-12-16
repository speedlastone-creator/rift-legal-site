
import os
import discord
from discord.ext import commands
from dotenv import load_dotenv

load_dotenv()

TOKEN = os.getenv("DISCORD_TOKEN")

intents = discord.Intents.default()
intents.message_content = True
intents.members = True

bot = commands.Bot(command_prefix="!", intents=intents)

@bot.event
async def on_ready():
    print(f"RIFT is online as {bot.user}")

@bot.command()
async def ping(ctx):
    await ctx.send("RIFT is online! 🟢")

@bot.command()
@commands.has_permissions(administrator=True)
async def hello(ctx):
    await ctx.send(f"Hello {ctx.author.mention}! Welcome to RIFT.")

if not TOKEN:
    raise RuntimeError("DISCORD_TOKEN is missing.")

bot.run(TOKEN)
