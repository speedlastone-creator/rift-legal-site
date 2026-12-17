
import os
import discord
from discord.ext import commands


VERIFIED_ROLE_ID = int(os.getenv("VERIFIED_ROLE_ID", "0"))
WELCOME_CHANNEL_ID = int(os.getenv("WELCOME_CHANNEL_ID", "0"))


class VerificationView(discord.ui.View):
    def __init__(self):
        super().__init__(timeout=None)

    @discord.ui.button(
        label="Verify Me",
        style=discord.ButtonStyle.success,
        emoji="✅",
        custom_id="rift:verify"
    )
    async def verify_button(
        self,
        interaction: discord.Interaction,
        button: discord.ui.Button
    ):
        if not isinstance(interaction.user, discord.Member):
            await interaction.response.send_message(
                "This server verification is unavailable.",
                ephemeral=True
            )
            return

        if not VERIFIED_ROLE_ID:
            await interaction.response.send_message(
                "Verification is not configured yet. Contact an admin.",
                ephemeral=True
            )
            return

        role = interaction.guild.get_role(VERIFIED_ROLE_ID)

        if role is None:
            await interaction.response.send_message(
                "The verified role could not be found.",
                ephemeral=True
            )
            return

        if role in interaction.user.roles:
            await interaction.response.send_message(
                "You are already verified! ✅",
                ephemeral=True
            )
            return

        try:
            await interaction.user.add_roles(
                role,
                reason="Completed RIFT verification"
            )

            await interaction.response.send_message(
                "You are now verified! Welcome to the server. 🎉",
                ephemeral=True
            )

        except discord.Forbidden:
            await interaction.response.send_message(
                "I cannot assign your role. Please contact an admin.",
                ephemeral=True
            )


async def setup(bot):

    bot.add_view(VerificationView())

    @bot.command(name="verifysetup")
    @commands.has_permissions(administrator=True)
    async def verifysetup(ctx):

        embed = discord.Embed(
            title="🔐 Server Verification",
            description=(
                "Welcome to the server!\n\n"
                "Click the button below to verify yourself "
                "and receive access to the server."
            ),
            color=discord.Color.blue()
        )

        embed.set_footer(text="Powered by RIFT")

        await ctx.send(
            embed=embed,
            view=VerificationView()
        )

    @bot.event
    async def on_member_join(member):

        if WELCOME_CHANNEL_ID:
            channel = member.guild.get_channel(WELCOME_CHANNEL_ID)

            if channel:
                embed = discord.Embed(
                    title="👋 Welcome!",
                    description=(
                        f"Welcome {member.mention} to "
                        f"**{member.guild.name}**!\n\n"
                        "Please verify yourself to get started."
                    ),
                    color=discord.Color.blue()
                )

                await channel.send(embed=embed)
