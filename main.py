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
        data["users"][uid] = {"cowoncy": 1000, "last_hunt": 0, "last_daily": 0, "last_pray": 0, "zoo": {}, "married": None, "level": 1, "xp": 0, "hunt_count": 0}
    # zoo sekarang dict: {"🐶": 5, "🐱": 2} biar bisa ngitung tier
    if isinstance(data["users"][uid].get("zoo"), list):
        # convert list lama ke dict baru
        new_zoo = {}
        for h in data["users"][uid]["zoo"]:
            new_zoo[h] = new_zoo.get(h, 0) + 1
        data["users"][uid]["zoo"] = new_zoo
    return data["users"][uid]

def save():
    with open("data.json", "w") as f:
        json.dump(data, f)

# --- TIER HEWAN PERSIS OWO ---
# C = Common, U = Uncommon, R = Rare, E = Epic, S = Special, M = Mythical, G = Gem, L = Legendary
TIER_HEWAN = {
    "C": ["🐛", "🐜", "🐝", "🦋", "🐞", "🦗", "🕷️", "🐌", "🐚", "🦟"],
    "U": ["🐭", "🐹", "🐰", "🐿️", "🦔", "🦇", "🐻", "🐨", "🐼", "🦥"],
    "R": ["🐶", "🐱", "🐺", "🦊", "🦝", "🐷", "🐮", "🐔", "🐧", "🦆"],
    "E": ["🐴", "🦄", "🦓", "🦌", "🐂", "🐃", "🐄", "🐑", "🐐", "🦙"],
    "S": ["🐘", "🦏", "🦛", "🦒", "🐪", "🦘", "🦬", "🐊", "🐢", "🦎"],
    "M": ["🦖", "🦕", "🐳", "🐬", "🦈", "🐙", "🦑", "🦐", "🦀", "🐡"],
    "G": ["💎", "🔮", "👑", "💍", "🏆", "🌟", "✨", "🔥", "❄️", "🌈"],
    "L": ["🐲", "👽", "🤖", "👾", "🧚", "🧞", "🦸", "🧛", "🧟", "🐉"],
}

TIER_POINT = {"C": 1, "U": 2, "R": 5, "E": 10, "S": 25, "M": 50, "G": 100, "L": 500}
TIER_EMOJI = {"C": "🟫", "U": "⬜", "R": "🟦", "E": "🟪", "S": "🟨", "M": "🟥", "G": "💎", "L": "🌟"}

# Peluang dapet tier: C paling sering, L paling langka
TIER_CHANCE = [("C", 40), ("U", 25), ("R", 15), ("E", 10), ("S", 5), ("M", 3), ("G", 1.5), ("L", 0.5)]

def roll_hewan():
    r = random.uniform(0, 100)
    total = 0
    for tier, chance in TIER_CHANCE:
        total += chance
        if r <= total:
            hewan = random.choice(TIER_HEWAN[tier])
            return hewan, tier
    return random.choice(TIER_HEWAN["C"]), "C"

def get_tier_of(hewan):
    for tier, list_hewan in TIER_HEWAN.items():
        if hewan in list_hewan:
            return tier
    return "C"

ALIAS = {"h": "hunt", "z": "zoo", "b": "battle", "p": "pray", "d": "daily", "s": "sell", "y": "buy", "c": "coinflip", "l": "slots", "i": "inv", "t": "top", "f": "profile", "a": "bal", "g": "hunt"}

@client.event
async def on_ready():
    print(f"veLsky {client.user} online!")

@client.event
async def on_message(message):
    if message.author == client.user:
        return
    prefix = data.get("prefix", "vel ")
    content_raw = message.content
    content_lower = content_raw.lower().strip()

    if content_lower.startswith("vel prefix"):
        parts = content_raw.split()
        if len(parts) < 3:
            await message.channel.send(f"Prefix: **`{prefix.strip()}`**\n`vel prefix v` / `vel prefix !` / `vel prefix vel`")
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
        await message.channel.send(f"✅ Prefix jadi **`{p.strip()}`**! Coba `{p.strip()[0]}h` buat hunt!")
        return

    cmd = None
    args = []
    is_alias = False
    if len(content_lower) >= 2 and content_lower[0] == prefix.strip()[0].lower():
        second = content_lower[1]
        if second in ALIAS and (len(content_lower) == 2 or content_lower[2] == " "):
            cmd = ALIAS[second]
            rest = content_lower[2:].strip()
            args = [cmd] + rest.split() if rest else [cmd]
            is_alias = True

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

    # ============ HUNT PERSIS OWO ============
    if cmd == "hunt":
        sisa = 10 - (now - u["last_hunt"])
        if sisa > 0:
            await message.channel.send(f"⏳ {message.author.mention} capek! Tunggu **{int(sisa)} detik**!")
            return
        u["last_hunt"] = now
        u["hunt_count"] += 1
        # Hunt dapet 5-12 hewan sekaligus kayak OwO
        jumlah = random.randint(5, 12)
        dapet_list = []
        dapet_cowoncy = random.randint(50, 300)
        u["cowoncy"] += dapet_cowoncy
        for _ in range(jumlah):
            hewan, tier = roll_hewan()
            u["zoo"][hewan] = u["zoo"].get(hewan, 0) + 1
            dapet_list.append(hewan)

        # XP
        xp_dapet = random.randint(50, 150)
        u["xp"] += xp_dapet
        naik = False
        if u["xp"] >= u["level"] * 100:
            u["xp"] = 0
            u["level"] += 1
            naik = True
        save()

        # Hitung hunt empowered kayak OwO: [hunt_count / 1000]
        empowered = min(1000, u["hunt_count"] * 2)
        lvl_txt = f"\n🎉 **LEVEL UP!** Kamu sekarang Level {u['level']}!" if naik else ""
        await message.channel.send(
            f"🌱 | **{message.author.display_name}, hunt is empowered by** 🌊 [{empowered}/1000]\n"
            f"💙 [{empowered}/1000] 💎 [25/125] ⭐ [50/1250] !\n"
            f"🌱 | You found: {' '.join(dapet_list)}\n"
            f"🌱 | **{message.author.display_name}** gained **{xp_dapet}xp**! +{dapet_cowoncy} cowoncy! Saldo: {u['cowoncy']}{lvl_txt}"
        )

    elif cmd == "zoo":
        zoo = u.get("zoo", {})
        if not zoo:
            await message.channel.send(f"🌱 {message.author.mention} zoo kamu masih kosong! Hunt dulu pakai `{p[0]}h`!")
            return
        # Hitung per tier
        tier_counts = {t: 0 for t in ["C","U","R","E","S","M","G","L"]}
        zoo_points = 0
        for hewan, jumlah in zoo.items():
            tier = get_tier_of(hewan)
            tier_counts[tier] += jumlah
            zoo_points += jumlah * TIER_POINT[tier]

        # Tampilan persis screenshot OwO: huruf C U R E S M G L vertikal
        # Format: C [emoji] [count] dst, dibikin rapi
        lines = []
        for tier in ["C","U","R","E","S","M","G","L"]:
            # ambil hewan-hewan di tier itu yang kamu punya
            hewan_di_tier = [h for h in zoo.keys() if get_tier_of(h) == tier]
            if hewan_di_tier:
                hewan_str = " ".join([f"{h}{zoo[h]:03d}" for h in hewan_di_tier])
                lines.append(f"**{tier}** {hewan_str}")
            else:
                lines.append(f"**{tier}** ❓ 000")

        await message.channel.send(
            f"🌿🌱🌳 **{message.author.display_name}'s zoo!** 🌳🌱🌿\n\n"
            + "\n".join(lines) +
            f"\n\n**Zoo Points: {zoo_points:,}**\n"
            f"G-{tier_counts['G']}, L-{tier_counts['L']}, M-{tier_counts['M']}, S-{tier_counts['S']}, E-{tier_counts['E']}, R-{tier_counts['R']}, U-{tier_counts['U']}, C-{tier_counts['C']}"
        )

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
        await message.channel.send(f"⚔️ **{message.author.display_name} goes into battle!** vs **{lawan.display_name}**")
        pemenang = random.choice([message.author, lawan])
        dapet = random.randint(100, 500)
        if pemenang.id == message.author.id:
            u["cowoncy"] += dapet
            save()
            await message.channel.send(f"🏆 **{message.author.display_name}** MENANG! +{dapet}!")
        else:
            lawan_data = get_user(lawan.id)
            lawan_data["cowoncy"] += dapet
            u["cowoncy"] = max(0, u["cowoncy"] - 100)
            save()
            await message.channel.send(f"🏆 **{lawan.display_name}** MENANG! +{dapet}!")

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
        total_hewan = sum(u.get("zoo", {}).values())
        await message.channel.send(f"💰 {message.author.mention} saldo: **{u['cowoncy']} cowoncy** | Level: {u['level']} | Zoo: {total_hewan} hewan")

    elif cmd == "sell":
        if not u.get("zoo"):
            await message.channel.send("Nggak ada hewan buat dijual!")
            return
        # jual 1 hewan random
        hewan = random.choice(list(u["zoo"].keys()))
        u["zoo"][hewan] -= 1
        if u["zoo"][hewan] <= 0:
            del u["zoo"][hewan]
        tier = get_tier_of(hewan)
        dapet = TIER_POINT[tier] * random.randint(5, 15)
        u["cowoncy"] += dapet
        save()
        await message.channel.send(f"💸 {message.author.mention} jual **{hewan}** (Tier {tier}) dapet **{dapet} cowoncy**! Saldo: {u['cowoncy']}")

    elif cmd == "buy":
        if u["cowoncy"] < 500:
            await message.channel.send(f"Saldo kurang! Butuh 500, kamu cuma {u['cowoncy']}")
            return
        u["cowoncy"] -= 500
        hewan, tier = roll_hewan()
        u["zoo"][hewan] = u["zoo"].get(hewan, 0) + 1
        save()
        await message.channel.send(f"🛒 {message.author.mention} beli hewan **{hewan}** (Tier {tier}) 500 cowoncy! Saldo: {u['cowoncy']}")

    elif cmd == "coinflip":
        if len(args) < 3:
            await message.channel.send(f"Cara: `{p}coinflip 100 heads` atau `{p[0]}c 100 heads`")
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
            await message.channel.send(f"Cara: `{p}slots 100`")
            return
        try:
            bet = int(args[1])
        except:
            await message.channel.send("Bet harus angka!")
            return
        if bet > u["cowoncy"] or bet <= 0:
            await message.channel.send("Bet nggak valid!")
            return
        SLOT = ["🍒", "🍋", "🍇", "💎", "⭐", "🔔", "🍀"]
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
        zoo = u.get("zoo", {})
        total = sum(zoo.values())
        await message.channel.send(f"🎒 **Inventory {message.author.display_name}:**\n💰 Cowoncy: {u['cowoncy']}\n🦁 Total Hewan: {total}\n⭐ Level: {u['level']} (XP: {u['xp']})\n💍 Menikah: {u['married'] or 'Jomblo'}")

    elif cmd == "profile":
        total = sum(u.get("zoo", {}).values())
        await message.channel.send(f"👤 **Profile {message.author.display_name}**\n💰 Cowoncy: {u['cowoncy']}\n⭐ Level: {u['level']} | XP: {u['xp']}\n🦁 Zoo: {total} hewan\n💍 Status: {u['married'] or 'Jomblo'}")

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
        await message.channel.send(f"Prefix sekarang: **`{p}`**")

    elif cmd == "help":
        await message.channel.send(f"**veLsky Bot ✨ | Prefix: `{p}`**\n\n**SINGKAT:**\n`{p[0]}h` = hunt | `{p[0]}z` = zoo | `{p[0]}b` = battle | `{p[0]}p` = pray\n`{p[0]}d` = daily | `{p[0]}a` = bal | `{p[0]}s` = sell\n\n**TIER ZOO:**\nC = Common | U = Uncommon | R = Rare | E = Epic\nS = Special | M = Mythical | G = Gem | L = Legendary\n\n**PANJANG:**\n`{p}hunt` `{p}zoo` `{p}battle` `{p}pray` `{p}daily` `{p}bal`\n`{p}coinflip 100 heads` `{p}slots 100` `{p}buy` `{p}sell`\n`{p}profile` `{p}inv` `{p}top`\n\n**GANTI PREFIX:** `vel prefix v` -> jadi `vh`, `vz`")

client.run(os.getenv("TOKEN"))
