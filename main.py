import discord
import random
import os
import time
import json

intents = discord.Intents.default()
intents.message_content = True
intents.members = True
client = discord.Client(intents=intents)

try:
    with open("data.json", "r") as f:
        data = json.load(f)
except:
    data = {"users": {}, "prefix": "vel "}

if "users" not in data:
    data = {"users": data, "prefix": "vel "}
if "prefix" not in data:
    data["prefix"] = "vel "

def get_user(uid):
    uid = str(uid)
    if uid not in data["users"]:
        data["users"][uid] = {"cowoncy": 1000, "last_hunt": 0, "last_daily": 0, "last_pray": 0, "zoo": [], "married": None, "level": 1, "xp": 0}
    return data["users"][uid]

def save():
    with open("data.json", "w") as f:
        json.dump(data, f)

HEWAN = ["🐶 Anjing", "🐱 Kucing", "🐰 Kelinci", "🦊 Rubah", "🐼 Panda", "🦁 Singa", "🐯 Harimau", "🐷 Babi", "🐥 Ayam", "🐸 Katak", "🦄 Unicorn", "🐲 Naga", "🦖 Dino", "👽 Alien"]
SLOT = ["🍒", "🍋", "🍇", "💎", "⭐", "🔔", "🍀"]

def add_xp(u, amount=10):
    u["xp"] += amount
    if u["xp"] >= u["level"] * 100:
        u["xp"] = 0
        u["level"] += 1
        return True
    return False

@client.event
async def on_ready():
    print(f"veLsky {client.user} online! Prefix: {data['prefix']}")

@client.event
async def on_message(message):
    if message.author == client.user:
        return

    prefix = data.get("prefix", "vel ")
    content_lower = message.content.lower()

    # --- FITUR GANTI PREFIX ---
    # vel prefix !  atau  vel prefix ?
    if content_lower.startswith("vel prefix"):
        parts = message.content.split()
        if len(parts) < 3:
            await message.channel.send(f"Prefix sekarang: **`{prefix.strip()}`**\nCara ganti: `vel prefix !` atau `vel prefix ?` atau `vel prefix vel`")
            return
        new_prefix = parts[2]
        # kalau user ketik "vel", balikin ke "vel "
        if new_prefix == "vel":
            data["prefix"] = "vel "
            save()
            await message.channel.send(f"✅ Prefix dibalikin ke **`vel`**! Sekarang pakai `vel hunt`, `vel bal`, dll.")
        else:
            # kalau prefix baru tanpa spasi, misal "!" -> jadi "!hunt", kalau "v!" juga bisa
            # kita simpen tanpa spasi biar bisa "!hunt"
            if new_prefix in ["!", "?", ".", "$", "%", "v!", "sky", "vl"]:
                data["prefix"] = new_prefix
            else:
                data["prefix"] = new_prefix + " "
            save()
            p = data["prefix"]
            await message.channel.send(f"✅ Prefix diganti jadi **`{p.strip()}`**!\nSekarang pakai `{p}hunt`, `{p}bal`, `{p}help`, `{p}daily` dll.\nBalikin: `vel prefix vel` (tetep pakai vel buat balikin, biar nggak bingung)")
        return

    # --- CEK PREFIX ---
    # Kalau pesan nggak pakai prefix yang aktif, cue
