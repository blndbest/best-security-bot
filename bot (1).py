import discord
from discord.ext import commands
import os

# ---- ڕێکخستنەکان ----
TOKEN = os.getenv("DISCORD_TOKEN")
LOG_CHANNEL_ID = 1502644453393829979
PREFIX = "!"

intents = discord.Intents.default()
intents.message_content = True
intents.messages = True
intents.members = True

bot = commands.Bot(command_prefix=PREFIX, intents=intents)

# ---- لیستی وشە قەدەغەکراوەکان ----
banned_words = [
    "7iz",
    "بێشەرەف",
    "qndar",
    "gandar",
    "gawad",
    "qa7ba",
    "qahba",
    "qa7pa",
    "qahpa",
    "kir",
    "quz",
    "ker",
    "kuz",
    "qn",
    "mamk",
    "hiz",
    "hez",
    "7ez",
    "nawgal",
    "sarakay",
    "gubxo",
    "gwbxo",
    "gbx",
    "gwebxo",
    "gibxo",
    "gwibxo",
    "qonara",
    "qondara",
    "maza",
    "besharaf",
    "bisharaf",
    "benamws",
    "binamws",
    "bedab",
    "bexlaq",
    "bixlaq",
    "qwz",
    "qwn",
    "sagbab",
    "xwere",
    "xwire",
    "swarbm",
    "swartabm",
    "7aiwan",
    "bugem",
    "bwgem",
]

DM_MESSAGE = (
    "👋 سڵاو {user}!\n\n"
    "🔒 **BEST Security** ڕێگە نادات وشەی نەشیاو بەکار بهێنیت.\n\n"
    "مێسەجەکەت لە سێرڤەری **{server}** سڕایەوە چونکە وشەیەکی قەدەغەکراوی تێدا بوو.\n\n"
    "📝 **مێسەجەکەی تۆ:**\n"
    "```{content}```\n"
    "تکایە ڕێز لە یاساکانی سێرڤەرەکە بگرە. سوپاس! 🙏"
)

@bot.event
async def on_ready():
    print(f"✅ BEST Security ئامادەیە: {bot.user}")
    print(f"📋 ژمارەی وشە قەدەغەکراو: {len(banned_words)}")
    print(f"📢 ژووری لۆگ ID: {LOG_CHANNEL_ID}")

@bot.event
async def on_message(message):
    if message.author == bot.user:
        return

    if message.guild is None:
        await bot.process_commands(message)
        return

    content_lower = message.content.lower()

    for word in banned_words:
        if word.lower() in content_lower:
            original_content = message.content
            channel_name = message.channel.name
            user = message.author
            guild = message.guild

            try:
                await message.delete()
            except discord.Forbidden:
                print("❌ بۆت destûrî 'Manage Messages' nîye")
                return
            except discord.NotFound:
                return

            try:
                dm_text = DM_MESSAGE.format(
                    user=user.name,
                    server=guild.name,
                    content=original_content[:500]
                )
                await user.send(dm_text)
                dm_status = "✅ DM نێردرا"
            except discord.Forbidden:
                dm_status = "⚠️ نەتوانرا DM بنێردرێت"
            except Exception as e:
                dm_status = f"❌ هەڵە: {e}"

            log_channel = bot.get_channel(LOG_CHANNEL_ID)
            if log_channel:
                embed = discord.Embed(
                    title="🚨 مێسەجی نەشیاو سڕایەوە",
                    color=discord.Color.red(),
                    timestamp=message.created_at
                )
                embed.add_field(
                    name="👤 یوزەر",
                    value=f"{user.mention}\n`{user}` (ID: {user.id})",
                    inline=False
                )
                embed.add_field(name="📍 ژوور", value=f"#{channel_name}", inline=True)
                embed.add_field(name="📨 دۆخی DM", value=dm_status, inline=True)
                embed.add_field(
                    name="💬 ناوەڕۆکی مێسەج",
                    value=f"```{original_content[:1000]}```",
                    inline=False
                )
                embed.set_footer(text=f"BEST Security • {guild.name}")
                if user.avatar:
                    embed.set_thumbnail(url=user.avatar.url)

                try:
                    await log_channel.send(embed=embed)
                except Exception as e:
                    print(f"❌ نەتوانرا لۆگ بنێردرێت: {e}")
            return

    await bot.process_commands(message)

@bot.command(name="addword")
@commands.has_permissions(administrator=True)
async def add_word(ctx, *, word: str):
    if word.lower() not in [w.lower() for w in banned_words]:
        banned_words.append(word)
        await ctx.send(f"✅ وشەی `{word}` زیاد کرا.")
    else:
        await ctx.send(f"⚠️ وشەکە پێشتر لە لیستەدایە.")

@bot.command(name="removeword")
@commands.has_permissions(administrator=True)
async def remove_word(ctx, *, word: str):
    for w in banned_words:
        if w.lower() == word.lower():
            banned_words.remove(w)
            await ctx.send(f"✅ وشەی `{word}` سڕایەوە.")
            return
    await ctx.send(f"❌ وشەکە لە لیستدا نییە.")

@bot.command(name="listwords")
@commands.has_permissions(administrator=True)
async def list_words(ctx):
    if banned_words:
        words = "\n".join(f"• {w}" for w in banned_words)
        await ctx.send(f"📋 **وشە قەدەغەکراوەکان:**\n{words}")
    else:
        await ctx.send("📋 لیستەکە بەتاڵە.")

bot.run(TOKEN)
