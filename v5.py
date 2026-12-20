import discord
import asyncio
import random
import os
import io
import sys
import time
import re
import aiohttp
import requests
from datetime import datetime, timezone, timedelta

# --- BOT CONFIGURATION ---
OWNER_ID = 1231812641799012425
PREFIX = "-"
TOKENS = [
    "50239048706%3ATlxCGZe48gj1Jx%3A19%3AAYl4If5dswcsQxnOdt9wo5fkSEh7J8tCBObBEtnYMg",
    "50239048706%3AyJ2u2j4czuz8tc%3A27%3AAYkkg4mfGC56fy51rSIsciq0WsL3srmlboPIAYd3Qg"
]

active_clients = []
bot_online = {}

# --- STATE MANAGEMENT VARIABLES ---
co_keng_users = set()
autoreact_users = {}
autoreact_everyone = {} # channel_id -> [emojis]
saved_slots = {}

spam_tasks = {}
server_locks = {}
active_tasks = {}

current_delay = 0.9
pfp_delay_val = 10
pfp_spam_delay = 0.5
domain_delay_val = 0.5
BURST_LIMIT = 15
REST_TIME = 3.5
global_nc_delay = 0.9

# Swipe variables
swipe_active = {}
start_time = time.time()
destroy_active = {}
destroy_targets = {}

# --- SLIDE TEXTS (𝐀ɴꜱʜ Version) ---
SLIDE_TEXTS = [
    "𝙄𝙕𝙕𝘼𝙏 𝙆𝙍𝙊 𝙏𝙐𝙈𝙃𝘼𝙍𝙀 𝘽𝘼𝘼𝙋 𝐀ɴꜱʜ 𝙆𝙄 😑🙌🏾",
    "𝙂𝘼𝘿𝘿𝙃𝘼 𝘿𝙄𝙆𝙃𝘼 𝙆𝙃𝙊𝘿 𝘿𝙄𝙔𝘼 𝙏𝙀𝙍𝙄 𝙈𝘼𝘼 𝘿𝙄𝙆𝙃𝙄 𝘾𝙃𝙊𝘿 𝘿𝙄𝙔𝘼 🙊🤦🏾😂",
    "𝐀ɴꜱʜ 𝘽𝘿𝙈𝙊𝙎𝙃 𝙎𝙋𝙀𝘼𝙆𝙄𝙉𝙂 𝙁𝙍𝙊𝙈 𝙏𝙀𝙍𝙄 𝙈𝙆𝘽🤦🏾☎️ ",
    "𝘾𝙐𝘿𝙉𝘼 𝙈𝙉𝘼 𝙃𝘼𝙄 😩🤟🏻",
    "𝙏𝙀𝙍𝙄 𝙈𝘼𝘼 𝘾𝙊𝘿 𝙆𝙀 𝙈𝘼𝙍 𝘿𝙐𝙉𝙂𝘼 🤣🖕🏾",
    "𝙏𝙀𝙍𝙄 𝙈𝘼𝘼 𝘾𝙐𝘿 𝙍𝙃𝙄 𝙃𝘼𝙄 𝙉𝘼𝘾𝙃𝙊 👻🕺",
    "𝙃𝙔 𝘾𝙊𝙏𝙐 😉✌🏾",
    "𝙁𝘼𝙎𝙏 𝙇𝙄𝙆𝙃",
    "𝘾𝙐𝘿 𝙆𝙀 𝙈𝙍𝙂𝙔𝘼 𝙆𝙔𝘼 💀😹",
    "𝙃𝙇𝙒 𝙋𝙂𝙇 𝘽𝙃𝘼𝙂 𝙈𝙏 🏃‍♂️💨",
    "𝐀ɴꜱʜ 𝘾𝙃𝙊𝘿 𝙍𝙃𝘼 𝙃𝘼𝙄 TERI MAA KO👻🔥",
    "𝙏𝙀𝙍𝙄 𝙈𝘼𝘼 LAUDE PE❓",
    "𝙏𝙀𝙍𝙄 𝘽𝙃𝙀𝙉 𝙈𝘼𝙍𝘿𝙐 ❓",
    "𝙃𝙀𝙇𝙋 𝙃𝙀𝙇𝙋 𝙈𝙏 𝙆𝙍 𝘾𝙊𝙏𝙐 😩👍🏾",
    "𝙋𝙐𝙅𝘼 𝙆𝙍 𝙏𝙀𝙍E 𝘽𝘼𝘼𝙋  𝙆𝙄 🙏🏾🔥🙏🏾🔥🙏🏾🔥🙏🏾🔥",
    "𝙃𝙇𝙒 𝙃𝙇𝙒 𝙃𝘼𝙈𝙇𝘼 𝙃𝙊𝙂𝙔𝘼 𝙏𝙀𝙍𝙄 𝙈𝙆𝘽 𝙈𝙀 😱😂",
    "𝙏𝙀𝙍𝙄 𝘽𝙆𝘾 𝙈𝙀 𝘽𝙄𝙂𝘽𝙊𝙎𝙎 📺😆",
    "𝙃𝙇𝙒 𝙍𝙀𝙋𝙇𝙔 𝙁𝘼𝙎𝙏 ",
    "𝙁𝘼𝙎𝙏 𝙏𝙔𝙋𝙀 𝙆𝙍 𝘿𝘼𝙍 𝙈𝙏 😤⌨️",
    "𝙃𝙀𝙇𝙋 𝙃𝙀𝙇𝙋 𝙏𝙀𝙍𝙄 𝙈𝘼𝘼 𝘾𝙃𝙐𝘿 𝙂𝙔𝙄 😩",
    "𝐀ɴꜱʜ 𝘼𝘽𝘽𝙐"
]

# --- SWIPE TEXTS ---
SWIPE_TEXTS = [
    "YOUR MOM LOOKS SO DAMMMN SEXY 💀🥀",
    "I Like To Fuck You Sis+Mom Together Mix 🌚🥀",
    "You Retard fucking Bitch 💀",
    "Faggot MF 💀🥀",
    "Pussy Kid I'll Make Your Pussy More deeper 🌚🥀",
    "Sybau Bitch 💀🌚",
    "Stfu or else I'll Make your mom My Baby 🥀",
    "TERI MAA KI CHUT ME MERA GHODA 🐎🔥",
    "RANDI KE BACHE APNI MAA BACHA 🏃‍♂️💨",
    "TERI BEHEN KA BHOSDA FAAD DUNGA ⚡💥",
    "𝐀ɴꜱʜ KA LUND TERI MAA KE MUH ME 🍭🤣",
    "CHUP REH BSDK TERI MAA CHUD RAHI HAI 🤫🔥",
    "TERI MAA KI GAND ME DANDA 🦯💀",
    "APNI MAA KO BHEJ MERE PAAS 📩💋"
]

# --- SPAM2 LINES ---
SPAM2_LINES = [
    "╰┈➤𝐓ᴇʀɪ 𝐌ᴀ 𝐂ʜᴏᴅ 𝐃ᴜɴɢᴀ ────୨ৎ──── ʀₐₙᴅyₖₑ 😁🔥˚˖𓍢ִ໋❀",
    "‎ꫂ᭪݁ †℮ЯI MΛΛ 𝘬𝘢 𝘣𝘩𝘰𝘴𝘥𝘢𝘢𝘢 🤢🖐️❤️‍🔥ᝰ.ᐟ⠀ ⠀ ⠀ ⠀♱ ⠀",
    "ᥬᩤ 𝐓ᵤₘₗₒgₒ ₖᵢ ₘₐₐyₐ cₒd dᵤₙgₐ ⏔⏔⏔ ꒰ ᧔ෆ᧓ ꒱ ⏔⏔⏔ 🎀⤷ ゛ ˎˊ˗",
    "𑣲 ꪮꪗ ᥴʜᵤρ 𝗧ꫀ𝘳𝓲 ꪑꫝꫝ ꪑꫀ𝘳𝓲  𝘳ꪊꪀᦔꪗꪗ 🧸ྀིᶻ 𝗓 𐰁",
    "𐙚⋆°🦢｡⋆♡ṭєяı ɞѧһєṅ ҡı һȏṭ ċһȗԀѧıı 🌸💮ꉂ(˵˃ ᗜ ˂˵)"
]

# --- MASSSPAM LINES ---
MASSSPAM_LINES = [
    "I will put motorcyle inside your mom pussy",
    "get a life kiddo",
    "Faggot",
    "I will cum inside your mom",
    "I will fuck your mom at 4am",
    "messing with dad? awww noo",
    "you deserve a cumshot baby",
    "yo shitty face",
    "yo mom getting fucked so bad",
    "You look like frog",
    "kidd yk this is how i got yo mom",
    "Get fucked bitch",
    "sybauu kidddd",
    "get the fuck off",
    "ride on my dick i enjoy it a lot",
    "enough ? now get of my dick",
    "Stfu nigger",
    "I fucked your mom bitch",
    "bullshits",
    "Nigga",
    "Bitch shut your nasty ass up",
    "Stay down bitch",
    "dickhead suck my cock"
]

# --- UPDATED GIF SPAM LINKS ---
GIF_SPAM_LINKS = [
    "https://tenor.com/view/idleglance-amv-anime-edit-bleach-ichigo-gif-26343607",
    "https://tenor.com/view/cartenon-temple-sung-jin-woo-solo-leveling-god-smile-gif-88420222071333923",
    "https://tenor.com/view/sungjinwoo-sung-jin-woo-aura-solo-leveling-solo-leveling-season-2-gif-16949607708403842969",
    "https://tenor.com/view/mui-goku-manga-aura-gif-27646920",
    "https://tenor.com/view/mob-psycho-season3-mob-psycho-shigeo-shigeo-kageyama-mob-gif-26873452",
    "https://tenor.com/view/yuji-itadori-jjk-yuji-angry-yuji-aura-yuji-evil-gif-4984356844537238872",
    "https://tenor.com/view/jujutsu-kaisen-jujutsu-itadori-itadori-yuji-yuji-itadori-gif-5672321367206625996",
    "https://tenor.com/view/sung-jin-woo-solo-leveling-murderous-stance-aura-gif-11407273526344014249",
    "https://tenor.com/view/jujutsu-kaisen-anime-itadori-gif-22395617"
]

# --- SPAM4 PATTERNS ---
FILL_PATTERNS = [
    "CHIDIYA CHADI PED PE USNE DIYA MOOT {text} KI MA KI XHUT" + "{filler}" * 1200 + "CHIDIYA CHADI PED PE USNE DIYA MOOT {text} KI MA KI XHUT",
    "{text} TUM SAB KA BAAP 𝐀ɴꜱʜ KE ALAWA KOI HO SKTA HE KYA?>" + "{filler}" * 1200 + "{text} TUM SAB KA BAAP 𝐀ɴꜱʜ KE ALAWA KOI HO SKTA HE KYA?>",
    "MATKE ME NAHI THA PANI {text} KI MAA NIKLI RANDIYO KI RANI" + "{filler}" * 1200 + "MATKE ME NAHI THA PANI {text} KI MAA NIKLI RANDIYO KI RANI",
    "JHARNE ME THA EK JHIL {text} KI MAA KA XHUT KHALIYA EK CHIL" + "{filler}" * 1200 + "JHARNE ME THA EK JHIL {text} KI MAA KA XHUT KHALIYA EK CHIL"
]

# --- WORD ARRAYS AND ASSET SETS ---
GCNC_WORDS = ["ᦔɪᥴᴋʜᴇꫝᦔ", "ᥴᴏᥴᴋꪗʜꫀʜᦔ", "ꪀɪɢɢᴇʀ", "ßɪᴛᥴʜ", "ғꪊᥴᴋꫀᴅ ᴜρ", "sꪶᴜᴛ ", "ηᴜᴍɞ"]
GCNC_EMOJIS = ["⚡"]

SRVR_WORDS = ["मादरचोद", "बहनचोद", "गुलाम", "कुट्टिया", "रांड", "चुदक्कड़", "चुद", "लंड चूस", "тєяι мαα кα внσѕ∂α 🤢👞"]
SRVR_EMOJIS = ["❄", "🪐", "☄️", "🌊", "🌬", "🌤"]

GCNC2_WORDS = ["तेरी माँ की चूत"]
GCNC2_EMOJIS = ["❤️", "🩵", "🤍", "🖤", "💜️‍", "💙", "💚", "💛", "🧡", "💗", "💓", "💞", "💕", "💝", "💘", "💖"]

TEXTNC_HEARTS = ["❤️", "🩷", "🩵", "🤍", "❤️‍🩹", "💗", "❤️‍🔥"]

EMOJINC_SETS = ["🫣", "😭", "🤣", "😤", "🤢", "🤡", "💀", "🖕", "🤬", "🔥"]
MOON_EMOJIS = ["🌑", "🌒", "🌓", "🌔", "🌕", "🌖", "🌗", "🌘"]
CLOUD_EMOJIS = ["☁️", "⛅", "⛈️", "🌤", "🌥", "🌦", "🌧", "🌨", "🌩"]

SPEEDNC_FLAGS = ["🇧🇩", "🇧🇪", "🇧🇷", "🇨🇦", "🇫🇷", "🇩🇪", "🇮🇳", "🇮🇹", "🇯🇵", "🇲🇽", "🇷🇺", "🇬🇧", "🇺🇸"]
TIME_EMOJIS = ["🕛", "🕧", "🕐", "🕜", "🕑", "🕝", "🕒", "🕞", "🕓", "🕟", "🕔", "🕠", "🕕", "🕡", "🕖", "🕢"]

CAR_EMOJIS = ["🚂", "🚌", "🚑", "🚒", "🚓", "🚕", "🚗", "🚙", "🛻", "🚚", "🚜", "🛸", "🚁"]
ANIMAL_EMOJIS = ["🐀", "🐧", "🦁", "🐯", "🐻", "🐼", "🐨", "🐺", "🦊", "🦅", "🦈", "🦍", "🐍"]

DESTROY_ROASTS = [
    "Faggot Ranned away",
    "Nigger Get Your Fuck Bitch ass Up",
    "you shitty bitch",
    "Fuck up Niggr",
    "You're done retard bitch",
    "TERI MAA KI CHUT ME BOMB 💣💥",
    "RANDI KE BACHE BHEEK MAANG 🤲🏾🤣",
    "TERI BEHEN KI CHUT ME 𝐀ɴꜱʜ KA NAAM ✍️🔥",
    "APNI MAA KI GAND BACHA SAKTA HAI TO BACHA 🛡️💀",
    "TERI MAA KI CHUT ME MERA PAIRO KA JOOTA 👟🔥",
    "BSDK TERI MAA KO BAZAAR ME BECH DUNGA 🏪💰",
    "TERI MAA KI CHUT ME 𝐀ɴꜱʜ KA JALWA 👑⚡"
]

# --- COPYCAT VARIABLES ---
copycat_targets = {}
copycat_enabled = {}

# --- HELP SECTIONS ---

# HELP 1: Normal Commands
def get_help_normal():
    return f"""━━━〔 🔥 **𝐀ɴꜱʜ LEGACY • NORMAL CMDS** 🔥 〕━━━

╭⧼ 👑 **ADMIN & MISC** ⧽
│ ◈ `{PREFIX}credits`       ⤷ 📜 ᴄʀᴇᴅɪᴛs
│ ◈ `{PREFIX}ping`          ⤷ 🏓 ʟᴀᴛᴇɴᴄʏ 
│ ◈ `{PREFIX}uptime`        ⤷ ⏰ ᴜᴘᴛɪᴍᴇ
│ ◈ `{PREFIX}on`            ⤷ 🟢 ᴛᴜʀɴ ʙᴏᴛ ᴏɴ
│ ◈ `{PREFIX}off`           ⤷ 🔴 ᴛᴜʀɴ ʙᴏᴛ ᴏғғ
│ ◈ `{PREFIX}leave`         ⤷ 🚪 ʟᴇᴀᴠᴇ 
│ ◈ `{PREFIX}changeprefix`  ⤷ ⚙️ ɴᴇᴡ ᴘʀᴇғɪx
│ ◈ `{PREFIX}access @user`  ⤷ ➕ ᴀᴅᴅ sᴜᴅᴏ
│ ◈ `{PREFIX}unaccess @user`⤷ ❌ ʀᴇᴍ sᴜᴅᴏ
│ ◈ `{PREFIX}alldelay`      ⤷ ⏱️ ᴀʟʟ ᴅᴇʟᴀʏs
╰──────────────╯

╭⧼ 🖼️ **PICTURE CMDS** ⧽
│ ◈ `{PREFIX}set1-10`       ⤷ 💾 sᴀᴠᴇ ɪᴍᴀɢᴇ (ʀᴇᴘʟʏ)
│ ◈ `{PREFIX}resetall`      ⤷ 🗑️ ᴄʟᴇᴀʀ sʟᴏᴛs
│ ◈ `{PREFIX}gcpfp`         ⤷ 🟢 ɢᴄ ɪᴄᴏɴ ʟᴏᴏᴘ
│ ◈ `{PREFIX}srvrpfp`       ⤷ 🟢 sᴇʀᴠᴇʀ ɪᴄᴏɴ ʟᴏᴏᴘ
│ ◈ `{PREFIX}pfpspam`       ⤷ 🟢 sᴘᴀᴍ ɪᴍᴀɢᴇs
│ ◈ `{PREFIX}stoppic`       ⤷ 🔴 sᴛᴏᴘ ɪᴄᴏɴ
│ ◈ `{PREFIX}stoppfpspam`   ⤷ 🔴 sᴛᴏᴘ ᴘғᴘ sᴘᴀᴍ
│ ◈ `{PREFIX}pfpdelay`      ⤷ ⏱️ ᴘғᴘ ᴅᴇʟᴀʏ
│ ◈ `{PREFIX}pfpspamdelay`  ⤷ ⏱️ ᴘғᴘ sᴘᴀᴍ ᴅᴇʟᴀʏ
╰──────────────╯

╭⧼ 🎯 **AUTOREACT** ⧽
│ ◈ `{PREFIX}autoreact @user <emoji>` ⤷ 🎯 sᴇᴛ
│ ◈ `{PREFIX}stopautoreact` ⤷ 🔴 ᴄʟᴇᴀʀ
╰──────────────╯

╭⧼ 📋 **COPYCAT** ⧽
│ ◈ `{PREFIX}copycat @user` ⤷ 📋 ᴍɪʀʀᴏʀ ᴜsᴇʀ
│ ◈ `{PREFIX}stopcopycat`   ⤷ 🔴 sᴛᴏᴘ ᴄᴏᴘʏᴄᴀᴛ
╰──────────────╯

╭━━━━━━━━━━━━━━━━━━━━━━╮
╰─『 👑 ꪖꪀ𝘴ʜ ßʜΑɢᴡꫝɴ 👑 』─╯
╰━━━━━━━━━━━━━━━━━━━━━━╯"""

# HELP 2: Spam + NC Commands
def get_help_spam():
    return f"""━━━〔 🔥 **𝐀ɴꜱʜ LEGACY • SPAM/NC CMDS** 🔥 〕━━━

╭⧼ ⚡ **NC MODES (Group Name Loop)** ⧽
│ ◈ `{PREFIX}gcnc <text>`     ⤷ 🟢 ᴇɴɢʟɪsʜ ʟᴏᴏᴘ
│ ◈ `{PREFIX}gcnc2 <text>`    ⤷ 🟢 ᴅᴏɢ ʟᴏᴏᴘ
│ ◈ `{PREFIX}emojinc <text>`  ⤷ 🟢 ᴄʜᴜᴅ ʟᴏᴏᴘ
│ ◈ `{PREFIX}textnc <text>`   ⤷ 🟢 ʜᴇᴀʀᴛ ʟᴏᴏᴘ
│ ◈ `{PREFIX}flagnc <text>`   ⤷ 🟢 ғʟᴀɢ ʟᴏᴏᴘ
│ ◈ `{PREFIX}timenc <text>`   ⤷ 🟢 ᴛɪᴍᴇ ʟᴏᴏᴘ
│ ◈ `{PREFIX}moonnc <text>`   ⤷ 🟢 ᴏʀʙɪᴛ ʟᴏᴏᴘ
│ ◈ `{PREFIX}cloudnc <text>`  ⤷ 🟢 ᴄʟᴏᴜᴅ ʟᴏᴏᴘ
│ ◈ `{PREFIX}carnc <text>`    ⤷ 🟢 ʜɪɢʜᴡᴀʏ ʟᴏᴏᴘ
│ ◈ `{PREFIX}animalnc <text>` ⤷ 🟢 ᴀɴɪᴍᴀʟ ʟᴏᴏᴘ
│ ◈ `{PREFIX}srvrnc <text>`   ⤷ 🟢 ᴛᴏxɪᴄ ʟᴏᴏᴘ
│ ◈ `{PREFIX}stopnc`          ⤷ 🔴 sᴛᴏᴘ ᴀʟʟ ɴᴄ
╰──────────────╯

╭⧼ 💬 **SPAM MODES** ⧽
│ ◈ `{PREFIX}smallspam <text>` ⤷ 🟢 ʜᴇᴀʀᴛ sᴘᴀᴍ
│ ◈ `{PREFIX}spam1 <text>`     ⤷ 🟢 ʜᴇᴀᴠʏ sᴘᴀᴍ (ʟᴏᴏᴘ)
│ ◈ `{PREFIX}spam2`            ⤷ 🟢 ɢᴏᴅ ʟɪɴᴇs
│ ◈ `{PREFIX}spam3 <text>`     ⤷ 🟢 ᴘᴀᴛᴛᴇʀɴ sᴘᴀᴍ
│ ◈ `{PREFIX}spam4 <text> <filler>` ⤷ 🟢 ғɪʟʟᴇʀ sᴘᴀᴍ
│ ◈ `{PREFIX}spam5 <emoji> <text>` ⤷ 🟢 ʀᴀɴᴅᴏᴍ ᴇᴍᴏᴊɪ sᴘᴀᴍ
│ ◈ `{PREFIX}massspam @user`   ⤷ 🟢 ᴍᴀss sᴘᴀᴍ ʟɪɴᴇs
│ ◈ `{PREFIX}gifspam`          ⤷ 🟢 ɢɪғ sᴘᴀᴍ
│ ◈ `{PREFIX}slides @user`     ⤷ 🎯 sʟɪᴅᴇ sᴘᴀᴍ (𝐀ɴꜱʜ ᴛᴇxᴛs)
│ ◈ `{PREFIX}swipe @user`      ⤷ 🎯 sᴡɪᴘᴇ sᴘᴀᴍ (ʀᴇᴘʟʏ ᴛᴏ ᴍsɢ)
│ ◈ `{PREFIX}stopspam`         ⤷ 🔴 sᴛᴏᴘ sᴘᴀᴍ
│ ◈ `{PREFIX}stopspam2`        ⤷ 🔴 sᴛᴏᴘ ɢᴏᴅ
│ ◈ `{PREFIX}stopspam3`        ⤷ 🔴 sᴛᴏᴘ ᴘᴀᴛᴛᴇʀɴ
│ ◈ `{PREFIX}stopspam4`        ⤷ 🔴 sᴛᴏᴘ ғɪʟʟᴇʀ
│ ◈ `{PREFIX}stopspam5`        ⤷ 🔴 sᴛᴏᴘ sᴘᴀᴍ5
│ ◈ `{PREFIX}stopmassspam`     ⤷ 🔴 sᴛᴏᴘ ᴍᴀss
│ ◈ `{PREFIX}stopgifspam`      ⤷ 🔴 sᴛᴏᴘ ɢɪғ
│ ◈ `{PREFIX}stopswipe`        ⤷ 🔴 sᴛᴏᴘ sᴡɪᴘᴇ
│ ◈ `{PREFIX}stopall`          ⤷ 🛑 sᴛᴏᴘ ᴀʟʟ
╰──────────────╯

╭━━━━━━━━━━━━━━━━━━━━━━╮
╰─『 👑 ꪖꪀ𝘴ʜ ßʜΑɢᴡꫝɴ 👑 』─╯
╰━━━━━━━━━━━━━━━━━━━━━━╯"""

# HELP 3: Secret Help (Hidden Commands)
def get_help_secret():
    return f"""━━━〔 🔥 **𝐀ɴꜱʜ LEGACY • SECRET CMDS** 🔥 〕━━━

╭⧼ 🕵️ **HIDDEN COMMANDS** ⧽
│ ◈ `{PREFIX}rping`         ⤷ 📶 ʀᴇᴀʟ ʟᴀᴛᴇɴᴄʏ
│ ◈ `{PREFIX}destroy @user` ⤷ 💀 ᴅᴇsᴛʀᴏʏ ᴛᴀʀɢᴇᴛ
│ ◈ `{PREFIX}gameover`      ⤷ 🎮 ɢᴀᴍᴇ ᴏᴠᴇʀ ɢɪғ
│ ◈ `{PREFIX}gamestart`     ⤷ 🎮 ʟᴇᴛ ᴛʜᴇ ɢᴀᴍᴇ ʙᴇɢɪɴ
│ ◈ `{PREFIX}stream <text>` ⤷ 🎥 sᴛʀᴇᴀᴍ sᴛᴀᴛᴜs
│ ◈ `{PREFIX}join <invite>` ⤷ 🔗 ᴊᴏɪɴ sᴇʀᴠᴇʀ 
│ ◈ `{PREFIX}stopdestroy`   ⤷ 🔴 sᴛᴏᴘ ᴅᴇsᴛʀᴏʏ
│ ◈ `{PREFIX}addtoken`      ⤷ ➕ ᴀᴅᴅ ʙᴏᴛ ᴛᴏᴋᴇɴ
│ ◈ `{PREFIX}revoketoken`   ⤷ ➖ ʀᴇᴍᴏᴠᴇ ʙᴏᴛ ᴛᴏᴋᴇɴ
│ ◈ `{PREFIX}revokebadtoken`⤷ 🧹 ᴄʟᴇᴀʀ ɪɴᴠᴀʟɪᴅ ᴛᴋɴs
│ ◈ `{PREFIX}listtokens`    ⤷ 📋 ʟɪsᴛ ᴀʟʟ ᴛᴏᴋᴇɴs
╰──────────────╯

╭━━━━━━━━━━━━━━━━━━━━━━╮
╰─『 👑 ꪖꪀ𝘴ʜ ßʜΑɢᴡꫝɴ 👑 』─╯
╰━━━━━━━━━━━━━━━━━━━━━━╯"""

def get_credits_menu():
    return f"""⚡═══〔 🔮 **ꪖꪀ𝘴ʜ 𝗟𝗘𝗚𝗔𝗖𝗬 • 𝗢𝗪𝗡𝗘𝗥𝗦𝗛𝗜𝗣** 🔮 〕═══⚡

  🔮 **𝐒𝐂𝐑𝐈𝐏𝐓 𝐀𝐔𝐓𝐇𝐎𝐑𝐒𝐇𝐈𝐏**
  » 👑 **Developer:** `ꪖꪀ𝘴ʜ`
  » 🪐 **Engine:** `ꪖꪀ𝘴ʜ 𝗣𝗬𝗧𝗛𝗢𝗡 𝗦𝗘𝗟𝗙𝗕𝗢𝗧`
  » 🛡️ **Status:** `Protected Legacy Edition`
  » 🏺 **Power:** `Multi-Token Monolithic Architecture`

  🦅 **👑 ꪖꪀ𝘴ʜ 𝗢𝗪𝗡𝗦 𝗧𝗛𝗜𝗦 𝗦𝗣𝗔𝗖𝗘 👑**
═══━━━━━━━━━━━━━━━━━━━━━━═══"""

def get_huge_spam(target):
    return [
        f"𝗧𝗘𝗥𝗜 𝗠𝗔𝗔 𝗞𝗔 𝗚𝗔𝗡𝗗 𝗠𝗘𝗡𝗘 𝗠𝗔𝗥𝗔 ----//--{target} 🤣🔥" * 30,
        f"----//--{target} 𝗞𝗜 𝗕𝗛𝗘𝗡 𝗖𝗛𝗨𝗗 𝗚𝗔𝗜 𝗔?? 𝗕𝗛𝗔𝗚 𝗥??𝗛𝗜 😂😂" * 30,
        f" {target}  _ _ _____( 𝗣𝗢𝗧𝗧𝗬 𝘒𝘏𝘈𝘕𝘌 𝘝𝘈𝘓𝘈 𝘔𝘈Đ𝘈𝙍𝗖𝗛𝗢Đ" * 30,
        f"TERI MAA RANDY 𝗛𝗘 𝗠𝗔𝗡 𝗝𝗔 {target} 🖕💀" * 30,
        f" {target} TERI MAA KA BUR PHAD DUNGA 𝗛𝗔𝗛𝗔𝗛𝗔 ⚡" * 30
    ]

def generate_spam3_text(target, emoji):
    pattern = f"𓍯𓍯{emoji}" * 140
    return f"{target} TERA ABBU 𝐀ɴꜱʜ BHAGWAN IS HERE ⚡🎏\n{target} -/-{emoji}{pattern}-/- {target} TERA ABBU Jᦔ BʜAɢWAN 🎗"

def is_authorized(message, client):
    return (message.author.id == OWNER_ID) or (client.user and message.author.id == client.user.id) or (message.author.id in co_keng_users)

def create_bot_instance(token_index, is_main_bot=False):
    client = discord.Client()
    active_clients.append(client)
    bot_online[token_index] = True

    @client.event
    async def on_ready():
        print("-" * 40)
        if is_main_bot:
            print(f"👑 [MAIN BOT #{token_index}] ONLINE - Help responder")
        else:
            print(f"⚡ [BOT #{token_index}] ONLINE - Spam enabled")
        print(f"Username: {client.user.name}")
        print(f"ID: {client.user.id}")
        print("-" * 40)

    @client.event
    async def on_guild_update(before, after):
        if after.id not in server_locks:
            return
        if after.name != server_locks[after.id]:
            await asyncio.sleep(3)
            try:
                await after.edit(name=server_locks[after.id])
            except:
                pass

    @client.event
    async def on_message(message):
        global current_delay, pfp_delay_val, pfp_spam_delay, domain_delay_val, PREFIX, global_nc_delay, destroy_active, destroy_targets, swipe_active, TOKENS

        # --- CHECK IF BOT IS ONLINE ---
        if not bot_online.get(token_index, True):
            return

        # --- AUTOREACT ---
        if not message.author.bot:
            # Check for specific user autoreact
            if message.author.id in autoreact_users:
                emojis_to_react = autoreact_users[message.author.id]
                for emo in emojis_to_react:
                    try: 
                        await message.add_reaction(emo)
                    except: 
                        pass
            
            # Check for @everyone autoreact in this channel
            chan_id = str(message.channel.id)
            if chan_id in autoreact_everyone:
                emojis_to_react = autoreact_everyone[chan_id]
                for emo in emojis_to_react:
                    try:
                        await message.add_reaction(emo)
                    except:
                        pass

        # --- COPYCAT ---
        channel_id = str(message.channel.id)
        if channel_id in copycat_enabled and copycat_enabled[channel_id]:
            target_id = copycat_targets.get(channel_id)
            if target_id and message.author.id == target_id:
                try:
                    if message.content:
                        await message.channel.send(message.content)
                    if message.attachments:
                        for att in message.attachments:
                            await message.channel.send(att.url)
                    if message.embeds:
                        for embed in message.embeds:
                            if embed.url:
                                await message.channel.send(embed.url)
                    if message.stickers:
                        for sticker in message.stickers:
                            await message.channel.send(f"Sticker: {sticker.name}")
                except:
                    pass

        raw_content = message.content.strip()
        
        # --- CHECK FOR HELP COMMANDS ---
        is_help_trigger = raw_content.lower() in ["help", f"{PREFIX}help", f"{PREFIX}shelp", "shelp", f"{PREFIX}secrethelp", "secrethelp", "credits"]
        
        # --- CHECK IF USER IS AUTHORIZED ---
        authorized = is_authorized(message, client)
        
        # --- UNAUTHORIZED USER CHECK ---
        if raw_content.startswith(PREFIX) or is_help_trigger:
            if not authorized:
                if is_help_trigger:
                    try:
                        await message.reply("🎀🕊️ TERI MAA KI CHUT BOT CHALANE KI AUKAT BNA 💕👑")
                    except:
                        await message.channel.send("🎀🕊️ TERI MAA KI CHUT BOT CHALANE KI AUKAT BNA 💕👑")
                    return
                else:
                    parts = raw_content[len(PREFIX):].split()
                    if parts:
                        cmd = parts[0].lower()
                        valid_commands = [
                            "help", "shelp", "secrethelp", "credits", "ping", "rping", "changeprefix", "delay", "pfpdelay", 
                            "pfpspamdelay", "domaindelay", "uptime", "off", "on", "set1", "set2", "set3", "set4", 
                            "set5", "set6", "set7", "set8", "set9", "set10", "resetall", "domaincreate", "domainspam", 
                            "domaindelete", "smallspam", "spam1", "spam2", "spam3", "spam4", "spam5", "massspam", "gifspam", "gcnc", 
                            "gcnc2", "emojinc", "textnc", "flagnc", "timenc", "srvrnc", "moonnc", "cloudnc", "carnc", 
                            "animalnc", "gcpfp", "srvrpfp", "pfpspam", "access", "unaccess", "autoreact", "stopautoreact", 
                            "swipe", "stopswipe", "stopdestroy", "stoppfpspam", "stoppic", "stopnc", "stopspam", "stopspam2", 
                            "stopspam3", "stopspam4", "stopspam5", "stopmassspam", "stopgifspam", "stopall", "destroy", "gameover", "gamestart", "leave",
                            "copycat", "stopcopycat", "slides", "stream", "join", "alldelay", "addtoken", "revoketoken", "revokebadtoken", "listtokens"
                        ]
                        if cmd in valid_commands:
                            try:
                                await message.reply("🎀🕊️ TERI MAA KI CHUT BOT CHALANE KI AUKAT BNA 💕👑")
                            except:
                                await message.channel.send("🎀🕊️ TERI MAA KI CHUT BOT CHALANE KI AUKAT BNA 💕👑")
                            return

        if not authorized:
            return

        if not raw_content.startswith(PREFIX) and not is_help_trigger:
            return

        if is_help_trigger:
            cmd = raw_content.lower()
            if cmd == "help" or cmd == f"{PREFIX}help":
                cmd = "help"
            elif cmd == "shelp" or cmd == f"{PREFIX}shelp":
                cmd = "shelp"
            elif cmd == "secrethelp" or cmd == f"{PREFIX}secrethelp":
                cmd = "secrethelp"
            elif cmd == "credits":
                cmd = "credits"
            else:
                return
            args = []
        else:
            parts = raw_content[len(PREFIX):].split()
            if not parts:
                return
            cmd = parts[0].lower()
            args = parts[1:]

        # --- HELP COMMANDS - ONLY MAIN BOT ---
        if cmd == "help":
            if not is_main_bot:
                return
            try: 
                await message.delete()
            except: 
                pass
            await message.channel.send(get_help_normal())
            return

        elif cmd == "shelp":
            if not is_main_bot:
                return
            try: 
                await message.delete()
            except: 
                pass
            await message.channel.send(get_help_spam())
            return

        elif cmd == "secrethelp":
            if not is_main_bot:
                return
            try: 
                await message.delete()
            except: 
                pass
            await message.channel.send(get_help_secret())
            return

        elif cmd == "credits":
            if not is_main_bot:
                return
            try: 
                await message.delete()
            except: 
                pass
            await message.channel.send(get_credits_menu())
            return

        # --- ON / OFF COMMANDS ---
        elif cmd == "on":
            bot_online[token_index] = True
            await message.channel.send(f"🟢 Bot #{token_index} is now **ONLINE**")
            return

        elif cmd == "off":
            bot_online[token_index] = False
            await message.channel.send(f"🔴 Bot #{token_index} is now **OFFLINE**")
            return

        # --- FAKE PING (1-10ms) ---
        elif cmd == "ping":
            fake_latency = random.randint(1, 10)
            await message.channel.send(f"🏓 Pong from `{client.user.name}`: **{fake_latency}ms**")
            return

        # --- REAL PING (Hidden) ---
        elif cmd == "rping":
            start = time.perf_counter()
            await message.channel.typing()
            end = time.perf_counter()
            real_latency = round((end - start) * 1000, 2)
            await message.channel.send(f"📶 Real ping from `{client.user.name}`: **{real_latency}ms**")
            return

        # --- LEAVE COMMAND ---
        elif cmd == "leave":
            try:
                if message.guild:
                    await message.channel.send(f"👋 Leaving guild: {message.guild.name}")
                    await asyncio.sleep(1)
                    await message.guild.leave()
                elif isinstance(message.channel, discord.GroupChannel):
                    await message.channel.send(f"👋 Leaving group: {message.channel.name}")
                    await asyncio.sleep(1)
                    await message.channel.leave()
                else:
                    await message.channel.send("❌ Can't leave this type of channel")
            except Exception as e:
                await message.channel.send(f"❌ Error leaving: {str(e)}")

        # --- DESTROY COMMAND ---
        elif cmd == "destroy":
            channel_id = str(message.channel.id)
            
            if channel_id in destroy_active:
                destroy_active[channel_id] = False
                await asyncio.sleep(0.5)
            
            if args:
                target = " ".join(args)
                if message.mentions:
                    target = message.mentions[0].mention
                
                destroy_targets[channel_id] = target
                destroy_active[channel_id] = True
                
                # Send Gojo GIF first
                await message.channel.send("https://tenor.com/view/satoru-gojo-hollow-purple-jujutsu-kaisen-gif-20963812")
                await asyncio.sleep(1.5)
                
                async def destroy_loop():
                    roast_index = 0
                    while destroy_active.get(channel_id, False):
                        try:
                            roast = DESTROY_ROASTS[roast_index % len(DESTROY_ROASTS)]
                            # Send with # at beginning for large text
                            if target.startswith("<@"):
                                msg = f"# {target} {roast} 💀"
                            else:
                                msg = f"# **{target}** {roast} 💀"
                            await message.channel.send(msg)
                            await asyncio.sleep(1.0)
                            roast_index += 1
                        except asyncio.CancelledError:
                            break
                        except:
                            await asyncio.sleep(0.5)
                
                task = asyncio.create_task(destroy_loop())
                if f"destroy_{channel_id}_{client.user.id}" in active_tasks:
                    try:
                        active_tasks[f"destroy_{channel_id}_{client.user.id}"].cancel()
                    except:
                        pass
                active_tasks[f"destroy_{channel_id}_{client.user.id}"] = task
                
                if is_main_bot:
                    await message.channel.send(f"💀 Destroy engaged on {target}")
            else:
                await message.channel.send("❌ Please specify a target: `.destroy @user`")

        # --- GAMEOVER COMMAND ---
        elif cmd == "gameover":
            try:
                await message.channel.send("https://tenor.com/view/gameover-gif-6381799150252474686")
                await asyncio.sleep(1)
                await message.channel.send("🤮 ᴡᴇᴀᴋ ʙɪᴛᴄʜ 🤣")
            except Exception as e:
                await message.channel.send(f"❌ Error: {str(e)}")

        # --- GAMESTART COMMAND ---
        elif cmd == "gamestart":
            try:
                await message.channel.send("https://tenor.com/en-GB/view/scary-let-the-games-begin-saw-gif-8229619721920144381")
                await asyncio.sleep(1)
                await message.channel.send("✈️ ᴀʙ ᴛᴇʀɪ ᴄʜᴜᴅᴀɪ sᴛᴀʀᴛ ʜᴏɢᴀ ✈️")
            except Exception as e:
                await message.channel.send(f"❌ Error: {str(e)}")

        # --- SLIDES COMMAND (with @user) ---
        elif cmd == "slides":
            if not args:
                await message.channel.send("❌ Please specify a user: `.slides @user` or `.slides @everyone`")
                return
            
            target = args[0]
            is_everyone = target.lower() == "@everyone"
            
            # Get target user if not everyone
            if not is_everyone:
                if message.mentions:
                    target = message.mentions[0].mention
                else:
                    target = args[0]
            
            key = f"slides_{message.channel.id}_{client.user.id}"
            if key in active_tasks:
                try: 
                    active_tasks[key].cancel()
                except: 
                    pass

            async def slides_loop():
                while True:
                    try:
                        slide_text = random.choice(SLIDE_TEXTS)
                        await message.channel.send(f"{target} {slide_text}")
                        await asyncio.sleep(current_delay if current_delay > 0 else 0.5)
                    except asyncio.CancelledError: 
                        break
                    except: 
                        await asyncio.sleep(0.5)
            
            task = asyncio.create_task(slides_loop())
            active_tasks[key] = task
            if is_main_bot:
                await message.channel.send(f"🎯 Slides engaged on {target}!")

        # --- SWIPE COMMAND (with @user, reply to message) ---
        elif cmd == "swipe":
            if not args:
                await message.channel.send("❌ Please specify a user: `.swipe @user` (reply to a message)")
                return
            
            if not message.reference:
                await message.channel.send("❌ Please reply to a message with `.swipe @user`")
                return
            
            # Get target user
            if message.mentions:
                target = message.mentions[0].mention
            else:
                target = args[0]
            
            try:
                target_msg = await message.channel.fetch_message(message.reference.message_id)
                channel_id = str(message.channel.id)
                
                if channel_id in swipe_active:
                    if "task" in swipe_active[channel_id]:
                        try:
                            swipe_active[channel_id]["task"].cancel()
                        except:
                            pass
                    del swipe_active[channel_id]
                
                async def swipe_loop():
                    while True:
                        try:
                            swipe_text = random.choice(SWIPE_TEXTS)
                            await target_msg.reply(f"{target} {swipe_text}")
                            await asyncio.sleep(current_delay if current_delay > 0 else 0.5)
                        except asyncio.CancelledError:
                            break
                        except discord.NotFound:
                            break
                        except:
                            await asyncio.sleep(0.5)
                
                task = asyncio.create_task(swipe_loop())
                swipe_active[channel_id] = {
                    "target_message_id": target_msg.id,
                    "target_user_id": target_msg.author.id,
                    "task": task
                }
                
                await message.channel.send(f"🔄 Swipe loop engaged on {target_msg.author.name}'s message for {target}!")
                
            except discord.NotFound:
                await message.channel.send("❌ The message you replied to no longer exists!")
            except Exception as e:
                await message.channel.send(f"❌ Error: {str(e)}")

        # --- STOP SWIPE ---
        elif cmd == "stopswipe":
            channel_id = str(message.channel.id)
            if channel_id in swipe_active:
                try:
                    if "task" in swipe_active[channel_id]:
                        swipe_active[channel_id]["task"].cancel()
                except:
                    pass
                del swipe_active[channel_id]
                if is_main_bot:
                    await message.channel.send("🛑 Swipe stopped")
            else:
                if is_main_bot:
                    await message.channel.send("❌ No active swipe in this channel")

        # --- COPYCAT COMMAND ---
        elif cmd == "copycat" and message.mentions:
            target_user = message.mentions[0]
            channel_id = str(message.channel.id)
            copycat_targets[channel_id] = target_user.id
            copycat_enabled[channel_id] = True
            await message.channel.send(f"📋 Now copying **{target_user.name}** in this channel!")
            return

        # --- STOP COPYCAT ---
        elif cmd == "stopcopycat":
            channel_id = str(message.channel.id)
            if channel_id in copycat_enabled:
                copycat_enabled[channel_id] = False
                copycat_targets.pop(channel_id, None)
                await message.channel.send("🛑 Copycat stopped!")
            else:
                await message.channel.send("❌ No active copycat in this channel")
            return

        # --- STREAM COMMAND ---
        elif cmd == "stream" and args:
            stream_text = " ".join(args)
            if client.ws:
                payload = {
                    "op": 3,
                    "d": {
                        "since": 0,
                        "activities": [{
                            "name": stream_text,
                            "type": 1,
                            "url": "https://www.twitch.tv/yourchannel"
                        }],
                        "status": "online",
                        "afk": False
                    }
                }
                await client.ws.send_json(payload)
                await message.channel.send(f"🎥 Now streaming: **{stream_text}**")
            return

        # --- JOIN COMMAND ---
        elif cmd == "join" and args:
            if not is_main_bot:
                return
            
            invite = args[0].strip()
            # Extract invite code from full link or just code
            if "/" in invite:
                code = invite.split("/")[-1].split("?")[0]
            else:
                code = invite
            
            await message.channel.send(f"🔗 Attempting to join server with all {len(active_clients)} bots...")
            
            joined = 0
            failed = 0
            
            for i, bot_client in enumerate(active_clients, 1):
                try:
                    token_idx = i - 1
                    if token_idx < len(TOKENS):
                        token = TOKENS[token_idx]
                        
                        url = f"https://discord.com/api/v9/invites/{code}"
                        headers = {"Authorization": token}
                        resp = requests.post(url, headers=headers)
                        
                        if resp.status_code == 200:
                            guild_name = resp.json().get("guild", {}).get("name", "Unknown")
                            await message.channel.send(f"✅ Bot #{i} joined **{guild_name}**")
                            joined += 1
                        else:
                            await message.channel.send(f"❌ Bot #{i} failed to join (Error: {resp.status_code})")
                            failed += 1
                        
                        await asyncio.sleep(0.5)
                except Exception as e:
                    await message.channel.send(f"❌ Bot #{i} error: {str(e)}")
                    failed += 1
            
            await message.channel.send(f"📊 **Join Summary:** ✅ {joined} joined, ❌ {failed} failed")
            return

        # --- STOP DESTROY ---
        elif cmd == "stopdestroy":
            channel_id = str(message.channel.id)
            if channel_id in destroy_active:
                destroy_active[channel_id] = False
            for k in list(active_tasks.keys()):
                if k.startswith(f"destroy_{channel_id}"):
                    try:
                        active_tasks[k].cancel()
                        del active_tasks[k]
                    except:
                        pass
            if channel_id in destroy_targets:
                del destroy_targets[channel_id]
            if is_main_bot:
                await message.channel.send("🛑 Destroy stopped")

        # --- ALL OTHER COMMANDS ---
        elif cmd == "changeprefix" and args:
            PREFIX = args[0]
            await message.channel.send(f"⚙️ Prefix changed to: `{PREFIX}`")

        elif cmd == "delay" and args:
            try:
                seconds = float(args[0])
                if 0.01 <= seconds <= 5.0:
                    current_delay = seconds
                    global_nc_delay = seconds
                    await message.channel.send(f"⏱️ Delay: **{current_delay}s**")
            except: 
                pass

        elif cmd == "alldelay" and args:
            try:
                seconds = float(args[0])
                current_delay = seconds
                pfp_delay_val = seconds
                pfp_spam_delay = seconds
                domain_delay_val = seconds
                global_nc_delay = seconds
                await message.channel.send(f"⏱️ All Delays set to: **{seconds}s**")
            except:
                pass

        elif cmd == "pfpdelay" and args:
            try:
                pfp_delay_val = float(args[0])
                await message.channel.send(f"⏱️ PFP Delay: {pfp_delay_val}s")
            except: 
                pass

        elif cmd == "pfpspamdelay" and args:
            try:
                pfp_spam_delay = float(args[0])
                await message.channel.send(f"⏱️ PFP Spam Delay: {pfp_spam_delay}s")
            except: 
                pass

        elif cmd == "domaindelay" and args:
            try:
                domain_delay_val = float(args[0])
                await message.channel.send(f"⏱️ Domain delay: {domain_delay_val}s")
            except: 
                pass

        elif cmd == "uptime":
            current_time = time.time()
            uptime_seconds = int(current_time - start_time)
            hours, remainder = divmod(uptime_seconds, 3600)
            minutes, seconds = divmod(remainder, 60)
            await message.channel.send(f"⏳ Uptime: `{hours}h {minutes}m {seconds}s`")

        elif cmd.startswith("set") and cmd[3:].isdigit():
            slot = cmd[3:]
            if 1 <= int(slot) <= 10 and message.reference:
                ref = await message.channel.fetch_message(message.reference.message_id)
                if ref.attachments:
                    saved_slots[slot] = ref.attachments[0].url
                    await message.channel.send(f"💾 Slot {slot} saved.")

        elif cmd == "resetall":
            saved_slots.clear()
            await message.channel.send("🧹 Slots cleared.")

        # --- DOMAIN RAID MODULE ---
        elif cmd == "domaincreate" and args:
            if not message.guild: 
                return
            try:
                amt = int(args[0])
                c_name = args[1] if len(args) > 1 else "domain-run"
                await message.channel.send(f"🚧 Creating {amt} channels...")
                for _ in range(amt):
                    try:
                        await message.guild.create_text_channel(name=c_name)
                        await asyncio.sleep(domain_delay_val)
                    except: 
                        pass
            except: 
                pass

        elif cmd == "domainspam" and args:
            if not message.guild: 
                return
            try:
                amt = int(args[0])
                spam_txt = " ".join(args[1:])
                await message.channel.send("☄️ Domain spam engaged...")

                valid_channels = [c for c in message.guild.text_channels if "domain" in c.name.lower() or len(message.guild.text_channels) <= 50]

                async def single_target_spam(chan):
                    for _ in range(amt):
                        try:
                            await chan.send(spam_txt)
                            await asyncio.sleep(domain_delay_val)
                        except: 
                            pass

                for channel in valid_channels:
                    asyncio.create_task(single_target_spam(channel))
            except: 
                pass

        elif cmd == "domaindelete":
            if not message.guild: 
                return
            await message.channel.send("🧹 Deleting domain channels...")
            for channel in list(message.guild.text_channels):
                if "domain" in channel.name.lower() or "run" in channel.name.lower():
                    try:
                        await channel.delete()
                        await asyncio.sleep(domain_delay_val)
                    except: 
                        pass

        # --- SPAM TRIGGERS ---
        elif cmd == "smallspam" and args:
            target_name = " ".join(args)
            key = f"spam_{message.channel.id}_{client.user.id}"
            if key in active_tasks:
                try: 
                    active_tasks[key].cancel()
                except: 
                    pass

            async def small_loop():
                while True:
                    try:
                        chosen_heart = random.choice(TEXTNC_HEARTS)
                        payload = f"{target_name} कॉमगॉड बनेगा? तेरी मां चोद दूँ 🚀👑😂{chosen_heart}"
                        await message.channel.send(payload)
                        await asyncio.sleep(current_delay if current_delay > 0 else 0.1)
                    except asyncio.CancelledError: 
                        break
                    except: 
                        await asyncio.sleep(0.5)
            active_tasks[key] = asyncio.create_task(small_loop())
            if is_main_bot:
                await message.channel.send(f"💥 SmallSpam engaged on {client.user.name}")

        elif cmd == "spam1" and args:
            target = " ".join(args)
            spam_key = f"spam1_{message.channel.id}_{client.user.id}"
            if spam_key in spam_tasks:
                try: 
                    spam_tasks[spam_key].cancel()
                except: 
                    pass

            async def run_spam1():
                burst = 0
                lines = get_huge_spam(target)
                try:
                    while True:
                        for line in lines:
                            await message.channel.send(line[:1990])
                            burst += 1
                            if burst >= BURST_LIMIT:
                                await asyncio.sleep(REST_TIME)
                                burst = 0
                            else:
                                await asyncio.sleep(current_delay)
                except asyncio.CancelledError:
                    return
            spam_tasks[spam_key] = asyncio.create_task(run_spam1())
            if is_main_bot:
                await message.channel.send("⚡ Spam1 engaged (Loop)")

        elif cmd == "spam2":
            key = f"spam2_{message.channel.id}_{client.user.id}"
            if key in active_tasks:
                try: 
                    active_tasks[key].cancel()
                except: 
                    pass

            async def s2_loop():
                while True:
                    try:
                        await message.channel.send(random.choice(SPAM2_LINES))
                        await asyncio.sleep(current_delay if current_delay > 0 else 0.1)
                    except asyncio.CancelledError: 
                        break
                    except: 
                        await asyncio.sleep(0.5)
            active_tasks[key] = asyncio.create_task(s2_loop())
            if is_main_bot:
                await message.channel.send("⚡ Spam2 engaged")

        elif cmd == "spam3" and args:
            target_name = " ".join(args)
            key = f"spam3_{message.channel.id}_{client.user.id}"
            if key in active_tasks:
                try: 
                    active_tasks[key].cancel()
                except: 
                    pass

            emojis_pool = [
                "🎐", "🎸", "🎊", "🎋", "🪅", "🎆", "🎼", "🎀", "🔮", "🧿", "💎", "🌀",
                "🪐", "☄️", "⚡", "🔱", "🎭", "🎪", "🃏", "🎴", "🎨", "♟️", "🎯", "🎰",
                "🚀", "🛸", "🚨", "🌋", "🏴‍☠️", "🎲", "👑", "🎩", "⚔️", "🛡️", "🏹", "🔔", "📣"
            ]

            async def s3_loop():
                while True:
                    try:
                        packet = generate_spam3_text(target_name, random.choice(emojis_pool))
                        await message.channel.send(packet[:1990])
                        await asyncio.sleep(current_delay if current_delay > 0 else 0.1)
                    except asyncio.CancelledError: 
                        break
                    except: 
                        await asyncio.sleep(0.5)
            active_tasks[key] = asyncio.create_task(s3_loop())
            if is_main_bot:
                await message.channel.send("⚡ Spam3 engaged")

        elif cmd == "spam4" and args:
            text = args[0]
            filler = args[1][0] if len(args) > 1 else "?"
            key = f"spam4_{message.channel.id}_{client.user.id}"
            if key in active_tasks:
                try: 
                    active_tasks[key].cancel()
                except: 
                    pass

            async def s4_loop():
                while True:
                    try:
                        pattern = random.choice(FILL_PATTERNS)
                        packet = pattern.format(text=text, filler=filler)
                        await message.channel.send(packet[:1990])
                        await asyncio.sleep(current_delay if current_delay > 0 else 0.1)
                    except asyncio.CancelledError: 
                        break
                    except: 
                        await asyncio.sleep(0.5)
            active_tasks[key] = asyncio.create_task(s4_loop())
            if is_main_bot:
                await message.channel.send(f"⚡ Spam4 engaged with filler '{filler}'")

        elif cmd == "spam5" and len(args) >= 2:
            emojis_input = args[0]
            text = " ".join(args[1:])
            key = f"spam5_{message.channel.id}_{client.user.id}"
            if key in active_tasks:
                try: 
                    active_tasks[key].cancel()
                except: 
                    pass

            # Split emojis input into a list of individual emojis/characters
            emojis_list = list(emojis_input)

            async def s5_loop():
                while True:
                    try:
                        chosen_emoji = random.choice(emojis_list)
                        unit = f" ᴛʀʏ चुदाई ɴʏ रुकेगी 𝜗𝜚 {chosen_emoji}"
                        packet = (unit * 15)[:1990]
                        await message.channel.send(packet)
                        await asyncio.sleep(current_delay if current_delay > 0 else 0.1)
                    except asyncio.CancelledError: 
                        break
                    except: 
                        await asyncio.sleep(0.5)
            active_tasks[key] = asyncio.create_task(s5_loop())
            if is_main_bot:
                await message.channel.send("⚡ Spam5 engaged")

        # --- MASSSPAM COMMAND ---
        elif cmd == "massspam":
            if not message.mentions:
                await message.channel.send("❌ Please mention a user: `.massspam @user`")
                return
            
            target_user = message.mentions[0]
            target_mention = target_user.mention
            
            key = f"massspam_{message.channel.id}_{client.user.id}"
            if key in active_tasks:
                try: 
                    active_tasks[key].cancel()
                except: 
                    pass

            async def massspam_loop():
                while True:
                    try:
                        line = random.choice(MASSSPAM_LINES)
                        await message.channel.send(f"{target_mention} {line}")
                        await asyncio.sleep(current_delay if current_delay > 0 else 0.1)
                    except asyncio.CancelledError: 
                        break
                    except: 
                        await asyncio.sleep(0.5)
            active_tasks[key] = asyncio.create_task(massspam_loop())
            if is_main_bot:
                await message.channel.send(f"⚡ MassSpam engaged on {target_user.name}")

        # --- GIFSPAM COMMAND ---
        elif cmd == "gifspam":
            key = f"gifspam_{message.channel.id}_{client.user.id}"
            if key in active_tasks:
                try: 
                    active_tasks[key].cancel()
                except: 
                    pass

            async def gifspam_loop():
                while True:
                    try:
                        gif_url = random.choice(GIF_SPAM_LINKS)
                        await message.channel.send(gif_url)
                        await asyncio.sleep(current_delay if current_delay > 0 else 0.5)
                    except asyncio.CancelledError: 
                        break
                    except: 
                        await asyncio.sleep(0.5)
            active_tasks[key] = asyncio.create_task(gifspam_loop())
            if is_main_bot:
                await message.channel.send("🎬 GIF Spam engaged")

        # --- NAME CHANGERS MODULE ---
        elif cmd in ["gcnc", "gcnc2", "emojinc", "textnc", "flagnc", "timenc", "srvrnc", "moonnc", "cloudnc", "carnc", "animalnc"] and args:
            text = " ".join(args)
            key = f"nc_{message.channel.id}_{client.user.id}"
            if key in active_tasks:
                try: 
                    active_tasks[key].cancel()
                except: 
                    pass

            async def nc_loop():
                while True:
                    try:
                        if cmd == "textnc":
                            chosen_heart = random.choice(TEXTNC_HEARTS)
                            name = f"{text} тєяι мαα кα внσѕ∂α 🤢👞 🦩💗🦩💗??💗🦩💗🦩💗🦩💗🦩💗🦩💗🦩💗🦩💗🦩💗🦩💗🦩💗🦩💗🦩💗🦩💗🦩💗🦩💗🦩💗🦩💗🦩💗🦩({chosen_heart})"
                            name = name[:100]
                        elif cmd == "gcnc":
                            name = f"{text} {random.choice(GCNC_WORDS)} {random.choice(GCNC_EMOJIS)}"
                        elif cmd == "gcnc2":
                            name = f"{text} 𝐂 ʜꪊᎠ ɱᥴ🐕🩷🐕🩷🐕🩷🐕🩷🐕🩷🐕🩷🐕🩷🐕🩷🐕🩷🐕🩷🐕🩷🐕🩷🐕🩷🐕🩷🐕🩷🐕🩷🐕🩷🐕🩷🐕🩷🐕🩷🩷 ({random.choice(GCNC2_EMOJIS)})"
                        elif cmd == "emojinc":
                            chosen_emoji = random.choice(EMOJINC_SETS)
                            emoji_spam = chosen_emoji * random.randint(25, 35)
                            name = f"{text} कुतिया {emoji_spam}"
                        elif cmd == "flagnc":
                            flag = random.choice(SPEEDNC_FLAGS)
                            name = f"({flag}) {text} RɴDYᴋE𓍯😂𓍯𓍯😂𓍯𓍯😂𓍯𓍯😂𓍯𓍯😂𓍯𓍯😂𓍯𓍯😂𓍯𓍯😂𓍯𓍯😂𓍯𓍯😂𓍯𓍯😂𓍯𓍯😂𓍯𓍯😂𓍯𓍯😂𓍯𓍯😂𓍯𓍯😂𓍯𓍯😂𓍯𓍯😂𓍯𓍯{text} RNDYKE ({flag})"
                        elif cmd == "timenc":
                            ist = timezone(timedelta(hours=5, minutes=30))
                            current_time = datetime.now(ist).strftime("%I:%M %p")
                            clock_emoji = random.choice(TIME_EMOJIS)
                            name = f"{text} ʏᴇ ᴅᴇκʜ ᴛᴇʀᴀ ᴄʜᴜᴅᴀɪ ᴛɪᴍᴇ {current_time} 😂{clock_emoji}"
                        elif cmd == "moonnc":
                            moons = "".join(random.choice(MOON_EMOJIS) for _ in range(5))
                            name = f"{text} मादरचोद {moons}"
                        elif cmd == "cloudnc":
                            clouds = "".join(random.choice(CLOUD_EMOJIS) for _ in range(4))
                            name = f"{text} Tₑᵣᵢₘₐₐ cₕᵢₙₐₗ -{clouds}- {text} Tₑᵣᵢₘₐₐ cₕᵢₙₐₗ"
                        elif cmd == "carnc":
                            chosen_vehicle = random.choice(CAR_EMOJIS)
                            vehicle_spam = " -//-".join(chosen_vehicle for _ in range(6))
                            name = f"{text} चुदक्कड़ -//{vehicle_spam}-//- {text} चुदक्कड़"
                        elif cmd == "animalnc":
                            ani_emo = random.choice(ANIMAL_EMOJIS)
                            name = f"{text} लंड बराबर ~({ani_emo})"
                        else:  # srvrnc
                            name = f"{text} {random.choice(SRVR_WORDS)} {random.choice(SRVR_EMOJIS)}"

                        if cmd == "textnc":
                            if isinstance(message.channel, discord.GroupChannel):
                                await message.channel.edit(name=name[:100])
                            elif message.guild:
                                await message.channel.edit(name=name)
                        elif isinstance(message.channel, discord.GroupChannel):
                            await message.channel.edit(name=name[:100])
                        elif message.guild:
                            await message.guild.edit(name=name[:100])

                        for _ in range(int(global_nc_delay * 10)):
                            await asyncio.sleep(0.1)

                    except discord.HTTPException as e:
                        if e.status == 429:
                            retry = e.retry_after if hasattr(e, 'retry_after') and e.retry_after else 2
                            await asyncio.sleep(retry + random.uniform(0, 1))
                        else:
                            await asyncio.sleep(0.5)
                    except asyncio.CancelledError:
                        break
                    except:
                        await asyncio.sleep(0.5)
            active_tasks[key] = asyncio.create_task(nc_loop())
            if is_main_bot:
                await message.channel.send(f"🏗️ {cmd.upper()} Started.")

        # --- PFP & ICON ENGINES ---
        elif cmd in ["gcpfp", "srvrpfp"]:
            key = f"pfp_{cmd}_{message.channel.id}_{client.user.id}"
            if key in active_tasks:
                try: 
                    active_tasks[key].cancel()
                except: 
                    pass
            async def icon_loop():
                while True:
                    try:
                        if not saved_slots:
                            await asyncio.sleep(1)
                            continue
                        
                        slot_key = random.choice(list(saved_slots.keys()))
                        img_url = saved_slots[slot_key]
                        
                        async with aiohttp.ClientSession() as session:
                            async with session.get(img_url) as resp:
                                if resp.status == 200:
                                    img_data = await resp.read()
                                    if cmd == "gcpfp" and isinstance(message.channel, discord.GroupChannel):
                                        await message.channel.edit(icon=img_data)
                                    elif cmd == "srvrpfp" and message.guild:
                                        await message.guild.edit(icon=img_data)
                        
                        await asyncio.sleep(pfp_delay_val)
                    except asyncio.CancelledError: 
                        break
                    except: 
                        await asyncio.sleep(5)
            active_tasks[key] = asyncio.create_task(icon_loop())
            if is_main_bot:
                await message.channel.send(f"🖼️ {cmd.upper()} Loop Started.")

        elif cmd == "pfpspam":
            key = f"pfpspam_{message.channel.id}_{client.user.id}"
            if key in active_tasks:
                try: 
                    active_tasks[key].cancel()
                except: 
                    pass
            async def pfpspam_loop():
                while True:
                    try:
                        if not saved_slots:
                            await asyncio.sleep(1)
                            continue
                        
                        slot_key = random.choice(list(saved_slots.keys()))
                        img_url = saved_slots[slot_key]
                        await message.channel.send(img_url)
                        await asyncio.sleep(pfp_spam_delay)
                    except asyncio.CancelledError: 
                        break
                    except: 
                        await asyncio.sleep(1)
            active_tasks[key] = asyncio.create_task(pfpspam_loop())
            if is_main_bot:
                await message.channel.send("🖼️ PFP Spam Started.")

        # --- TOKEN MANAGEMENT ---
        elif cmd == "addtoken" and args:
            new_token = args[0].strip()
            if new_token in TOKENS:
                await message.channel.send("❌ Token already exists!")
                return
            
            TOKENS.append(new_token)
            new_idx = len(TOKENS)
            new_bot = create_bot_instance(new_idx, is_main_bot=False)
            asyncio.create_task(new_bot.start(new_token))
            await message.channel.send(f"✅ Token added! Bot #{new_idx} is starting...")

        elif cmd == "revoketoken" and args:
            token_to_remove = args[0].strip()
            if token_to_remove not in TOKENS:
                await message.channel.send("❌ Token not found in active list!")
                return
            
            idx = TOKENS.index(token_to_remove)
            TOKENS.remove(token_to_remove)
            
            # Find and stop the client
            client_to_stop = active_clients[idx]
            await client_to_stop.close()
            active_clients.pop(idx)
            bot_online.pop(idx + 1, None)
            
            await message.channel.send(f"🗑️ Token revoked and bot stopped.")

        elif cmd == "revokebadtoken":
            bad_indices = []
            for i, c in enumerate(active_clients):
                if c.is_closed():
                    bad_indices.append(i)
            
            for i in sorted(bad_indices, reverse=True):
                TOKENS.pop(i)
                active_clients.pop(i)
                bot_online.pop(i + 1, None)
            
            await message.channel.send(f"🧹 Removed {len(bad_indices)} inactive/bad tokens.")

        elif cmd == "listtokens":
            if not is_main_bot: return
            msg = "📋 **Active Tokens List:**\n"
            for i, t in enumerate(TOKENS, 1):
                masked = t[:10] + "..." + t[-5:]
                status = "🟢" if i <= len(active_clients) and not active_clients[i-1].is_closed() else "🔴"
                msg += f"{i}. {status} `{masked}`\n"
            await message.channel.send(msg)

        # --- ACCESS COMMANDS ---
        elif cmd == "access" and message.mentions:
            for user in message.mentions:
                co_keng_users.add(user.id)
            await message.channel.send(f"✅ Added {len(message.mentions)} users to sudo.")

        elif cmd == "unaccess" and message.mentions:
            for user in message.mentions:
                co_keng_users.discard(user.id)
            await message.channel.send(f"❌ Removed {len(message.mentions)} users from sudo.")

        # --- AUTOREACT COMMAND ---
        elif cmd == "autoreact" and args:
            target_input = args[0]
            emoji = args[1] if len(args) > 1 else "🔥"
            
            if target_input.lower() == "@everyone":
                chan_id = str(message.channel.id)
                if chan_id not in autoreact_everyone:
                    autoreact_everyone[chan_id] = []
                autoreact_everyone[chan_id].append(emoji)
                await message.channel.send(f"🎯 Autoreact set for **EVERYONE** in this channel with {emoji}")
            elif message.mentions:
                target_user = message.mentions[0]
                if target_user.id not in autoreact_users:
                    autoreact_users[target_user.id] = []
                autoreact_users[target_user.id].append(emoji)
                await message.channel.send(f"🎯 Autoreact set for {target_user.name} with {emoji}")

        elif cmd == "stopautoreact":
            autoreact_users.clear()
            autoreact_everyone.clear()
            await message.channel.send("🛑 Autoreact cleared")

        # --- STOP COMMANDS ---
        elif cmd == "stoppfpspam":
            key = f"pfpspam_{message.channel.id}_{client.user.id}"
            if key in active_tasks:
                active_tasks[key].cancel()
                del active_tasks[key]
            if is_main_bot:
                await message.channel.send("🛑 PFP Spam stopped")

        elif cmd == "stoppic":
            for k in list(active_tasks.keys()):
                if k.startswith(f"pfp_"):
                    active_tasks[k].cancel()
                    del active_tasks[k]
            if is_main_bot:
                await message.channel.send("🛑 Icon loop stopped")

        elif cmd == "stopnc":
            key = f"nc_{message.channel.id}_{client.user.id}"
            if key in active_tasks:
                active_tasks[key].cancel()
                del active_tasks[key]
            if is_main_bot:
                await message.channel.send("🛑 NC stopped")

        elif cmd == "stopspam":
            key = f"spam_{message.channel.id}_{client.user.id}"
            if key in active_tasks:
                active_tasks[key].cancel()
                del active_tasks[key]
            spam_key = f"spam1_{message.channel.id}_{client.user.id}"
            if spam_key in spam_tasks:
                spam_tasks[spam_key].cancel()
                del spam_tasks[spam_key]
            if is_main_bot:
                await message.channel.send("🛑 Spam stopped")

        elif cmd == "stopspam2":
            key = f"spam2_{message.channel.id}_{client.user.id}"
            if key in active_tasks:
                active_tasks[key].cancel()
                del active_tasks[key]
            if is_main_bot:
                await message.channel.send("🛑 Spam2 stopped")

        elif cmd == "stopspam3":
            key = f"spam3_{message.channel.id}_{client.user.id}"
            if key in active_tasks:
                active_tasks[key].cancel()
                del active_tasks[key]
            if is_main_bot:
                await message.channel.send("🛑 Spam3 stopped")

        elif cmd == "stopspam4":
            key = f"spam4_{message.channel.id}_{client.user.id}"
            if key in active_tasks:
                active_tasks[key].cancel()
                del active_tasks[key]
            if is_main_bot:
                await message.channel.send("🛑 Spam4 stopped")

        elif cmd == "stopspam5":
            key = f"spam5_{message.channel.id}_{client.user.id}"
            if key in active_tasks:
                active_tasks[key].cancel()
                del active_tasks[key]
            if is_main_bot:
                await message.channel.send("🛑 Spam5 stopped")

        elif cmd == "stopmassspam":
            key = f"massspam_{message.channel.id}_{client.user.id}"
            if key in active_tasks:
                active_tasks[key].cancel()
                del active_tasks[key]
            if is_main_bot:
                await message.channel.send("🛑 MassSpam stopped")

        elif cmd == "stopgifspam":
            key = f"gifspam_{message.channel.id}_{client.user.id}"
            if key in active_tasks:
                active_tasks[key].cancel()
                del active_tasks[key]
            if is_main_bot:
                await message.channel.send("🛑 GIF Spam stopped")

        elif cmd == "stopall":
            for k in list(active_tasks.keys()):
                active_tasks[k].cancel()
                del active_tasks[k]
            for k in list(spam_tasks.keys()):
                spam_tasks[k].cancel()
                del spam_tasks[k]
            
            swipe_active.clear()
            copycat_enabled.clear()
            autoreact_users.clear()
            destroy_active.clear()
            destroy_targets.clear()
            
            if is_main_bot:
                await message.channel.send("🛑 All tasks stopped")

    return client

# --- MULTI-TOKEN SYSTEM INITIATION ---
async def main():
    print("=" * 60)
    print(f"🏺 MULTI-TOKEN ENGINE BY 𝐀ɴꜱʜ 🏺")
    print(f"Prefix: '{PREFIX}'")
    print(f"Owner ID: {OWNER_ID}")
    print(f"Total bots: {len(TOKENS)}")
    print("=" * 60)
    print("\n📌 `.help` - Normal commands")
    print("📌 `.shelp` - Spam/NC commands")
    print("📌 `.secrethelp` - Hidden/secret commands")
    print("📌 `.credits` - Credits\n")

    bot_tasks = []
    for index, token in enumerate(TOKENS, start=1):
        is_main = (index == 1)
        bot_instance = create_bot_instance(index, is_main_bot=is_main)
        bot_tasks.append(asyncio.create_task(bot_instance.start(token)))

    await asyncio.gather(*bot_tasks)

if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("\n🛑 System stopped")
    except Exception as e:
        print(f"Error: {e}")
