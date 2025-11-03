import os
import asyncio
import discord
from discord.ext import commands
from utils.wol import wake_server
from utils.ssh_tools import run_ssh_command, wait_for_ssh
from utils.minecraft_status import is_minecraft_online

# Charger les variables d'environnement
DISCORD_TOKEN = os.getenv("DISCORD_TOKEN")
SERVER_IP = os.getenv("SERVER_IP")
SERVER_MAC = os.getenv("SERVER_MAC")
SSH_USER = os.getenv("SSH_USER")
SSH_KEY_PATH = os.getenv("SSH_KEY_PATH")

# Config bot
intents = discord.Intents.default()
bot = commands.Bot(command_prefix="!", intents=intents)

# Petite fonction helper
async def send_embed(ctx, title, description, color=discord.Color.blurple()):
    embed = discord.Embed(title=title, description=description, color=color)
    await ctx.send(embed=embed)

# --- Commandes ---

@bot.command()
async def wake(ctx):
    """Démarre le serveur Minecraft (Wake-on-LAN + Docker Compose)"""
    await send_embed(ctx, "🔌 Wake", "Envoi du paquet Wake-on-LAN...")
    if not wake_server(SERVER_MAC):
        await send_embed(ctx, "Erreur", "Impossible d’envoyer le paquet WOL.", discord.Color.red())
        return

    await send_embed(ctx, "⏳ Attente du serveur...", "Ping du port SSH en cours (max 60s)...")
    if not wait_for_ssh(SERVER_IP):
        await send_embed(ctx, "⚠️ Timeout", "Impossible de joindre le serveur. Contacte Pipo 🙂", discord.Color.red())
        return

    await send_embed(ctx, "🚀 Lancement du serveur Minecraft...", "")
    result = run_ssh_command(SSH_USER, SERVER_IP, SSH_KEY_PATH, "cd ~/minecraft && docker compose --profile iws up -d")
    if result is not None:
        await send_embed(ctx, "✅ Serveur lancé", "Le serveur Minecraft est en cours de démarrage.")
    else:
        await send_embed(ctx, "⚠️ Erreur SSH", "Échec du lancement du serveur via SSH.", discord.Color.red())


@bot.command()
async def status(ctx):
    """Affiche le statut du serveur Minecraft"""
    await send_embed(ctx, "📡 Status", "Vérification du statut du serveur...")
    online = is_minecraft_online(SERVER_IP)
    if online:
        await send_embed(ctx, "🟢 Serveur en ligne", "Le serveur Minecraft est UP et répond au port 25565.")
    else:
        await send_embed(ctx, "🔴 Serveur hors ligne", "Aucune réponse du serveur Minecraft.")


@bot.command()
async def sleep(ctx):
    """Arrête le serveur Minecraft avec confirmation"""
    await send_embed(ctx, "🛌 Sleep", "Tu es sur le point d’arrêter le serveur Minecraft.\nTape `oui` dans les **30 secondes** pour confirmer.")

    def check(m):
        return m.author == ctx.author and m.channel == ctx.channel and m.content.lower() == "oui"

    try:
        msg = await bot.wait_for("message", check=check, timeout=30.0)
        if msg:
            await send_embed(ctx, "🛑 Arrêt du serveur...", "Sauvegarde et extinction en cours...")
            result = run_ssh_command(
                SSH_USER,
                SERVER_IP,
                SSH_KEY_PATH,
                "cd ~/minecraft && docker compose down && sudo shutdown now"
            )
            if result is not None:
                await send_embed(ctx, "✅ Serveur arrêté", "Le serveur Minecraft s’éteint proprement.")
            else:
                await send_embed(ctx, "⚠️ Erreur SSH", "Impossible d’arrêter le serveur.", discord.Color.red())
    except asyncio.TimeoutError:
        await send_embed(ctx, "⌛ Timeout", "Aucune confirmation reçue. Commande annulée.", discord.Color.orange())


@bot.event
async def on_ready():
    print(f"✅ Connecté en tant que {bot.user}")
    await bot.change_presence(activity=discord.Game("🌍 Manage Minecraft Server"))

# Lancement du bot
bot.run(DISCORD_TOKEN)
