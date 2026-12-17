
import os
import discord
from discord.ext import commands
from dotenv import load_dotenv

from backend.verification import setup as setup_verification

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
    await ctx.send(
        f"Hello {ctx.author.mention}! Welcome to RIFT."
    )


async def main():
    if not TOKEN:
        raise RuntimeError("DISCORD_TOKEN is missing.")

    async with bot:
        await setup_verification(bot)
        await bot.start(TOKEN)


if __name__ == "__main__":
    import asyncio
    asyncio.run(main())

