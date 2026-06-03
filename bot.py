import discord
from discord.ext import commands
from discord import app_commands
import asyncio
import json
import random

intents = discord.Intents.all()

bot = commands.Bot(
    command_prefix="/",
    intents=intents
)

# ---------------- CONFIG ---------------- #

ticket_claims = {}
blacklisted = []
saved_embeds = {}

# ---------------- EVENTS ---------------- #

@bot.event
async def on_ready():
    print(f"{bot.user} is online.")
    try:
        synced = await bot.tree.sync()
        print(f"Synced {len(synced)} commands")
    except Exception as e:
        print(e)

# ---------------- AUTOMATION ---------------- #

@bot.tree.command(name="send-embed")
async def send_embed(interaction: discord.Interaction, title: str, description: str):
    embed = discord.Embed(
        title=title,
        description=description,
        color=0x2F6BFF
    )
    await interaction.channel.send(embed=embed)
    await interaction.response.send_message("✅ Embed sent.", ephemeral=True)

@bot.tree.command(name="create-embed")
async def create_embed(interaction: discord.Interaction, title: str, description: str):
    embed = discord.Embed(
        title=title,
        description=description,
        color=0x2F6BFF
    )
    await interaction.response.send_message(embed=embed)

@bot.tree.command(name="save-embed")
async def save_embed(interaction: discord.Interaction, name: str, title: str, description: str):
    saved_embeds[name] = {
        "title": title,
        "description": description
    }
    await interaction.response.send_message(f"✅ Saved embed `{name}`")

@bot.tree.command(name="list-embeds")
async def list_embeds(interaction: discord.Interaction):
    if not saved_embeds:
        return await interaction.response.send_message("No embeds saved.")
    
    text = "\n".join(saved_embeds.keys())
    await interaction.response.send_message(f"```{text}```")

# ---------------- TICKETS ---------------- #

@bot.tree.command(name="panel")
async def panel(interaction: discord.Interaction):

    embed = discord.Embed(
        title="🎫 Support Panel",
        description="Click below to create a ticket.",
        color=0x2F6BFF
    )

    await interaction.response.send_message(embed=embed)

@bot.tree.command(name="claim")
async def claim(interaction: discord.Interaction):

    ticket_claims[interaction.channel.id] = interaction.user.id

    await interaction.response.send_message(
        f"✅ Ticket claimed by {interaction.user.mention}"
    )

@bot.tree.command(name="unclaim")
async def unclaim(interaction: discord.Interaction):

    ticket_claims.pop(interaction.channel.id, None)

    await interaction.response.send_message("✅ Ticket unclaimed.")

@bot.tree.command(name="rename")
async def rename(interaction: discord.Interaction, name: str):

    await interaction.channel.edit(name=name)

    await interaction.response.send_message(
        f"✅ Renamed to `{name}`"
    )

@bot.tree.command(name="ticketlookup")
async def ticketlookup(interaction: discord.Interaction):

    owner = ticket_claims.get(interaction.channel.id)

    if not owner:
        return await interaction.response.send_message(
            "❌ No ticket owner."
        )

    user = await bot.fetch_user(owner)

    await interaction.response.send_message(
        f"🎫 Claimed by {user}"
    )

# ---------------- MODERATION ---------------- #

@bot.tree.command(name="lock")
async def lock(interaction: discord.Interaction):

    overwrite = interaction.channel.overwrites_for(
        interaction.guild.default_role
    )

    overwrite.send_messages = False

    await interaction.channel.set_permissions(
        interaction.guild.default_role,
        overwrite=overwrite
    )

    await interaction.response.send_message("🔒 Channel locked.")

@bot.tree.command(name="unlock")
async def unlock(interaction: discord.Interaction):

    overwrite = interaction.channel.overwrites_for(
        interaction.guild.default_role
    )

    overwrite.send_messages = True

    await interaction.channel.set_permissions(
        interaction.guild.default_role,
        overwrite=overwrite
    )

    await interaction.response.send_message("🔓 Channel unlocked.")

@bot.tree.command(name="purge")
async def purge(interaction: discord.Interaction, amount: int):

    await interaction.channel.purge(limit=amount)

    await interaction.response.send_message(
        f"🗑 Deleted {amount} messages.",
        ephemeral=True
    )

@bot.tree.command(name="kick")
async def kick(interaction: discord.Interaction, member: discord.Member):

    await member.kick()

    await interaction.response.send_message(
        f"👢 Kicked {member}"
    )

@bot.tree.command(name="ban")
async def ban(interaction: discord.Interaction, member: discord.Member):

    await member.ban()

    await interaction.response.send_message(
        f"🔨 Banned {member}"
    )

@bot.tree.command(name="mute")
async def mute(interaction: discord.Interaction, member: discord.Member):

    await member.timeout(
        discord.utils.utcnow() + discord.timedelta(minutes=10)
    )

    await interaction.response.send_message(
        f"🔇 Muted {member}"
    )

# ---------------- ROLES ---------------- #

@bot.tree.command(name="addrole")
async def addrole(interaction: discord.Interaction, member: discord.Member, role: discord.Role):

    await member.add_roles(role)

    await interaction.response.send_message(
        f"✅ Added {role.name} to {member}"
    )

@bot.tree.command(name="removestaff")
async def removestaff(interaction: discord.Interaction, member: discord.Member, role: discord.Role):

    await member.remove_roles(role)

    await interaction.response.send_message(
        f"✅ Removed {role.name}"
    )

# ---------------- BLACKLIST ---------------- #

@bot.tree.command(name="blacklist")
async def blacklist(interaction: discord.Interaction, member: discord.Member):

    blacklisted.append(member.id)

    await interaction.response.send_message(
        f"🚫 Blacklisted {member}"
    )

@bot.tree.command(name="unblacklist")
async def unblacklist(interaction: discord.Interaction, member: discord.Member):

    if member.id in blacklisted:
        blacklisted.remove(member.id)

    await interaction.response.send_message(
        f"✅ Removed blacklist from {member}"
    )

# ---------------- GIVEAWAYS ---------------- #

giveaways = {}

@bot.tree.command(name="giveaway_start")
async def giveaway_start(
    interaction: discord.Interaction,
    prize: str
):

    msg = await interaction.channel.send(
        f"🎉 GIVEAWAY 🎉\nPrize: **{prize}**\nReact with 🎉"
    )

    await msg.add_reaction("🎉")

    giveaways[msg.id] = prize

    await interaction.response.send_message(
        "✅ Giveaway started.",
        ephemeral=True
    )

@bot.tree.command(name="giveaway_end")
async def giveaway_end(interaction: discord.Interaction, message_id: str):

    try:
        msg = await interaction.channel.fetch_message(int(message_id))

        users = []

        for reaction in msg.reactions:
            if reaction.emoji == "🎉":
                async for user in reaction.users():
                    if not user.bot:
                        users.append(user)

        if not users:
            return await interaction.response.send_message(
                "❌ No entries."
            )

        winner = random.choice(users)

        await interaction.response.send_message(
            f"🏆 Winner: {winner.mention}"
        )

    except:
        await interaction.response.send_message(
            "❌ Invalid giveaway."
        )

# ---------------- UTILITY ---------------- #

@bot.tree.command(name="stats")
async def stats(interaction: discord.Interaction):

    embed = discord.Embed(
        title="📊 Bot Stats",
        color=0x2F6BFF
    )

    embed.add_field(
        name="Servers",
        value=len(bot.guilds)
    )

    embed.add_field(
        name="Users",
        value=len(bot.users)
    )

    await interaction.response.send_message(embed=embed)

@bot.tree.command(name="calc")
async def calc(interaction: discord.Interaction, equation: str):

    try:
        result = eval(equation)

        await interaction.response.send_message(
            f"🧮 Result: `{result}`"
        )

    except:
        await interaction.response.send_message(
            "❌ Invalid equation."
        )

@bot.tree.command(name="leaderboard")
async def leaderboard(interaction: discord.Interaction):

    members = sorted(
        interaction.guild.members,
        key=lambda m: m.joined_at.timestamp() if m.joined_at else 0
    )

    text = ""

    for i, m in enumerate(members[:10], start=1):
        text += f"{i}. {m.name}\n"

    embed = discord.Embed(
        title="🏆 Leaderboard",
        description=text,
        color=0x2F6BFF
    )

    await interaction.response.send_message(embed=embed)

# ---------------- WELCOME ---------------- #

welcome_channel = None

@bot.tree.command(name="welcome_enable")
async def welcome_enable(interaction: discord.Interaction):

    global welcome_channel
    welcome_channel = interaction.channel.id

    await interaction.response.send_message(
        "✅ Welcome system enabled."
    )

@bot.event
async def on_member_join(member):

    global welcome_channel

    if welcome_channel:

        channel = bot.get_channel(welcome_channel)

        embed = discord.Embed(
            title="👋 Welcome",
            description=f"{member.mention} joined the server.",
            color=0x2F6BFF
        )

        await channel.send(embed=embed)

# ---------------- PAYMENT ---------------- #

@bot.tree.command(name="payment")
async def payment(interaction: discord.Interaction):

    embed = discord.Embed(
        title="💳 Payment Methods",
        description="""
PayPal
CashApp
Crypto
Apple Pay
""",
        color=0x2F6BFF
    )

    await interaction.response.send_message(embed=embed)

# ---------------- BOT TOKEN ---------------- #

bot.run("token")