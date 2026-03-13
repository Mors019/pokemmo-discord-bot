import discord
from discord.ext import commands
from discord import app_commands
import requests
import sqlite3
from datetime import datetime
import os

import os

TOKEN = os.getenv("TOKEN")

intents = discord.Intents.default()
bot = commands.Bot(command_prefix="!", intents=intents)

# -----------------------------
# BANCO DE DADOS
# -----------------------------

conn = sqlite3.connect("ranking.db")
cursor = conn.cursor()

cursor.execute("""
CREATE TABLE IF NOT EXISTS scouts (
user TEXT PRIMARY KEY,
pontos INTEGER
)
""")

conn.commit()

# -----------------------------
# FUNÇÕES
# -----------------------------

def pokemon_existe(nome):

    url = f"https://pokeapi.co/api/v2/pokemon/{nome.lower()}"
    r = requests.get(url)

    return r.status_code == 200


def registrar_usuario(user):

    cursor.execute("SELECT pontos FROM scouts WHERE user=?", (user,))
    resultado = cursor.fetchone()

    if resultado:

        cursor.execute(
            "UPDATE scouts SET pontos = pontos + 1 WHERE user=?",
            (user,)
        )

    else:

        cursor.execute(
            "INSERT INTO scouts VALUES (?,1)",
            (user,)
        )

    conn.commit()


def criar_embed(tipo,pokemon,regiao,local,autor):

    cores = {
        "swarm":0xff5733,
        "pheno":0x2ecc71,
        "alpha":0x9b59b6
    }

    titulos = {
        "swarm":"🔥 SWARM DETECTADA",
        "pheno":"🌿 PHENOMENON DETECTADO",
        "alpha":"🐉 ALPHA AVISTADO"
    }

    tempo = int(datetime.utcnow().timestamp())

    embed = discord.Embed(
        title=titulos[tipo],
        color=cores[tipo]
    )

    embed.add_field(name="Pokémon",value=pokemon.capitalize(),inline=True)
    embed.add_field(name="Região",value=regiao.capitalize(),inline=True)
    embed.add_field(name="Local",value=local,inline=False)

    embed.add_field(
        name="Detectado",
        value=f"<t:{tempo}:R>",
        inline=False
    )

    embed.set_thumbnail(
        url=f"https://img.pokemondb.net/sprites/home/normal/{pokemon.lower()}.png"
    )

    embed.set_footer(text=f"Scout: {autor}")

    return embed

# -----------------------------
# SLASH COMMANDS
# -----------------------------


@bot.tree.command(name="swarm",description="Reportar uma swarm")
@app_commands.describe(
pokemon="Nome do Pokémon",
regiao="Região",
local="Local do evento"
)
async def swarm(interaction:discord.Interaction,pokemon:str,regiao:str,local:str):

    if not pokemon_existe(pokemon):

        await interaction.response.send_message(
        "❌ Pokémon não encontrado.",
        ephemeral=True
        )

        return

    registrar_usuario(str(interaction.user))

    embed = criar_embed(
        "swarm",
        pokemon,
        regiao,
        local,
        interaction.user
    )

    await interaction.response.send_message(embed=embed)


@bot.tree.command(name="pheno",description="Reportar phenomenon")
async def pheno(interaction:discord.Interaction,pokemon:str,regiao:str,local:str):

    if not pokemon_existe(pokemon):

        await interaction.response.send_message(
        "❌ Pokémon não encontrado.",
        ephemeral=True
        )

        return

    registrar_usuario(str(interaction.user))

    embed = criar_embed(
        "pheno",
        pokemon,
        regiao,
        local,
        interaction.user
    )

    await interaction.response.send_message(embed=embed)


@bot.tree.command(name="alpha",description="Reportar alpha")
async def alpha(interaction:discord.Interaction,pokemon:str,regiao:str,local:str):

    if not pokemon_existe(pokemon):

        await interaction.response.send_message(
        "❌ Pokémon não encontrado.",
        ephemeral=True
        )

        return

    registrar_usuario(str(interaction.user))

    embed = criar_embed(
        "alpha",
        pokemon,
        regiao,
        local,
        interaction.user
    )

    await interaction.response.send_message(embed=embed)


# -----------------------------
# RANKING
# -----------------------------

@bot.tree.command(name="ranking",description="Ranking de scouts")
async def ranking(interaction:discord.Interaction):

    cursor.execute(
        "SELECT user,pontos FROM scouts ORDER BY pontos DESC LIMIT 10"
    )

    resultados = cursor.fetchall()

    if not resultados:

        await interaction.response.send_message("Ainda não há registros.")
        return

    texto = ""

    for i,(user,pontos) in enumerate(resultados,1):

        texto += f"{i}. {user} — {pontos} reports\n"

    embed = discord.Embed(
        title="🏆 Scouts da Fenda do Bikini",
        description=texto,
        color=0xf1c40f
    )

    await interaction.response.send_message(embed=embed)

# -----------------------------
# BOT ONLINE
# -----------------------------

@bot.event
async def on_ready():

    await bot.tree.sync()

    print(f"Bot online: {bot.user}")

bot.run(TOKEN)