import discord
import random
import os

intents = discord.Intents.default()
intents.message_content = True
client = discord.Client(intents=intents)

cowoncy = {}

@client.event
async def on_ready():
    print(f"Bot {client.user} udah online!")

@client.event
async def on_message(message):
    if message.author == client.user:
        return
    user = str(message.author.id)
    if user not in cowoncy:
        cowoncy[user] = 1000

    if message.content == "vel hunt":
        dapet = random.randint(50, 300)
        cowoncy[user] += dapet
        await message.channel.send(f"🏹 {message.author.mention} hunt dapet **{dapet} cowoncy**! Saldo: {cowoncy[user]}")

    if message.content == "vel battle":
        menang = random.choice([True, False])
        if menang:
            dapet = random.randint(100, 500)
            cowoncy[user] += dapet
            await message.channel.send(f"⚔️ {message.author.mention} MENANG! +{dapet} cowoncy! Saldo: {cowoncy[user]}")
        else:
            await message.channel.send(f"⚔️ {message.author.mention} KALAH! Saldo: {cowoncy[user]}")

    if message.content == "vel pray":
        dapet = random.randint(100, 1000)
        cowoncy[user] += dapet
        await message.channel.send(f"🙏 {message.author.mention} pray dapet **{dapet} cowoncy**! Saldo: {cowoncy[user]}")

    if message.content == "vel bal":
        await message.channel.send(f"💰 {message.author.mention} saldo: **{cowoncy[user]} cowoncy**")

    if message.content == "vel help":
        await message.channel.send(f"**veLsky Bot** ✨\n`vel hunt` - hunt cowoncy\n`vel battle` - battle\n`vel pray` - pray\n`vel bal` - cek saldo")

client.run(os.getenv("TOKEN"))
