import discord
import os
import aiohttp
import urllib.parse
import random
import re
import asyncio

intents = discord.Intents.default()
intents.message_content = True
intents.members = True
client = discord.Client(intents=intents)

chat_history = {}
POLLINATIONS_KEY = os.getenv("POLLINATIONS_KEY", "")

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
    print(f"veLsky AI {client.user} online! API Baru ON")

@client.event
async def on_message(message):
    if message.author == client.user or message.author.bot:
        return
    content = message.content.strip()
    if not content:
        return
    content_lower = content.lower()
    mention = message.author.mention

    # ===== 1. GAMBAR + MENTION - TURBO CEPET =====
    is_gambar = False
    for kw in GAMBAR_KEYWORDS:
        if kw in content_lower:
            is_gambar = True
            break

    if is_gambar:
        prompt_gambar = bersihin_prompt(content_lower)
        if len(prompt_gambar) < 2:
            await message.reply(f"{mention} Mau gambar apa? Contoh: `buatin gambar kucing astronot`")
            return
        loading_msg = await message.reply(f"{mention} 🎨 Lagi bikin gambar **{prompt_gambar}**... tunggu 5-10 detik ya ⏳")
        try:
            encoded = urllib.parse.quote(prompt_gambar)
            seed = random.randint(1, 999999)
            image_url = f"https://image.pollinations.ai/prompt/{encoded}?model=turbo&width=768&height=768&seed={seed}&nologo=true&enhance=true"
            headers = {}
            if POLLINATIONS_KEY:
                headers["Authorization"] = f"Bearer {POLLINATIONS_KEY}"
            async with aiohttp.ClientSession() as session:
                async with session.get(image_url, headers=headers, timeout=60) as resp:
                    if resp.status == 503 or resp.status == 429:
                        await loading_msg.edit(content=f"{mention} 😭 Server gambarnya lagi penuh banget, coba lagi 10 detik lagi ya!\nKetik lagi: `buatin gambar {prompt_gambar}`")
                        return
                    if resp.status != 200:
                        await loading_msg.edit(content=f"{mention} Gagal bikin gambar, coba lagi ya!")
                        return
            e = discord.Embed(title=f"🎨 {prompt_gambar}", description=f"Buat {mention} nih! ✨", color=0x9B59B6)
            e.set_image(url=image_url)
            e.set_footer(text=f"veLsky AI • Diminta oleh {message.author.display_name}")
            await message.reply(f"{mention} Nih gambarnya! 👇", embed=e)
            await loading_msg.delete()
        except Exception as e:
            print("ERROR GAMBAR:", e)
            try:
                await loading_msg.edit(content=f"{mention} Server gambarnya lagi sibuk, coba lagi 10 detik lagi ya!")
            except:
                pass
        return

    # ===== 2. AUTO REPLY CHAT + MENTION - API BARU POST =====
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

            system_prompt = "Kamu adalah veLsky, AI yang ramah, lucu, santai, gaya bahasa anak Indonesia, gaul tapi sopan, suka pakai emoji dikit. Jawab singkat, maksimal 3 paragraf. Jangan bilang kamu Meta AI. Kamu adalah veLsky."

            headers = {"Content-Type": "application/json"}
            if POLLINATIONS_KEY:
                headers["Authorization"] = f"Bearer {POLLINATIONS_KEY}"

            payload = {
                "model": "openai",
                "messages": [
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": f"Riwayat:\n{history_text}\nUser: {pertanyaan}"}
                ],
                "max_tokens": 500
            }

            jawaban = ""
            async with aiohttp.ClientSession() as session:
                async with session.post("https://text.pollinations.ai/openai", json=payload, headers=headers, timeout=30) as resp:
                    if resp.status == 200:
                        data_json = await resp.json()
                        try:
                            jawaban = data_json["choices"][0]["message"]["content"]
                        except:
                            jawaban = ""
                    else:
                        print("API ERROR STATUS:", resp.status)
                        jawaban = ""

            if not jawaban or len(jawaban) < 2 or "404" in jawaban:
                await message.reply(f"{mention} 😭 Waduh server AI-nya lagi sibuk, coba lagi 5 detik lagi ya!")
                return

            jawaban = jawaban.strip()
            chat_history[uid].append({"q": pertanyaan, "a": jawaban})
            if len(chat_history[uid]) > 10:
                chat_history[uid] = chat_history[uid][-10:]

            full_jawaban = f"{mention} {jawaban}"
            if len(full_jawaban) > 1900:
                await message.reply(full_jawaban[:1900])
                for i in range(1900, len(full_jawaban), 1900):
                    await message.channel.send(full_jawaban[i:i+1900])
            else:
                await message.reply(full_jawaban)

        except Exception as e:
            print("ERROR AI:", e)
            await message.reply(f"{mention} Waduh error, coba lagi ya!")

client.run(os.getenv("TOKEN"))
