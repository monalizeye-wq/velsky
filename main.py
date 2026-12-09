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

# Semua kata yang dianggap minta gambar
GAMBAR_KEYWORDS = [
    "buatkan gambar", "bikin gambar", "buat gambar", 
    "buatin gambar", "buatin", "buatkan", "bikin", 
    "gambar", "draw", "gambarkan", "image", "lukis",
    "buatin foto", "buatkan foto"
]

def bersihin_prompt(text):
    # Hapus mention <@123456> dan <@!123456>
    text = re.sub(r'<@!?\d+>', '', text)
    # Hapus kata sampah
    for kata in ["buatkan gambar", "bikin gambar", "buat gambar", "buatin gambar", "buatin foto", "buatkan foto", "buatkan", "buatin", "bikin", "buat", "gambar", "draw", "gambarkan", "image", "lukis", "tolong", "dong", "ya", "please", "pls"]:
        text = text.replace(kata, " ")
    # Hapus spasi double
    text = re.sub(r'\s+', ' ', text).strip()
    return text

@client.event
async def on_ready():
    print(f"veLsky AI {client.user} online! Auto Reply ON")

@client.event
async def on_message(message):
    if message.author == client.user or message.author.bot:
        return
    
    content = message.content.strip()
    if not content:
        return

    content_lower = content.lower()

    # ===== 1. GAMBAR - CEK DULU =====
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

        async with message.channel.typing():
            try:
                encoded = urllib.parse.quote(prompt_gambar)
                seed = random.randint(1, 999999)
                # Model flux, paling stabil
                image_url = f"https://image.pollinations.ai/prompt/{encoded}?model=flux&width=1024&height=1024&seed={seed}&nologo=true&enhance=true"

                # Cara 1: Kirim sebagai Embed (biar cakep)
                e = discord.Embed(title=f"🎨 {prompt_gambar}", description=f"Diminta oleh {message.author.mention}", color=0x9B59B6)
                e.set_image(url=image_url)
                e.set_footer(text="veLsky AI • Pollinations Flux")
                await message.channel.send(embed=e)

                # Cara 2: Kirim link langsung juga, biar kalau embed gagal tetep bisa dibuka
                # Kita kirim sebagai pesan biasa, Discord otomatis preview gambarnya
                # await message.channel.send(image_url)

            except Exception as e:
                print("ERROR GAMBAR:", e)
                await message.channel.send("Gagal bikin gambar, coba lagi ya! Coba prompt yang lebih simpel, misal `buatin gambar kucing`")
        return

    # ===== 2. AUTO REPLY CHAT - BALES SEMUA, NGGAK USAH MENTION =====
    # Biar nggak bales command bot lain yang pakai prefix ! / / / vel
    if content_lower.startswith(("!", "/", "vel ", "vh", "vz", "v ")):
        return

    # Biar nggak bales pesan yang cuma emoji / stiker doang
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
                    # Kalau error 404 / kosong, coba lagi dengan model lain
                    if not jawaban or len(jawaban) < 2 or "404" in jawaban or "Not Found" in jawaban:
                        # Coba cara ke-2 pakai OpenAI endpoint
                        async with session.get(f"https://text.pollinations.ai/{urllib.parse.quote(pertanyaan)}?model=openai", timeout=30) as resp2:
                            jawaban = await resp2.text()
                    
                    if not jawaban or len(jawaban) < 2:
                        await message.channel.send("Aduh AI-nya lagi bengong, coba tanya lagi ya!")
                        return

                    # Bersihin jawaban kalau ada sampah
                    jawaban = jawaban.strip()
                    chat_history[uid].append({"q": pertanyaan, "a": jawaban})
                    # Batasin history biar nggak numpuk
                    if len(chat_history[uid]) > 10:
                        chat_history[uid] = chat_history[uid][-10:]

                    if len(jawaban) > 1900:
                        # Kirim per potong kalau kepanjangan
                        for i in range(0, len(jawaban), 1900):
                            await message.channel.send(jawaban[i:i+1900])
                    else:
                        await message.channel.send(jawaban)
        except Exception as e:
            print("ERROR AI:", e)
            await message.channel.send("Waduh error, coba lagi ya!")

client.run(os.getenv("TOKEN"))
