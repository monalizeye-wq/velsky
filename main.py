import discord
import os
import aiohttp
import urllib.parse
import random

intents = discord.Intents.default()
intents.message_content = True
intents.members = True
client = discord.Client(intents=intents)

chat_history = {}
GAMBAR_KEYWORDS = ["buatkan gambar", "bikin gambar", "buat gambar", "gambar", "draw", "gambarkan", "buatin gambar", "image", "lukis"]

@client.event
async def on_ready():
    print(f"veLsky AI {client.user} online!")

@client.event
async def on_message(message):
    if message.author == client.user or message.author.bot:
        return
    content = message.content.strip()
    if not content:
        return
    content_lower = content.lower()

    # ===== GAMBAR =====
    is_gambar = False
    prompt_gambar = content
    for kw in GAMBAR_KEYWORDS:
        if kw in content_lower:
            is_gambar = True
            prompt_gambar = content_lower.replace(kw, "").strip()
            if not prompt_gambar:
                prompt_gambar = content
            break

    if is_gambar:
        if len(prompt_gambar) < 2:
            await message.channel.send("Mau gambar apa? Contoh: `buatkan gambar kucing astronot`")
            return
        async with message.channel.typing():
            try:
                encoded = urllib.parse.quote(prompt_gambar)
                seed = random.randint(1, 999999)
                image_url = f"https://image.pollinations.ai/prompt/{encoded}?width=1024&height=1024&seed={seed}&nologo=true&enhance=true"
                e = discord.Embed(title=f"🎨 {prompt_gambar}", color=0x9B59B6)
                e.set_image(url=image_url)
                e.set_footer(text=f"veLsky AI • diminta oleh {message.author.display_name}")
                await message.channel.send(embed=e)
            except Exception as e:
                print(e)
                await message.channel.send("Gagal bikin gambar, coba lagi!")
        return

    # ===== CHAT - BALES SEMUA, NGGAK USAH MENTION / CHANNEL KHUSUS =====
    is_dm = isinstance(message.channel, discord.DMChannel)
    is_mentioned = client.user in message.mentions
    # Kalau di server #general, cuma bales kalau di-mention, biar nggak spam
    # Kalau di DM, langsung bales
    if not (is_dm or is_mentioned):
        # Kalau mau bales SEMUA chat di #general juga, hapus 3 baris if ini
        # Tapi saran aku, di server rame mending mention aja
        return

    pertanyaan = content.replace(f"<@{client.user.id}>", "").strip()
    if not pertanyaan:
        await message.channel.send(f"Halo {message.author.mention}! Mau nanya apa? Atau `buatkan gambar kucing`")
        return

    async with message.channel.typing():
        try:
            uid = str(message.author.id)
            if uid not in chat_history:
                chat_history[uid] = []
            history_text = ""
            for h in chat_history[uid][-4:]:
                history_text += f"User: {h['q']}\nAI: {h['a']}\n"

            prompt = f"Kamu adalah veLsky, AI ramah, lucu, gaya anak Indonesia, gaul tapi sopan. Jawab singkat, max 3 paragraf. Jangan bilang kamu Meta AI.\nRiwayat:\n{history_text}\nUser: {pertanyaan}\nveLsky:"

            # Pakai Pollinations Text API - GRATIS, TANPA KEY
            encoded = urllib.parse.quote(prompt)
            url = f"https://text.pollinations.ai/{encoded}?model=openai"

            async with aiohttp.ClientSession() as session:
                async with session.get(url) as resp:
                    jawaban = await resp.text()
                    if not jawaban or len(jawaban) < 2:
                        await message.channel.send("AI lagi bengong, coba lagi ya!")
                        return
                    chat_history[uid].append({"q": pertanyaan, "a": jawaban})
                    if len(jawaban) > 1900:
                        jawaban = jawaban[:1900] + "..."
                    await message.channel.send(jawaban)
        except Exception as e:
            print("ERROR AI:", e)
            await message.channel.send("Waduh error, coba lagi ya!")

client.run(os.getenv("TOKEN"))
