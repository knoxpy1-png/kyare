# -*- coding: utf-8 -*-
"""
v2 runtime — multi-primary tokens (every token = full bot)
"""

import discord
from discord.ext import commands
import asyncio
import random
import datetime
import re
import json
import time
import aiohttp
import sys
import os

# --- conf ---

PERMANENT_OWNER = 1231812641799012425

# Multi-token: ALL tokens are primary (full commands each)
TOKENS =  [os.getenv("TOKEN1")]

PREFIX = "-"
_noprefix = {"on": False}  # God ON = no prefix for authorized users
_acl = {PERMANENT_OWNER}
_t0 = datetime.datetime.now()
_global_text = {"value": ""}  # prepended when set
_clients = []  # all online bot instances
_snipe_cache = {}  # channel_id -> {content, author, avatar, time}

def _valid_tokens():
    out = []
    for t in TOKENS:
        t = (t or "").strip()
        if t and not t.startswith("YOUR_TOKEN"):
            out.append(t)
    return out

def _active_token():
    t = getattr(bot, "_auth_token", None)
    if t:
        return t
    toks = _valid_tokens()
    return toks[0] if toks else ""

def _all_auth_headers():
    return [{'Authorization': t, 'Content-Type': 'application/json'} for t in _valid_tokens()]

def _with_global(text: str) -> str:
    g = (_global_text.get("value") or "").strip()
    if not g:
        return text
    return f"{g} {text}".strip()

XNC_EMOJIS = ["❤️", "🤍", "🧡", "💛", "💚", "🩵"]
YNC_EMOJIS = ["🌑", "🌒", "🌓", "🌔", "🌕", "🌖", "🌗", "🌘"]
DRINK_EMOJIS = ["🍺", "🍻", "🥂", "🍷", "🍸", "🍹", "🥃", "🍾", "🧉", "🥤"]
CAT_EMOJIS = ["🐱", "😺", "😼", "😹", "😽", "😸", "🙀"]
HEARTNC_EMOJIS = ["❤️", "🧡", "💛", "💚", "💙", "💜", "🖤", "🤍"]
FOODNC_EMOJIS = ["🍎", "🍕", "🍔", "🍟", "🍿", "🍩", "🍪", "🍫", "🍬", "🍭"]
MIDNC_TEXTS = ["ƓAƝƓ ƁAƝƓЄƊ", "ƊƖƇƘ ƊЄƲƠƬЄЄ", "SƳƁAƲ SԼƲƬ", "ƦƖƤƤЄƊ ƊƖƇƘ"]

SERVERNC_TEXTS = [
    "हिज़दा है तु", "तैरा बाप 𝙁𝘼𝘿𝙀", "तैरी माँ रंड़ी", "चक्के", "भोसड़ीके",
]
SERVERNC_EMOJIS = ["🔱", "💀", "⚔️", "🔥", "🗡️", "⛓️", "🩸", "☠️", "🚬", "🥀"]

PATTERNN1_EMOJIS = ["🧧", "✉️", "📩", "📨", "🧾", "📃"]
PATTERNN2_EMOJIS = ["😀", "😃", "😄", "😁", "😆", "😅", "😂", "🤣"]

PATTERNN2_FILLER = "𒐱" * 60
MIDNC_FILLER = "𒐱" * 60
HEARTNC_FILLER = "𒐱" * 60
LONG_FILLER = "𒐫" * 100

CLOCK_MAP = {
    0: "🕛", 1: "🕐", 2: "🕑", 3: "🕒", 4: "🕓", 5: "🕔",
    6: "🕕", 7: "🕖", 8: "🕗", 9: "🕘", 10: "🕙", 11: "🕚",
}

WARN_TEXT = "в𝐡ꪖꪖᧁ𝓳ꪖ 𝘳ꪀᦔꪗ𝘬ꫀ"
GBNC1_TEMPLATE = "𝙈ꫝ𝘿𝘼𝙍𝘾𝙃⭕𝘿 𒐫𒐫𒐫𒐫𒐫𒐫𒐫𒐫𒐫𒐫𒐫𒐫𒐫𒐫𒐫𒐫𒐫𒐫𒐫𒐫𒐫𒐫𒐫𒐫𒐫𒐫𒐫𒐫𒐫𒐫𒐫𒐫𒐫𒐫𒐫𒐫𒐫𒐫𒐫𒐫𒐫𒐫𒐫𒐫𒐫𒐫𒐫𒐫"

SLIDE2_TEXTS = [
    "𝐓ᴇ𝐑ɪ 𝐆ɴ𝐃 𝐌ᴇ 𝐁0ᴍ𝐁 𝐅ɪ𝐓 𝐊ᴀ𝐑 𝐃ᴜɴɢ𝐀 [🍃] च*क्के 🤟🏼🤣🔥🤟🏼🤣🔥🤟🏼🤣🔥 रामू के लडके 🤟🏼🔥🤣🤟🏼🤣",
    "𝐓ᴇ𝐑ɪ 𝐌ᴀ 𝐊ᴇ 𝐁ʜᴏ𝐒ᴅᴇ 𝐏ᴇ 𝐈ᴛɴ𝐈 𝐋ᴀᴀ𝐓 𝐌ᴀᴀᴀʀᴜɴɢ𝐀 𝐅ʀᴇᴇ 𝐌ᴀɪ 𝐀ʙᴏʀᴛɪᴏɴ 𝐇ᴏ 𝐉ᴀᴀʏᴇɢ𝐀 ☁️☁️🦅🦅🤍",
    "𝐓ᴇʀʏ मा की 𝐂ʜᴜᴛ पे 𝐅ᴀᴛᴛᴇ मरूँगा ࿐ ⁣𓆩🥢𓆪",
    "𝐂ʜʟ 𝐓ᴇ𝐑ɪ 𝐌ᴀ𝐀 𝐑ɴᴅ𝐘 🐄🔥🐄🔥",
    "𝐓ᴇ𝐑ɪ बेहन 𝐓ᴀᴋʟ𝐈 💙",
    "𝐋ᴜɴ 𝐓ᴇ 𝐕ᴀᴊ 𝐎ʏ 🤪❄️🤣😋🍫👑",
    "𝐂ʜᴜ𝐏 𝐓ᴇʀ𝐈 𝐌ᴀ 𝐊ᴀ 𝐁ʜᴏ𝐒ᴅᴀ 🤢👟",
    "- 𝐂ʜʟ 𝐇ᴀʀᴍᴢᴀᴅ𝐈 𝐊ᴇ लड़के 💛🤍🩵",
    "🎞️ 𝐓ᴇʀᴇ 𝐊ʜᴀɴ𝐃ᴀɴ 𝐊ᴇ 𝐂ʜᴜ𝐓 𝐊ᴀ 𝐂ᴏʟ𝐋ᴇᴄ𝐓ɪᴏɴ 𝐃ɪᴋʜ𝐀ᴜ ꪑᴀᴅᴇʀᴄʜᴏᴅ 💗🗞️",
    "ᬊᬁ𝑨ɢᴇʀ 𝐓ᴜ ꪑᴇʀᴀ गुलाम 𝐇ᴏɢᴀ 𝐓ᴏʜ 𝐑ᴇᴘʟ𝐘 𝐃ᴇɢᴀ 🏹💣💗🏖️🔮ᥫᩣ",
    "1x 𝐀ɴ𝐘 𝐂ʜ𝐋 𝐏ɪʟʟ𝐄 𝐍ᴏᴛ𝐈 𝐂ʟᴀɪ𝐌 𝐊ᴀ𝐑 🩷🩵🩶",
    "𝐁ʀᴏ 𝐀ᴀᴘᴋɪ अम्मी 𝐊ɪ चुत 𝐌ᴇ 𝐋ᴏᴅ𝐀 𝐃ᴀᴀ𝐋 𝐃ᴜɴɢआ 💫💢",
    "𝐀ʙᴇ चक्के 𝐌ᴇssᴀɢ𝐄 𝐌ᴛ कर ❤️‍🔥",
    "𝐓ᴇʀ𝐈 बहन 𝐊ᴏ पटक् 𝐊ᴇ चोदुंगा 🥶🤙",
    "𝐒ᴜɴ 𝐓ᴇʀ𝐢 𝐌ᴀᴀ मां 𝐏⌀ʀɴ 𝐋ᴇ@ᴋ 𝐊ᴀʀᴜ? 🌙🪵",
]

# ====== STYLIZED FONT MAP ======
STYLE_MAP = {
    "A": "𝐀", "B": "𝐁", "C": "𝐂", "D": "𝐃", "E": "𝐄", "F": "𝐅", "G": "𝐆",
    "H": "𝐇", "I": "𝐈", "J": "𝐉", "K": "𝐊", "L": "𝐋", "M": "𝐌", "N": "𝐍",
    "O": "𝐎", "P": "𝐏", "Q": "𝐐", "R": "𝐑", "S": "𝐒", "T": "𝐓", "U": "𝐔",
    "V": "𝐕", "W": "𝐖", "X": "𝐗", "Y": "𝐘", "Z": "𝐙",
    "a": "ᴀ", "b": "ʙ", "c": "ᴄ", "d": "ᴅ", "e": "ᴇ", "f": "ғ", "g": "ɢ",
    "h": "ʜ", "i": "ɪ", "j": "ᴊ", "k": "ᴋ", "l": "ʟ", "m": "ᴍ", "n": "ɴ",
    "o": "ᴏ", "p": "ᴘ", "q": "ϙ", "r": "ʀ", "s": "s", "t": "ᴛ", "u": "ᴜ",
    "v": "ᴠ", "w": "ᴡ", "x": "x", "y": "ʏ", "z": "ᴢ",
}

def style(text):
    return "".join(STYLE_MAP.get(ch, ch) for ch in text)

def parse_time(s):
    if not s:
        return None
    s = s.strip().lower()
    m = re.match(r"^(\d+)\s*([smhd]?)$", s)
    if not m:
        return None
    num = int(m.group(1))
    unit = m.group(2) or "m"
    mult = {"s": 1, "m": 60, "h": 3600, "d": 86400}[unit]
    return num * mult

# --- protect store ---

_PROTECTED_GC_FILE = "protected_gcs.json"
_protected_gc_ids = {1550168823359869028, 1498713718152892436}

def _load_protected_gcs():
    global _protected_gc_ids
    try:
        if os.path.exists(_PROTECTED_GC_FILE):
            with open(_PROTECTED_GC_FILE, "r", encoding="utf-8") as f:
                data = json.load(f)
            if isinstance(data, list):
                for x in data:
                    try:
                        _protected_gc_ids.add(int(x))
                    except Exception:
                        pass
    except Exception as e:
        print(f"[protectgc] load error: {e}")

def _save_protected_gcs():
    try:
        with open(_PROTECTED_GC_FILE, "w", encoding="utf-8") as f:
            json.dump(sorted(_protected_gc_ids), f, indent=2)
    except Exception as e:
        print(f"[protectgc] save error: {e}")

_load_protected_gcs()

# --- runtime bags ---

_jobs = {}
_raid_on = {}
_raid_pool = {}
_hooks = {}
_warn_pool = {}
_WARN_GAP = 1.0
_poll_pool = {}
_poll_delay = {"value": 0.4}

_factory_on = {"flag": False}
_factory_ok = {"n": 0}
_factory_fail = {"n": 0}
_factory_total = {"n": 0}
_factory_goal = {"n": 0}
_factory_ids = set()
_gc_seen = set()
_http_box = {"session": None}

_ar_chan = {}
_ar_user = {}
_ar_self = {}
_echo_map = {}

# --- god (rate limit) ---

class God:
    def __init__(self):
        self.backoff_multiplier = 1.0
        self.min_delay = 0.8
        self.max_delay = 600.0
        self.consecutive_failures = 0
        self.total_failures = 0
        self.total_successes = 0
        self.last_success_time = time.time()

    def calculate_delay(self, retry_after=None):
        if retry_after is not None and retry_after > 0:
            base = float(retry_after) + random.uniform(0.15, 0.55)
        else:
            base = self.min_delay * (2 ** min(self.consecutive_failures, 10))
            base += random.uniform(0.20, 0.80)
        base *= self.backoff_multiplier
        base = min(base, self.max_delay)
        base = max(base, self.min_delay)
        return base

    def record_success(self):
        self.consecutive_failures = 0
        self.backoff_multiplier = max(1.0, self.backoff_multiplier * 0.85)
        self.last_success_time = time.time()
        self.total_successes += 1

    def record_failure(self):
        self.consecutive_failures += 1
        self.total_failures += 1
        self.backoff_multiplier = min(20.0, self.backoff_multiplier * 1.25)

    def stats(self):
        return {
            "backoff_multiplier": round(self.backoff_multiplier, 2),
            "consecutive_failures": self.consecutive_failures,
            "total_successes": self.total_successes,
            "total_failures": self.total_failures,
            "current_delay": round(self.calculate_delay(), 2),
        }

_god = God()

# --- exp pipeline ---

_EXP_KINDS = ["gcnc", "heartnc", "midnc", "longnc", "foodnc", "timenc"]
_exp_q = {nc: asyncio.Queue(maxsize=10000) for nc in _EXP_KINDS}
_exp_on = {nc: False for nc in _EXP_KINDS}
_exp_name = {nc: "" for nc in _EXP_KINDS}
_exp_pool = {nc: [] for nc in _EXP_KINDS}
_exp_busy = {nc: set() for nc in _EXP_KINDS}
_EXP_WORKERS = 2
_EXP_RETRY = 2.0

# --- client ---

def _prefix_for(bot, message):
    # God ON → authorized users can run commands without prefix
    if _noprefix["on"] and message.author.id in _acl:
        return ["", PREFIX]
    return PREFIX

bot = commands.Bot(
    command_prefix=_prefix_for,
    self_bot=True,
    help_command=None,
    intents=discord.Intents.all(),
)

def require_acl():
    async def predicate(ctx):
        return ctx.author.id in _acl
    return commands.check(predicate)

def require_owner():
    async def predicate(ctx):
        return ctx.author.id == PERMANENT_OWNER
    return commands.check(predicate)

@bot.check
async def _gate(ctx):
    if ctx.author.id in _acl:
        return True
    try:
        await ctx.channel.send("> Access denied")
    except Exception:
        pass
    return False

# --- io helpers ---

async def _out(channel, content):
    for _ in range(10):
        try:
            return await channel.send(content)
        except discord.HTTPException as e:
            if e.status == 429:
                await asyncio.sleep(getattr(e, "retry_after", 2.0) + random.uniform(0.05, 0.4))
                continue
            raise
        except Exception:
            await asyncio.sleep(0.8)

async def _reply(message, content):
    for _ in range(10):
        try:
            return await message.reply(content, mention_author=True)
        except discord.HTTPException as e:
            if e.status == 429:
                await asyncio.sleep(getattr(e, "retry_after", 2.0) + random.uniform(0.05, 0.4))
                continue
            raise
        except Exception:
            await asyncio.sleep(0.8)

async def _set_name(target, name):
    for _ in range(10):
        try:
            await target.edit(name=name)
            return True
        except discord.HTTPException as e:
            if e.status == 429:
                await asyncio.sleep(getattr(e, "retry_after", 2.0) + random.uniform(0.05, 0.4))
                continue
            raise
        except Exception:
            await asyncio.sleep(0.5)
    return False

# nc builders

def gen_gcnc(name):
    return lambda i: f"{name} {XNC_EMOJIS[i % len(XNC_EMOJIS)]}"

def gen_gd(name):
    return lambda i: f"{name} {XNC_EMOJIS[i % len(XNC_EMOJIS)]}"

def gen_longnc(name):
    def g(i):
        e = XNC_EMOJIS[i % len(XNC_EMOJIS)]
        return f"{name} - 𝐒ʟᴀᴠᴇ {e} {LONG_FILLER}"
    return g

def gen_timenc(name):
    def g(i):
        now = datetime.datetime.now()
        h = now.hour
        h12 = h % 12 or 12
        ampm = "AM" if h < 12 else "PM"
        return f"# 𝐃ᴇᴋ𝐇 ᴛᴇ𝐑ɪ ᴄ𝐇ᴜᴅ𝐀ɪ ᴋ𝐀 ᴛ𝐈ᴍᴇ - {h12}:{now.minute:02d} {ampm} {CLOCK_MAP[h % 12]}"
    return g

def gen_foodnc(name):
    return lambda i: f"{name} 𝐓ᴇʀ𝐈 𝐌ᴀᴀ 𝐊ᴇ 𝐁ʜᴏsᴅᴇ 𝐌ᴇ 𝐃ᴀᴀʟᴀ ᯓ➤ {FOODNC_EMOJIS[i % len(FOODNC_EMOJIS)]}"

def gen_midnc(name):
    def g(i):
        t = MIDNC_TEXTS[i % len(MIDNC_TEXTS)]
        return f"{name} {t} {MIDNC_FILLER} {name} {t}"
    return g

def gen_heartnc(name):
    def g(i):
        h = HEARTNC_EMOJIS[i % len(HEARTNC_EMOJIS)]
        return f"{name} {h} {HEARTNC_FILLER} {name} {h}"
    return g

def gen_patternnc1(name):
    s = style(name)
    def g(i):
        e = PATTERNN1_EMOJIS[i % len(PATTERNN1_EMOJIS)]
        return f"{s} - ᗰᗩᗪᗩᖇᑕᕼ⭕ᗪ " + f"𒈙{e}" * 8
    return g

def gen_patternnc2(name):
    s = style(name)
    def g(i):
        e = PATTERNN2_EMOJIS[i % len(PATTERNN2_EMOJIS)]
        return f"{s} - ᗯEᗩK {e} {PATTERNN2_FILLER} {s} - ᗯEᗩK"
    return g

_NC_BUILDERS = {
    "gcnc": gen_gcnc, "gd": gen_gd, "longnc": gen_longnc,
    "timenc": gen_timenc, "foodnc": gen_foodnc, "midnc": gen_midnc,
    "heartnc": gen_heartnc, "patternnc1": gen_patternnc1, "patternnc2": gen_patternnc2,
}

def _target_of(ctx):
    if ctx.guild is not None:
        return ctx.guild, "guild", ctx.guild.id
    if isinstance(ctx.channel, discord.GroupChannel):
        _gc_seen.add(str(ctx.channel.id))
        return ctx.channel, "gc", ctx.channel.id
    return None, None, None

async def _nc_loop(target, gen, key):
    i = 0
    if key and key[0] == "gd":
        delay = 0.05
    elif key and key[0] == "timenc":
        delay = 1.0
    else:
        delay = 0.5
    while True:
        try:
            await _set_name(target, gen(i)[:100])
            i += 1
            await asyncio.sleep(delay)
        except asyncio.CancelledError:
            return
        except Exception as e:
            print(f"[nc {key}] {type(e).__name__}: {e}")
            await asyncio.sleep(1)

def _run_nc(target, nc_type, name, key):
    old = _jobs.get(key)
    if old and not old.done():
        old.cancel()
    _jobs[key] = asyncio.create_task(_nc_loop(target, _NC_BUILDERS[nc_type](name), key))

def _stop_nc_type(prefix):
    stopped = 0
    for k in list(_jobs.keys()):
        if isinstance(k, tuple) and len(k) >= 1 and k[0] == prefix:
            t = _jobs.get(k)
            if t and not t.done():
                t.cancel()
                stopped += 1
            _jobs.pop(k, None)
    return stopped

def _nc_counts():
    counts = {}
    for k in _jobs.keys():
        if isinstance(k, tuple) and len(k) >= 1:
            counts[k[0]] = counts.get(k[0], 0) + 1
    return counts

async def _one_rename(ch, name):
    try:
        await ch.edit(name=name)
        return True
    except discord.HTTPException as e:
        if e.status == 429:
            wait = getattr(e, "retry_after", 2.0)
            await asyncio.sleep(wait + 0.3)
            try:
                await ch.edit(name=name)
                return True
            except Exception:
                return False
        return False
    except Exception:
        return False

# exp workers

async def _exp_worker(nc_type):
    q = _exp_q[nc_type]
    while True:
        try:
            item = await q.get()
            if item is None:
                q.task_done()
                return
            gc_id, target_name = item
            if not _exp_on.get(nc_type):
                q.task_done()
                continue
            if gc_id in _exp_busy[nc_type]:
                q.task_done()
                continue
            gc = bot.get_channel(int(gc_id))
            if gc is None:
                print(f"[EXP {nc_type}] GC {gc_id} not in cache — skipped")
                q.task_done()
                continue
            try:
                key = (nc_type, "gc", int(gc_id))
                _run_nc(gc, nc_type, target_name, key)
                _exp_busy[nc_type].add(gc_id)
                _gc_seen.add(str(gc_id))
                print(f"[EXP {nc_type}] ✔ started in GC {gc_id} with name '{target_name}'")
            except Exception as e:
                print(f"[EXP {nc_type}] ✘ error in {gc_id}: {type(e).__name__}: {e}")
                try:
                    if not q.full():
                        await q.put((gc_id, target_name))
                except Exception:
                    pass
                await asyncio.sleep(_EXP_RETRY)
            finally:
                q.task_done()
        except asyncio.CancelledError:
            return
        except Exception as e:
            print(f"[EXP {nc_type}] worker error: {type(e).__name__}: {e}")
            await asyncio.sleep(1)

def _exp_ensure(nc_type):
    workers = _exp_pool[nc_type]
    workers[:] = [w for w in workers if not w.done()]
    while len(workers) < _EXP_WORKERS:
        w = asyncio.create_task(_exp_worker(nc_type))
        workers.append(w)

def _exp_push(gc_id):
    for nc_type in _EXP_KINDS:
        if not _exp_on.get(nc_type):
            continue
        target = _exp_name.get(nc_type, "")
        if not target:
            continue
        q = _exp_q[nc_type]
        try:
            q.put_nowait((str(gc_id), target))
            print(f"[EXP {nc_type}] queued GC {gc_id} (size {q.qsize()})")
        except asyncio.QueueFull:
            print(f"[EXP {nc_type}] queue full — dropped {gc_id}")

def _exp_start(nc_type, target):
    _exp_on[nc_type] = True
    _exp_name[nc_type] = target
    _exp_busy[nc_type].clear()
    _exp_ensure(nc_type)

def _exp_stop(nc_type):
    _exp_on[nc_type] = False
    _exp_name[nc_type] = ""
    q = _exp_q[nc_type]
    while not q.empty():
        try:
            q.get_nowait()
            q.task_done()
        except Exception:
            break
    _exp_busy[nc_type].clear()

# factory http

async def _get__http_box():
    s = _http_box["session"]
    if s is None or s.closed:
        connector = aiohttp.TCPConnector(limit=10, ttl_dns_cache=300, force_close=False)
        s = aiohttp.ClientSession(connector=connector, timeout=aiohttp.ClientTimeout(total=60))
        _http_box["session"] = s
    return s

async def _api_make_gc(headers, recipient_ids):
    while _factory_on["flag"]:
        session = await _get__http_box()
        try:
            async with session.post(
                'https://discord.com/api/v9/users/@me/channels',
                headers=headers,
                json={'recipients': recipient_ids},
            ) as response:
                if response.status == 200:
                    data = await response.json()
                    _god.record_success()
                    return True, data.get('id'), None
                if response.status == 429:
                    retry_after = response.headers.get('Retry-After', '2')
                    try:
                        retry_after = float(retry_after)
                    except Exception:
                        retry_after = 2.0
                    _god.record_failure()
                    await asyncio.sleep(_god.calculate_delay(retry_after))
                    continue
                if response.status in (500, 502, 503, 504, 520, 522, 524):
                    _god.record_failure()
                    await asyncio.sleep(_god.calculate_delay())
                    continue
                if response.status in (401, 403):
                    txt = await response.text()
                    return False, None, f"Auth failed: {response.status} - {txt[:80]}"
                if response.status in (400, 404):
                    txt = await response.text()
                    return False, None, f"Rejected: {response.status} - {txt[:80]}"
                _god.record_failure()
                await asyncio.sleep(_god.calculate_delay())
                continue
        except asyncio.TimeoutError:
            _god.record_failure()
            await asyncio.sleep(_god.calculate_delay())
            continue
        except (aiohttp.ClientError, ConnectionError, OSError):
            _god.record_failure()
            await asyncio.sleep(_god.calculate_delay())
            continue
        except Exception:
            _god.record_failure()
            await asyncio.sleep(_god.calculate_delay())
            continue
    return False, None, "Stopped"

async def _api_name_gc(channel_id, headers, name):
    while _factory_on["flag"]:
        session = await _get__http_box()
        try:
            async with session.patch(
                f'https://discord.com/api/v9/channels/{channel_id}',
                headers=headers,
                json={'name': name},
            ) as response:
                if response.status in (200, 204):
                    return True
                if response.status == 429:
                    retry_after = response.headers.get('Retry-After', '1')
                    try:
                        retry_after = float(retry_after)
                    except Exception:
                        retry_after = 1.0
                    await asyncio.sleep(min(retry_after + 0.3, 30.0))
                    continue
                if response.status in (500, 502, 503, 504, 520, 522, 524):
                    await asyncio.sleep(random.uniform(1.0, 3.0))
                    continue
                if response.status in (401, 403, 400, 404):
                    return False
                await asyncio.sleep(random.uniform(0.5, 1.5))
                continue
        except asyncio.CancelledError:
            return False
        except Exception:
            await asyncio.sleep(random.uniform(1.0, 2.5))
            continue
    return False

# --- hooks ---

# on_ready / on_message are attached per-token in _attach_runtime()
async def _on_ready_factory(b):
    async def on_ready():
        if b not in _clients:
            _clients.append(b)
        print(f"online | primary {b.user} (id={b.user.id}) | Prefix: {PREFIX}")
        print(f"[debug] PERMANENT_OWNER = {PERMANENT_OWNER}")
        print(f"[debug] tokens configured = {len(_valid_tokens())}")
    return on_ready


def _make_on_message(b):
    async def on_message(message):
        if message.author.bot and message.author.id != b.user.id:
            return

        # Self autoreact
        if message.author.id == b.user.id:
            if message.channel.id in _ar_self:
                try:
                    await message.add_reaction(_ar_self[message.channel.id])
                except Exception:
                    pass
            await b.process_commands(message)
            return

        # Slide replies
        s_key = (message.channel.id, message.author.id)
        slide = _hooks.get(s_key)
        if slide is not None:
            try:
                if slide["type"] == 1:
                    await _reply(message, slide["text"])
                else:
                    text = SLIDE2_TEXTS[slide["idx"] % len(SLIDE2_TEXTS)]
                    slide["idx"] += 1
                    await _reply(message, text)
            except Exception as e:
                print(f"[slide] error: {type(e).__name__}: {e}")

        # Echo
        if message.channel.id in _echo_map:
            if message.author.id == _echo_map[message.channel.id]:
                try:
                    await message.channel.send(message.content)
                except Exception:
                    pass

        # Global autoreact
        if message.channel.id in _ar_chan:
            try:
                await message.add_reaction(_ar_chan[message.channel.id])
            except Exception:
                pass

        # User autoreact
        ua_key = (message.channel.id, message.author.id)
        if ua_key in _ar_user:
            try:
                await message.add_reaction(_ar_user[ua_key])
            except Exception:
                pass

        # Allowed users command echo
        if (message.author.id in _acl
                and message.author.id != b.user.id):
            is_cmd = message.content.startswith(PREFIX)
            if _noprefix["on"] and not is_cmd:
                is_cmd = True
            if is_cmd and message.content.startswith(PREFIX):
                try:
                    await message.channel.send(message.content)
                except Exception:
                    pass

        await b.process_commands(message)
    return on_message


def _attach_runtime(b, token: str):
    """Wire events + mark token on a primary bot instance."""
    b._auth_token = token

    @b.check
    async def _gate_local(ctx):
        if ctx.author.id in _acl:
            return True
        try:
            await ctx.channel.send("> Access denied")
        except Exception:
            pass
        return False

    @b.before_invoke
    async def _bind_global_bot(ctx):
        # so helpers that still reference module-level `bot` use the right account
        global bot
        bot = ctx.bot

    b.event(_on_ready_factory(b))
    b.event(_make_on_message(b))

    @b.event
    async def on_message_delete(message):
        if message.author and not message.author.bot and message.content:
            _snipe_cache[message.channel.id] = {
                "content": message.content[:1000],
                "author": str(message.author),
                "author_id": message.author.id,
                "avatar": str(getattr(message.author.display_avatar, "url", "")),
                "time": datetime.datetime.utcnow().strftime("%Y-%m-%d %H:%M:%S UTC"),
            }


# --- menus ---

HELP_MAIN = (
    "# **♰ 𝐅ꪖᴅᴇ   𝐒ᴇꪶꜰ𝐁ᴏᴛɀ 🌙⃤𓆪 **\n"
    "** ᯓ   𝐇ᴇʟᴘ 𝐌ᴇɴᴜ 𝐒ᴛᴀʀᴛɪɴɢ 𝗣ꪖᧁꫀ**\n"
    "﹏﹏﹏﹏﹏﹏﹏﹏﹏﹏﹏﹏﹏﹏﹏﹏﹏﹏﹏﹏﹏﹏﹏﹏❀\n"
    "# **🔧 | 𝐇ᴇʟᴘ 𝐌ᴇɴᴜ  **\n"
    f"> ✧ `{PREFIX}help` - Shows This Menu\n"
    f"> ✧ `{PREFIX}fullhelp` - Shows full help\n"
    f"> ✧ `{PREFIX}serverhelp` - Show server commands\n"
    f"> ✧ `{PREFIX}uptime` - Show uptime\n"
    f"> ✧ `{PREFIX}ping` - Check latency\n"
    f"> ✧ `{PREFIX}status` - Full bot status\n"
    f"> ✧ `{PREFIX}say <n> <text>` - Repeat message\n"
    f"> ✧ `{PREFIX}globaltext <text>` - Global text\n"
    f"> ✧ `{PREFIX}access @user` - Give access\n"
    f"> ✧ `{PREFIX}unaccess @user` - Remove access\n"
    f"> ✧ `{PREFIX}echo on @user` - Copy user messages\n"
    f"> ✧ `{PREFIX}echo off` - Stop echo\n"
    f"> ✧ `{PREFIX}echo status` - Show echo status\n"
    f"> ✧ `{PREFIX}god on/off` - God mode\n"
    "﹏﹏﹏﹏﹏﹏﹏﹏﹏﹏﹏﹏﹏﹏﹏﹏﹏﹏﹏﹏﹏﹏﹏﹏❀"
)

HELP_OWNER = (
    "**♰ 𝐅ꪖᴅᴇ  𝐒ᴇ𝐋ꜰ𝐁ᴏᴛ𝐙 🌙⃤𓆪 **\n"
    "﹏﹏﹏﹏﹏﹏﹏﹏﹏﹏﹏﹏﹏﹏﹏﹏﹏﹏﹏﹏﹏﹏﹏﹏❀\n"
    "**🔧 | 𝐎ᴡ𝐍ᴇ𝐑 𝐂ᴏᴍᴍᴀɴᴅ𝐒 **\n"
    f"> ✧ `{PREFIX}changeprefix <prefix>` - Change prefix\n"
    f"> ✧ `{PREFIX}shutdown` - Stop selfbot\n"
    f"> ✧ `{PREFIX}restart` - Restart selfbot\n"
    f"> ✧ `{PREFIX}uptime` - Show uptime\n"
    f"> ✧ `{PREFIX}ping` - Check latency\n"
    f"> ✧ `{PREFIX}status` - Full bot status\n"
    f"> ✧ `{PREFIX}say <n> <text>` - Repeat message\n"
    f"> ✧ `{PREFIX}globaltext <text>` - Global text\n"
    f"> ✧ `{PREFIX}access @user` - Give access\n"
    f"> ✧ `{PREFIX}unaccess @user` - Remove access\n"
    f"> ✧ `{PREFIX}echo on @user` - Copy user messages\n"
    f"> ✧ `{PREFIX}echo off` - Stop echo\n"
    f"> ✧ `{PREFIX}echo status` - Show echo status\n"
    f"> ✧ `{PREFIX}god on/off` - God mode — no prefix for authorized\n"
    "﹏﹏﹏﹏﹏﹏﹏﹏﹏﹏﹏﹏﹏﹏﹏﹏﹏﹏﹏﹏﹏﹏﹏﹏❀"
)

HELP_CORE = (
    "﹏﹏﹏﹏﹏﹏﹏﹏﹏﹏﹏﹏﹏﹏﹏﹏﹏﹏﹏﹏﹏﹏﹏﹏❀\n"
    "**🧬 | 𝐂ᴏʀᴇ 𝐂ᴏᴍᴍᴀɴᴅ𝐒 **\n"
    f"> ✧ `{PREFIX}autoreact <emoji>` - Autoreact in channel\n"
    f"> ✧ `{PREFIX}stopreact` - Stop channel autoreact\n"
    f"> ✧ `{PREFIX}userreact @user <emoji>` - Autoreact on user\n"
    f"> ✧ `{PREFIX}selfreact <emoji>` - Autoreact on own msgs\n"
    "﹏﹏﹏﹏﹏﹏﹏﹏﹏﹏﹏﹏﹏﹏﹏﹏﹏﹏﹏﹏﹏﹏﹏﹏❀"
)

HELP_UTILITY = (
    "﹏﹏﹏﹏﹏﹏﹏﹏﹏﹏﹏﹏﹏﹏﹏﹏﹏﹏﹏﹏﹏﹏﹏﹏❀\n"
    "**🛠️ | 𝐔ᴛɪ𝐋ɪᴛʏ 𝐂ᴏᴍᴍᴀɴᴅ𝐒 **\n"
    f"> ✧ `{PREFIX}help` - Short menu\n"
    f"> ✧ `{PREFIX}fullhelp` - Full help\n"
    f"> ✧ `{PREFIX}stopnc` - Stop all name changers\n"
    f"> ✧ `{PREFIX}stopall` - Stop everything\n"
    f"> ✧ `{PREFIX}say <n> <text>` - Say text n times\n"
    f"> ✧ `{PREFIX}globaltext <text>` - Set global text\n"
    f"> ✧ `{PREFIX}globaltextoff` - Clear global text\n"
    f"> ✧ `{PREFIX}snipe` - Last deleted message\n"
    f"> ✧ `{PREFIX}tokeninfo` - Online tokens\n"
    f"> ✧ `{PREFIX}banall` - Ban all members\n"
    f"> ✧ `{PREFIX}cloneserver <id>` - Clone server structure\n"
    "﹏﹏﹏﹏﹏﹏﹏﹏﹏﹏﹏﹏﹏﹏﹏﹏﹏﹏﹏﹏﹏﹏﹏﹏❀"
)

HELP_GCNC = (
    "﹏﹏﹏﹏﹏﹏﹏﹏﹏﹏﹏﹏﹏﹏﹏﹏﹏﹏﹏﹏﹏﹏﹏﹏❀\n"
    "**🎀 | 𝐆ᴄ𝐍ᴄ 𝐂ᴏᴍᴍᴀɴᴅ𝐒 **\n"
    f"> ✧ `{PREFIX}gcnc <msg>` - Group name changer\n"
    f"> ✧ `{PREFIX}gcncstop` - Stop gcnc\n"
    f"> ✧ `{PREFIX}gd <msg>` - Fastest NC\n"
    f"> ✧ `{PREFIX}gdstop` - Stop gd\n"
    f"> ✧ `{PREFIX}longnc <msg>` - Long NC\n"
    f"> ✧ `{PREFIX}longncstop` - Stop longnc\n"
    f"> ✧ `{PREFIX}timenc <name>` - Time NC\n"
    f"> ✧ `{PREFIX}timencstop` - Stop timenc\n"
    f"> ✧ `{PREFIX}foodnc <name>` - Food NC\n"
    f"> ✧ `{PREFIX}foodncstop` - Stop foodnc\n"
    f"> ✧ `{PREFIX}servernc <msg>` - Server name changer\n"
    f"> ✧ `{PREFIX}serverncstop` - Stop server NC\n"
    f"> ✧ `{PREFIX}midnc <name>` - MID NC\n"
    f"> ✧ `{PREFIX}midncstop` - Stop midnc\n"
    f"> ✧ `{PREFIX}heartnc <name>` - Heart NC\n"
    f"> ✧ `{PREFIX}heartncstop` - Stop heartnc\n"
    f"> ✧ `{PREFIX}patternnc1 <name>` - Pattern NC (envelopes)\n"
    f"> ✧ `{PREFIX}patternncstop` - Stop patternnc1\n"
    f"> ✧ `{PREFIX}patternnc2 <name>` - Pattern NC (WEAK)\n"
    f"> ✧ `{PREFIX}patternncstop2` - Stop patternnc2\n"
    "﹏﹏﹏﹏﹏﹏﹏﹏﹏﹏﹏﹏﹏﹏﹏﹏﹏﹏﹏﹏﹏﹏﹏﹏❀\n"
    "**🚀 | 𝐆ᴄ𝐍ᴄ 𝐄𝐗𝐏 **\n"
    f"> ✧ `{PREFIX}gcncexp <target>` - Auto gcnc in new GCs\n"
    f"> ✧ `{PREFIX}gcncexpstop` - Stop gcnc exp\n"
    f"> ✧ `{PREFIX}heartncexp <target>` - Auto heartnc in new GCs\n"
    f"> ✧ `{PREFIX}heartncexpstop` - Stop heartnc exp\n"
    f"> ✧ `{PREFIX}midncexp <target>` - Auto midnc in new GCs\n"
    f"> ✧ `{PREFIX}midncexpstop` - Stop midnc exp\n"
    f"> ✧ `{PREFIX}longncexp <target>` - Auto longnc in new GCs\n"
    f"> ✧ `{PREFIX}longncexpstop` - Stop longnc exp\n"
    f"> ✧ `{PREFIX}foodncexp <target>` - Auto foodnc in new GCs\n"
    f"> ✧ `{PREFIX}foodncexpstop` - Stop foodnc exp\n"
    f"> ✧ `{PREFIX}timencexp <target>` - Auto timenc in new GCs\n"
    f"> ✧ `{PREFIX}timencexpstop` - Stop timenc exp\n"
    "════════════════════════════════════════════════"
)

HELP_FIGHT = (
    "﹏﹏﹏﹏﹏﹏﹏﹏﹏﹏﹏﹏﹏﹏﹏﹏﹏﹏﹏﹏﹏﹏﹏﹏❀\n"
    "**🥀 | 𝐅ɪɢʜᴛ 𝐂ᴏᴍᴍᴀɴᴅ𝐒 **\n"
    f"> ✧ `{PREFIX}spam1 <text or @user>` - Cat spam\n"
    f"> ✧ `{PREFIX}stopspam1` - Stop spam1\n"
    f"> ✧ `{PREFIX}warn @user [amount]` - Warn spam\n"
    f"> ✧ `{PREFIX}stopwarn` - Stop warn spam\n"
    f"> ✧ `{PREFIX}pollspam q | o1 | o2` - Poll spam\n"
    f"> ✧ `{PREFIX}pollspamspeed <sec>` - Poll spam delay\n"
    f"> ✧ `{PREFIX}stoppollspam` - Stop poll spam\n"
    f"> ✧ `{PREFIX}slide1 @user <msg>` - Reply on user msgs\n"
    f"> ✧ `{PREFIX}slide2 @user` - Fixed-text slide\n"
    f"> ✧ `{PREFIX}slidestop @user` - Stop slide\n"
    f"> ✧ `{PREFIX}gameover` - Send game over gif\n"
    f"> ✧ `{PREFIX}gameoverall` - Game over in all GCs\n"
    "﹏﹏﹏﹏﹏﹏﹏﹏﹏﹏﹏﹏﹏﹏﹏﹏﹏﹏﹏﹏﹏﹏﹏﹏❀"
)

HELP_BOT = (
    "﹏﹏﹏﹏﹏﹏﹏﹏﹏﹏﹏﹏﹏﹏﹏﹏﹏﹏﹏﹏﹏﹏﹏﹏❀\n"
    "**🤖 | 𝐁ᴏᴛ 𝐂ᴏᴍᴍᴀɴᴅ𝐒 **\n"
    f"> ✧ `{PREFIX}copypfp @user` - Copy PFP (or reply img)\n"
    f"> ✧ `{PREFIX}changedisplay <name>` - Change display name\n"
    f"> ✧ `{PREFIX}setbio <text>` - Set bio\n"
    f"> ✧ `{PREFIX}clearbio` - Clear bio\n"
    "﹏﹏﹏﹏﹏﹏﹏﹏﹏﹏﹏﹏﹏﹏﹏﹏﹏﹏﹏﹏﹏﹏﹏﹏❀"
)

HELP_RAID = (
    "﹏﹏﹏﹏﹏﹏﹏﹏﹏﹏﹏﹏﹏﹏﹏﹏﹏﹏﹏﹏﹏﹏﹏﹏❀\n"
    "**⚔️ | 𝐑ᴀɪᴅ 𝐂ᴏᴍᴍᴀɴᴅ𝐒 **\n"
    f"> ✧ `{PREFIX}raid <msg> @user` - Reply-raid user\n"
    f"> ✧ `{PREFIX}raidstop` - Stop raid\n"
    "﹏﹏﹏﹏﹏﹏﹏﹏﹏﹏﹏﹏﹏﹏﹏﹏﹏﹏﹏﹏﹏﹏﹏﹏❀"
)

HELP_GCMAKER = (
    "﹏﹏﹏﹏﹏﹏﹏﹏﹏﹏﹏﹏﹏﹏﹏﹏﹏﹏﹏﹏﹏﹏﹏﹏❀\n"
    "**🌀 | 𝐆𝐂 𝐌ᴀᴋᴇʀ 𝐂ᴏᴍᴍᴀɴᴅ𝐒 **\n"
    f"> ✧ `{PREFIX}makegc <count> @u1 @u2` - Create groups (V4)\n"
    f"> ✧ `{PREFIX}stopgc` - Stop GCMaker\n"
    f"> ✧ `{PREFIX}gcstatus` - Check status\n"
    f"> ✧ `{PREFIX}gcreset` - Reset stats\n"
    f"> ✧ `{PREFIX}disbandallgc` - Disband all created GCs\n"
    f"> ✧ `{PREFIX}protectgc [id]` - Protect a GC\n"
    f"> ✧ `{PREFIX}unprotectgc [id]` - Unprotect a GC\n"
    f"> ✧ `{PREFIX}protectedgcs` - List protected GCs\n"
    f"> ✧ `{PREFIX}cleargcprotect` - Wipe protected list\n"
    f"> ✧ `{PREFIX}gbnc1 [text]` - Rename all GCMaker groups\n"
    f"> ✧ `{PREFIX}stopnc1` - Stop gbnc1\n"
    "﹏﹏﹏﹏﹏﹏﹏﹏﹏﹏﹏﹏﹏﹏﹏﹏﹏﹏﹏﹏﹏﹏﹏﹏❀"
)

HELP_SERVER = (
    "﹏﹏﹏﹏﹏﹏﹏﹏﹏﹏﹏﹏﹏﹏﹏﹏﹏﹏﹏﹏﹏﹏﹏﹏❀\n"
    "**🌐 | 𝐒ᴇʀᴠᴇʀ 𝐂ᴏᴍᴍᴀɴᴅ𝐒 **\n"
    "﹏﹏﹏﹏﹏﹏﹏﹏﹏﹏﹏﹏﹏﹏﹏﹏﹏﹏﹏﹏﹏﹏﹏﹏❀\n"
    "**🛡️ | 𝐌ᴏᴅᴇʀᴀᴛɪᴏɴ **\n"
    f"> ✧ `{PREFIX}mute @user <time>` - Mute user\n"
    f"> ✧ `{PREFIX}unmute @user` - Unmute user\n"
    f"> ✧ `{PREFIX}kick @user <reason>` - Kick user\n"
    f"> ✧ `{PREFIX}ban @user <reason>` - Ban user\n"
    f"> ✧ `{PREFIX}clean <amount>` - Clean messages\n"
    f"> ✧ `{PREFIX}lock` - Lock channel\n"
    f"> ✧ `{PREFIX}slowmode <seconds>` - Set slowmode\n"
    f"> ✧ `{PREFIX}serverinfo` - Server info\n"
    f"> ✧ `{PREFIX}userinfo @user` - User info\n"
    f"> ✧ `{PREFIX}channelinfo` - Channel info\n"
    f"> ✧ `{PREFIX}leaveserver` - Leave server\n"
    f"> ✧ `{PREFIX}leavegc` - Leave group chat\n"
    "﹏﹏﹏﹏﹏﹏﹏﹏﹏﹏﹏﹏﹏﹏﹏﹏﹏﹏﹏﹏﹏﹏﹏﹏❀\n"
    "**🎀 | 𝐒ᴇʀᴠᴇʀ 𝐍ᴄ **\n"
    f"> ✧ `{PREFIX}servernc <msg>` - Server name changer\n"
    f"> ✧ `{PREFIX}serverncstop` - Stop server NC\n"
    "﹏﹏﹏﹏﹏﹏﹏﹏﹏﹏﹏﹏﹏﹏﹏﹏﹏﹏﹏﹏﹏﹏﹏﹏❀"
)

HELP_PAGES = [HELP_OWNER, HELP_CORE, HELP_UTILITY, HELP_GCNC, HELP_FIGHT, HELP_BOT, HELP_RAID, HELP_GCMAKER, HELP_SERVER]

@bot.command()
@require_acl()
async def help(ctx):
    try:
        await ctx.message.add_reaction("🍃")
    except Exception:
        pass
    await _out(ctx.channel, HELP_MAIN)

@bot.command()
@require_acl()
async def fullhelp(ctx):
    for page in HELP_PAGES:
        await _out(ctx.channel, page)
        await asyncio.sleep(0.7)

@bot.command()
@require_acl()
async def serverhelp(ctx):
    await _out(ctx.channel, HELP_SERVER)

# --- core ---

@bot.command()
@require_owner()
async def shutdown(ctx):
    await _out(ctx.channel, f"> 🛑 {style('shutting down selfbot')}...")
    await asyncio.sleep(1)
    await bot.close()

@bot.command()
@require_owner()
async def restart(ctx):
    await _out(ctx.channel, f"> ♻️ {style('restarting selfbot')}...")
    await asyncio.sleep(1)
    try:
        os.execv(sys.executable, [sys.executable] + sys.argv)
    except Exception as e:
        await _out(ctx.channel, f"> ❌ {style('restart failed')}: `{str(e)[:120]}`")

@bot.command()
@require_acl()
async def uptime(ctx):
    d = datetime.datetime.now() - _t0
    h, rem = divmod(d.seconds, 3600)
    m, s = divmod(rem, 60)
    await _out(ctx.channel, f"{style('Uptime')}: **{d.days}d {h}h {m}m {s}s**")

@bot.command()
@require_acl()
async def ping(ctx):
    await _out(ctx.channel, f"{style('Pong')}! `{round(bot.latency * 1000)}ms`")

@bot.command()
@require_acl()
async def globaltext(ctx, *, text: str = None):
    """Set / show / clear global text prefix for say & spam."""
    if text is None:
        cur = _global_text.get("value") or ""
        if not cur:
            return await _out(ctx.channel, f"> globaltext: **off**\n> set: `{PREFIX}globaltext <text>` · clear: `{PREFIX}globaltextoff`")
        return await _out(ctx.channel, f"> globaltext: `{cur}`")
    low = text.strip().lower()
    if low in ("off", "clear", "none", "0"):
        _global_text["value"] = ""
        return await _out(ctx.channel, "> ✅ globaltext **cleared**")
    _global_text["value"] = text.strip()
    await _out(ctx.channel, f"> ✅ globaltext set to:\n```{text.strip()[:500]}```")

@bot.command()
@require_acl()
async def globaltextoff(ctx):
    _global_text["value"] = ""
    await _out(ctx.channel, "> ✅ globaltext **off**")

@bot.command()
@require_acl()
async def say(ctx, times: int = None, *, text: str = None):
    """!say <times> <text>  — send text N times (max 50). Applies globaltext if set."""
    if times is None or text is None:
        return await _out(ctx.channel, f"> usage: `{PREFIX}say <times> <text>`  e.g. `{PREFIX}say 5 hello`")
    try:
        times = int(times)
    except Exception:
        return await _out(ctx.channel, f"> usage: `{PREFIX}say <times> <text>`")
    times = max(1, min(times, 50))
    content = _with_global(text)
    try:
        await ctx.message.delete()
    except Exception:
        pass
    sent = 0
    for i in range(times):
        try:
            await _out(ctx.channel, content)
            sent += 1
            await asyncio.sleep(0.45)
        except Exception:
            await asyncio.sleep(1.0)
    await _out(ctx.channel, f"> ✅ said **{sent}/{times}** times")

@bot.command()
@require_acl()
async def status(ctx):
    d = datetime.datetime.now() - _t0
    h, rem = divmod(d.seconds, 3600)
    m, s = divmod(rem, 60)
    uptime_str = f"{d.days}d {h}h {m}m {s}s"
    latency = round(bot.latency * 1000)

    maha = "ON ✅" if _noprefix["on"] else "OFF ❌"
    gc_run = "Running 🟢" if _factory_on["flag"] else "Stopped 🔴"

    nc_counts = _nc_counts()
    nc_lines = "\n".join(f">   · `{k}`: **{v}**" for k, v in nc_counts.items()) or ">   · (none)"
    total_nc = sum(nc_counts.values())

    active_exps = [k for k, v in _exp_on.items() if v]
    if active_exps:
        exp_lines = "\n".join(
            f">   · `{k}` → **{_exp_name.get(k, '?')}**"
            for k in active_exps
        )
    else:
        exp_lines = ">   · (none)"

    slides_n = len(_hooks)
    warn_n = sum(1 for t in _warn_pool.values() if t and not t.done())
    poll_n = sum(1 for t in _poll_pool.values() if t and not t.done())
    raid_n = sum(1 for v in _raid_on.values() if v)
    echo_n = len(_echo_map)
    autoreact_n = len(_ar_chan) + len(_ar_user) + len(_ar_self)

    s = _god.stats()

    text = (
        f"**♰ 𝐅ꪖᴅᴇ  𝐒ᴛᴀᴛᴜꜱ **\n"
        f"﹏﹏﹏﹏﹏﹏﹏﹏﹏﹏﹏﹏﹏﹏﹏﹏﹏﹏﹏﹏﹏﹏﹏﹏❀\n"
        f"**📡 | 𝐂ᴏɴɴᴇᴄᴛɪᴏɴ **\n"
        f"> ✧ User: **{bot.user}**\n"
        f"> ✧ Latency: `{latency}ms`\n"
        f"> ✧ Uptime: **{uptime_str}**\n"
        f"> ✧ Prefix: `{PREFIX}`\n"
        f"> ✧ God mode: **{maha}**\n"
        f"> ✧ Allowed users: **{len(_acl)}**\n"
        f"> ✧ Tokens: **{len(_clients) or len(_valid_tokens())}/{len(_valid_tokens())}**\n"
        f"> ✧ Globaltext: `{(_global_text.get('value') or 'off')[:60]}`\n"
        f"﹏﹏﹏﹏﹏﹏﹏﹏﹏﹏﹏﹏﹏﹏﹏﹏﹏﹏﹏﹏﹏﹏﹏﹏❀\n"
        f"**🌀 | 𝐆𝐂 𝐌ᴀᴋᴇʀ **\n"
        f"> ✧ Status: **{gc_run}**\n"
        f"> ✧ Batch: `{_factory_ok['n']}/{_factory_goal['n']}`\n"
        f"> ✧ Failed: `{_factory_fail['n']}` · Total ever: `{_factory_total['n']}`\n"
        f"> ✧ Tracked GCs: **{len(_factory_ids)}**\n"
        f"> ✧ Protected GCs: **{len(_protected_gc_ids)}**\n"
        f"> ✧ Backoff: `{s['backoff_multiplier']}x` · Consec fails: `{s['consecutive_failures']}`\n"
        f"﹏﹏﹏﹏﹏﹏﹏﹏﹏﹏﹏﹏﹏﹏﹏﹏﹏﹏﹏﹏﹏﹏﹏﹏❀\n"
        f"**🎀 | 𝐍ᴀᴍᴇ 𝐂ʜᴀɴɢᴇʀꜱ ** (total: **{total_nc}**)\n"
        f"{nc_lines}\n"
        f"﹏﹏﹏﹏﹏﹏﹏﹏﹏﹏﹏﹏﹏﹏﹏﹏﹏﹏﹏﹏﹏﹏﹏﹏❀\n"
        f"**🚀 | 𝐄𝐗𝐏 𝐀ᴄᴛɪᴠᴇ **\n"
        f"{exp_lines}\n"
        f"﹏﹏﹏﹏﹏﹏﹏﹏﹏﹏﹏﹏﹏﹏﹏﹏﹏﹏﹏﹏﹏﹏﹏﹏❀\n"
        f"**🥀 | 𝐎ᴛʜᴇʀ 𝐓ᴀꜱᴋꜱ **\n"
        f"> ✧ Slides: **{slides_n}** · Warns: **{warn_n}** · Polls: **{poll_n}**\n"
        f"> ✧ Raids: **{raid_n}** · Echo channels: **{echo_n}**\n"
        f"> ✧ Autoreacts: **{autoreact_n}**\n"
        f"﹏﹏﹏﹏﹏﹏﹏﹏﹏﹏﹏﹏﹏﹏﹏﹏﹏﹏﹏﹏﹏﹏﹏﹏❀"
    )
    await _out(ctx.channel, text)

@bot.command()
@require_owner()
async def access(ctx, member: discord.Member = None):
    if not member:
        return await _out(ctx.channel, f"> {style('usage')}: `!access @user`")
    _acl.add(member.id)
    await _out(ctx.channel, f"> ✅ {style('access granted to')} {member.mention}")

@bot.command()
@require_owner()
async def unaccess(ctx, member: discord.Member = None):
    if not member:
        return await _out(ctx.channel, f"> {style('usage')}: `!unaccess @user`")
    if member.id == PERMANENT_OWNER:
        return await _out(ctx.channel, f"> ❌ cannot remove owner")
    _acl.discard(member.id)
    await _out(ctx.channel, f"> ✅ {style('access removed from')} {member.mention}")

@bot.command()
@require_acl()
async def changeprefix(ctx, *, new_prefix: str = None):
    global PREFIX
    if not new_prefix:
        return await _out(ctx.channel, f"> {style('usage')}: `!changeprefix <new>`")
    PREFIX = new_prefix.strip()
    # prefix resolved via _prefix_for
    await _out(ctx.channel, f"> ✅ {style('prefix changed to')} `{PREFIX}`")

@bot.command(name="god")
@require_acl()
async def god_cmd(ctx, mode: str = None):
    if mode is None:
        status = "ON" if _noprefix["on"] else "OFF"
        return await _out(ctx.channel,
            f"> 🌀 **God mode:** **{status}**\n"
            f"> usage: `{PREFIX}god on` / `{PREFIX}god off`")
    mode = mode.strip().lower()
    if mode in ("on", "1", "true", "enable"):
        _noprefix["on"] = True
        await _out(ctx.channel,
            f"> 🌀 **God ON**\n"
            f"> Ab authorized users **bina prefix** ke commands chala sakte hain")
    elif mode in ("off", "0", "false", "disable"):
        _noprefix["on"] = False
        await _out(ctx.channel,
            f"> 🌀 **God OFF**\n"
            f"> Ab normal prefix chahiye: `{PREFIX}`")
    else:
        await _out(ctx.channel, f"> usage: `{PREFIX}god on` / `{PREFIX}god off`")

# --- echo ---

@bot.command()
@require_acl()
async def echo(ctx, mode: str = None, member: discord.Member = None):
    if mode is None:
        return await _out(ctx.channel, f"> {style('usage')}: `!echo on @user` / `!echo off` / `!echo status`")
    mode = mode.lower()
    if mode == "on":
        if not member:
            return await _out(ctx.channel, f"> {style('usage')}: `!echo on @user`")
        _echo_map[ctx.channel.id] = member.id
        await _out(ctx.channel, f"> 🔊 {style('echo enabled')} · copying **{member.display_name}**")
    elif mode == "off":
        if ctx.channel.id in _echo_map:
            del _echo_map[ctx.channel.id]
            await _out(ctx.channel, f"> 🔇 {style('echo disabled')}")
        else:
            await _out(ctx.channel, f"> ⚠️ {style('no echo active')}")
    elif mode == "status":
        if ctx.channel.id in _echo_map:
            uid = _echo_map[ctx.channel.id]
            try:
                u = await bot.fetch_user(uid)
                name = u.display_name
            except Exception:
                name = str(uid)
            await _out(ctx.channel, f"> 📡 echo **ON** · copying **{name}**")
        else:
            await _out(ctx.channel, f"> 📡 echo **OFF**")
    else:
        await _out(ctx.channel, f"> {style('usage')}: `!echo on @user` / `!echo off` / `!echo status`")

# --- reacts ---

@bot.command()
@require_acl()
async def autoreact(ctx, *, emoji: str = None):
    if not emoji:
        return await _out(ctx.channel, f"> {style('usage')}: `!autoreact <emoji>`")
    _ar_chan[ctx.channel.id] = emoji
    await _out(ctx.channel, f"> ✅ {style('autoreact enabled with')} {emoji}")

@bot.command()
@require_acl()
async def stopreact(ctx):
    if ctx.channel.id in _ar_chan:
        del _ar_chan[ctx.channel.id]
        await _out(ctx.channel, f"> 🛑 {style('autoreact disabled')}")
    else:
        await _out(ctx.channel, f"> ❌ {style('no autoreact set')}")

@bot.command()
@require_acl()
async def userreact(ctx, member: discord.Member = None, *, emoji: str = None):
    if not member or not emoji:
        return await _out(ctx.channel, f"> {style('usage')}: `!userreact @user <emoji>`")
    _ar_user[(ctx.channel.id, member.id)] = emoji
    await _out(ctx.channel, f"> ✅ autoreact for **{member.display_name}** with {emoji}")

@bot.command()
@require_acl()
async def selfreact(ctx, *, emoji: str = None):
    if not emoji:
        return await _out(ctx.channel, f"> {style('usage')}: `!selfreact <emoji>`")
    _ar_self[ctx.channel.id] = emoji
    await _out(ctx.channel, f"> ✅ self autoreact with {emoji}")

# --- nc cmds ---

@bot.command()
@require_acl()
async def gcnc(ctx, *, name: str = None):
    if not name:
        return
    target, scope, tid = _target_of(ctx)
    if target is None:
        return
    key = ("gcnc", scope, tid)
    await _out(ctx.channel, f"> {style('GCNC STARTED FOR')} **{name}**")
    _run_nc(target, "gcnc", name, key)

@bot.command()
@require_acl()
async def gcncstop(ctx):
    stopped = _stop_nc_type("gcnc")
    await _out(ctx.channel, f"> 🛑 {style('GCNC STOPPED')}" if stopped else f"> {style('no gcnc running')}")

@bot.command()
@require_acl()
async def gd(ctx, *, name: str = None):
    if not name:
        return
    target, scope, tid = _target_of(ctx)
    if target is None:
        return
    key = ("gd", scope, tid)
    await _out(ctx.channel, f"> {style('GD STARTED FOR')} **{name}**")
    _run_nc(target, "gd", name, key)

@bot.command()
@require_acl()
async def gdstop(ctx):
    stopped = _stop_nc_type("gd")
    await _out(ctx.channel, f"> 🛑 {style('GD STOPPED')}" if stopped else f"> {style('no gd running')}")

@bot.command()
@require_acl()
async def longnc(ctx, *, name: str = None):
    if not name:
        return
    target, scope, tid = _target_of(ctx)
    if target is None:
        return
    key = ("longnc", scope, tid)
    await _out(ctx.channel, f"> {style('LONGNC STARTED FOR')} **{name}**")
    _run_nc(target, "longnc", name, key)

@bot.command()
@require_acl()
async def longncstop(ctx):
    stopped = _stop_nc_type("longnc")
    await _out(ctx.channel, f"> 🛑 {style('LONGNC STOPPED')}" if stopped else f"> {style('no longnc running')}")

@bot.command()
@require_acl()
async def timenc(ctx, *, name: str = None):
    if not name:
        return
    target, scope, tid = _target_of(ctx)
    if target is None:
        return
    key = ("timenc", scope, tid)
    await _out(ctx.channel, f"> {style('TIMENC STARTED')}")
    _run_nc(target, "timenc", name, key)

@bot.command()
@require_acl()
async def timencstop(ctx):
    stopped = _stop_nc_type("timenc")
    await _out(ctx.channel, f"> 🛑 {style('TIMENC STOPPED')}" if stopped else f"> {style('no timenc running')}")

@bot.command()
@require_acl()
async def foodnc(ctx, *, name: str = None):
    if not name:
        return
    target, scope, tid = _target_of(ctx)
    if target is None:
        return
    key = ("foodnc", scope, tid)
    await _out(ctx.channel, f"> {style('FOODNC STARTED FOR')} **{name}**")
    _run_nc(target, "foodnc", name, key)

@bot.command()
@require_acl()
async def foodncstop(ctx):
    stopped = _stop_nc_type("foodnc")
    await _out(ctx.channel, f"> 🛑 {style('FOODNC STOPPED')}" if stopped else f"> {style('no foodnc running')}")

@bot.command()
@require_acl()
async def midnc(ctx, *, name: str = None):
    if not name:
        return
    target, scope, tid = _target_of(ctx)
    if target is None:
        return
    key = ("midnc", scope, tid)
    await _out(ctx.channel, f"> {style('MIDNC STARTED FOR')} **{name}**")
    _run_nc(target, "midnc", name, key)

@bot.command()
@require_acl()
async def midncstop(ctx):
    stopped = _stop_nc_type("midnc")
    await _out(ctx.channel, f"> 🛑 {style('MIDNC STOPPED')}" if stopped else f"> {style('no midnc running')}")

@bot.command()
@require_acl()
async def heartnc(ctx, *, name: str = None):
    if not name:
        return
    target, scope, tid = _target_of(ctx)
    if target is None:
        return
    key = ("heartnc", scope, tid)
    await _out(ctx.channel, f"> {style('HEARTNC STARTED FOR')} **{name}**")
    _run_nc(target, "heartnc", name, key)

@bot.command()
@require_acl()
async def heartncstop(ctx):
    stopped = _stop_nc_type("heartnc")
    await _out(ctx.channel, f"> 🛑 {style('HEARTNC STOPPED')}" if stopped else f"> {style('no heartnc running')}")

@bot.command()
@require_acl()
async def patternnc1(ctx, *, name: str = None):
    if not name:
        return
    target, scope, tid = _target_of(ctx)
    if target is None:
        return
    key = ("patternnc1", scope, tid)
    await _out(ctx.channel, f"> {style('PATTERNN1 STARTED FOR')} **{style(name)}**")
    _run_nc(target, "patternnc1", name, key)

@bot.command()
@require_acl()
async def patternncstop(ctx):
    stopped = _stop_nc_type("patternnc1")
    await _out(ctx.channel, f"> 🛑 {style('PATTERNN1 STOPPED')}" if stopped else f"> {style('no patternnc1 running')}")

@bot.command()
@require_acl()
async def patternnc2(ctx, *, name: str = None):
    if not name:
        return
    target, scope, tid = _target_of(ctx)
    if target is None:
        return
    key = ("patternnc2", scope, tid)
    await _out(ctx.channel, f"> {style('PATTERNN2 STARTED FOR')} **{style(name)}**")
    _run_nc(target, "patternnc2", name, key)

@bot.command()
@require_acl()
async def patternncstop2(ctx):
    stopped = _stop_nc_type("patternnc2")
    await _out(ctx.channel, f"> 🛑 {style('PATTERNN2 STOPPED')}" if stopped else f"> {style('no patternnc2 running')}")

# --- guild nc ---

@bot.command()
@require_acl()
async def servernc(ctx, *, custom: str = ""):
    if ctx.guild is None:
        return await _out(ctx.channel, f"> ⚠️ {style('server only')}")
    key = ("servernc", "guild", ctx.guild.id)
    old = _jobs.get(key)
    if old and not old.done():
        old.cancel()
    await _out(ctx.channel, f"> {style('SERVERNC STARTED')}" + (f" · **{custom}**" if custom else ""))

    async def srv_loop():
        i = 0
        while True:
            try:
                if custom:
                    e = SERVERNC_EMOJIS[i % len(SERVERNC_EMOJIS)]
                    new_name = f"{custom} {e}"[:100]
                else:
                    t = SERVERNC_TEXTS[i % len(SERVERNC_TEXTS)]
                    e = SERVERNC_EMOJIS[i % len(SERVERNC_EMOJIS)]
                    new_name = f"{t} {e}"[:100]
                await _set_name(ctx.guild, new_name)
                i += 1
                await asyncio.sleep(300)
            except asyncio.CancelledError:
                break
            except Exception as e:
                print(f"[servernc] {e}")
                await asyncio.sleep(60)
    _jobs[key] = asyncio.create_task(srv_loop())

@bot.command()
@require_acl()
async def serverncstop(ctx):
    stopped = _stop_nc_type("servernc")
    await _out(ctx.channel, f"> 🛑 {style('SERVERNC STOPPED')}" if stopped else f"> {style('no servernc running')}")

# --- kill switches ---

@bot.command()
@require_acl()
async def stopnc(ctx):
    stopped = 0
    for k in list(_jobs.keys()):
        t = _jobs.get(k)
        if t and not t.done():
            t.cancel()
            stopped += 1
        _jobs.pop(k, None)
    for nc in _EXP_KINDS:
        _exp_stop(nc)
    await _out(ctx.channel, f"> 🛑 {style('STOPPED')} {stopped} {style('NAME CHANGER(S)')}" if stopped else f"> {style('no name changers running')}")

@bot.command()
@require_acl()
async def stopall(ctx):
    killed = {"nc": 0, "raid": 0, "slide": 0, "warn": 0, "poll": 0, "gc": 0}
    for k in list(_jobs.keys()):
        t = _jobs.get(k)
        if t and not t.done():
            t.cancel()
            killed["nc"] += 1
        _jobs.pop(k, None)
    for nc in _EXP_KINDS:
        _exp_stop(nc)
    for cid in list(_raid_on.keys()):
        _raid_on[cid] = False
    for cid in list(_raid_pool.keys()):
        for t in _raid_pool[cid]:
            if not t.done():
                t.cancel()
                killed["raid"] += 1
        _raid_pool.pop(cid, None)
    killed["slide"] = len(_hooks)
    _hooks.clear()
    for k, t in list(_warn_pool.items()):
        if t and not t.done():
            t.cancel()
            killed["warn"] += 1
        _warn_pool.pop(k, None)
    for k, t in list(_poll_pool.items()):
        if t and not t.done():
            t.cancel()
            killed["poll"] += 1
        _poll_pool.pop(k, None)
    if _factory_on["flag"]:
        killed["gc"] = 1
    _factory_on["flag"] = False
    await _out(ctx.channel,
        f"> 🛑 {style('STOPPED EVERYTHING')}\n"
        f"> nc: **{killed['nc']}** · raid: **{killed['raid']}** · "
        f"slide: **{killed['slide']}** · warn: **{killed['warn']}** · "
        f"poll: **{killed['poll']}** · gcmaker: **{killed['gc']}**")

# --- slide ---

@bot.command()
@require_acl()
async def slide1(ctx, member: discord.User = None, *, msg: str = None):
    if not member or not msg:
        return await _out(ctx.channel, f"> {style('usage')}: `!slide1 @user <msg>`")
    s_key = (ctx.channel.id, member.id)
    _hooks[s_key] = {"type": 1, "text": msg, "idx": 0}
    await _out(ctx.channel, f"> {style('SLIDE 1 STARTED FOR')} **{member.name}**")

@bot.command()
@require_acl()
async def slide2(ctx, member: discord.User = None):
    if not member:
        return await _out(ctx.channel, f"> {style('usage')}: `!slide2 @user`")
    s_key = (ctx.channel.id, member.id)
    _hooks[s_key] = {"type": 2, "text": None, "idx": 0}
    await _out(ctx.channel, f"> {style('SLIDE 2 STARTED FOR')} **{member.name}**")

@bot.command()
@require_acl()
async def slidestop(ctx, member: discord.User = None):
    if not member:
        return await _out(ctx.channel, f"> {style('usage')}: `!slidestop @user`")
    s_key = (ctx.channel.id, member.id)
    if s_key in _hooks:
        del _hooks[s_key]
        await _out(ctx.channel, f"> {style('SLIDE STOPPED FOR')} **{member.name}**")
    else:
        await _out(ctx.channel, f"> {style('no slide active for that user')}")

# --- spam1 ---

@bot.command()
@require_acl()
async def spam1(ctx, *, payload: str = None):
    if not payload:
        return await _out(ctx.channel, f"> {style('usage')}: `!spam1 <text or @user>`")
    try:
        await ctx.message.delete()
    except Exception:
        pass
    if ctx.message.mentions:
        target_display = f"<@{ctx.message.mentions[0].id}>"
    else:
        target_display = payload
    top_bar = "▀" * 40
    divider = "─" * 52
    bottom_bar = "▄" * 40
    key_s1 = ("spam1", bot.user.id)
    old = _jobs.get(key_s1)
    if old and not old.done():
        old.cancel()

    async def spam1_loop():
        idx = 0
        while True:
            try:
                cat = CAT_EMOJIS[idx % len(CAT_EMOJIS)]
                def make_line():
                    return (f"# 𓆩{cat}𓆪 {target_display} "
                            f"𝐀ʙᴇ 𝐓ᴇʀɪ 𝐌ᴀ 𝐊ɪ 𝐆ᴜʟꫝʙɪ 𝐂ʜᴜᴛ 𝐏ᴇ 𝐋ᴀɴᴅ "
                            f"𝐌ᴀʀᴜ 𝐑ɴᴅʏᴋᴇ 𓆩{cat}𓆪")
                parts = [top_bar]
                for _ in range(4):
                    parts.append(make_line())
                    parts.append(divider)
                parts.pop()
                parts.append(make_line())
                parts.append(bottom_bar)
                one_block = "\n".join(parts)
                final = ""
                while len(final) + len(one_block) + 1 <= 2000:
                    final += one_block + "\n"
                final = final.rstrip() or one_block[:2000]
                await _out(ctx.channel, _with_global(final))
                idx += 1
                await asyncio.sleep(0.6)
            except asyncio.CancelledError:
                return
            except Exception as e:
                print(f"[spam1] {e}")
                await asyncio.sleep(1)
    _jobs[key_s1] = asyncio.create_task(spam1_loop())

@bot.command()
@require_acl()
async def stopspam1(ctx):
    key_s1 = ("spam1", bot.user.id)
    t = _jobs.get(key_s1)
    if t and not t.done():
        t.cancel()
        _jobs.pop(key_s1, None)
        await _out(ctx.channel, f"> {style('spam1 stopped')}")
    else:
        await _out(ctx.channel, f"> {style('no spam1 running')}")

# --- warn ---

@bot.command()
@require_acl()
async def warn(ctx, member: discord.Member = None, amount: int = 10):
    if not member:
        return await _out(ctx.channel, f"> ⚠️ {style('usage')}: `!warn @user [amount]`")
    amount = max(1, min(amount, 50))
    key = (ctx.channel.id, member.id)
    old = _warn_pool.get(key)
    if old and not old.done():
        old.cancel()
        _warn_pool.pop(key, None)
    try:
        await ctx.message.delete()
    except Exception:
        pass
    await _out(ctx.channel, f"> ⚠️ {style('WARN STARTED FOR')} **{member.name}** · {amount} times")

    async def warn_loop():
        try:
            for i in range(amount):
                if key not in _warn_pool:
                    return
                content_w = f"{member.mention} {WARN_TEXT} [{i+1}/{amount}]".replace("@", "＠")
                await _out(ctx.channel, content_w)
                await asyncio.sleep(_WARN_GAP)
        except asyncio.CancelledError:
            pass
        finally:
            _warn_pool.pop(key, None)
    _warn_pool[key] = asyncio.create_task(warn_loop())

@bot.command()
@require_acl()
async def stopwarn(ctx):
    stopped = 0
    for k, t in list(_warn_pool.items()):
        if t and not t.done():
            t.cancel()
            stopped += 1
        _warn_pool.pop(k, None)
    await _out(ctx.channel, f"> 🛑 {style('stopped')} **{stopped}** warn task(s)")

# --- polls ---

@bot.command()
@require_acl()
async def pollspam(ctx, *, payload: str = None):
    if payload and "|" in payload:
        pieces = [p.strip() for p in payload.split("|") if p.strip()]
        question = pieces[0]
        options = pieces[1:] if len(pieces) > 1 else ["𝐄ᴠ", "𝐕ᴡ𝐒", "𝐅ᴀᴅᴇ"]
        if len(options) < 2:
            options = ["𝐄ᴠ", "𝐕ᴡ𝐒", "𝐅ᴀᴅᴇ"]
        options = [o[:55] for o in options[:10]]
    elif payload:
        question = payload
        options = ["𝐄ᴠ", "𝐕ᴡ𝐒", "𝐅ᴀᴅᴇ"]
    else:
        question = "𝐅ᴀᴅᴇ 𝐒ᴇʟғ𝐁ᴏᴛ 𝐏ᴏʟ𝐥"
        options = ["𝐄ᴠ", "𝐕ᴡ𝐒", "𝐅ᴀᴅᴇ"]
    question = question[:300]
    cid = ctx.channel.id
    if cid in _poll_pool and not _poll_pool[cid].done():
        _poll_pool[cid].cancel()
        del _poll_pool[cid]
        await _out(ctx.channel, f"> 🛑 {style('poll spam stopped')}")
        return
    await _out(ctx.channel, f"> 📊 **Poll Spam Started** · `{question}`")

    async def pollspam_loop():
        count = 1
        while True:
            try:
                poll = discord.Poll(
                    question=f"{question} #{count}",
                    duration=datetime.timedelta(hours=1),
                    multiple=False
                )
                for opt in options:
                    poll.add_answer(text=opt)
                await ctx.channel.send(poll=poll)
                count += 1
                await asyncio.sleep(_poll_delay["value"])
            except asyncio.CancelledError:
                break
            except discord.HTTPException as e:
                if e.status == 429:
                    await asyncio.sleep(getattr(e, "retry_after", 5) + 0.5)
                else:
                    await asyncio.sleep(1.5)
            except Exception:
                await asyncio.sleep(1.5)
    _poll_pool[cid] = asyncio.create_task(pollspam_loop())

@bot.command()
@require_acl()
async def pollspamspeed(ctx, delay: float = 0.5):
    _poll_delay["value"] = max(0.5, delay)
    await _out(ctx.channel, f"> ✅ poll spam delay set to **{_poll_delay['value']}s**")

@bot.command()
@require_acl()
async def stoppollspam(ctx):
    cid = ctx.channel.id
    if cid in _poll_pool and not _poll_pool[cid].done():
        _poll_pool[cid].cancel()
        del _poll_pool[cid]
        await _out(ctx.channel, f"> 🛑 {style('poll spam stopped')}")
    else:
        await _out(ctx.channel, f"> ⚠️ {style('no poll spam running')}")

# --- gameover ---

@bot.command()
@require_acl()
async def gameover(ctx):
    try:
        await ctx.message.delete()
    except Exception:
        pass
    await _out(ctx.channel,
        "**𝐆𝐀𝐌𝐄 𝐎𝐕𝐄𝐑**\n"
        "https://media.tenor.com/6iDFyrVr5dYAAAAM/game-over-gameover.gif")

@bot.command()
@require_acl()
async def gameoverall(ctx):
    try:
        await ctx.message.delete()
    except Exception:
        pass
    sent = 0
    failed = 0
    for gid in list(_gc_seen):
        ch = bot.get_channel(int(gid))
        if ch is None:
            _gc_seen.discard(gid)
            continue
        try:
            await _out(ch,
                "**𝐆𝐀𝐌𝐄 𝐎𝐕𝐄𝐑**\n"
                "https://media.tenor.com/6iDFyrVr5dYAAAAM/game-over-gameover.gif")
            sent += 1
            await asyncio.sleep(0.7)
        except Exception:
            failed += 1
    await _out(ctx.channel, f"> 🎮 gameover sent to **{sent}** gcs · failed **{failed}**")

# --- profile ---

@bot.command()
@require_acl()
async def copypfp(ctx, member: discord.User = None):
    image_url = None
    source = ""
    if member:
        try:
            u = await bot.fetch_user(member.id)
            image_url = str(u.display_avatar.url)
            if image_url.endswith(".webp"):
                image_url = image_url[:-5] + ".png"
            source = f"@{u.name}'s pfp"
        except Exception as e:
            return await _out(ctx.channel, f"> ❌ could not fetch user: `{str(e)[:100]}`")
    elif ctx.message.reference:
        try:
            replied = await ctx.channel.fetch_message(ctx.message.reference.message_id)
            if replied.attachments:
                image_url = replied.attachments[0].url
                source = "replied attachment"
            elif replied.embeds:
                for emb in replied.embeds:
                    if emb.image and emb.image.url:
                        image_url = emb.image.url
                        source = "replied embed"
                        break
            if not image_url:
                return await _out(ctx.channel, f"> ❌ no image found in replied message")
        except Exception as e:
            return await _out(ctx.channel, f"> ❌ could not fetch replied: `{str(e)[:100]}`")
    else:
        return await _out(ctx.channel, f"> ⚠️ usage: `!copypfp @user` or reply to image")
    try:
        async with aiohttp.ClientSession() as session:
            async with session.get(image_url) as resp:
                if resp.status != 200:
                    return await _out(ctx.channel, f"> ❌ failed to download (HTTP {resp.status})")
                img_bytes = await resp.read()
        await bot.user.edit(avatar=img_bytes)
        await _out(ctx.channel, f"> ✅ pfp changed from {source}")
    except discord.HTTPException as e:
        if e.status == 429:
            wait = getattr(e, "retry_after", 600)
            await _out(ctx.channel, f"> ⏳ rate limited · try again in **{int(wait)}s**")
        else:
            await _out(ctx.channel, f"> ❌ failed: `{str(e)[:120]}`")
    except Exception as e:
        await _out(ctx.channel, f"> ❌ error: `{str(e)[:120]}`")

@bot.command()
@require_acl()
async def changedisplay(ctx, *, name: str = None):
    if not name:
        return await _out(ctx.channel, f"> ⚠️ usage: `!changedisplay New Name`")
    if len(name) > 32:
        return await _out(ctx.channel, f"> ❌ display name max 32 characters")
    try:
        await bot.user.edit(global_name=name)
        await _out(ctx.channel, f"> ✅ display name changed to **{name}**")
    except Exception as e:
        await _out(ctx.channel, f"> ❌ failed: `{str(e)[:120]}`")

@bot.command()
@require_acl()
async def setbio(ctx, *, text_bio: str = None):
    if not text_bio:
        return await _out(ctx.channel, f"> ⚠️ usage: `!setbio your bio`")
    if len(text_bio) > 190:
        return await _out(ctx.channel, f"> ❌ bio max 190 characters")
    try:
        await bot.user.edit(bio=text_bio)
        await _out(ctx.channel, f"> ✅ **bio changed**\n```{text_bio}```")
    except Exception as e:
        await _out(ctx.channel, f"> ❌ failed: `{str(e)[:120]}`")

@bot.command()
@require_acl()
async def clearbio(ctx):
    try:
        await bot.user.edit(bio="")
        await _out(ctx.channel, f"> ✅ **bio cleared**")
    except Exception as e:
        await _out(ctx.channel, f"> ❌ failed: `{str(e)[:120]}`")

# --- raid ---

@bot.command()
@require_acl()
async def raid(ctx, *, args: str = None):
    try:
        await ctx.message.delete()
    except Exception:
        pass
    if not args:
        return await _out(ctx.channel, f"> {style('usage')}: `!raid <msg> @user`")
    parts = args.split()
    user_tokens, msg_parts = [], []
    for tk in parts:
        if tk.startswith("<@") or tk.startswith("@"):
            user_tokens.append(tk)
        elif user_tokens:
            user_tokens.append(tk)
        else:
            msg_parts.append(tk)
    raid_msg = " ".join(msg_parts).strip()
    if not raid_msg or not user_tokens:
        return await _out(ctx.channel, f"> {style('usage')}: `!raid <msg> @user`")
    users = []
    for tk in user_tokens:
        if tk.startswith("<@") and tk.endswith(">"):
            uid = tk[2:-1].lstrip("!")
            try:
                users.append(await bot.fetch_user(int(uid)))
            except Exception:
                pass
    if not users:
        return await _out(ctx.channel, f"> {style('no valid users')}")
    cid = ctx.channel.id
    if _raid_on.get(cid):
        _raid_on[cid] = False
        if cid in _raid_pool:
            for t in _raid_pool[cid]:
                if not t.done():
                    t.cancel()
            _raid_pool.pop(cid, None)
        await asyncio.sleep(0.15)
    _raid_on[cid] = True
    _raid_pool[cid] = []
    lock_state = {"msg_id": None, "targets": {u.id for u in users}}
    channel = ctx.channel

    async def locker():
        while _raid_on.get(cid, False):
            try:
                if lock_state["msg_id"] is None:
                    async for m in channel.history(limit=50):
                        if m.author.id in lock_state["targets"]:
                            lock_state["msg_id"] = m.id
                            break
                await asyncio.sleep(0.1)
            except asyncio.CancelledError:
                return
            except Exception:
                await asyncio.sleep(0.1)

    async def raider(_tid):
        while _raid_on.get(cid, False):
            try:
                if lock_state["msg_id"] is None:
                    await asyncio.sleep(0.2)
                    continue
                try:
                    target_msg = await channel.fetch_message(lock_state["msg_id"])
                except Exception:
                    lock_state["msg_id"] = None
                    await asyncio.sleep(0.2)
                    continue
                try:
                    await target_msg.reply(raid_msg, mention_author=True)
                except Exception:
                    pass
                await asyncio.sleep(0.5)
            except asyncio.CancelledError:
                return
            except Exception:
                await asyncio.sleep(0.5)

    _raid_pool[cid].append(asyncio.create_task(locker()))
    for i in range(3):
        _raid_pool[cid].append(asyncio.create_task(raider(i)))
    await _out(channel, f"> {style('raid started')}")

@bot.command()
@require_acl()
async def raidstop(ctx):
    try:
        await ctx.message.delete()
    except Exception:
        pass
    cid = ctx.channel.id
    if cid in _raid_on:
        _raid_on[cid] = False
    if cid in _raid_pool:
        for t in _raid_pool[cid]:
            if not t.done():
                t.cancel()
        _raid_pool.pop(cid, None)
    await _out(ctx.channel, f"> {style('raid stopped')}")

# --- mod ---

@bot.command()
@require_acl()
async def mute(ctx, member: discord.Member = None, time_str: str = "10m"):
    if not member or not ctx.guild:
        return await _out(ctx.channel, f"> {style('usage')}: `!mute @user <time>`")
    secs = parse_time(time_str) or 600
    secs = min(secs, 28 * 86400)
    try:
        until = datetime.datetime.now(datetime.timezone.utc) + datetime.timedelta(seconds=secs)
        await member.timeout(until, reason="muted")
        await _out(ctx.channel, f"> 🔇 muted {member.mention} for **{time_str}**")
    except Exception as e:
        await _out(ctx.channel, f"> ❌ mute failed: `{str(e)[:100]}`")

@bot.command()
@require_acl()
async def unmute(ctx, member: discord.Member = None):
    if not member or not ctx.guild:
        return await _out(ctx.channel, f"> {style('usage')}: `!unmute @user`")
    try:
        await member.timeout(None, reason="unmuted")
        await _out(ctx.channel, f"> 🔊 unmuted {member.mention}")
    except Exception as e:
        await _out(ctx.channel, f"> ❌ unmute failed: `{str(e)[:100]}`")

@bot.command()
@require_owner()
async def kick(ctx, member: discord.Member = None, *, reason: str = "no reason"):
    if not member or not ctx.guild:
        return await _out(ctx.channel, f"> {style('usage')}: `!kick @user <reason>`")
    try:
        await member.kick(reason=reason[:400])
        await _out(ctx.channel, f"> 👢 kicked {member.mention}")
    except Exception as e:
        await _out(ctx.channel, f"> ❌ kick failed: `{str(e)[:100]}`")

@bot.command()
@require_owner()
async def ban(ctx, member: discord.Member = None, *, reason: str = "no reason"):
    if not member or not ctx.guild:
        return await _out(ctx.channel, f"> {style('usage')}: `!ban @user <reason>`")
    try:
        await member.ban(reason=reason[:400], delete_message_days=0)
        await _out(ctx.channel, f"> 🔨 banned {member.mention}")
    except Exception as e:
        await _out(ctx.channel, f"> ❌ ban failed: `{str(e)[:100]}`")

@bot.command()
@require_acl()
async def clean(ctx, amount: int = 10):
    amount = max(1, min(amount, 100))
    deleted = 0
    async for m in ctx.channel.history(limit=amount + 1):
        try:
            await m.delete()
            deleted += 1
            await asyncio.sleep(0.3)
        except Exception:
            pass
    await _out(ctx.channel, f"> 🧹 cleaned **{deleted}** messages")

@bot.command()
@require_acl()
async def lock(ctx):
    if not ctx.guild:
        return
    try:
        ow = ctx.channel.overwrites_for(ctx.guild.default_role)
        ow.send_messages = False
        await ctx.channel.set_permissions(ctx.guild.default_role, overwrite=ow)
        await _out(ctx.channel, f"> 🔒 channel locked")
    except Exception as e:
        await _out(ctx.channel, f"> ❌ lock failed: `{str(e)[:100]}`")

@bot.command()
@require_acl()
async def slowmode(ctx, secs: int = 0):
    try:
        await ctx.channel.edit(slowmode_delay=max(0, min(secs, 21600)))
        await _out(ctx.channel, f"> 🐢 slowmode set to **{secs}s**")
    except Exception as e:
        await _out(ctx.channel, f"> ❌ slowmode failed: `{str(e)[:100]}`")

@bot.command()
@require_acl()
async def serverinfo(ctx):
    if not ctx.guild:
        return
    g = ctx.guild
    await _out(ctx.channel,
        f"**🌐 Server Info**\n"
        f"**Name:** {g.name}\n"
        f"**ID:** `{g.id}`\n"
        f"**Owner:** <@{g.owner_id}>\n"
        f"**Members:** {g.member_count}\n"
        f"**Channels:** {len(g.channels)}\n"
        f"**Roles:** {len(g.roles)}")

@bot.command()
@require_acl()
async def userinfo(ctx, member: discord.Member = None):
    if not member:
        return await _out(ctx.channel, f"> usage: `!userinfo @user`")
    await _out(ctx.channel,
        f"**👤 User Info**\n"
        f"**Name:** {member}\n"
        f"**ID:** `{member.id}`\n"
        f"**Created:** {member.created_at.strftime('%Y-%m-%d')}")

@bot.command()
@require_acl()
async def channelinfo(ctx):
    await _out(ctx.channel,
        f"**📺 Channel Info**\n"
        f"**Name:** {getattr(ctx.channel, 'name', 'DM')}\n"
        f"**ID:** `{ctx.channel.id}`\n"
        f"**Type:** {type(ctx.channel).__name__}")

@bot.command()
@require_owner()
async def leaveserver(ctx):
    if not ctx.guild:
        return
    try:
        await _out(ctx.channel, f"> 👋 leaving server...")
        await ctx.guild.leave()
    except Exception as e:
        print(f"[leaveserver] {e}")

@bot.command()
@require_owner()
async def leavegc(ctx):
    if not isinstance(ctx.channel, discord.GroupChannel):
        return await _out(ctx.channel, f"> ❌ not a group chat")
    if ctx.channel.id in _protected_gc_ids:
        return await _out(ctx.channel, f"> 🔒 gc is protected · `{ctx.channel.id}`")
    try:
        await _out(ctx.channel, f"> 👋 leaving group...")
        await ctx.channel.leave()
    except Exception as e:
        await _out(ctx.channel, f"> ❌ leave failed: `{str(e)[:100]}`")

# --- protect store ---

@bot.command()
@require_acl()
async def protectgc(ctx, gid: int = None):
    if gid is None:
        if not isinstance(ctx.channel, discord.GroupChannel):
            return await _out(ctx.channel, f"> no id given and not in a gc")
        gid = ctx.channel.id
    _protected_gc_ids.add(int(gid))
    _save_protected_gcs()
    await _out(ctx.channel, f"> 🔒 protected `{gid}` · total `{len(_protected_gc_ids)}`")

@bot.command()
@require_acl()
async def unprotectgc(ctx, gid: int = None):
    if gid is None:
        if not isinstance(ctx.channel, discord.GroupChannel):
            return await _out(ctx.channel, f"> no id given and not in a gc")
        gid = ctx.channel.id
    if gid in _protected_gc_ids:
        _protected_gc_ids.discard(gid)
        _save_protected_gcs()
        await _out(ctx.channel, f"> 🔓 unprotected `{gid}` · total `{len(_protected_gc_ids)}`")
    else:
        await _out(ctx.channel, f"> not protected `{gid}`")

@bot.command()
@require_acl()
async def protectedgcs(ctx):
    if not _protected_gc_ids:
        return await _out(ctx.channel, f"> no protected gcs")
    ids = sorted(_protected_gc_ids)
    text = f"> 🔒 **protected gcs** ({len(ids)})\n" + "\n".join(f"> `{x}`" for x in ids[:30])
    if len(ids) > 30:
        text += f"\n> ... and {len(ids)-30} more"
    await _out(ctx.channel, text)

@bot.command()
@require_acl()
async def cleargcprotect(ctx):
    count = len(_protected_gc_ids)
    _protected_gc_ids.clear()
    _save_protected_gcs()
    await _out(ctx.channel, f"> 🧹 cleared · {count} entries removed")

# --- exp cmds ---

@bot.command()
@require_acl()
async def gcncexp(ctx, *, target: str = None):
    if not target:
        return await _out(ctx.channel, "> please provide a target name")
    _exp_start("gcnc", target)
    await _out(ctx.channel, f"> 🚀 {style('GCNCEXP STARTED')} · target: **{target}**")

@bot.command()
@require_acl()
async def gcncexpstop(ctx):
    _exp_stop("gcnc")
    await _out(ctx.channel, f"> 🛑 {style('GCNCEXP STOPPED')}")

@bot.command()
@require_acl()
async def heartncexp(ctx, *, target: str = None):
    if not target:
        return await _out(ctx.channel, "> please provide a target name")
    _exp_start("heartnc", target)
    await _out(ctx.channel, f"> 🚀 {style('HEARTNCEXP STARTED')} · target: **{target}**")

@bot.command()
@require_acl()
async def heartncexpstop(ctx):
    _exp_stop("heartnc")
    await _out(ctx.channel, f"> 🛑 {style('HEARTNCEXP STOPPED')}")

@bot.command()
@require_acl()
async def midncexp(ctx, *, target: str = None):
    if not target:
        return await _out(ctx.channel, "> please provide a target name")
    _exp_start("midnc", target)
    await _out(ctx.channel, f"> 🚀 {style('MIDNCEXP STARTED')} · target: **{target}**")

@bot.command()
@require_acl()
async def midncexpstop(ctx):
    _exp_stop("midnc")
    await _out(ctx.channel, f"> 🛑 {style('MIDNCEXP STOPPED')}")

@bot.command()
@require_acl()
async def longncexp(ctx, *, target: str = None):
    if not target:
        return await _out(ctx.channel, "> please provide a target name")
    _exp_start("longnc", target)
    await _out(ctx.channel, f"> 🚀 {style('LONGNCEXP STARTED')} · target: **{target}**")

@bot.command()
@require_acl()
async def longncexpstop(ctx):
    _exp_stop("longnc")
    await _out(ctx.channel, f"> 🛑 {style('LONGNCEXP STOPPED')}")

@bot.command()
@require_acl()
async def foodncexp(ctx, *, target: str = None):
    if not target:
        return await _out(ctx.channel, "> please provide a target name")
    _exp_start("foodnc", target)
    await _out(ctx.channel, f"> 🚀 {style('FOODNCEXP STARTED')} · target: **{target}**")

@bot.command()
@require_acl()
async def foodncexpstop(ctx):
    _exp_stop("foodnc")
    await _out(ctx.channel, f"> 🛑 {style('FOODNCEXP STOPPED')}")

@bot.command()
@require_acl()
async def timencexp(ctx, *, target: str = None):
    if not target:
        return await _out(ctx.channel, "> please provide a target name")
    _exp_start("timenc", target)
    await _out(ctx.channel, f"> 🚀 {style('TIMENCEXP STARTED')} · target: **{target}**")

@bot.command()
@require_acl()
async def timencexpstop(ctx):
    _exp_stop("timenc")
    await _out(ctx.channel, f"> 🛑 {style('TIMENCEXP STOPPED')}")

# --- factory ---

@bot.command()
@require_acl()
async def makegc(ctx, count: int = None, *mentions_or_ids):
    try:
        await ctx.message.delete()
    except Exception:
        pass
    if count is None or count < 1:
        return await _out(ctx.channel, f"> {style('usage')}: `!makegc <count> @u1 @u2 ...`")
    users = list(ctx.message.mentions)
    if len(users) < 2:
        # try parsing IDs from remaining args
        for tok in mentions_or_ids:
            try:
                users.append(await bot.fetch_user(int(str(tok).strip())))
            except Exception:
                pass
    if len(users) < 2:
        return await _out(ctx.channel, f"> {style('need at least 2 users')}")
    if len(users) > 9:
        users = users[:9]

    _factory_on["flag"] = True
    _factory_ok["n"] = 0
    _factory_fail["n"] = 0
    _factory_goal["n"] = count
    _god.backoff_multiplier = 1.0
    _god.consecutive_failures = 0

    headers = {'Authorization': _active_token(), 'Content-Type': 'application/json'}
    recipient_ids = [str(u.id) for u in users]

    await _out(ctx.channel,
        f"> **𝐅ꫝᴅᴇ** GCMAKER V4 — ACTIVATED\n"
        f"> Target: **{count}** GCs × **{len(users)}** users\n"
        f"> Workers: **2** · Delay: **2.5s**\n"
        f"> Mode: **infinite retry**")

    _t0_gc = time.time()
    created_lock = asyncio.Lock()
    stop_flag = asyncio.Event()

    async def worker(worker_id):
        while not stop_flag.is_set():
            async with created_lock:
                if _factory_ok["n"] >= count:
                    return
            ok, channel_id, err = await _api_make_gc(headers, recipient_ids)
            if not _factory_on["flag"]:
                return
            if not ok:
                async with created_lock:
                    _factory_fail["n"] += 1
                if err and "Auth" in err:
                    stop_flag.set()
                    try:
                        await ctx.channel.send(f"> ⚠️ Fatal: {err[:120]}")
                    except Exception:
                        pass
                    return
                continue
            _factory_total["n"] += 1
            current_num = _factory_total["n"]
            group_name = f"ᯓ➤ 𝐅ꫝᴅᴇ'ꜱ 𝐃ᴏᴍ𝐀ɪ𝐍 ˎˊ˗-{current_num}"
            async with created_lock:
                _factory_ok["n"] += 1
                current = _factory_ok["n"]
            _factory_ids.add(str(channel_id))
            _gc_seen.add(str(channel_id))
            asyncio.create_task(_api_name_gc(channel_id, headers, group_name))
            _exp_push(channel_id)
            if current % 5 == 0 or current == count:
                try:
                    await ctx.channel.send(
                        f"> ✅ `{current}/{count}` created · ID: `{channel_id}`\n"
                        f"> Name: `{group_name}`")
                except Exception:
                    pass
            await asyncio.sleep(2.5)

    worker_tasks = [asyncio.create_task(worker(i)) for i in range(2)]
    while not stop_flag.is_set():
        if all(t.done() for t in worker_tasks):
            break
        if not _factory_on["flag"]:
            stop_flag.set()
            break
        if _factory_ok["n"] >= count:
            break
        await asyncio.sleep(0.5)
    stop_flag.set()
    for t in worker_tasks:
        if not t.done():
            t.cancel()
    await asyncio.gather(*worker_tasks, return_exceptions=True)

    _factory_on["flag"] = False
    elapsed = time.time() - _t0_gc
    await _out(ctx.channel,
        f"> **𝐅ꫝᴅᴇ** GCMAKER — ✅ DONE\n"
        f"> Created: `{_factory_ok['n']}` · Failed: `{_factory_fail['n']}`\n"
        f"> Total ever: `{_factory_total['n']}`\n"
        f"> Time: `{elapsed:.0f}s`")

@bot.command()
@require_acl()
async def stopgc(ctx):
    was_running = _factory_on["flag"]
    _factory_on["flag"] = False
    await asyncio.sleep(0.5)
    if not was_running:
        return await _out(ctx.channel, f"> {style('gcmaker was not running')}")
    await _out(ctx.channel,
        f"> 🛑 **GCMAKER STOPPED**\n"
        f"> Created this run: `{_factory_ok['n']}/{_factory_goal['n']}`\n"
        f"> Failed: `{_factory_fail['n']}`\n"
        f"> Total ever: `{_factory_total['n']}`")

@bot.command()
@require_acl()
async def gcstatus(ctx):
    status = "Running" if _factory_on["flag"] else "Stopped"
    s = _god.stats()
    nc_counts = _nc_counts()
    nc_lines = "\n".join(f">   {k}: {v}" for k, v in nc_counts.items()) or ">   (none)"
    total_nc = sum(nc_counts.values())
    active_exps = [k for k, v in _exp_on.items() if v]
    exp_line = (" · ".join(f"`{k}`" for k in active_exps)) if active_exps else "(none)"
    await _out(ctx.channel,
        f"> **𝐅ꫝᴅᴇ** GCMAKER STATUS\n"
        f"> Status: **{status}**\n"
        f"> Current batch: `{_factory_ok['n']}/{_factory_goal['n']}`\n"
        f"> Failed: `{_factory_fail['n']}` · Total ever: `{_factory_total['n']}`\n"
        f"> Workers: `2` · Delay: `2.5s`\n\n"
        f"> **God:**\n"
        f">   Backoff: `{s['backoff_multiplier']}x` · Consec fails: `{s['consecutive_failures']}`\n"
        f">   Total fails: `{s['total_failures']}` · Successes: `{s['total_successes']}`\n\n"
        f"> **Active EXPs:** {exp_line}\n"
        f"> **Active NCs:**\n{nc_lines}\n"
        f">   TOTAL: `{total_nc}`")

@bot.command()
@require_acl()
async def gcreset(ctx):
    _factory_total["n"] = 0
    _factory_ok["n"] = 0
    _factory_fail["n"] = 0
    _god.backoff_multiplier = 1.0
    _god.consecutive_failures = 0
    _god.total_failures = 0
    _god.total_successes = 0
    await _out(ctx.channel, f"> {style('gcmaker stats reset')}")

@bot.command()
@require_acl()
async def disbandallgc(ctx):
    try:
        await ctx.message.delete()
    except Exception:
        pass
    if not _factory_ids:
        return await _out(ctx.channel, f"> {style('no gcmaker groups tracked')}")
    stopped_nc = 0
    for k in list(_jobs.keys()):
        if isinstance(k, tuple) and len(k) >= 3:
            if str(k[2]) in _factory_ids:
                t = _jobs.get(k)
                if t and not t.done():
                    t.cancel()
                    stopped_nc += 1
                _jobs.pop(k, None)
    await _out(ctx.channel,
        f"> 🗑️ **{style('disbanding all gcs')}**\n"
        f"> Tracked: **{len(_factory_ids)}** · NCs stopped: **{stopped_nc}**")
    disbanded = 0
    failed = 0
    protected_skip = 0
    to_remove = []
    for gid in list(_factory_ids):
        gid_int = int(gid)
        if gid_int in _protected_gc_ids:
            protected_skip += 1
            continue
        gc = bot.get_channel(gid_int)
        if gc is None:
            to_remove.append(gid)
            failed += 1
            continue
        try:
            recipients = list(gc.recipients)
            kicked_here = 0
            for member in recipients:
                if member.id == bot.user.id:
                    continue
                try:
                    await gc.remove_recipient(member)
                    kicked_here += 1
                    await asyncio.sleep(1.0)
                except Exception:
                    pass
            await gc.leave()
            disbanded += 1
            to_remove.append(gid)
            try:
                await ctx.channel.send(f"> ✅ `{gid}` · kicked {kicked_here} · left")
            except Exception:
                pass
            await asyncio.sleep(1.0)
        except Exception as e:
            failed += 1
            print(f"[disbandallgc] {gid}: {type(e).__name__}: {e}")
    for gid in to_remove:
        _factory_ids.discard(gid)
    await _out(ctx.channel,
        f"> **{style('disbandallgc complete')}**\n"
        f"> Disbanded: **{disbanded}**\n"
        f"> Failed: **{failed}**\n"
        f"> Protected (skipped): **{protected_skip}**\n"
        f"> Remaining tracked: **{len(_factory_ids)}**")

@bot.command()
@require_acl()
async def gbnc1(ctx, *, target_text: str = ""):
    key_gb = ("gbnc1", bot.user.id)
    old = _jobs.get(key_gb)
    if old and not old.done():
        old.cancel()
    if not _factory_ids:
        return await _out(ctx.channel, f"> {style('no gcmaker groups found')}")
    await _out(ctx.channel, f"> {style('GBNC1 STARTED')}: **{len(_factory_ids)}** groups")

    async def gb_loop():
        idx = 0
        while True:
            try:
                alive = []
                for gid in list(_factory_ids):
                    ch = bot.get_channel(int(gid))
                    if ch is None:
                        _factory_ids.discard(gid)
                        continue
                    alive.append(ch)
                if not alive:
                    break
                tasks = []
                for ch in alive:
                    drink = DRINK_EMOJIS[idx % len(DRINK_EMOJIS)]
                    if target_text:
                        new_name = f"{target_text} {GBNC1_TEMPLATE} {drink}"[:100]
                    else:
                        new_name = f"{GBNC1_TEMPLATE} {drink}"[:100]
                    tasks.append(_one_rename(ch, new_name))
                await asyncio.gather(*tasks, return_exceptions=True)
                idx += 1
                await asyncio.sleep(0.3)
            except asyncio.CancelledError:
                return
            except Exception as e:
                print(f"[gbnc1] loop error: {e}")
                await asyncio.sleep(1)
    _jobs[key_gb] = asyncio.create_task(gb_loop())

@bot.command()
@require_acl()
async def stopnc1(ctx):
    stopped = _stop_nc_type("gbnc1")
    await _out(ctx.channel, f"> 🛑 {style('GBNC1 STOPPED')}" if stopped else f"> {style('no gbnc1 running')}")


# --- extra cmds ---

@bot.command()
@require_acl()
async def snipe(ctx):
    """Show last deleted message in this channel."""
    data = _snipe_cache.get(ctx.channel.id)
    if not data:
        return await _out(ctx.channel, "> ❌ nothing to snipe here")
    text = (
        f"**🔫 Snipe**\n"
        f"> **Author:** {data['author']} (`{data['author_id']}`)\n"
        f"> **When:** {data['time']}\n"
        f"> **Content:**\n```{data['content'][:900]}```"
    )
    await _out(ctx.channel, text)


@bot.command()
@require_acl()
async def tokeninfo(ctx):
    """List all online primary tokens / accounts."""
    lines = [
        f"**🔑 Token info**",
        f"> Configured: **{len(_valid_tokens())}** · Online clients: **{len(_clients)}**",
        f"﹏﹏﹏﹏﹏﹏﹏﹏﹏﹏﹏﹏﹏﹏﹏﹏﹏﹏﹏﹏﹏﹏﹏﹏❀",
    ]
    if not _clients:
        lines.append("> ❌ no clients online yet")
    else:
        for i, c in enumerate(_clients, 1):
            u = getattr(c, "user", None)
            if u is None:
                lines.append(f"> `{i}.` offline/unknown")
                continue
            lat = ""
            try:
                if hasattr(c, "latency"):
                    lat = f" · `{round(c.latency * 1000)}ms`"
            except Exception:
                pass
            lines.append(f"> `{i}.` **{u}** · id `{u.id}`{lat}")
    await _out(ctx.channel, "\n".join(lines))


@bot.command()
@require_owner()
async def banall(ctx, *, reason: str = "banall"):
    """Ban all members in the current server (owner only). Skips self + permanent owner."""
    if not ctx.guild:
        return await _out(ctx.channel, "> ❌ server only")
    await _out(ctx.channel, f"> ⚠️ **banall starting** · reason: `{reason[:100]}`")
    banned = 0
    failed = 0
    skipped = 0
    me = ctx.bot.user.id
    for member in list(ctx.guild.members):
        if member.id in (me, PERMANENT_OWNER) or member.id == ctx.guild.owner_id:
            skipped += 1
            continue
        if member.bot:
            # still try bots unless fail
            pass
        try:
            await member.ban(reason=reason[:400], delete_message_days=0)
            banned += 1
            await asyncio.sleep(0.6)
        except Exception:
            failed += 1
            await asyncio.sleep(0.3)
    await _out(
        ctx.channel,
        f"> **banall done**\n"
        f"> banned: **{banned}** · failed: **{failed}** · skipped: **{skipped}**",
    )


@bot.command()
@require_owner()
async def cloneserver(ctx, target_id: int = None):
    """
    Clone current server structure into target guild id.
    Usage: run in SOURCE server → !cloneserver <TARGET_GUILD_ID>
    Needs manage roles/channels on both.
    """
    if not ctx.guild:
        return await _out(ctx.channel, "> ❌ run this in the **source** server")
    if target_id is None:
        return await _out(ctx.channel, f"> usage: `{PREFIX}cloneserver <target_guild_id>`")
    src = ctx.guild
    dst = ctx.bot.get_guild(int(target_id))
    if dst is None:
        return await _out(ctx.channel, f"> ❌ target guild `{target_id}` not found (join it first)")

    await _out(ctx.channel, f"> 🧬 cloning **{src.name}** → **{dst.name}** …")

    # roles (bottom → top, skip @everyone)
    role_map = {}
    roles = [r for r in sorted(src.roles, key=lambda r: r.position) if not r.is_default()]
    created_roles = 0
    for role in roles:
        try:
            new_role = await dst.create_role(
                name=role.name,
                colour=role.colour,
                hoist=role.hoist,
                mentionable=role.mentionable,
                permissions=role.permissions,
                reason="cloneserver",
            )
            role_map[role.id] = new_role
            created_roles += 1
            await asyncio.sleep(0.4)
        except Exception as e:
            print(f"[cloneserver] role {role.name}: {e}")

    # categories + channels
    created_ch = 0
    cat_map = {}
    # categories first
    for cat in src.categories:
        try:
            overwrites = {}
            for target, ow in cat.overwrites.items():
                if isinstance(target, discord.Role):
                    mapped = role_map.get(target.id, dst.default_role if target.is_default() else None)
                    if mapped is not None:
                        overwrites[mapped] = ow
            new_cat = await dst.create_category(name=cat.name, overwrites=overwrites, reason="cloneserver")
            cat_map[cat.id] = new_cat
            created_ch += 1
            await asyncio.sleep(0.5)
        except Exception as e:
            print(f"[cloneserver] cat {cat.name}: {e}")

    for ch in src.channels:
        if isinstance(ch, discord.CategoryChannel):
            continue
        parent = cat_map.get(ch.category_id) if ch.category_id else None
        overwrites = {}
        try:
            for target, ow in ch.overwrites.items():
                if isinstance(target, discord.Role):
                    mapped = role_map.get(target.id, dst.default_role if target.is_default() else None)
                    if mapped is not None:
                        overwrites[mapped] = ow
        except Exception:
            overwrites = {}
        try:
            if isinstance(ch, discord.TextChannel):
                await dst.create_text_channel(
                    name=ch.name,
                    category=parent,
                    topic=ch.topic,
                    slowmode_delay=ch.slowmode_delay,
                    nsfw=ch.nsfw,
                    overwrites=overwrites,
                    reason="cloneserver",
                )
                created_ch += 1
            elif isinstance(ch, discord.VoiceChannel):
                await dst.create_voice_channel(
                    name=ch.name,
                    category=parent,
                    bitrate=min(ch.bitrate, dst.bitrate_limit),
                    user_limit=ch.user_limit,
                    overwrites=overwrites,
                    reason="cloneserver",
                )
                created_ch += 1
            await asyncio.sleep(0.55)
        except Exception as e:
            print(f"[cloneserver] channel {getattr(ch, 'name', ch)}: {e}")

    # try server name + icon
    try:
        await dst.edit(name=src.name)
    except Exception:
        pass
    try:
        if src.icon:
            asset = src.icon
            data = await asset.read()
            await dst.edit(icon=data)
    except Exception:
        pass

    await _out(
        ctx.channel,
        f"> ✅ **cloneserver done**\n"
        f"> roles: **{created_roles}** · channels/cats: **{created_ch}**\n"
        f"> source: `{src.id}` → target: `{dst.id}`",
    )



# --- boot ---

async def _run_all():
    """Every token is a full primary bot (commands + events)."""
    toks = _valid_tokens()
    if not toks:
        print("❌ TOKENS list empty / placeholder. File mein real tokens daalo.")
        return

    print(f"boot v2 | multi-primary | tokens: {len(toks)}")
    _clients.clear()

    # Template `bot` already has all @bot.command() registered.
    # First token reuses template bot; extra tokens get command copies.

    async def _start_primary(b, token, index):
        _attach_runtime(b, token)
        try:
            await b.start(token)
        except discord.LoginFailure as e:
            print(f"[primary#{index}] LOGIN FAILED: {e}")
        except Exception as e:
            print(f"[primary#{index}] error: {type(e).__name__}: {e}")

    tasks = []

    # Token 0 → module-level bot (all decorators live here)
    tasks.append(_start_primary(bot, toks[0], 1))

    # Token 1..N → new Bot instances with copied commands
    for i, token in enumerate(toks[1:], start=2):
        b = commands.Bot(
            command_prefix=_prefix_for,
            self_bot=True,
            help_command=None,
            intents=discord.Intents.all(),
        )
        # copy commands from template
        for cmd in list(bot.commands):
            try:
                b.add_command(cmd.copy())
            except Exception as e:
                print(f"[primary#{i}] cmd copy fail {cmd.name}: {e}")
        tasks.append(_start_primary(b, token, i))

    await asyncio.gather(*tasks, return_exceptions=True)


if __name__ == "__main__":
    try:
        asyncio.run(_run_all())
    except KeyboardInterrupt:
        print("stopped")
