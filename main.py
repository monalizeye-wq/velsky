import discord
import os
import aiohttp
import urllib.parse
import random

intents = discord.Intents.default()
intents.message_content = True
intents.members = True
client = discord.Client(intents=intents)

GEMINI_KEY = os.getenv("GEMINI_API_KEY")

# Simpan history chat per user biar nyambung
chat_history = {}

# Kata kunci buat deteksi gambar
GAMBAR_KEYWORDS = ["buatkan gambar", "bikin gambar", "buat gambar", "gambar", "draw", "gambarkan", "buatin gambar", "image", "lukis"]

@client.event
async def on_ready():
    print(f"veLsky AI {client.user} online! Mode: Langsung Chat")

@client.event
async def on_message(message):
    if message.author == client.user:
        return

    # Biar bot nggak bales bot lain
    if message.author.bot:
        return

    content = message.content.strip()
    if not content:
        return

    content_lower = content.lower()

    # ===== CEK APAKAH MINTA GAMBAR =====
    is_gambar = False
    prompt_gambar = content
    for kw in GAMBAR_KEYWORDS:
        if kw in content_lower:
            is_gambar = True
            # Hapus kata "buatkan gambar" nya, sisain promptnya aja
            # "buatkan gambar kucing astronot" -> "kucing astronot"
            prompt_gambar = content_lower.replace(kw, "").strip()
            # Kalau promptnya kosong, pakai content asli
            if not prompt_gambar:
                prompt_gambar = content
            break

    # ===== KALAU MINTA GAMBAR =====
    if is_gambar:
        if not prompt_gambar or len(prompt_gambar) < 2:
            await message.channel.send("Mau gambar apa? Contoh: `buatkan gambar kucing astronot`")
            return
        async with message.channel.typing():
            try:
                # Pakai Pollinations, gratis, tanpa API key
                encoded = urllib.parse.quote(prompt_gambar)
                # Random seed biar gambarnya beda-beda tiap minta
                seed = random.randint(1, 999999)
                image_url = f"https://image.pollinations.ai/prompt/{encoded}?width=1024&height=1024&seed={seed}&nologo=true&enhance=true"
                
                e = discord.Embed(title=f"🎨 {prompt_gambar}", color=0x9B59B6)
                e.set_image(url=image_url)
                e.set_footer(text=f"veLsky AI • diminta oleh {message.author.display_name}")
                await message.channel.send(embed=e)
            except Exception as e:
                await message.channel.send(f"Gagal bikin gambar, coba lagi! ({e})")
        return

    # ===== KALAU CHAT BIASA, LANGSUNG JAWAB AI =====
    # Biar nggak bales semua chat di server rame, bot cuma bales kalau:
    # 1. Di DM, atau
    # 2. Di-mention, atau
    # 3. Di channel yang namanya ada "ai" / "velsky" / "chat"
    # Kalau mau bot bales SEMUA chat di server, hapus pengecekan ini
    is_dm = isinstance(message.channel, discord.DMChannel)
    is_mentioned = client.user in message.mentions
    channel_name = getattr(message.channel, 'name', '').lower()
    is_ai_channel = any(k in channel_name for k in ["ai", "velsky", "chat", "bot"])

    if not (is_dm or is_mentioned or is_ai_channel):
        return

    # Hapus mention kalau ada, biar AI nggak bingung
    pertanyaan = content.replace(f"<@{client.user.id}>", "").strip()
    if not pertanyaan:
        await message.channel.send(f"Halo {message.author.mention}! Mau nanya apa? Atau mau gambar? Ketik aja `buatkan gambar kucing`")
        return

    async with message.channel.typing():
        try:
            # Ambil history biar nyambung
            uid = str(message.author.id)
            if uid not in chat_history:
                chat_history[uid] = []
            # Simpan 6 chat terakhir aja biar nggak kepanjangan
            history_text = ""
            for h in chat_history[uid][-6:]:
                history_text += f"User: {h['q']}\nAI: {h['a']}\n"

            full_prompt = f"""Kamu adalah veLsky, AI yang ramah, lucu, santai, gaya bahasa anak Indonesia, pakai bahasa gaul tapi sopan. Jawab singkat, maksimal 3 paragraf, jangan terlalu panjang. Jangan bilang kamu adalah Meta AI atau Gemini.

Riwayat chat:
{history_text}

User sekarang nanya: {pertanyaan}

Jawab dengan gaya veLsky:"""

            async with aiohttp.ClientSession() as session:
                url = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-2.0-flash:generateContent?key={GEMINI_KEY}"
                payload = {"contents": [{"parts": [{"text": full_prompt}]}]}
                async with session.post(url, json=payload) as resp:
                    hasil = await resp.json()
                    if "candidates" not in hasil:
                        await message.channel.send("AI lagi error, coba lagi bentar ya!")
                        print(hasil)
                        return
                    jawaban = hasil["candidates"][0]["content"]["parts"][0]["text"]
                    # Simpan ke history
                    chat_history[uid].append({"q": pertanyaan, "a": jawaban})
                    # Potong kalau kepanjangan (Discord limit 2000)
                    if len(jawaban) > 1900:
                        jawaban = jawaban[:1900] + "..."
                    await message.channel.send(jawaban)
        except Exception as e:
            print(e)
            await message.channel.send("Waduh AI-nya lagi error, coba lagi ya!")

client.run(os.getenv("TOKEN"))
