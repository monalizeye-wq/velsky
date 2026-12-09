import discord
import os
import aiohttp
import urllib.parse
import random
import re

intents = discord.Intents.default()
intents.message_content = True
intents.members = True
client = discord.Client(intents=intents)

chat_history = {}

GAMBAR_KEYWORDS = [
    "buatkan gambar", "bikin gambar", "buat gambar",
    "buatin gambar", "buatin", "buatkan", "bikin",
    "gambar", "draw", "gambarkan", "image", "lukis",
    "buatin foto", "buatkan foto", "foto"
]

def bersihin_prompt(text):
    text = re.sub(r'<@!?\d+>', '', text)
    for kata in ["buatkan gambar", "bikin gambar", "buat gambar", "buatin gambar", "buatin foto", "buatkan foto", "buatkan", "buatin", "bikin", "buat", "gambar", "draw", "gambarkan", "image", "lukis", "tolong", "dong", "ya", "please", "pls", "foto"]:
        text = text.replace(kata, " ")
    text = re.sub(r'\s+', ' ', text).strip()
    return text

@client.event
async def on_ready():
    print(f"veLsky AI {client.user} online! Auto Reply + Turbo Image ON")

@client.event
async def on_message(message):
    if message.author == client.user or message.author.bot:
        return

    content = message.content.strip()
    if not content:
        return

    content_lower = content.lower()

    # ===== 1. GAMBAR - TURBO CEPET =====
    is_gambar = False
    for kw in GAMBAR_KEYWORDS:
        if kw in content_lower:
            is_gambar = True
            break

    if is_gambar:
        prompt_gambar = bersihin_prompt(content_lower)

        if len(prompt_gambar) < 2:
            await message.channel.send("Mau gambar apa? Contoh: `buatin gambar kucing astronot`")
            return

        # Pesan loading biar tau bot lagi kerja
        loading_msg = await message.channel.send(f"🎨 Lagi bikin gambar **{prompt_gambar}**... tunggu 5-10 detik ya {message.author.mention} ⏳")

        try:
            encoded = urllib.parse.quote(prompt_gambar)
            seed = random.randint(1, 999999)
            # TURBO = 3x lebih cepet dari FLUX, ukuran 768 biar cepet ke-load di HP
            image_url = f"https://image.pollinations.ai/prompt/{encoded}?model=turbo&width=768&height=768&seed={seed}&nologo=true&enhance=true"

            e = discord.Embed(title=f"🎨 {prompt_gambar}", description=f"Diminta oleh {message.author.mention}", color=0x9B59B6)
            e.set_image(url=image_url)
            e.set_footer(text="veLsky AI • Turbo - Cepet!")
            await message.channel.send(embed=e)
            await loading_msg.delete()

        except Exception as e:
            print("ERROR GAMBAR:", e)
            try:
                await loading_msg.edit(content="Gagal bikin gambar, coba lagi ya! Coba prompt yang lebih simpel.")
            except:
                pass
        return

    # ===== 2. AUTO REPLY CHAT - BALES SEMUA =====
    if content_lower.startswith(("!", "/", "vel ", "vh", "vz", "v ")):
        return
    if len(content) < 2:
        return

    pertanyaan = re.sub(r'<@!?\d+>', '', content).strip()
    if not pertanyaan:
        return

    async with message.channel.typing():
        try:
            uid = str(message.author.id)
            if uid not in chat_history:
                chat_history[uid] = []

            history_text = ""
            for h in chat_history[uid][-4:]:
                history_text += f"User: {h['q']}\nAI: {h['a']}\n"

            prompt = f"Kamu adalah veLsky, AI yang ramah, lucu, santai, gaya bahasa anak Indonesia, gaul tapi sopan, suka pakai emoji dikit. Jawab singkat, maksimal 3 paragraf, jangan terlalu panjang. Jangan bilang kamu Meta AI atau Gemini. Kamu adalah veLsky.\n\nRiwayat:\n{history_text}\nUser: {pertanyaan}\nveLsky:"

            encoded = urllib.parse.quote(prompt)
            url = f"https://text.pollinations.ai/{encoded}"

            async with aiohttp.ClientSession() as session:
                async with session.get(url, timeout=30) as resp:
                    jawaban = await resp.text()
                    if not jawaban or len(jawaban) < 2 or "404" in jawaban or "Not Found" in jawaban:
                        async with session.get(f"https://text.pollinations.ai/{urllib.parse.quote(pertanyaan)}?model=openai", timeout=30) as resp2:
                            jawaban = await resp2.text()

                    if not jawaban or len(jawaban) < 2:
                        await message.channel.send("Aduh AI-nya lagi bengong, coba tanya lagi ya!")
                        return

                    jawaban = jawaban.strip()
                    chat_history[uid].append({"q": pertanyaan, "a": jawaban})
                    if len(chat_history[uid]) > 10:
                        chat_history[uid] = chat_history[uid][-10:]

                    if len(jawaban) > 1900:
                        for i in range(0, len(jawaban), 1900):
                            await message.channel.send(jawaban[i:i+1900])
                    else:
                        await message.channel.send(jawaban)
        except Exception as e:
            print("ERROR AI:", e)
            await message.channel.send("Waduh error, coba lagi ya!")

client.run(os.getenv("TOKEN"))
