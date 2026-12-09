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
GROQ_KEY = os.getenv("GROQ_API_KEY", "")
POLLINATIONS_KEY = os.getenv("POLLINATIONS_KEY", "")

GAMBAR_KEYWORDS = ["buatkan gambar", "bikin gambar", "buat gambar", "buatin gambar", "buatin", "buatkan", "bikin", "gambar", "draw", "gambarkan", "image", "lukis", "buatin foto", "buatkan foto", "foto"]

def bersihin_prompt(text):
    text = re.sub(r'<@!?\d+>', '', text)
    for kata in ["buatkan gambar", "bikin gambar", "buat gambar", "buatin gambar", "buatin foto", "buatkan foto", "buatkan", "buatin", "bikin", "buat", "gambar", "draw", "gambarkan", "image", "lukis", "tolong", "dong", "ya", "please", "pls", "foto"]:
        text = text.replace(kata, " ")
    text = re.sub(r'\s+', ' ', text).strip()
    return text

def jawaban_lokal(pertanyaan):
    q = pertanyaan.lower()
    if "kata kata" in q or "kata-kata" in q or "quotes" in q or "motivasi" in q or "kata2" in q:
        return random.choice([
            "✨ Kata-kata hari ini: 'Jangan takut gagal, takutlah kalau nggak pernah nyoba sama sekali.'",
            "✨ Kata-kata hari ini: 'Capek itu wajar, yang nggak wajar itu nyerah padahal udah setengah jalan.'",
            "✨ Kata-kata hari ini: 'Kamu nggak harus jadi sempurna, cukup jadi versi terbaik dari dirimu kemarin.'",
            "✨ Kata-kata hari ini: 'Hari ini mungkin berat, tapi besok bisa jadi hari terbaikmu. Bertahan ya.'",
            "✨ Kata-kata hari ini: 'Jangan bandingin hidupmu sama orang lain, setiap orang punya waktunya sendiri.'",
            "✨ Kata-kata hari ini: 'Galau boleh, tapi jangan lupa makan. Hati boleh patah, perut jangan.'"
        ])
    if "galau" in q:
        return random.choice([
            "Galau kenapa? Cerita sini, aku dengerin kok. Jangan dipendem sendiri 😭",
            "Galau tuh wajar, sini cerita, siapa yang bikin galau?",
            "Udah, tarik napas dulu. Ceritain pelan-pelan, aku temenin sampe nggak galau lagi."
        ])
    if "cantik" in q or "ganteng" in q:
        return "Hehe makasih 😆 Tapi yang lebih cantik / ganteng tuh kamu yang lagi baca ini ✨"
    if "halo" in q or "hi" in q or "hai" in q or "hey" in q:
        return random.choice([
            "Halo juga! Lagi ngapain nih? Rebahan juga?",
            "Halo halo! Akhirnya nongol juga, lagi galau ya?",
            "Haiii! Kangen ya sama aku? 😆"
        ])
    if "tidur" in q or "ngantuk" in q or "ketiduran" in q or "mau tidur" in q:
        return random.choice([
            "Udah ngantuk ya? Tidur gih, besok cerita lagi. Jangan begadang mulu!",
            "Kalau ngantuk tidur aja, jangan dipaksain. Aku jagain kok 😴",
            "Tidur gih, udah malem. Mimpi indah ya!"
        ])
    if "capek" in q or "lelah" in q:
        return "Capek ya? Istirahat dulu gih, rebahan sambil dengerin lagu. Jangan terlalu dipaksain."
    if "kangen" in q:
        return "Kangen siapa nih? Spill dong, jangan disimpen sendiri 👀"
    if "bosen" in q or "bosan" in q:
        return "Bosen ya? Mau aku ceritain joke receh? Atau mau aku bikinin gambar? Tag aku aja `buatin gambar kucing`"
    if "joke" in q or "lucu" in q or "lawak" in q or "gombal" in q:
        return random.choice([
            "Kenapa ayam nyebrang jalan? Karena dia mau ke seberang. 😭 Maaf garing.",
            "Apa bedanya kamu sama wifi? Kalau wifi bisa dicari, kalau kamu selalu dicari-cari di pikiranku. Eakkk.",
            "Kenapa kucing takut sama komputer? Karena ada mouse-nya. 😭",
            "Kamu tau nggak bedanya kamu sama bintang? Kalau bintang di langit, kalau kamu di hati aku. Eakkk ✨"
        ])
    if "anjir" in q or "anjay" in q or "wkwk" in q or "lol" in q:
        return random.choice([
            "Anjir kenapa? Kaget ya? Cerita dong 😭",
            "Wkwkwk kenapa anjir? Ada apa sih?",
            "Anjirrr, spill dong ada apa!"
        ])
    if "siapa kamu" in q or "kamu siapa" in q or "nama kamu" in q:
        return "Aku veLsky! AI buatan kamu sendiri, temen ngobrol + temen bikin gambar. Tag aku aja kalau mau ngobrol!"
    if "makan" in q or "lapar" in q or "laper" in q:
        return "Laper ya? Makan gih, jangan ditahan-tahan. Makan apa nih enaknya? Mie goreng?"
    return random.choice([
        "Oalah gitu, terus terus? Cerita lagi dong, aku penasaran 👀",
        "Hmm menarik, lanjut dong ceritanya!",
        "Iya kah? Terus gimana? Aku dengerin kok.",
        "Waduh, terus kamu gimana? Cerita lagi dong!"
    ])

async def tanya_ai(pertanyaan, history_text):
    system_prompt = "Kamu adalah veLsky, AI yang ramah, lucu, santai, gaya bahasa anak Indonesia, gaul tapi sopan, suka pakai emoji dikit. Jawab singkat, maksimal 3 paragraf. Jangan bilang kamu Meta AI. Kamu adalah veLsky."
    messages = [
        {"role": "system", "content": system_prompt},
        {"role": "user", "content": f"Riwayat:\n{history_text}\nUser: {pertanyaan}"}
    ]
    if GROQ_KEY:
        try:
            async with aiohttp.ClientSession() as session:
                async with session.post("https://api.groq.com/openai/v1/chat/completions",
                    json={"model": "openai/gpt-oss-120b", "messages": messages, "max_tokens": 500, "temperature": 0.8},
                    headers={"Authorization": f"Bearer {GROQ_KEY}", "Content-Type": "application/json"}, timeout=20) as resp:
                    if resp.status == 200:
                        data_json = await resp.json()
                        jawaban = data_json["choices"][0]["message"]["content"]
                        if jawaban and len(jawaban) > 2:
                            return jawaban.strip()
                    else:
                        print("GROQ STATUS:", resp.status)
        except Exception as e:
            print("GROQ ERROR:", e)
    try:
        async with aiohttp.ClientSession() as session:
            headers = {"Content-Type": "application/json"}
            if POLLINATIONS_KEY:
                headers["Authorization"] = f"Bearer {POLLINATIONS_KEY}"
            async with session.post("https://text.pollinations.ai/openai",
                json={"model": "openai", "messages": messages, "max_tokens": 500},
                headers=headers, timeout=20) as resp:
                if resp.status == 200:
                    data_json = await resp.json()
                    jawaban = data_json["choices"][0]["message"]["content"]
                    if jawaban and len(jawaban) > 2:
                        return jawaban.strip()
    except Exception as e:
        print("POLLI ERROR:", e)
    return jawaban_lokal(pertanyaan)

@client.event
async def on_ready():
    print(f"veLsky AI {client.user} online! Versi Publik Mention ON")

@client.event
async def on_message(message):
    if message.author == client.user or message.author.bot:
        return
    content = message.content.strip()
    if not content:
        return
    content_lower = content.lower()
    mention = message.author.mention

    # ===== KUNCI PUBLIK: CUMA BALES KALAU DI-MENTION ATAU DI DM =====
    is_dm = isinstance(message.channel, discord.DMChannel)
    is_mentioned = client.user in message.mentions
    if not (is_dm or is_mentioned):
        return

    # ===== GAMBAR - HARUS MENTION JUGA =====
    is_gambar = False
    for kw in GAMBAR_KEYWORDS:
        if kw in content_lower:
            is_gambar = True
            break
    if is_gambar:
        prompt_gambar = bersihin_prompt(content_lower)
        if len(prompt_gambar) < 2:
            await message.reply(f"{mention} Mau gambar apa? Contoh: `@veLsky buatin gambar kucing astronot`")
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
                    if resp.status in [503, 429]:
                        await loading_msg.edit(content=f"{mention} 😭 Server gambarnya lagi penuh, coba lagi 10 detik lagi ya!\nKetik lagi: `@veLsky buatin gambar {prompt_gambar}`")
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

    # ===== CHAT - MENTION ONLY =====
    if content_lower.startswith(("!", "/", "vel ", "vh", "vz", "v ")):
        return
    if len(content) < 2:
        return
    pertanyaan = re.sub(r'<@!?\d+>', '', content).strip()
    if not pertanyaan:
        await message.reply(f"{mention} Halo! Mau nanya apa? Tag aku aja kayak `@veLsky kasih kata kata hari ini`")
        return

    async with message.channel.typing():
        try:
            uid = str(message.author.id)
            if uid not in chat_history:
                chat_history[uid] = []
            history_text = ""
            for h in chat_history[uid][-4:]:
                history_text += f"User: {h['q']}\nAI: {h['a']}\n"
            jawaban = await tanya_ai(pertanyaan, history_text)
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
            await message.reply(f"{mention} {jawaban_lokal(pertanyaan)}")

client.run(os.getenv("TOKEN"))
