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

# ALIAS: huruf pertama command
# vh = hunt, vz = zoo, vb = battle, vp = pray, vd = daily, vs = sell, vy = buy, vc = coinflip, vl = slots, vi = inv, vt = top, vf = profile, va = bal
ALIAS = {
    "h": "hunt",
    "z": "zoo",
    "b": "battle",
    "p": "pray",
    "d": "daily",
    "s": "sell",
    "y": "buy",
    "c": "coinflip",
    "l": "slots",
    "i": "inv",
    "t": "top",
    "f": "profile",
    "a": "bal",
    "g": "hunt",  # kayak di OwO, gg / gh juga hunt
}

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
    content_raw = message.content
    content_lower = content_raw.lower().strip()

    # --- GANTI PREFIX, selalu pakai "vel prefix" ---
    if content_lower.startswith("vel prefix"):
        parts = content_raw.split()
        if len(parts) < 3:
            await message.channel.send(f"Prefix sekarang: **`{prefix.strip()}`**\nCara ganti: `vel prefix v` atau `vel prefix !` atau `vel prefix vel`\nAlias: kalau prefix `v`, ketik `vh` aja buat hunt!")
            return
        new_prefix = parts[2]
        if new_prefix == "vel":
            data["prefix"] = "vel "
        elif new_prefix in ["v", "!", "?", ".", "$"]:
            data["prefix"] = new_prefix
        else:
            data["prefix"] = new_prefix + " "
        save()
        p = data["prefix"]
        await message.channel.send(f"✅ Prefix jadi **`{p.strip()}`**!\nSekarang bisa pakai:\n- Panjang: `{p}hunt`, `{p}zoo`\n- Singkat: `{p.strip()[0]}h` = hunt, `{p.strip()[0]}z` = zoo, `{p.strip()[0]}b` = battle\nBalikin: `vel prefix vel`")
        return

    # --- ALIAS SINGKAT: vh, vz, vb, dll ---
    # Cek kalau pesan cuma 2 huruf, misal "vh" atau "vz" atau "vb"
    # atau "vh 100" buat coinflip / slots
    cmd = None
    args = []
    is_alias = False

    # 1. Cek alias 2 huruf
    if len(content_lower) >= 2 and content_lower[0] == prefix.strip()[0].lower():
        second = content_lower[1]
        # pastikan bukan "vel ..." yang panjang, tapi "vh", "vz"
        # kalau pesan "vh" doang atau "vh 100"
        if second in ALIAS and (len(content_lower) == 2 or content_lower[2] == " "):
            cmd = ALIAS[second]
            # ambil sisa args setelah "vh"
            rest = content_lower[2:].strip()
            args = [cmd] + rest.split() if rest else [cmd]
            is_alias = True
            # khusus coinflip / slots yang butuh angka, args udah bener

    # 2. Kalau bukan alias, cek prefix panjang: "vel hunt" / "v hunt" / "!hunt"
    if not is_alias:
        if not content_lower.startswith(prefix.lower()):
            return
        cmd_text = content_lower[len(prefix):].strip()
        if not cmd_text:
            return
        args = cmd_text.split()
        cmd = args[0]

    u = get_user(message.author.id)
    now = time.time()
    p = prefix.strip()

    if cmd == "hunt":
        sisa = 10 - (now - u["last_hunt"])
        if sisa > 0:
            await message.channel.send(f"⏳ {message.author.mention} capek! Tunggu **{int(sisa)} detik**!")
            return
        u["last_hunt"] = now
        dapet = random.randint(50, 300)
        u["cowoncy"] += dapet
        hewan_txt = ""
        if random.random() < 0.8:
            hewan = random.choice(HEWAN)
            u["zoo"].append(hewan)
            hewan_txt = f"\n🎁 Dapet hewan: **{hewan}**!"
        naik = add_xp(u)
        save()
        lvl_txt = f"\n🎉 LEVEL UP! Level {u['level']}!" if naik else ""
        await message.channel.send(f"🏹 {message.author.mention} hunt dapet **{dapet} cowoncy**! Saldo: {u['cowoncy']}{hewan_txt}{lvl_txt}")

    elif cmd == "battle":
        if not message.mentions:
            menang = random.choice([True, False])
            if menang:
                dapet = random.randint(100, 500)
                u["cowoncy"] += dapet
                save()
                await message.channel.send(f"⚔️ {message.author.mention} MENANG! +{dapet}! Saldo: {u['cowoncy']}")
            else:
                await message.channel.send(f"⚔️ {message.author.mention} KALAH! Saldo: {u['cowoncy']}")
            return
        lawan = message.mentions[0]
        pemenang = random.choice([message.author, lawan])
        dapet = random.randint(100, 500)
        if pemenang.id == message.author.id:
            u["cowoncy"] += dapet
            save()
            await message.channel.send(f"⚔️ **{message.author.display_name}** MENANG lawan **{lawan.display_name}**! +{dapet}!")
        else:
            lawan_data = get_user(lawan.id)
            lawan_data["cowoncy"] += dapet
            u["cowoncy"] = max(0, u["cowoncy"] - 100)
            save()
            await message.channel.send(f"⚔️ **{lawan.display_name}** MENANG! +{dapet}!")

    elif cmd == "pray":
        sisa = 5 - (now - u["last_pray"])
        if sisa > 0:
            await message.channel.send(f"⏳ Pray lagi dalam {int(sisa)} detik!")
            return
        u["last_pray"] = now
        dapet = random.randint(100, 1000)
        u["cowoncy"] += dapet
        save()
        await message.channel.send(f"🙏 {message.author.mention} pray dapet **{dapet} cowoncy**! Saldo: {u['cowoncy']}")

    elif cmd == "daily":
        sisa = 20 - (now - u["last_daily"])
        if sisa > 0:
            await message.channel.send(f"⏳ Daily udah diklaim! Tunggu {int(sisa)} detik!")
            return
        u["last_daily"] = now
        u["cowoncy"] += 1000
        save()
        await message.channel.send(f"🎁 {message.author.mention} DAILY dapet **1000 cowoncy**! Saldo: {u['cowoncy']}")

    elif cmd == "bal":
        await message.channel.send(f"💰 {message.author.mention} saldo: **{u['cowoncy']} cowoncy** | Level: {u['level']} | Zoo: {len(u['zoo'])} hewan")

    elif cmd == "zoo":
        if not u["zoo"]:
            await message.channel.send(f"🦁 {message.author.mention} zoo kosong! Hunt dulu!")
        else:
            await message.channel.send(f"🦁 **Zoo {message.author.display_name}:**\n" + "\n".join(u["zoo"]))

    elif cmd == "sell":
        if not u["zoo"]:
            await message.channel.send("Nggak ada hewan buat dijual!")
            return
        jual = u["zoo"].pop(0)
        dapet = random.randint(200, 800)
        u["cowoncy"] += dapet
        save()
        await message.channel.send(f"💸 {message.author.mention} jual **{jual}** dapet **{dapet} cowoncy**! Saldo: {u['cowoncy']}")

    elif cmd == "buy":
        if u["cowoncy"] < 500:
            await message.channel.send(f"Saldo kurang! Butuh 500, kamu cuma {u['cowoncy']}")
            return
        u["cowoncy"] -= 500
        hewan = random.choice(HEWAN)
        u["zoo"].append(hewan)
        save()
        await message.channel.send(f"🛒 {message.author.mention} beli hewan **{hewan}** 500 cowoncy! Saldo: {u['cowoncy']}")

    elif cmd == "coinflip":
        # bisa: "vel coinflip 100 heads" atau alias "vc 100 heads"
        if len(args) < 3:
            await message.channel.send(f"Cara: `{p}coinflip 100 heads` atau alias `{p[0]}c 100 heads`")
            return
        try:
            bet = int(args[1])
        except:
            await message.channel.send("Bet harus angka!")
            return
        pilihan = args[2]
        if bet > u["cowoncy"] or bet <= 0:
            await message.channel.send("Bet nggak valid!")
            return
        hasil = random.choice(["heads", "tails"])
        if hasil == pilihan:
            u["cowoncy"] += bet
            save()
            await message.channel.send(f"🪙 Hasil: **{hasil}**! MENANG +{bet}! Saldo: {u['cowoncy']}")
        else:
            u["cowoncy"] -= bet
            save()
            await message.channel.send(f"🪙 Hasil: **{hasil}**! KALAH -{bet}! Saldo: {u['cowoncy']}")

    elif cmd == "slots":
        if len(args) < 2:
            await message.channel.send(f"Cara: `{p}slots 100` atau `{p[0]}l 100`")
            return
        try:
            bet = int(args[1])
        except:
            await message.channel.send("Bet harus angka!")
            return
        if bet > u["cowoncy"] or bet <= 0:
            await message.channel.send("Bet nggak valid!")
            return
        hasil = [random.choice(SLOT) for _ in range(3)]
        teks = " | ".join(hasil)
        if hasil[0] == hasil[1] == hasil[2]:
            menang = bet * 5
            u["cowoncy"] += menang
            save()
            await message.channel.send(f"🎰 **{teks}** JACKPOT! +{menang}! Saldo: {u['cowoncy']}")
        elif hasil[0] == hasil[1] or hasil[1] == hasil[2] or hasil[0] == hasil[2]:
            u["cowoncy"] += bet
            save()
            await message.channel.send(f"🎰 **{teks}** Lumayan! +{bet}! Saldo: {u['cowoncy']}")
        else:
            u["cowoncy"] -= bet
            save()
            await message.channel.send(f"🎰 **{teks}** Zonk! -{bet}! Saldo: {u['cowoncy']}")

    elif cmd == "inv":
        await message.channel.send(f"🎒 **Inventory {message.author.display_name}:**\n💰 Cowoncy: {u['cowoncy']}\n🦁 Hewan: {len(u['zoo'])}\n⭐ Level: {u['level']} (XP: {u['xp']})\n💍 Menikah: {u['married'] or 'Jomblo'}")

    elif cmd == "profile":
        await message.channel.send(f"👤 **Profile {message.author.display_name}**\n💰 Cowoncy: {u['cowoncy']}\n⭐ Level: {u['level']} | XP: {u['xp']}\n🦁 Zoo: {len(u['zoo'])} hewan\n💍 Status: {u['married'] or 'Jomblo'}")

    elif cmd == "top":
        sorted_users = sorted(data["users"].items(), key=lambda x: x[1]["cowoncy"], reverse=True)[:5]
        teks = "**🏆 TOP SULTAN veLsky:**\n"
        for i, (uid, d) in enumerate(sorted_users, 1):
            teks += f"{i}. <@{uid}> - **{d['cowoncy']} cowoncy** (Lv {d.get('level',1)})\n"
        await message.channel.send(teks)

    elif cmd == "pat":
        if not message.mentions:
            await message.channel.send(f"Tag temen! `{p}pat @temen`")
            return
        target = message.mentions[0]
        await message.channel.send(f"🥰 {message.author.mention} ngelus-ngelus **{target.display_name}**!")

    elif cmd == "marry":
        if not message.mentions:
            await message.channel.send(f"Tag yang mau dinikahin! `{p}marry @temen`")
            return
        target = message.mentions[0]
        u["married"] = target.display_name
        save()
        await message.channel.send(f"💍 {message.author.mention} dan **{target.display_name}** resmi MENIKAH!")

    elif cmd == "prefix":
        await message.channel.send(f"Prefix sekarang: **`{p}`**\nGanti: `vel prefix v` / `vel prefix !`")

    elif cmd == "help":
        await message.channel.send(f"**veLsky Bot ✨ | Prefix: `{p}`**\n\n**SINGKAT (Alias) - Kayak OwO:**\n`{p[0]}h` = hunt | `{p[0]}z` = zoo | `{p[0]}b` = battle | `{p[0]}p` = pray\n`{p[0]}d` = daily | `{p[0]}a` = bal | `{p[0]}s` = sell | `{p[0]}t` = top\n\n**PANJANG:**\n`{p}hunt` `{p}zoo` `{p}battle` `{p}pray` `{p}daily` `{p}bal`\n`{p}coinflip 100 heads` `{p}slots 100` `{p}buy` `{p}sell`\n`{p}profile` `{p}inv` `{p}top` `{p}pat @temen` `{p}marry @temen`\n\n**GANTI PREFIX:**\n`vel prefix v` -> jadi `vh`, `vz`\n`vel prefix !` -> jadi `!h`, `!z`\n`vel prefix vel` -> balik ke `vel hunt`")

client.run(os.getenv("TOKEN"))
