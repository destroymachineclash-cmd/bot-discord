import discord
import random
import os
import requests
import schedule
import time
import threading
from dotenv import load_dotenv

load_dotenv()

TOKEN = os.getenv("TOKEN")

intents = discord.Intents.default()
intents.message_content = True

client = discord.Client(intents=intents)

# MANHWA HYPE
manhwas = [
    "Solo Leveling Ragnarok",
    "Omniscient Reader",
    "The Beginning After The End",
    "Return of the Mount Hua Sect",
    "Damn Reincarnation",
    "Pick Me Up Infinite Gacha",
    "Swordmaster’s Youngest Son",
    "Nano Machine",
    "Reaper of the Drifting Moon",
    "Player Who Returned 10000 Years Later",
    "The World After the Fall",
    "SSS-Class Suicide Hunter",
    "Murim Login",
    "Overgeared"
]

historico = []

def buscar(nome):
    try:
        url = f"https://api.jikan.moe/v4/manga?q={nome}"
        res = requests.get(url)
        data = res.json()

        manga = data["data"][0]

        return {
            "titulo": manga["title"],
            "sinopse": (manga["synopsis"] or "Sem sinopse")[:200] + "...",
            "imagem": manga["images"]["jpg"]["image_url"],
            "link": manga["url"]
        }

    except:
        return {
            "titulo": nome,
            "sinopse": "Manhwa hype atual 🔥",
            "imagem": "",
            "link": ""
        }

def recomendar_inteligente():
    global historico

    opcoes = [m for m in manhwas if m not in historico]

    if not opcoes:
        historico = []
        opcoes = manhwas

    escolha = random.choice(opcoes)
    historico.append(escolha)

    return escolha

async def enviar_embed(canal, nome, titulo_msg):
    rec = buscar(nome)

    embed = discord.Embed(
        title=f"🔥 {rec['titulo']}",
        description=rec['sinopse'],
        color=0x111111
    )

    if rec["imagem"]:
        embed.set_image(url=rec["imagem"])

    embed.add_field(name="📖 Leia mais", value=rec["link"], inline=False)

    await canal.send(titulo_msg, embed=embed)

# AUTOMÁTICO TODO DIA
def job_diario():
    canal = discord.utils.get(client.get_all_channels(), name="geral")
    if canal:
        nome = recomendar_inteligente()
        client.loop.create_task(enviar_embed(canal, nome, "⏰ Manhwa do dia"))

# TOP SEMANAL
def job_semanal():
    canal = discord.utils.get(client.get_all_channels(), name="geral")
    if canal:
        top = random.sample(manhwas, 5)

        msg = "📊 TOP MANHWA DA SEMANA:\n\n"
        for i, nome in enumerate(top, 1):
            msg += f"{i}. {nome}\n"

        client.loop.create_task(canal.send(msg))

def schedule_thread():
    schedule.every().day.at("12:00").do(job_diario)
    schedule.every().monday.at("12:00").do(job_semanal)

    while True:
        schedule.run_pending()
        time.sleep(60)

@client.event
async def on_ready():
    print(f'Bot online como {client.user}')
    threading.Thread(target=schedule_thread).start()

@client.event
async def on_message(message):
    if message.author == client.user:
        return

    msg = message.content.lower()

    if msg == "!recomendar":
        nome = recomendar_inteligente()
        await enviar_embed(message.channel, nome, "🔥 Recomendação")

    elif msg == "!hype":
        nome = random.choice(manhwas)
        await enviar_embed(message.channel, nome, "💀 Manhwa Hype")

    elif msg == "!top":
        top = random.sample(manhwas, 5)

        texto = "📊 TOP MANHWA:\n\n"
        for i, nome in enumerate(top, 1):
            texto += f"{i}. {nome}\n"

        await message.channel.send(texto)

client.run(TOKEN)
