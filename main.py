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
        data["users"][uid] = {"cowoncy": 1000, "gems": 0, "lootbox": 1, "last_hunt": 0, "last_daily": 0, "last_pray": 0, "zoo": {}, "married": None, "level": 1, "xp": 0, "hunt_count": 0, "weapon": "🗡️ Pedang Kayu"}
    if isinstance(data["users"][uid].get("zoo"), list):
        new_zoo = {}
        for h in data["users"][uid]["zoo"]:
            new_zoo[h] = new_zoo.get(h, 0) + 1
        data["users"][uid]["zoo"] = new_zoo
    if "gems" not in data["users"][uid]:
        data["users"][uid]["gems"] = 0
    if "lootbox" not in data["users"][uid]:
        data["users"][uid]["lootbox"] = 1
    if "weapon" not in data["users"][uid]:
        data["users"][uid]["weapon"] = "🗡️ Pedang Kayu"
    return data["users"][uid]

def save():
    with open("data.json", "w") as f:
        json.dump(data, f)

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
TIER_COLOR = {"C": 0x8B7355, "U": 0x95A5A6, "R": 0x3498DB, "E": 0x9B59B6, "S": 0xF1C40F, "M": 0xE74C3C, "G": 0x00FFD4, "L": 0xFF00FF}
TIER_CHANCE = [("C", 40), ("U", 25), ("R", 15), ("E", 10), ("S", 5), ("M", 3), ("G", 1.5), ("L", 0.5)]
WEAPONS = ["🗡️ Pedang Kayu", "⚔️ Pedang Besi", "🏹 Busur", "🔨 Palu", "🪓 Kapak", "💣 Bom", "🔫 Pistol", "🗡️ Katana", "⚡ Pedang Petir", "👑 Pedang Legendaris"]

def roll_hewan():
    r = random.uniform(0, 100)
    total = 0
    for tier, chance in TIER_CHANCE:
        total += chance
        if r <= total:
            return random.choice(TIER_HEWAN[tier]), tier
    return random.choice(TIER_HEWAN["C"]), "C"

def get_tier_of(hewan):
    for tier, lst in TIER_HEWAN.items():
        if hewan in lst:
            return tier
    return "C"

ALIAS = {"h": "hunt", "z": "zoo", "b": "battle", "p": "pray", "d": "daily", "s": "sell", "y": "buy", "c": "coinflip", "l": "slots", "i": "inv", "t": "top", "f": "profile", "a": "bal", "g": "hunt", "o": "lootbox", "e": "gems"}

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
    first = p[0]

    # ===== HUNT - EMBED KAYAK OWO =====
    if cmd == "hunt":
        sisa = 10 - (now - u["last_hunt"])
        if sisa > 0:
            e = discord.Embed(title="⏳ Capek!", description=f"{message.author.mention} tunggu **{int(sisa)} detik** lagi!", color=0xE74C3C)
            await message.channel.send(embed=e)
            return
        u["last_hunt"] = now
        u["hunt_count"] += 1
        jumlah = random.randint(5, 12)
        dapet_list = []
        dapet_cowoncy = random.randint(50, 300)
        u["cowoncy"] += dapet_cowoncy
        for _ in range(jumlah):
            hewan, tier = roll_hewan()
            u["zoo"][hewan] = u["zoo"].get(hewan, 0) + 1
            dapet_list.append(hewan)
        xp_dapet = random.randint(50, 150)
        u["xp"] += xp_dapet
        naik = False
        if u["xp"] >= u["level"] * 100:
            u["xp"] = 0
            u["level"] += 1
            naik = True
        # kadang dapet gems / lootbox
        extra = ""
        if random.random() < 0.2:
            u["gems"] += 1
            extra += "\n💎 +1 Gems!"
        if random.random() < 0.15:
            u["lootbox"] += 1
            extra += "\n📦 +1 Lootbox!"
        save()
        empowered = min(1000, u["hunt_count"] * 2)
        e = discord.Embed(title=f"🌱 {message.author.display_name} pergi hunt!", color=0x2ECC71)
        e.add_field(name="🌊 Hunt Empowered", value=f"[{empowered}/1000] 💙 [{empowered}/1000] 💎 [25/125] ⭐ [50/1250]", inline=False)
        e.add_field(name="🐾 Kamu dapet:", value=" ".join(dapet_list), inline=False)
        e.add_field(name="🎁 Hadiah", value=f"+{dapet_cowoncy} cowoncy | +{xp_dapet}xp{extra}\n💰 Saldo: {u['cowoncy']} | ⭐ Level: {u['level']}", inline=False)
        if naik:
            e.add_field(name="🎉 LEVEL UP!", value=f"Kamu sekarang Level {u['level']}!", inline=False)
        e.set_footer(text=f"veLsky • {first}h = hunt | {first}z = zoo")
        await message.channel.send(embed=e)

    # ===== ZOO - EMBED TIER =====
    elif cmd == "zoo":
        zoo = u.get("zoo", {})
        if not zoo:
            e = discord.Embed(title="🦁 Zoo Kosong!", description=f"{message.author.mention} hunt dulu pakai `{first}h`!", color=0xE74C3C)
            await message.channel.send(embed=e)
            return
        tier_counts = {t: 0 for t in ["C","U","R","E","S","M","G","L"]}
        zoo_points = 0
        for hewan, jumlah in zoo.items():
            tier = get_tier_of(hewan)
            tier_counts[tier] += jumlah
            zoo_points += jumlah * TIER_POINT[tier]
        e = discord.Embed(title=f"🌿 {message.author.display_name}'s zoo! 🌿", color=0x2ECC71)
        for tier in ["C","U","R","E","S","M","G","L"]:
            hewan_di_tier = [h for h in zoo.keys() if get_tier_of(h) == tier]
            if hewan_di_tier:
                hewan_str = " ".join([f"{h}`{zoo[h]:03d}`" for h in hewan_di_tier])
                e.add_field(name=f"{tier} - Tier {tier}", value=hewan_str, inline=False)
            else:
                e.add_field(name=f"{tier} - Tier {tier}", value="❓ `000`", inline=False)
        e.add_field(name="⭐ Zoo Points", value=f"**{zoo_points:,}**", inline=False)
        e.add_field(name="📊 Total", value=f"G-{tier_counts['G']}, L-{tier_counts['L']}, M-{tier_counts['M']}, S-{tier_counts['S']}, E-{tier_counts['E']}, R-{tier_counts['R']}, U-{tier_counts['U']}, C-{tier_counts['C']}", inline=False)
        e.set_footer(text=f"veLsky • {first}h = hunt | {first}s = jual hewan")
        await message.channel.send(embed=e)

    elif cmd == "battle":
        if not message.mentions:
            menang = random.choice([True, False])
            if menang:
                dapet = random.randint(100, 500)
                u["cowoncy"] += dapet
                save()
                e = discord.Embed(title="⚔️ BATTLE!", description=f"**{message.author.display_name} MENANG!**\n+{dapet} cowoncy! Saldo: {u['cowoncy']}", color=0x2ECC71)
            else:
                e = discord.Embed(title="⚔️ BATTLE!", description=f"**{message.author.display_name} KALAH!**\nSaldo: {u['cowoncy']}", color=0xE74C3C)
            await message.channel.send(embed=e)
            return
        lawan = message.mentions[0]
        pemenang = random.choice([message.author, lawan])
        dapet = random.randint(100, 500)
        if pemenang.id == message.author.id:
            u["cowoncy"] += dapet
            save()
            await message.channel.send(embed=discord.Embed(title="⚔️ BATTLE!", description=f"🏆 **{message.author.display_name}** MENANG lawan **{lawan.display_name}**!\n+{dapet} cowoncy!", color=0x2ECC71))
        else:
            lawan_data = get_user(lawan.id)
            lawan_data["cowoncy"] += dapet
            u["cowoncy"] = max(0, u["cowoncy"] - 100)
            save()
            await message.channel.send(embed=discord.Embed(title="⚔️ BATTLE!", description=f"🏆 **{lawan.display_name}** MENANG lawan **{message.author.display_name}**!\n+{dapet} cowoncy!", color=0x2ECC71))

    elif cmd == "pray":
        sisa = 5 - (now - u["last_pray"])
        if sisa > 0:
            await message.channel.send(f"⏳ Pray lagi dalam {int(sisa)} detik!")
            return
        u["last_pray"] = now
        dapet = random.randint(100, 1000)
        u["cowoncy"] += dapet
        save()
        await message.channel.send(embed=discord.Embed(title="🙏 Pray!", description=f"{message.author.mention} dapet **{dapet} cowoncy**!\nSaldo: {u['cowoncy']}", color=0xF1C40F))

    elif cmd == "daily":
        sisa = 20 - (now - u["last_daily"])
        if sisa > 0:
            await message.channel.send(f"⏳ Daily udah diklaim! Tunggu {int(sisa)} detik!")
            return
        u["last_daily"] = now
        u["cowoncy"] += 1000
        u["lootbox"] += 1
        save()
        await message.channel.send(embed=discord.Embed(title="🎁 Daily Reward!", description=f"{message.author.mention} dapet **1000 cowoncy** + **1 Lootbox**!\nSaldo: {u['cowoncy']}", color=0x9B59B6))

    elif cmd == "bal":
        total = sum(u.get("zoo", {}).values())
        e = discord.Embed(title=f"💰 {message.author.display_name}", description=f"**Cowoncy:** {u['cowoncy']}\n**Gems:** {u['gems']} 💎\n**Lootbox:** {u['lootbox']} 📦\n**Level:** {u['level']} | **Zoo:** {total} hewan\n**Weapon:** {u['weapon']}", color=0x3498DB)
        await message.channel.send(embed=e)

    elif cmd == "sell":
        if not u.get("zoo"):
            await message.channel.send("Nggak ada hewan buat dijual!")
            return
        hewan = random.choice(list(u["zoo"].keys()))
        u["zoo"][hewan] -= 1
        if u["zoo"][hewan] <= 0:
            del u["zoo"][hewan]
        tier = get_tier_of(hewan)
        dapet = TIER_POINT[tier] * random.randint(5, 15)
        u["cowoncy"] += dapet
        save()
        await message.channel.send(embed=discord.Embed(title="💸 Jual Hewan!", description=f"{message.author.mention} jual **{hewan}** (Tier {tier})\n+{dapet} cowoncy! Saldo: {u['cowoncy']}", color=0x2ECC71))

    elif cmd == "buy":
        if u["cowoncy"] < 500:
            await message.channel.send(f"Saldo kurang! Butuh 500, kamu cuma {u['cowoncy']}")
            return
        u["cowoncy"] -= 500
        hewan, tier = roll_hewan()
        u["zoo"][hewan] = u["zoo"].get(hewan, 0) + 1
        save()
        await message.channel.send(embed=discord.Embed(title="🛒 Beli Hewan!", description=f"{message.author.mention} beli **{hewan}** (Tier {tier})\n-500 cowoncy! Saldo: {u['cowoncy']}", color=0x3498DB))

    elif cmd == "lootbox":
        if u["lootbox"] <= 0:
            await message.channel.send(f"Nggak punya lootbox! Hunt / Daily dulu buat dapet lootbox!")
            return
        u["lootbox"] -= 1
        dapet_cowoncy = random.randint(500, 2000)
        dapet_gems = random.randint(1, 5)
        hewan, tier = roll_hewan()
        u["zoo"][hewan] = u["zoo"].get(hewan, 0) + 1
        u["cowoncy"] += dapet_cowoncy
        u["gems"] += dapet_gems
        # kadang dapet weapon baru
        weapon_txt = ""
        if random.random() < 0.3:
            new_weapon = random.choice(WEAPONS)
            u["weapon"] = new_weapon
            weapon_txt = f"\n⚔️ Weapon baru: **{new_weapon}**!"
        save()
        e = discord.Embed(title="📦 LOOTBOX DIBUKA!", description=f"{message.author.mention} dapet:\n💰 +{dapet_cowoncy} cowoncy\n💎 +{dapet_gems} Gems\n🐾 Hewan: **{hewan}** (Tier {tier}){weapon_txt}\n\nSisa Lootbox: {u['lootbox']}", color=0xF1C40F)
        await message.channel.send(embed=e)

    elif cmd == "gems":
        await message.channel.send(embed=discord.Embed(title="💎 Gems!", description=f"{message.author.mention} punya **{u['gems']} Gems**\nGems bisa dipake buat beli lootbox: `{first}buygems`", color=0x00FFD4))

    elif cmd == "coinflip":
        if len(args) < 3:
            await message.channel.send(f"Cara: `{p}coinflip 100 heads` atau `{first}c 100 heads`")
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
            await message.channel.send(embed=discord.Embed(title="🪙 Coinflip!", description=f"Hasil: **{hasil}**!\nMENANG +{bet}! Saldo: {u['cowoncy']}", color=0x2ECC71))
        else:
            u["cowoncy"] -= bet
            save()
            await message.channel.send(embed=discord.Embed(title="🪙 Coinflip!", description=f"Hasil: **{hasil}**!\nKALAH -{bet}! Saldo: {u['cowoncy']}", color=0xE74C3C))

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
            await message.channel.send(embed=discord.Embed(title="🎰 SLOTS!", description=f"**{teks}**\nJACKPOT! +{menang}! Saldo: {u['cowoncy']}", color=0xF1C40F))
        elif hasil[0] == hasil[1] or hasil[1] == hasil[2] or hasil[0] == hasil[2]:
            u["cowoncy"] += bet
            save()
            await message.channel.send(embed=discord.Embed(title="🎰 SLOTS!", description=f"**{teks}**\nLumayan! +{bet}! Saldo: {u['cowoncy']}", color=0x2ECC71))
        else:
            u["cowoncy"] -= bet
            save()
            await message.channel.send(embed=discord.Embed(title="🎰 SLOTS!", description=f"**{teks}**\nZonk! -{bet}! Saldo: {u['cowoncy']}", color=0xE74C3C))

    elif cmd == "inv":
        zoo = u.get("zoo", {})
        total = sum(zoo.values())
        e = discord.Embed(title=f"🎒 Inventory {message.author.display_name}", description=f"💰 Cowoncy: {u['cowoncy']}\n💎 Gems: {u['gems']}\n📦 Lootbox: {u['lootbox']}\n🦁 Total Hewan: {total}\n⚔️ Weapon: {u['weapon']}\n⭐ Level: {u['level']} (XP: {u['xp']})\n💍 Menikah: {u['married'] or 'Jomblo'}", color=0x9B59B6)
        await message.channel.send(embed=e)

    elif cmd == "profile":
        total = sum(u.get("zoo", {}).values())
        e = discord.Embed(title=f"👤 {message.author.display_name}", description=f"💰 Cowoncy: {u['cowoncy']}\n💎 Gems: {u['gems']} | 📦 Lootbox: {u['lootbox']}\n⭐ Level: {u['level']} | XP: {u['xp']}\n🦁 Zoo: {total} hewan\n⚔️ Weapon: {u['weapon']}\n💍 Status: {u['married'] or 'Jomblo'}", color=0x3498DB)
        await message.channel.send(embed=e)

    elif cmd == "top":
        sorted_users = sorted(data["users"].items(), key=lambda x: x[1]["cowoncy"], reverse=True)[:5]
        teks = ""
        for i, (uid, d) in enumerate(sorted_users, 1):
            teks += f"{i}. <@{uid}> - **{d['cowoncy']} cowoncy** (Lv {d.get('level',1)})\n"
        e = discord.Embed(title="🏆 TOP SULTAN veLsky", description=teks, color=0xF1C40F)
        await message.channel.send(embed=e)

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
        e = discord.Embed(title="✨ veLsky Bot - Mirip OwO!", description=f"Prefix: `{p}` | Alias: `{first}h` = hunt, `{first}z` = zoo", color=0x9B59B6)
        e.add_field(name="🌱 Hunt & Zoo", value=f"`{first}h` hunt | `{first}z` zoo\n`{first}s` sell | `{first}y` buy", inline=False)
        e.add_field(name="⚔️ Battle & Ekonomi", value=f"`{first}b` battle | `{first}p` pray | `{first}d` daily | `{first}a` bal", inline=False)
        e.add_field(name="🎰 Judi & Loot", value=f"`{first}c 100 heads` coinflip\n`{first}l 100` slots\n`{first}o` lootbox | `{first}e` gems", inline=False)
        e.add_field(name="👤 Sosial", value=f"`{first}f` profile | `{first}i` inv | `{first}t` top\n`{first}pat @temen` | `{first}marry @temen`", inline=False)
        e.add_field(name="⚙️ Prefix", value="`vel prefix v` -> jadi `vh`, `vz`\n`vel prefix !` -> jadi `!h`, `!z`\n`vel prefix vel` -> balik ke `vel hunt`", inline=False)
        e.set_footer(text="veLsky • Bikin sendiri, mirip OwO!")
        await message.channel.send(embed=e)

client.run(os.getenv("TOKEN"))
