import discord
import random
import os
import time
import json

intents = discord.Intents.default()
intents.message_content = True
client = discord.Client(intents=intents)

# --- DATA SIMPANAN ---
# Biar saldo nggak ilang pas restart, disimpen di file
try:
    with open("data.json", "r") as f:
        data = json.load(f)
except:
    data = {}

def get_user(uid):
    uid = str(uid)
    if uid not in data:
        data[uid] = {"cowoncy": 1000, "last_hunt": 0, "last_daily": 0, "zoo": []}
    return data[uid]

def save():
    with open("data.json", "w") as f:
        json.dump(data, f)

HEWAN = ["🐶 Anjing", "🐱 Kucing", "🐰 Kelinci", "🦊 Rubah", "🐼 Panda", "🦁 Singa", "🐯 Harimau", "🐷 Babi", "🐥 Ayam", "🐸 Katak"]

@client.event
async def on_ready():
    print(f"Bot {client.user} udah online!")

@client.event
async def on_message(message):
    if message.author == client.user:
        return

    u = get_user(message.author.id)
    now = time.time()

    # vel hunt - cooldown 10 detik
    if message.content == "vel hunt":
        sisa = 10 - (now - u["last_hunt"])
        if sisa > 0:
            await message.channel.send(f"⏳ {message.author.mention} capek! Tunggu **{int(sisa)} detik** lagi buat hunt!")
            return
        u["last_hunt"] = now
        dapet = random.randint(50, 300)
        u["cowoncy"] += dapet
        # 30% dapet hewan
        hewan_dapet = ""
        if random.random() < 0.3:
            hewan = random.choice(HEWAN)
            u["zoo"].append(hewan)
            hewan_dapet = f"\n🎁 Kamu juga dapet hewan: **{hewan}**!"
        save()
        await message.channel.send(f"🏹 {message.author.mention} hunt dapet **{dapet} cowoncy**! Saldo: {u['cowoncy']}{hewan_dapet}")

    if message.content == "vel battle":
        menang = random.choice([True, False])
        if menang:
            dapet = random.randint(100, 500)
            u["cowoncy"] += dapet
            save()
            await message.channel.send(f"⚔️ {message.author.mention} MENANG! +{dapet} cowoncy! Saldo: {u['cowoncy']}")
        else:
            await message.channel.send(f"⚔️ {message.author.mention} KALAH! Saldo: {u['cowoncy']}")

    if message.content == "vel pray":
        dapet = random.randint(100, 1000)
        u["cowoncy"] += dapet
        save()
        await message.channel.send(f"🙏 {message.author.mention} pray dapet **{dapet} cowoncy**! Saldo: {u['cowoncy']}")

    if message.content == "vel bal":
        await message.channel.send(f"💰 {message.author.mention} saldo: **{u['cowoncy']} cowoncy** | Zoo: {len(u['zoo'])} hewan")

    if message.content == "vel daily":
        # cooldown 24 jam = 86400 detik, buat test kita bikin 20 detik dulu biar bisa coba
        sisa = 20 - (now - u["last_daily"])
        if sisa > 0:
            await message.channel.send(f"⏳ {message.author.mention} daily udah diklaim! Tunggu **{int(sisa)} detik** lagi!")
            return
        u["last_daily"] = now
        u["cowoncy"] += 1000
        save()
        await message.channel.send(f"🎁 {message.author.mention} DAILY dapet **1000 cowoncy**! Saldo: {u['cowoncy']}")

    if message.content == "vel zoo":
        if not u["zoo"]:
            await message.channel.send(f"🦁 {message.author.mention} zoo kamu masih kosong! Hunt dulu!")
        else:
            await message.channel.send(f"🦁 **Zoo {message.author.display_name}:**\n" + "\n".join(u["zoo"]))

    if message.content == "vel help":
        await message.channel.send(f"**veLsky Bot** ✨\n`vel hunt` - hunt (10 detik cooldown)\n`vel battle` - battle\n`vel pray` - pray\n`vel bal` - cek saldo\n`vel daily` - klaim harian\n`vel zoo` - liat hewan kamu")

client.run(os.getenv("TOKEN"))
