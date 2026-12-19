import requests
import json
import os
import time
import random
import threading
import websocket
import re
import base64
from datetime import datetime, timedelta
from concurrent.futures import ThreadPoolExecutor

try:
    threading.stack_size(512 * 1024)
except Exception:
    pass

# ==================== OWNER CONFIGURATION ====================
OWNER_USERNAME = "2xcrtdl._"
OWNER_ID = "1231812641799012425"

# ==================== MULTI-TOKEN CONFIGURATION ====================
TOKENS =  [os.getenv("TOKEN1")]

TOKENS = [t for t in TOKENS if t and t.strip() and not t.startswith('.')]

SUDO_FILE = "sudo_users.json"
GIF_LOCK_FILE = "gif_lock.json"
PREFIX = "-"
USE_PREFIX = {"enabled": True}
LAST_HELP_MSG = {}
KNOWN_COMMANDS = set("help ping status uptime prefixon prefixoff spam stopspam nc stopnc say aihelp".split())

# ── GIF URLs (raw — bypass monospace) ──
GIF_DOMAINEXP = "https://klipy.com/gifs/sukuna-mahoraga-2"
GIF_STOP      = "https://klipy.com/gifs/akabane-karma-assassination-classroom"
GIF_FUGA      = "https://klipy.com/gifs/kai-parker-fire-ball"
GIF_GAMEOVER  = "https://klipy.com/gifs/gameover-1"
GIF_LEAVE     = "https://klipy.com/gifs/obito-kamui-2"


ACTIVE_NC = {}; ACTIVE_CUSTOM_NC = {}; ACTIVE_STYLENC = {}; ACTIVE_STYLENC2 = {}
ACTIVE_TIMENC = {}; ACTIVE_GCNC = {}; ACTIVE_NCGLITCH = {}; ACTIVE_RACENC = {}
ACTIVE_RANDOMRENAME = {}; ACTIVE_REVERSERENAME = {}; ACTIVE_FLIPRENAME = {}
ACTIVE_CURSEDRENAME = {}; ACTIVE_SPAMRENAME = {}; ACTIVE_ALLNC = {}
ACTIVE_SPAM = {}; ACTIVE_SPAM2 = {}; ACTIVE_CUSTOM_SPAM = {}; ACTIVE_PIC_SPAM = {}
ACTIVE_LONGSPAM = {}; ACTIVE_LONGSPAM2 = {}; ACTIVE_LONGSPAM3 = {}; ACTIVE_FANCYSPAM = {}
ACTIVE_SLIDE = {}; ACTIVE_PIC_CHANGER = {}; ACTIVE_BIGSPAM = {}; ACTIVE_HEARTSPAM = {}
ACTIVE_NEWSNC = {}; ACTIVE_SUPERNC = {}; ACTIVE_WEATHERNEC = {}; ACTIVE_CLEANSPAM = {}
ACTIVE_ZODIACNC = {}; ACTIVE_MOODNC = {}; ACTIVE_SPAMNC = {}; ACTIVE_BREAKINGNC = {}
ACTIVE_WORDNC = {}; ACTIVE_METROSPAM = {}; ACTIVE_LITTLENC = {}; ACTIVE_FREEZENC = {}; ACTIVE_IGSPAM = {}
ACTIVE_EXTRASPAM = {}; ACTIVE_UTSPAM = {}; ACTIVE_FUGA = {}; ACTIVE_FCK_RNC = {}
ACTIVE_FCK_RSPAM = {}; ACTIVE_ZANESPAM = {}; ACTIVE_GCMAKE = {}; ACTIVE_LARGESPAM = {}; ACTIVE_FASTSPAM = {}

STOP_EVENTS = {
    "nc": {}, "customnc": {}, "stylenc": {}, "stylenc2": {}, "timenc": {},
    "gcnc": {}, "ncglitch": {}, "racenc": {}, "randomrename": {},
    "reverserename": {}, "fliprename": {}, "cursedrename": {}, "spamrename": {},
    "allnc": {}, "spam": {}, "spam2": {}, "customspam": {}, "picspam": {},
    "longspam": {}, "longspam2": {}, "longspam3": {}, "fancyspam": {}, "slide": {},
    "picchanger": {}, "bigspam": {}, "heartspam": {}, "newsnc": {}, "supernc": {},
    "weathernc": {}, "cleanspam": {}, "zodiacnc": {}, "moodnc": {}, "spamnc": {},
    "breakingnc": {}, "wordnc": {}, "metrospam": {}, "littlenc": {},
    "freezenc": {}, "extraspam": {}, "utspam": {}, "fuga": {},
    "fckrnc": {}, "fckrspam": {}, "zanespam": {}, "gcmake": {}, "igspam": {}, "largespam": {}, "fastspam": {}, "smartnc": {}, "fruitnc": {}
}

AUTOREPLY_TARGETS = {}
AUTOREACT_EMOJIS = {}
START_TIME = time.time()

# ══════════════════════════════════════════════════════════════════
#   SPEED / ANTI-BAN / ANTI-RATE-LIMIT CONFIG  — v5 tuned for 700 GCs
# ══════════════════════════════════════════════════════════════════
JITTER_MAX = 0.05
TOKEN_VALIDATION_CACHE = {}
DEAD_TOKENS = set()
TOKEN_RETRY_AFTER = {}
TOKEN_403_COUNT = {}
GLOBAL_403_STATE = {"active": False, "until": 0}

# ─── per-token knobs (tuned for 700-GC fanouts) ───
TOKEN_MAX_RPS            = 80
TOKEN_MAX_CONCURRENT     = 24
DEFAULT_MSG_COOLDOWN     = 0.05
DEFAULT_RENAME_COOLDOWN  = 0.05
GLOBAL_429_MAX_FREEZE    = 8
WORKER_COOLDOWN_SLEEP    = 0.05
WORKER_MAX_TRIES         = 20
BUCKET_SAFETY_MARGIN     = 0.02
FANOUT_STAGGER_BATCH     = 30
FANOUT_STAGGER_SLEEP     = 0.03

# ─── global outbound gate (raised ceiling) ───
GLOBAL_MAX_RPS           = 100
GLOBAL_MAX_INFLIGHT      = 60
GLOBAL_429_WINDOW        = 10.0
GLOBAL_429_PENALTY       = 2.5
GLOBAL_RECOVERY_STEP     = 0.85

# ─── worker loop pacing — UNSTOPPABLE ───
LOOP_MIN_INTERVAL        = 0.003
RENAME_CHANNEL_BUDGET    = 40
RENAME_CHANNEL_WINDOW    = 60.0
RENAME_FAIL_SLEEP_MIN    = 0.04
RENAME_FAIL_SLEEP_MAX    = 0.10

# ─── GC maker: adaptive cooldown ───
GC_BASE_COOLDOWN         = 1.5
GC_COOLDOWN_MAX          = 10.0
GC_SUCCESS_STREAK        = 0
GC_STREAK_THRESHOLD      = 8
GC_RATELIMIT_WAIT_BASE   = 15
GC_RATELIMIT_WAIT_MAX    = 300
GC_COOLDOWN              = GC_BASE_COOLDOWN
GC_RATELIMIT_WAIT        = GC_RATELIMIT_WAIT_BASE
_gc_lock = threading.Lock()
_gc_last = [0.0]

GC_CREATE_PARALLEL       = 10
GC_RENAME_RETRIES        = 6
FRIEND_REQ_PARALLEL      = 10
ACCEPT_REQ_PARALLEL      = 12

_CLIENT_UA = "Discord-Android/315100;RNA;Android;14;google sdk_gphone64_x86_64)"
_X_SUPER_PROPS = "eyJvcyI6IkFuZHJvaWQiLCJicm93c2VyIjoiRGlzY29yZCBBbmRyb2lkIiwiZGV2aWNlIjoiZ29vZ2xlIHNka19ncGhvbmU2NF94ODZfNjQiLCJzeXN0ZW1fbG9jYWxlIjoiZW4tVVMiLCJjbGllbnRfdmVyc2lvbiI6IjMxNS4xMCIsInJlbGVhc2VfY2hhbm5lbCI6InN0YWJsZSIsImRldmljZV92ZW5kb3JfaWQiOiJ1bmtub3duIiwiZGVzaWduX2lkIjowLCJjbGllbnRfYnVpbGRfbnVtYmVyIjozMTUxMDAsImNsaWVudF9ldmVudF9zb3VyY2UiOm51bGwsInJlZmVycmVyIjoiIiwicmVmZXJyaW5nX2RvbWFpbiI6IiJ9"

_HTTP_SESSIONS = {}
_HTTP_SESSIONS_LOCK = threading.Lock()

def _get_session(token):
    key = token[:16]
    s = _HTTP_SESSIONS.get(key)
    if s is not None:
        return s
    with _HTTP_SESSIONS_LOCK:
        s = _HTTP_SESSIONS.get(key)
        if s is None:
            s = requests.Session()
            adapter = requests.adapters.HTTPAdapter(
                pool_connections=128,
                pool_maxsize=256,
                max_retries=0,
                pool_block=False,
            )
            s.mount("https://", adapter)
            s.mount("http://", adapter)
            _HTTP_SESSIONS[key] = s
        return s

def _client_headers(token, json_body=False):
    h = {
        "Authorization": token,
        "User-Agent": _CLIENT_UA,
        "X-Super-Properties": _X_SUPER_PROPS,
        "X-Discord-Locale": "en-US",
        "Accept": "*/*",
        "Accept-Language": "en-US,en;q=0.9",
        "Accept-Encoding": "gzip, deflate",
        "X-Discord-Client-Properties": "eyJvcyI6IkFuZHJvaWQiLCJicm93c2VyIjoiRGlzY29yZCBBbmRyb2lkIiwiZGV2aWNlIjoiZ29vZ2xlIHNka19ncGhvbmU2NF94ODZfNjQiLCJzeXN0ZW1fbG9jYWxlIjoiZW4tVVMiLCJjbGllbnRfdmVyc2lvbiI6IjMxNS4xMCIsInJlbGVhc2VfY2hhbm5lbCI6InN0YWJsZSIsImRldmljZV92ZW5kb3JfaWQiOiJ1bmtub3duIiwiZGVzaWduX2lkIjowLCJjbGllbnRfYnVpbGRfbnVtYmVyIjozMTUxMDAsImNsaWVudF9ldmVudF9zb3VyY2UiOm51bGx9",
        "X-Debug-Options": "bugReporterEnabled",
    }
    if json_body:
        h["Content-Type"] = "application/json"
    return h

CHANNEL_RETRY_AFTER = {}
CHANNEL_LOCK = threading.Lock()

_GC_CACHE = {}
_GC_CACHE_LOCK = threading.Lock()

NC_DELAY = 0.001; SPAM_DELAY = 0.01; SPAM2_DELAY = 0.01
CUSTOM_SPAM_DELAY = 0.01; CUSTOM_NC_DELAY = 0.001; PIC_SPAM_DELAY = 0.05
SLIDE_DELAY = 0.001; RENAME_DELAY = 0.001; GCNC_DELAY = 0.001
PIC_CHANGE_DELAY = 0.3; LONGSPAM_DELAY = 0.01; LONGSPAM2_DELAY = 0.01
LONGSPAM3_DELAY = 0.01; ALLNC_DELAY = 0.001; BIGSPAM_DELAY = 0.01
HEARTSPAM_DELAY = 0.01; CLEANSPAM_DELAY = 0.01; METROSPAM_DELAY = 0.01

RATE_LIMIT_BREACHES = {}
LAST_REQUEST_TIME = {}
ALL_BOTS = []
BOT_USER_IDS = set()

GC_TARGET_NAME = "BILU HATER CUDAI CENTRE"
ACTIVE_JOBS = {}

LIVE_TOKENS = []
_TOKEN_ROTATE_LOCK = threading.Lock()
_TOKEN_ROTATE_IDX = [0]

# ══════════════════════════════════════════════════════════════════
#   AUTO-ATTACK REGISTRY
# ══════════════════════════════════════════════════════════════════
AUTO_ATTACKS = {}

def _register_auto(tok, feature, target, delay):
    key = tok[:10]
    lst = AUTO_ATTACKS.setdefault(key, [])
    lst[:] = [a for a in lst if a[0] != feature]
    lst.append((feature, target, delay))

def _clear_auto(tok, feature=None):
    key = tok[:10]
    if key not in AUTO_ATTACKS:
        return
    if feature is None:
        AUTO_ATTACKS.pop(key, None)
    else:
        AUTO_ATTACKS[key] = [a for a in AUTO_ATTACKS[key] if a[0] != feature]

def _run_auto_attacks(tok, gc_id):
    for feature, target, delay in list(AUTO_ATTACKS.get(tok[:10], [])):
        try:
            _start_auto_feature(feature, gc_id, target, tok, delay)
        except Exception:
            pass

# ══════════════════════════════════════════════════════════════════
#   TOKEN PACER
# ══════════════════════════════════════════════════════════════════
class TokenPacer:
    def __init__(self, max_rps):
        self.base_interval = 1.0 / max(1, max_rps)
        self._lock = threading.Lock()
        self._next_slot = 0.0
        self._frozen_until = 0.0
        self._speed_factor = 1.0
        self._consec_429 = 0
        self._last_429 = 0.0

    def _interval(self):
        return self.base_interval * self._speed_factor

    def frozen(self):
        return self._frozen_until > time.time()

    def wait(self):
        while True:
            with self._lock:
                now = time.time()
                if self._frozen_until > now:
                    sleep_for = min(self._frozen_until - now, 0.5)
                else:
                    if self._next_slot < now:
                        self._next_slot = now
                    sleep_for = self._next_slot - now
                    if sleep_for <= 0:
                        self._next_slot = now + self._interval() * random.uniform(0.85, 1.20)
                        return
                    sleep_for = min(sleep_for, 0.5)
            time.sleep(sleep_for)

    def freeze(self, seconds):
        with self._lock:
            self._frozen_until = max(self._frozen_until, time.time() + seconds)

    def on_429(self, is_global=False):
        with self._lock:
            self._consec_429 += 1
            self._last_429 = time.time()
            mul = 2.0 if is_global else 1.25
            self._speed_factor = min(self._speed_factor * mul, 8.0)

    def on_success(self):
        with self._lock:
            now = time.time()
            if now - self._last_429 > 8.0 and self._speed_factor > 1.0:
                self._speed_factor = max(1.0, self._speed_factor * 0.90)
                if self._speed_factor <= 1.01:
                    self._speed_factor = 1.0
                    self._consec_429 = 0

_PACERS = {}
_PACER_LOCK = threading.Lock()

def get_pacer(tok):
    key = tok[:10]
    p = _PACERS.get(key)
    if p is not None:
        return p
    with _PACER_LOCK:
        p = _PACERS.get(key)
        if p is None:
            p = TokenPacer(TOKEN_MAX_RPS)
            _PACERS[key] = p
        return p

_SEMS = {}
_SEM_LOCK = threading.Lock()

def get_token_sem(tok):
    key = tok[:10]
    s = _SEMS.get(key)
    if s is not None:
        return s
    with _SEM_LOCK:
        s = _SEMS.get(key)
        if s is None:
            s = threading.Semaphore(TOKEN_MAX_CONCURRENT)
            _SEMS[key] = s
        return s

# ══════════════════════════════════════════════════════════════════
#   GLOBAL RATE GATE
# ══════════════════════════════════════════════════════════════════
class GlobalRateGate:
    def __init__(self, base_rps, max_inflight):
        self.base_rps = float(base_rps)
        self.current_rps = float(base_rps)
        self._next_slot = 0.0
        self._lock = threading.Lock()
        self._sem = threading.Semaphore(max_inflight)
        self._last_429 = 0.0
        self._consec_429 = 0

    def acquire(self):
        self._sem.acquire()
        while True:
            with self._lock:
                now = time.time()
                if self._next_slot < now:
                    self._next_slot = now
                wait = self._next_slot - now
                if wait <= 0:
                    interval = 1.0 / max(1.0, self.current_rps)
                    self._next_slot = now + interval * random.uniform(0.85, 1.15)
                    return
                wait = min(wait, 0.5)
            time.sleep(wait)

    def release(self):
        try:
            self._sem.release()
        except ValueError:
            pass

    def on_429(self, global_scope=False):
        with self._lock:
            self._last_429 = time.time()
            self._consec_429 += 1
            mul = GLOBAL_429_PENALTY if global_scope else 1.15
            self.current_rps = max(3.0, self.current_rps / mul)

    def on_success(self):
        with self._lock:
            now = time.time()
            if now - self._last_429 > GLOBAL_429_WINDOW and self.current_rps < self.base_rps:
                self.current_rps = min(self.base_rps, self.current_rps / GLOBAL_RECOVERY_STEP)
                if self.current_rps >= self.base_rps * 0.98:
                    self.current_rps = self.base_rps
                    self._consec_429 = 0

_GLOBAL_GATE = GlobalRateGate(GLOBAL_MAX_RPS, GLOBAL_MAX_INFLIGHT)

# ══════════════════════════════════════════════════════════════════
#   PER-CHANNEL RENAME BUDGET
# ══════════════════════════════════════════════════════════════════
_RENAME_CHANNEL_LOCK = threading.Lock()
_RENAME_CHANNEL_LOG = {}

def rename_channel_budget_ok(g_id):
    with _RENAME_CHANNEL_LOCK:
        now = time.time()
        hist = _RENAME_CHANNEL_LOG.get(g_id, [])
        hist = [t for t in hist if now - t < RENAME_CHANNEL_WINDOW]
        if len(hist) >= RENAME_CHANNEL_BUDGET:
            _RENAME_CHANNEL_LOG[g_id] = hist
            return False
        hist.append(now)
        _RENAME_CHANNEL_LOG[g_id] = hist
        return True

# ══════════════════════════════════════════════════════════════════
#   PER-BUCKET RATE-LIMIT TRACKER
# ══════════════════════════════════════════════════════════════════
_ROUTE_ID_RE = re.compile(r"\d{15,21}")
_MAJOR_ID_RE = re.compile(r"/(?:channels|guilds|webhooks)/(\d{15,21})")

def _route_key(method, url):
    path = url.split("discord.com", 1)[-1]
    path = path.split("?", 1)[0]
    return f"{method}:{_ROUTE_ID_RE.sub(':id', path)}"

def _major_id(url):
    m = _MAJOR_ID_RE.search(url)
    return m.group(1) if m else "_"

class Bucket:
    __slots__ = ("lock", "remaining", "reset_at", "limit", "consec_429", "last_429", "frozen_until")
    def __init__(self):
        self.lock = threading.Lock()
        self.remaining = 1
        self.reset_at = 0.0
        self.limit = 1
        self.consec_429 = 0
        self.last_429 = 0.0
        self.frozen_until = 0.0

    def try_consume(self):
        with self.lock:
            now = time.time()
            if now < self.frozen_until:
                return self.frozen_until - now
            if now >= self.reset_at:
                self.remaining = max(0, self.limit - 1)
                return 0.0
            if self.remaining > 0:
                self.remaining -= 1
                return 0.0
            return self.reset_at - now

    def update_headers(self, headers):
        with self.lock:
            try:
                rem = headers.get("X-RateLimit-Remaining")
                if rem is not None:
                    self.remaining = int(rem)
                lim = headers.get("X-RateLimit-Limit")
                if lim is not None:
                    self.limit = max(1, int(lim))
                reset = headers.get("X-RateLimit-Reset-After")
                if reset is not None:
                    self.reset_at = time.time() + float(reset)
            except (ValueError, TypeError):
                pass

    def on_429(self, retry_after):
        with self.lock:
            self.consec_429 += 1
            self.last_429 = time.time()
            self.remaining = 0
            self.reset_at = time.time() + retry_after + BUCKET_SAFETY_MARGIN
            self.frozen_until = self.reset_at + min(0.15 * (self.consec_429 - 1), 1.0)

    def on_success(self):
        with self.lock:
            if time.time() - self.last_429 > 10.0:
                self.consec_429 = 0

_BUCKETS = {}
_BUCKETS_LOCK = threading.Lock()

def _bucket_for(token, method, url):
    key = (token[:16], _route_key(method, url), _major_id(url))
    b = _BUCKETS.get(key)
    if b is not None:
        return b
    with _BUCKETS_LOCK:
        b = _BUCKETS.get(key)
        if b is None:
            b = Bucket()
            _BUCKETS[key] = b
        return b

def _parse_retry_after(r):
    body_ra = 0.0
    try:
        body = r.json()
        body_ra = float(body.get("retry_after", 0) or 0)
    except Exception:
        pass
    hdr_ra = 0.0
    try:
        hdr_ra = float(r.headers.get("Retry-After", 0) or 0)
    except (ValueError, TypeError):
        pass
    return max(body_ra, hdr_ra)

def _fire_request(method, url, tok, fast_path=False, **kwargs):
    """
    fast_path=True → skip bucket pre-wait AND pacer pre-wait.
    Used for command responses so the reply doesn't queue behind 700
    spam workers on the same token's pacer. Still updates all rate-limit
    state on 429 so the workers stay protected.
    """
    if not tok or tok in DEAD_TOKENS:
        return None

    pacer  = get_pacer(tok)
    sem    = get_token_sem(tok)

    if not fast_path:
        bucket = _bucket_for(tok, method, url)
        wait = bucket.try_consume()
        if wait > 0:
            time.sleep(min(wait, 5.0) + random.uniform(0, 0.01))

    session = _get_session(tok)
    caller_headers = kwargs.pop("headers", None) or {}
    merged = _client_headers(tok, json_body=("json" in kwargs))
    merged.update(caller_headers)
    kwargs["headers"] = merged

    _GLOBAL_GATE.acquire()
    try:
        with sem:
            if not fast_path:
                pacer.wait()
            try:
                r = session.request(method, url, timeout=8, **kwargs)
            except requests.exceptions.RequestException:
                return None
            except Exception:
                return None
    finally:
        _GLOBAL_GATE.release()

    if r is None:
        return None

    # always update rate-limit state, even on fast_path
    bucket = _bucket_for(tok, method, url)
    bucket.update_headers(r.headers)

    if r.status_code == 429:
        retry = _parse_retry_after(r) or 0.5
        is_global = (
            r.headers.get("X-RateLimit-Global", "").lower() == "true"
            or r.headers.get("X-RateLimit-Scope", "").lower() == "global"
        )
        bucket.on_429(retry)
        pacer.on_429(is_global)
        _GLOBAL_GATE.on_429(is_global)
        if is_global:
            pacer.freeze(min(retry + 0.5, GLOBAL_429_MAX_FREEZE))
    elif r.status_code in (200, 201, 204):
        bucket.on_success()
        pacer.on_success()
        _GLOBAL_GATE.on_success()
    return r

def get_live_token(preferred=None):
    now = time.time()
    if preferred and preferred not in DEAD_TOKENS:
        ra = TOKEN_RETRY_AFTER.get(preferred)
        p = _PACERS.get(preferred[:10])
        frozen = (p is not None and p._frozen_until > now)
        if (not ra or now >= ra) and not frozen:
            return preferred
    with _TOKEN_ROTATE_LOCK:
        n = len(LIVE_TOKENS)
        if n == 0:
            return preferred
        for _ in range(n):
            _TOKEN_ROTATE_IDX[0] = (_TOKEN_ROTATE_IDX[0] + 1) % n
            t = LIVE_TOKENS[_TOKEN_ROTATE_IDX[0]]
            if t in DEAD_TOKENS:
                continue
            ra = TOKEN_RETRY_AFTER.get(t)
            if ra and now < ra:
                continue
            p = _PACERS.get(t[:10])
            if p is not None and p._frozen_until > now:
                continue
            return t
    return preferred

def channel_cooldown_ok(tok, cid):
    with CHANNEL_LOCK:
        return time.time() >= CHANNEL_RETRY_AFTER.get((tok[:10], cid), 0)

def channel_cooldown_set(tok, cid, sec):
    with CHANNEL_LOCK:
        CHANNEL_RETRY_AFTER[(tok[:10], cid)] = time.time() + sec + 0.05

def channel_cooldown_remaining(tok, cid):
    with CHANNEL_LOCK:
        until = CHANNEL_RETRY_AFTER.get((tok[:10], cid), 0)
    return max(0.0, until - time.time())

# ==================== DEPARTURE MESSAGE ====================
DEPARTURE_MSG = "𝗖𝗨𝗗𝗔𝗜 𝗛𝗢 𝗚𝗔𝗜 𝗔𝗕 𝗠𝗘𝗥𝗘 𝗝𝗔𝗔𝗡𝗘 𝗞𝗔 𝗧𝗜𝗠𝗘 😮‍💨🥂   https://klipy.com/gifs/gameover-1"

FCKRSPAM_ABUSES = [
    "𝐓ᴇʀɪ 𝐌ᴀᴀ 𝐊ᴀ 𝐏ɪɴᴋ 𝐁ʜꪮꜱʀᴀ", "𝐓ᴇʀɪ 𝐌ᴀᴀ 𝐊ᴀ 𝐁ʀᴏᴡɴ 𝐁ʜꪮꜱʀᴀ",
    "𝐓ᴇʀɪ ??ᴀᴀ 𝐊ᴀ 𝐑ᴇᴅ 𝐁ʜꪮꜱʀᴀ", "𝐓ᴇʀɪ 𝐌ᴀᴀ 𝐊ᴀ 𝐁ʟᴀᴄᴋ 𝐁ʜꪮꜱʀᴀ",
    "𝐓ᴇʀɪ 𝐌ᴀᴀ 𝐊ᴀ 𝐖ʜɪᴛᴇ 𝐁ʜꪮꜱʀᴀ", "𝐓ᴇʀɪ 𝐌ᴀᴀ 𝐊ᴀ 𝐆ʀᴇᴇɴ 𝐁ʜꪮꜱʀᴀ",
    "𝐓ᴇʀɪ 𝐌ᴀᴀ 𝐊ᴀ 𝐁ʟᴜᴇ 𝐁ʜꪮꜱʀᴀ",
]

COLOR_TO_EMOJI = {
    "𝐏ɪɴᴋ": "🩷", "𝐁ʀᴏᴡɴ": "🤎", "𝐑ᴇᴅ": "❤️",
    "𝐁ʟᴀᴄᴋ": "🖤", "𝐖ʜɪᴛᴇ": "🤍", "𝐆ʀᴇᴇɴ": "💚", "𝐁ʟᴜᴇ": "💙",
}

FCKRNC_TEMPLATE = "{target}-匕𝐸𝑅𝐼 爪𝐴𝐴 尺𝑁𝐷𝑌 𝐾𝐴 𝐿⭕𝐷𝐴 {emoji}𒐫𒐫𒐫🩷𒐫𒐫𒐫🩷𒐫𒐫𒐫🩷𒐫??𒐫🩷𒐫𒐫𒐫🩷𒐫𒐫𒐫🩷𒐫𒐫𒐫🩷𒐫𒐫𒐫🩷𒐫𒐫𒐫🩷𒐫𒐫𒐫🩷𒐫𒐫𒐫🩷𒐫𒐫𒐫🩷"

LEAVE_MSG = "🦜 𝐆ᴄ 𝐊ᴀɪ𝐒ᴇ 𝐋ᴇᴀꪜᴇ 𝐊ɪʏᴀ\nhttps://klipy.com/gifs/game-over-rsjungle"

# ==================== HELPERS ====================
def to_bold_math(text):
    bold_map = {
        'A':'𝐀','B':'𝐁','C':'𝐂','D':'𝐃','E':'𝐄','F':'𝐅','G':'𝐆','H':'𝐇','I':'𝐈','J':'𝐉','K':'𝐊','L':'𝐋','M':'𝐌','N':'𝐍','O':'𝐎','P':'𝐏','Q':'𝐐','R':'𝐑','S':'𝐒','T':'𝐓','U':'𝐔','V':'𝐕','W':'𝐖','X':'𝐗','Y':'𝐘','Z':'𝐙','a':'𝐚','b':'𝐛','c':'𝐜','d':'𝐝','e':'𝐞','f':'𝐟','g':'𝐠','h':'𝐡','i':'𝐢','j':'𝐣','k':'𝐤','l':'𝐥','m':'𝐦','n':'𝐧','o':'𝐨','p':'𝐩','q':'𝐪','r':'𝐫','s':'𝐬','t':'𝐭','u':'𝐮','v':'𝐯','w':'𝐰','x':'𝐱','y':'𝐲','z':'𝐳','0':'𝟎','1':'𝟏','2':'𝟐','3':'𝟑','4':'𝟒','5':'𝟓','6':'𝟔','7':'𝟕','8':'𝟖','9':'𝟗'}
    return ''.join(bold_map.get(c, c) for c in text)

def to_small_caps(text):
    small_map = {
        'a':'ᴀ','b':'ʙ','c':'ᴄ','d':'ᴅ','e':'ᴇ','f':'ꜰ','g':'ɢ','h':'ʜ','i':'ɪ','j':'ᴊ','k':'ᴋ','l':'ʟ','m':'ᴍ','n':'ɴ','o':'ᴏ','p':'ᴘ','q':'Q','r':'ʀ','s':'ꜱ','t':'ᴛ','u':'ᴜ','v':'ᴠ','w':'ᴡ','x':'x','y':'ʏ','z':'ᴢ',
        'A':'ᴀ','B':'ʙ','C':'ᴄ','D':'ᴅ','E':'ᴇ','F':'ꜰ','G':'ɢ','H':'ʜ','I':'ɪ','J':'ᴊ','K':'ᴋ','L':'ʟ','M':'ᴍ','N':'ɴ','O':'ᴏ','P':'ᴘ','Q':'Q','R':'ʀ','S':'ꜱ','T':'ᴛ','U':'ᴜ','V':'ᴠ','W':'ᴡ','X':'x','Y':'ʏ','Z':'ᴢ'
    }
    return ''.join(small_map.get(c, c) for c in text)

def apply_glitch(text):
    glitch_map = {
        'a':'α','b':'Ⴆ','c':'ƈ','d':'ԃ','e':'ҽ','f':'ϝ','g':'ɠ','h':'ԋ','i':'ι','j':'ʝ','k':'ƙ','l':'ʅ','m':'ɱ','n':'ɳ','o':'σ','p':'ρ','q':'ϙ','r':'ɾ','s':'ʂ','t':'ƚ','u':'υ','v':'ʋ','w':'ɯ','x':'x','y':'ყ','z':'ȥ',
        'A':'Α','B':'Ⴆ','C':'Ƈ','D':'Ԁ','E':'Ҽ','F':'Ϝ','G':'ԍ','H':'Ҥ','I':'Ⅰ','J':'J','K':'Ƙ','L':'Ⅼ','M':'Ⅿ','N':'ℕ','O':'Ơ','P':'Ƥ','Q':'Ԛ','R':'Ʀ','S':'Տ','T':'Ƭ','U':'Ʋ','V':'Ɣ','W':'Ԝ','X':'X','Y':'Ƴ','Z':'Ȥ'
    }
    return text.translate(str.maketrans(glitch_map))

def zalgoify(text):
    zalgo = ["̖","̗","̘","̙","̜","̝","̞","̟","̠","̤","̥","̦","̩","̪","̫","̬","̭","̮","̯","̰","̱","̲","̳","̹","̺","̻","̼","̽","̾","̿","̀","́","͂","̓","̈́","ͅ","͆","͇","͈","͉","͊","͋","͌","͍","͎","͏","͐","͑","͒","͓","͔","͕","͖","͗","͘","͙","͚","͛","͜","͝","͞","͟","͠","͡","͢","ͣ"]
    result = []
    for char in text:
        if char.strip():
            result.append(char + ''.join(random.choice(zalgo) for _ in range(random.randint(1,3))))
        else:
            result.append(char)
    return ''.join(result)

BAD_WORDS = ["बेहेनचोद", "मादरचोद", "भोसडीवाला", "गांडू", "लवडे", "चूतिये", "हरामी", "कमीने", "चक्का", "हिजड़ा", "पताका", "भड़वे", "साला", "कुत्ता", "सुअर", "बिल्ली", "रंडी", "कुतिया", "हरामज़ादा", "बदतमीज़", "बेवकूफ", "पागल", "झंडू", "चोर", "डाकू", "लुच्चा", "बदमाश", "शैतान", "भूत", "पिशाच", "काला", "भैंस", "गधा", "ऊंट", "साँप", "मेंढक", "तोता", "मोर", "गिद्ध", "चील", "बाज", "उल्लू", "चमगादड़", "भालू", "शेर", "चीता", "हाथी", "गैंडा", "भेड़िया", "लोमड़ी", "सियार", "नीलगाय", "जंगली", "भिखारी", "निगोडा", "झोला", "कंगाल", "फकीर", "चूद", "पिल", "किलास", "लौंड", "भोसरी", "चमार", "डोम", "बंजारा", "मल्लाह", "ख़ान", "पठान", "मुग़ल", "तरकी", "मुल्ला", "पंडित", "भट्ट", "शर्मा", "वर्मा", "गुप्ता", "अग्रवाल", "जैन", "सिंह", "यादव", "कुमार"]

BREAKING_ABUSES = ["KI MA CUD GYI", "KI BEHEN CUD GYI", "KI MA CHOD DIYA", "KI BEHEN CHOD DIYA", "KI MA RANDI BAN GYI", "KI BEHEN RANDI BAN GYI", "KI MA KA BHOSDA", "KI BEHEN KA BHOSDA", "KI MA HARAMI HAI", "KI BEHEN HARAMI HAI"]

WORDNC_WORDS = ["GULAM", "TATTE", "BHOSDI", "LAND", "GAANDU", "CHUTIYA", "HARAMI", "KAMINE", "RANDI", "BHENCHOD", "MADARCHOD", "LAVDA", "CHAKKA", "KUCH BHI", "BAKCHODI", "PHAT PHAT", "CHAMAR", "DOM"]

GCNC_WORDS = ["भिखारी", "चूद", "पिल", "किलास", "रंडी", "भोसडी", "लवडा", "गांड", "चमार", "डोम", "कंगाल", "झोला", "फकीर", "निगोडा", "हरामी", "लुच्चा", "बदमाश"]

MOON_EMOJIS = ["🌕", "🌖", "🌗", "🌘", "🌑", "🌒", "🌓", "🌔"]
FULL_MOON = ["🌕", "🌝", "🌙", "🌚", "🌛", "🌜"]
STYLENC_SYMBOLS = ["𒐫", "𒐬", "𒐭", "𒐮", "𒐯", "𒐰", "𒐱", "𒐲", "𒐳", "𒐴", "𒐵", "𒐶", "𒐷", "𒐸", "𒐹"]
CUNEIFORM_BLOCK = "𒅒𒈔𒅒𒇫𒄆" * 20
WING_EMOJIS = ["⚡", "🔥", "💀", "👑", "🦅", "🐉", "🌪", "🌈", "✨", "🌟", "💫", "⚔", "🛡", "🏹", "🌀", "🌊"]
HEART_EMOJIS = ["💖", "❤️", "🧡", "💛", "💚", "💙", "💜", "🖤", "🤍", "🤎", "💗", "💓", "💕", "💞", "💘"]
NEWS_LOCATIONS = ["Delhi", "Mumbai", "Bangalore", "Chennai", "Kolkata", "Hyderabad", "Ahmedabad", "Pune", "Lucknow", "Jaipur", "Chandigarh", "Bhopal", "Nagpur", "Surat", "Patna"]
NEWS_EVENTS = ["protest over price hike", "flood in low-lying areas", "power grid failure", "major accident on highway", "political rally turns violent", "school bus accident", "terror alert in city", "bank robbery", "building collapse", "communal tensions", "water shortage", "strike by municipal workers", "cyber attack on govt servers", "celebrity visit", "international summit"]
WEATHER_LOCATIONS = ["Delhi", "Mumbai", "Bangalore", "Chennai", "Kolkata", "Hyderabad", "Ahmedabad", "Pune", "Lucknow", "Jaipur", "Chandigarh", "Bhopal", "Nagpur", "Surat", "Patna", "London", "Tokyo", "Dubai", "Sydney", "New York", "Paris", "Berlin"]
WEATHER_CONDITIONS = [("☀️ Sunny", 20, 45), ("🌧️ Rainy", 5, 25), ("⛅ Cloudy", 10, 30), ("❄️ Snowy", -10, 5), ("🌪️ Stormy", 15, 35), ("🌤️ Partly Cloudy", 15, 35), ("🌦️ Light Rain", 10, 28), ("🌥️ Overcast", 12, 30)]
ZODIAC_SIGNS = [("♈ Aries", "bold & energetic"), ("♉ Taurus", "patient & reliable"), ("♊ Gemini", "curious & adaptable"), ("♋ Cancer", "emotional & protective"), ("♌ Leo", "confident & generous"), ("♍ Virgo", "analytical & kind"), ("♎ Libra", "balanced & charming"), ("♏ Scorpio", "intense & mysterious"), ("♐ Sagittarius", "adventurous & optimistic"), ("♑ Capricorn", "disciplined & ambitious"), ("♒ Aquarius", "innovative & humanitarian"), ("♓ Pisces", "artistic & empathetic")]
MOODS = [("😊 Happy", "joyful vibes"), ("😢 Sad", "need a hug"), ("😡 Angry", "watch out"), ("🤪 Crazy", "wild energy"), ("🥳 Party", "celebrate mode"), ("😴 Sleepy", "take a nap"), ("🤔 Thinking", "deep thoughts"), ("😎 Cool", "chill mode"), ("😂 Laughing", "funny moments"), ("😍 Love", "crushing hard"), ("😱 Scared", "spooked"), ("🥺 Pleading", "begging for mercy")]
VEHICLE_EMOJIS = ["🚗", "🚕", "🚙", "🚌", "🚎", "🏎️", "🚓", "🚑", "🚒", "🚐", "🚚", "🚛", "🚜", "🏍️", "🛵", "🚲", "🚨", "🚔", "🚍", "🚘", "🚖", "🚡", "🚠", "🚟", "🚃", "🚋", "🚞", "🚝", "🚄", "🚅", "🚈", "🚂", "✈️", "🚀", "🛸", "🚁", "🛶", "⛵", "🚤", "🛥️", "🛳️", "⛴️", "🚢"]
LODA_VARIANTS = ["𝐋𝚘𝐃ᴀ", "𝐁ʜ𝐎ꜱ𝐃ᴀ", "𝐋ᴜ𝐍ᴅ", "𝐂ʜ𝐔ᴛ", "𝐑ᴇ𝐗𝐢 𝐀𝚊𝐒ʜ𝐈q"]
FACE_EMOJIS = ["😀","😁","😂","🤣","😃","😄","😅","😆","😉","😊","😋","😎","😍","🥰","😘","😗","😙","😚","🥲","😜","🤪","😝","🤑","🤗","🤭","🤫","🤔","🤐","🤨","😐","😑","😶","😏","😒","🙄","😬","🤥","😌","😔","😪","🤤","😴","😷","🤒","🤕","🤢","🤮","🥴","😵","🤯","🤠","🥳","🥸","😎","🤓","🧐","😕","😟","🙁","☹️","😮","😯","😲","😳","🥺","😦","😧","😨","😰","😥","😢","😭","😱","😖","😣","😞","😓","😩","😫","🥱","😤","😡","😠","🤬","😈","👿","💀","☠️","👻","👽","👾","🤖","💩","😺","😸","😹","😻","😼","😽","🙀","😿","😾"]
LITTLENC_ABUSES = ["𝐒ʟ𝐔ᴛ", "𝐅ᴀ𝐓ʜ𝐄ʀ𝐋ᴇ𝐒ꜱ", "ꪑᴀ𝐃ᴀ𝐑ᴄ𝐇⭕ᴅ", "𝐖ʜ⭕𝐑ᴇ", "𝐌ᴀᴅ𝐑ᴄ𝐇⭕ᴅ"]
CURSE_WORDS = ["Bhenchod", "Bhikarchod", "Betichod", "Dadichod", "Madarchod"]
LONGSPAM2_TEMPLATE = "# 🎞️ {target} 𝐓ᴇʀᴇ 𝐊ʜᴀɴ𝐃ᴀɴ 𝐊ᴇ 𝐂ʜᴜ𝐓 ᴋᴀ 𝐂ᴏʟ𝐋ᴇᴄ𝐓ɪᴏɴ 𝐃ɪᴋʜ𝐀ᴜ {cursed} 💗🗞️"
LONGSPAM3_TEMPLATE = "# ᯓᡣ𐭩 𝐍ᴀᴅɪ 𝐊ɪɴᴀʀᴇ 𝐒ᴀɴᴘ 🐍𝐇ᴀɪ {target} 𝐊ɪ 𝐌ᴀ 𝐂ᴏᴅɴᴀ 𝐏ᴀᴀᴘ 𝐇ᴀɪ ᯓᡣ𐭩"
FREEZENC_ABUSES = ["𝐒ʟᴜᴛ🤡", "𝐃❗ᴄᴋ 𝐒ᴜᴄᴋᴇʀ🤢", "𝐅ᴀᴛʜᴇʀʟᴇss🥶", "𝐑ᴇᴛᴀʀᴅ🤮", "𝐌⭕ʀ⭕ɴ💩", "𝐁❗ᴛᴄʜ🥵"]
EXTRASPAM_WORDS = ["𝐀ʙᴇ 𝐎ʏᴇ 𝐓ᴇʀɪ 𝐉ɢʜᴀ 𝐓ʀᴀɪɴ 𝐌ᴇ 𝐓ᴀʟɪ 𝐓ʜᴏᴋɴᴇ 𝐊ɪ 𝐇ᴀɪ 𝐃ᴄ 𝐏ᴇ 𝐁ᴀᴀᴘ 𝐒ᴇ 𝐅ʏᴛ 𝐊ʀɴᴇ 𝐊ɪ 𝐍ɪ 😂👑🤣", "𝐂ᴜᴅ 𝐂ᴜᴅ 𝐊ᴇ 𝐌ᴀʀ 𝐆ʏᴀ 𝐊ʏ 𝐀ᴘɴɪ 𝐌ᴀᴀ 𝐊ɪ 𝐓ʀᴀʜ 🤣💋🎀", "𝐂ʜᴀʟ 𝐁ᴇ 𝐀ᴀɢᴇ 𝐁ᴀᴅʜ 𝐏ᴇsᴇ 𝐍ɪ 𝐇ᴇ 𝐀ʙ 🤢😴"]
FREEZE_BLOCK = "𓆩⃟" * 60
UTSPAM_TEMPLATE = ("ᴄʜ⭕ᴅ 𝐊ᴇ 𝐋ᴀᴅᴋᴇ 𝐁ᴀɴᴀᴜ 𝐓ᴜᴊʜᴇ 𝐒ᴘ△ᴍᴍᴇʀ 🤢🔥₊ ⊹ . ݁˖ . ݁𓂃. ݁₊ ⊹ . ݁˖ . ݁𓂃. ݁₊ ⊹ . ݁˖ . ⊹ . ݁˖ . ݁𓂃. ݁₊ ⊹ . ݁˖ . ݁𓂃. ݁₊ ⊹ . ݁˖ . ݁𓂃. ݁₊ ⊹ . ݁˖ . ݁𓂃. ݁₊ ⊹ . ݁˖ . ݁𓂃. ݁₊ ⊹ . ݁˖ . ݁𓂃. ݁₊ ⊹ . ݁˖ . ݁𓂃『 {target}  』𝐎ʏᴇ 𝐌ᴀᴅᴀʀᴄʜ⭕ᴅ 𝐊ᴇ 𝐋ᴀᴅᴋᴇ 𝐁ᴀɴᴀᴜ 𝐓ᴜᴊʜᴇ 𝐒ᴘ△ᴍᴍᴇʀ 🤢🔥")
FUGA_WORDS = ["{target} bald penguin", "{target} unemployed", "{target} live in hell cuz that is where u belong", "{target} has 0 rizz", "{target} is a walking L", "{target} got no bitches", "{target}'s existence is a mistake", "{target} is the final boss of cringe", "{target} eats glue", "{target} failed life", "{target} is a bot", "{target} is the reason why shampoo has instructions", "{target} got negative aura", "{target} is a fraud", "{target} is the side character in his own story", "{target} is a clown 🤡"]
UNAUTHORIZED_RESPONSE = "> **Trying to use BILU's bot, kid?** 🤣"
LEFT_WING = "𓆩"
RIGHT_WING = "𓆪"
NC_LIST = ["𝐇𝐀𝐓𝐄𝐑𝐒  ??𝑴𝑲𝑪 𝑴𝑬𝑰-->-ᥬ🌵᭄", "𝐇𝐀𝐓𝐄𝐑𝐒  𝑻𝑴𝑲𝑪 𝑴𝑬𝑰-->-ᥬ🍈᭄", "𝐇𝐀𝐓𝐄𝐑𝐒  𝑻𝑴𝑲𝑪 𝑴𝑬𝑰-->ᥬ🌶️᭄", "𝐇𝐀𝐓𝐄𝐑𝐒  𝑻𝑴𝑲𝑪 𝑴𝑬𝑰-->-ᥬ🥭᭄", "𝐇𝐀𝐓𝐄𝐑𝐒  𝑻𝑴𝑲𝑪 𝑴𝘌𝑰-->-ᥬ🍆᭄", "𝐇𝐀𝐓𝐄𝐑𝐒  𝑻𝑴𝑲𝑪 𝑴𝑬𝑰-->-ᥬ🍌᭄", "𝐇𝐀𝐓𝐄𝐑𝐒  𝑻𝑴𝑲𝑪 𝑴𝑬𝑰-->-ᥬ🥒᭄", "𝐇𝐀𝐓𝐄𝐑𝐒  𝑻𝑴𝑲𝑪 𝑴𝑬𝑰-->-ᥬ🍓᭄", "𝐇𝐀𝐓𝐄𝐑𝐒  𝑻𝑴𝑲𝑪 𝑴𝑬𝑰-->-ᥬ🌽᭄", "𝐇𝐀𝐓𝐄𝐑𝐒  𝑻𝑴𝑲𝑪 𝑴𝑬𝑰-->-ᥬ🍇᭄"]
SPAM2_SYMBOLS = ["🇦🇨", "🇦🇩", "🇦🇪", "🇦🇫", "🇦🇬", "🇦🇮", "🇦🇱", "🇦🇲", "🇦🇴", "🇦🇶", "🇦🇷", "🇦🇸", "🇦🇹", "🇦🇺", "🇦🇼", "🇧🇱", "🏴‍☠️", "🇧🇻", "🇯🇵", "🇨🇦", "🇱🇷", "🇧🇳", "🇵🇰", "🇰🇷", "🇬🇧"]
FRUIT_EMOJIS = ["🤘", "🍎", "🍏", "🍊", "🍋", "🍌", "🍉", "🍇", "🍓", "🍑", "🍒", "🍍", "🥝", "🍈", "🍐", "🥭"]
SUPERNC_SYMBOLS = "𒐫" * 42
REPLY_TEXTS = ["𝐖ᴏ ʙʜɪ ᴋʏᴀ ᴅɪɴ ᴛʜᴇ ᴊᴀʙ ᴛʀʏ ᴍᴀᴀ ᴍᴜᴊʜᴇ 𝐀ᴘɴᴀ 𝐂ʜᴜᴛ 𝐃ᴇᴛɪ ᴛʜɪ ʏᴀᴀʀ 💔🥀👌🏻", "𝐀ᴡᴀᴢ 𝐍ɪᴄʜᴇ 𝐆ᴜʟᴀᴀᴍ ??👇🏻", "𝐓ʀʏ 𝐌ᴀᴀ ɴᴇ 𝐂ʜᴜᴅɴᴇ 𝐌ᴀɪ ɢᴏʟᴅ 𝐌ᴇᴅᴀʟ 𝐉ᴇᴇᴛᴀ ᴇʏ 𝐃ᴏꜱᴛ 🤩👑", "𝐓ᴇʀɪ 𝐌ᴀᴀ ᴋɪ 𝐂ʜᴜᴛ 𝐌ᴇ 𝐌ᴇʀᴀ 𝐋ᴜɴᴅ 🖕🏻😈"]
CAT_EMOJIS = ["🐱", "😺", "😸", "😹", "😻", "😼", "😽", "🙀", "😿", "😾"]
IMAGE_SLOTS = {}


OWO_DATA_FILE = "owo_data.json"
OWO_TRIVIA_FILE = "owo_trivia_active.json"
HOSTED_FILE = "hosted_tokens.json"
NUKE_PENDING = {}
OWO_GIF_API = "https://nekos.best/api/v2/{action}"

OWO_ACTIONS = {
    "hug": ("🤗","hugs","tightly"), "pat": ("👋","pats","gently"),
    "kiss": ("😘","kisses","sweetly"), "slap": ("✋","slaps","hard"),
    "cuddle": ("🥰","cuddles","lovingly"), "poke": ("👉","pokes","playfully"),
    "bite": ("😈","bites","roughly"), "tickle": ("😆","tickles","mercilessly"),
    "highfive": ("🙌","high-fives","enthusiastically"), "dance": ("💃","dances with","happily"),
    "cry": ("😭","cries with","sadly"), "blush": ("😳","blushes at","shyly"),
    "smile": ("😊","smiles at","warmly"), "laugh": ("😂","laughs at","hysterically"),
    "wink": ("😉","winks at","flirtatiously"), "stare": ("👀","stares at","intensely"),
    "wave": ("👋","waves at","friendly"), "snuggle": ("🫂","snuggles with","cosily"),
    "boop": ("👆","boops","cutely"), "feed": ("🍱","feeds","kindly"),
    "lick": ("👅","licks","weirdly"), "shoot": ("🔫","shoots","fatally"),
    "kill": ("💀","kills","brutally"),
}

OWO_SHOP = {
    "lucky_charm": {"price": 5000, "desc": "Gamble boost"},
    "shield": {"price": 3000, "desc": "Rob protection"},
    "double_xp": {"price": 8000, "desc": "Double daily"},
    "vip_pass": {"price": 15000, "desc": "VIP access"},
}

OWO_TRIVIA = [
    ("Capital of France?", "paris"), ("Continents?", "7"),
    ("9 x 9?", "81"), ("Red Planet?", "mars"),
    ("Largest ocean?", "pacific"), ("Hexagon sides?", "6"),
]

SLOT_SYMBOLS = ["🍒", "🍋", "🍊", "🍇", "💎", "7️⃣", "⭐"]

def add_wing_emoji(text):
    return f"{text} 𓆩{random.choice(WING_EMOJIS)}𓆪"

def generate_stylenc_pattern(custom_text):
    symbols = ''.join(random.choice(STYLENC_SYMBOLS) for _ in range(random.randint(10, 20)))
    word = to_bold_math(random.choice(BAD_WORDS))
    moon = random.choice(MOON_EMOJIS)
    pattern = f"{custom_text} {symbols} {word} {moon} {symbols}"
    return to_bold_math(pattern[:100] if len(pattern) > 100 else pattern)

def generate_stylenc2_pattern(custom_text):
    wave = "｀、ヽ｀ヽ｀、、ヽ ｀ヽ 、ヽ｀🌙｀ヽヽ｀ヽ、ヽ｀ヽ｀、ヽ｀｀、ヽ 、｀｀、 ｀、ヽ｀ 、｀ ヽ｀ヽ、ヽ ｀、ヽ｀｀、ヽ、｀｀、｀、ヽ｀｀、 、ヽヽ｀、｀、、ヽヽ、｀｀、 、 ヽ｀、 ヽ｀｀、 ヽ｀ヽ｀、、ヽ ｀ヽ ヽ｀、"
    moon = random.choice(MOON_EMOJIS)
    word = to_bold_math(random.choice(BAD_WORDS))
    pattern = f"{custom_text} {wave} {word} {moon} {wave}"
    return to_bold_math(pattern[:100] if len(pattern) > 100 else pattern)

def generate_spam2_message(target):
    e1 = random.choice(SPAM2_SYMBOLS); e2 = random.choice(SPAM2_SYMBOLS)
    e3 = random.choice(SPAM2_SYMBOLS); e4 = random.choice(SPAM2_SYMBOLS)
    pattern = f"""# ▒▓█▇▅▃▂ [{e1}] [{target}] 𝐊ʏ 𝐇ᴇ 𝐇ɪᴊᴅᴇ 𝐃ᴄ 𝐊ʏ 𝐊ʀʀᴀ 𝐓ᴇʀɪ 𝐉ɢʜᴀ 𝐓ᴏʜ 𝐒ᴛᴀᴛɪᴏɴ 𝐏ʀ 𝐇ᴀɪ [{e2}] ▂▃▅▇█▓▒   # ▒▓█▇▅▃▂ [{e3}] [{target}] AVEY TERY AMMY KI CH0OT MEI DIWAALI KE PATAKHE FODU RNDYCE [{e4}] ▂▃▅▇█▓▒"""
    return (pattern + "\n" + pattern + "\n" + pattern)[:2000]

def generate_bigspam_message(target):
    fruit = random.choice(FRUIT_EMOJIS)
    header = f"# ╰┈➤ {target} Tᴇʀɪ Mᴀᴀ Tᴏʜ Lᴜɴ Dɪᴡᴀɴɪ Hᴇ Aʙ Tᴇʀɪ Bʜᴇɴ Bɪ Bɴɢʏɪ╭┈─ ◌ೄ◌ྀ ˊˎ"
    footer = f"╰┈➤{target} Bʜᴀɢ Jᴀ Rɴᴅɪᴋᴇ Tᴇʀɪ Mᴀᴀ Kᴇ BᴏʙU Pɪ Jᴀᴜɴɢᴀ ˏˋ°•*⁀➷˗ˏˋ꒰ {fruit} ꒱"
    blank_lines = "\n" * min(2000 - len(header) - len(footer) - 10, 150)
    return (header + blank_lines + footer)[:2000]

def generate_heartspam_message(target):
    heart = random.choice(HEART_EMOJIS)
    block = "# ▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓"
    line = f"# {target} 𝐂ʜᴜᴘ 𝐑ʜᴇ 𝐑ɴᴅɪ 𝐆ᴜʟᴀᴀᴍ 𓆰{heart}𓆪"
    parts = []
    for _ in range(6):
        parts.extend([block, line, block, "‎", "‎"])
    return "\n".join(parts)[:2000]

def generate_newsnc_name(target):
    loc = random.choice(NEWS_LOCATIONS); event = random.choice(NEWS_EVENTS)
    t = f"{random.randint(0,23):02d}:{random.randint(0,59):02d}"
    n = f"📺 {target} ᵀᴱᴿᴵ ᶜᵁᴰᴬᴵ ᴷᴱ ᵂᴬQᵀ --> {loc} {t}: {event}"
    return n[:97] + "..." if len(n) > 100 else n

def generate_weathernc_name(target):
    loc = random.choice(WEATHER_LOCATIONS)
    cond, tmin, tmax = random.choice(WEATHER_CONDITIONS)
    temp = random.randint(tmin, tmax)
    e = random.choice(["🌡️", "☔", "❄️", "💨", "🌈"])
    n = f"🌤 {target} ᵀᴱᴿᴵ ᴹᴬ ᴷᴵ ᴴᴬᴸᴬᵀ -> {loc} {temp}°C {cond} {e}"
    return n[:97] + "..." if len(n) > 100 else n

def generate_zodiacnc_name(target):
    sign, desc = random.choice(ZODIAC_SIGNS)
    n = f"🔮 {target} ʜɪ ᴛᴇʀɪ ᴍᴀ ᴋᴀ ᴢᴏᴅɪᴀᴄ -> {sign} – {desc}"
    return n[:97] + "..." if len(n) > 100 else n

def generate_moodnc_name(target):
    mood, desc = random.choice(MOODS)
    n = f"💭 {target}  ᴛᴇʀɪ ᴍᴀ ᴄᴜᴅᴀɪ ᴋᴀ ᴍᴏᴏᴅ -> {mood} – {desc}"
    return n[:97] + "..." if len(n) > 100 else n

def generate_supernc_name(target):
    n = f"{target} 𝙈𝘼𝘿𝘼𝙍𝘾𝙃⭕𝘿 𝘾𝙐𝘿𝙆𝙀 𝘽𝙃𝘼𝙂𝙉𝘼 𝙈𝘼𝙏 {SUPERNC_SYMBOLS}"
    return n[:97] + "..." if len(n) > 100 else n

def pad_to_length(text, max_len):
    if len(text) >= max_len: return text[:max_len]
    padded = text
    while len(padded) < max_len:
        remaining = max_len - len(padded) - 1
        if remaining <= 0:
            padded += ' '; break
        padded += ' ' + text[:remaining]
    return padded[:max_len]

# ══════════════════════════════════════════════════════════════════
#   ALL-SUFFIX FANOUT + ROBUST GC FETCH
# ══════════════════════════════════════════════════════════════════

def strip_all_suffix(parts):
    if parts and parts[-1].lower() == "all":
        return parts[:-1], True
    return parts, False

def get_all_group_dms(token, use_cache=True):
    for attempt in range(3):
        try:
            session = _get_session(token)
            r = session.get(
                "https://discord.com/api/v9/users/@me/channels",
                headers=_client_headers(token),
                timeout=12,
            )
            if r.status_code == 200:
                try:
                    data = r.json()
                except Exception:
                    data = []
                gcs = [c["id"] for c in data if isinstance(c, dict) and c.get("type") == 3]
                if gcs:
                    with _GC_CACHE_LOCK:
                        _GC_CACHE[token] = gcs
                elif not _GC_CACHE.get(token):
                    with _GC_CACHE_LOCK:
                        _GC_CACHE[token] = []
                return gcs if gcs else (_GC_CACHE.get(token, []) if use_cache else [])
            if r.status_code == 429:
                try: ra = float(r.json().get("retry_after", 1.0))
                except Exception: ra = 1.0
                time.sleep(min(ra, 3.0) + 0.1)
                continue
            if r.status_code in (401, 403):
                return _GC_CACHE.get(token, []) if use_cache else []
        except Exception:
            pass
        time.sleep(0.15 * (attempt + 1))
    return _GC_CACHE.get(token, []) if use_cache else []

def fanout(feature, worker_func, base_args, cid, token, use_all,
           success_single, success_all_tpl="✅ {feature} started on {count} GCs"):
    """
    v5 — the executing token is the ONLY token used for workers, because
    get_all_group_dms(token) returns exactly the GCs that THIS token is in.
    Rotating to other tokens sent requests to GCs those tokens aren't in
    → 403 → silent failure. Fixed by keeping the same token per fanout.
    """
    if use_all:
        gcs = get_all_group_dms(token)
        if not gcs:
            send_msg(cid, "❌ No group DMs found (empty even with cache).", token=token)
            return
        send_msg(cid, success_all_tpl.format(feature=feature.upper(), count=len(gcs)), token=token)

        n = len(gcs)
        # adaptive stagger — bigger fanouts drip in wider so we don't slam
        # the gate with 700 thread starts in one frame
        if n < 300:
            batch_size = FANOUT_STAGGER_BATCH
            stagger    = FANOUT_STAGGER_SLEEP
        else:
            batch_size = max(8, FANOUT_STAGGER_BATCH // (n // 300 + 1))
            stagger    = min(0.20, FANOUT_STAGGER_SLEEP * (n / 300))

        batch = 0
        for gc in gcs:
            args = (gc,) + tuple(base_args[1:])
            try:
                ev = get_stop_event(feature, gc, token); ev.set(); ev.clear()
                set_active(feature, gc, token, True)
                threading.Thread(target=worker_func, args=args, daemon=True).start()
            except Exception:
                pass
            batch += 1
            if batch >= batch_size:
                batch = 0
                time.sleep(stagger + random.uniform(0, stagger * 0.5))
    else:
        send_msg(cid, success_single, token=token)
        ev = get_stop_event(feature, cid, token); ev.set(); ev.clear()
        set_active(feature, cid, token, True)
        threading.Thread(target=worker_func, args=base_args, daemon=True).start()

def stop_maybe_all(feature, cid, token, use_all):
    if use_all:
        gcs = get_all_group_dms(token)
        for gc in gcs:
            get_stop_event(feature, gc, token).set()
            set_active(feature, gc, token, False)
        send_msg(cid, f"✅ {feature.upper()} stopped on {len(gcs)} GCs.", token=token)
    else:
        get_stop_event(feature, cid, token).set()
        set_active(feature, cid, token, False)
        send_msg(cid, f"✅ {feature.upper()} stopped.", token=token)

# ========== SUDO USERS ==========
def load_sudo():
    if os.path.exists(SUDO_FILE):
        try:
            with open(SUDO_FILE, "r") as f: return json.load(f)
        except: return []
    return []

def save_sudo(users):
    with open(SUDO_FILE, "w") as f: json.dump(users, f)

SUDO_USERS = load_sudo()


# ===== REPLY CTX =====
_ctx = threading.local()

def set_reply_ctx(uid, uname, bname, mid=None):
    _ctx.uid = uid
    _ctx.uname = uname or "user"
    _ctx.bname = bname or "bot"
    _ctx.mid = mid
    _ctx.on = True

def clear_reply_ctx():
    _ctx.on = False

def get_reply_hdr():
    if getattr(_ctx, 'on', False):
        dn = getattr(_ctx, 'uname', 'user')
        bn = getattr(_ctx, 'bname', 'bot')
        return f"> **{dn}** used **{bn}**\n"
    return ""

def get_reply_mid():
    return getattr(_ctx, 'mid', None)
# ====================



BOT_ACCESS_FILE = "bot_access.json"
def load_bot_access():
    if os.path.exists(BOT_ACCESS_FILE):
        try:
            with open(BOT_ACCESS_FILE) as f:
                return json.load(f)
        except: return {}
    return {}
def save_bot_access(data):
    try:
        with open(BOT_ACCESS_FILE, "w") as f:
            json.dump(data, f, indent=2)
    except: pass
BOT_ACCESS = load_bot_access()


# ========== NETWORK HELPERS ==========
def anti_rate_limit(token_key):
    now = time.time()
    if token_key not in LAST_REQUEST_TIME:
        LAST_REQUEST_TIME[token_key] = 0
    min_delay = 0.001 + random.uniform(0, JITTER_MAX)
    elapsed = now - LAST_REQUEST_TIME[token_key]
    if elapsed < min_delay:
        time.sleep(min_delay - elapsed)
    LAST_REQUEST_TIME[token_key] = time.time()

def _send_msg_once(c_id, text, reply_to, token, fast=False):
    payload = {"content": text}
    if reply_to:
        payload["message_reference"] = {"channel_id": str(c_id), "message_id": str(reply_to)}
    return _fire_request(
        "POST",
        f"https://discord.com/api/v9/channels/{c_id}/messages",
        token,
        fast_path=fast,
        headers={"Authorization": token, "Content-Type": "application/json"},
        json=payload,
    )

def _delete_msg_later(c_id, mid, token):
    time.sleep(2.0)
    try:
        _fire_request("DELETE", f"https://discord.com/api/v9/channels/{c_id}/messages/{mid}", token, headers={"Authorization": token}, fast_path=True)
    except: pass

def send_msg(c_id, text, reply_to=None, token=None):
    try:
        if "http://" not in text and "https://" not in text and "klipy.com" not in text:
            text = to_monospace(text)
    except: pass
    if isinstance(text, str) and not text.startswith("> ") and not text.startswith(">**") and not text.startswith("**"):
        if text.startswith("#"):
            pass
        else:
            text = "> " + text
    try:
        _h = get_reply_hdr()
        if _h and not reply_to:
            text = _h + text
        if reply_to is None:
            _m = get_reply_mid()
            if _m:
                reply_to = _m
    except: pass
    try:
        _h = get_reply_hdr()
        if _h: text = _h + text
    except: pass
    """
    v5 — the FIRST attempt uses the exact token passed (the bot that
    received the command, which is definitely a member of the channel).
    Only on 401/403 do we rotate. This is what fixes multi-bot silence:
    the reply was going out from a token that wasn't in the GC.
    Also fast_path=True so the reply doesn't queue behind 700 workers.
    """
    if not token: return None
    r = _send_msg_once(c_id, text, reply_to, token, fast=True)
    if r is not None and r.status_code in (401, 403):
        rotated = get_live_token(None)
        if rotated and rotated != token:
            r = _send_msg_once(c_id, text, reply_to, rotated, fast=True)
    if r is not None and r.status_code in (200, 201):
        is_status = any(k in text for k in ["✅", "❌", "⚠️", "started", "stopped", "Usage:", "enabled", "disabled", "Unknown command", "cleared", "Status:"])
        if getattr(_ctx, 'auto_del', False) and is_status:
            try:
                mid = r.json().get("id")
                if mid:
                    threading.Thread(target=_delete_msg_later, args=(c_id, mid, token), daemon=True).start()
            except: pass
    return r

def _direct_send(chan, text, tok):
    r = _fire_request(
        "POST",
        f"https://discord.com/api/v9/channels/{chan}/messages",
        tok,
        fast_path=True,
        headers={"Authorization": tok, "Content-Type": "application/json"},
        json={"content": text},
    )
    if r is not None and r.status_code in (200, 201):
        try: return r.json().get("id")
        except: return None
    return None

def _direct_edit(chan, mid, text, tok):
    r = _fire_request(
        "PATCH",
        f"https://discord.com/api/v9/channels/{chan}/messages/{mid}",
        tok,
        fast_path=True,
        headers={"Authorization": tok, "Content-Type": "application/json"},
        json={"content": text},
    )
    return r is not None and r.status_code in (200, 201)

def _change_gc_name_once(g_id, name, token):
    return _fire_request(
        "PATCH",
        f"https://discord.com/api/v9/channels/{g_id}",
        token,
        headers={"Authorization": token, "Content-Type": "application/json"},
        json={"name": name},
    )

def change_gc_name(g_id, name, token=None):
    if not token: return None
    working = get_live_token(token) or token
    r = _change_gc_name_once(g_id, name, working)
    if r is not None and r.status_code in (401, 403):
        rotated = get_live_token(working)
        if rotated and rotated != working:
            r = _change_gc_name_once(g_id, name, rotated)
    return r

# ══════════════════════════════════════════════════════════════════
#   WORKER PATHS
# ══════════════════════════════════════════════════════════════════

def _send_msg_quick(c_id, text, reply_to, token):
    payload = {"content": text}
    if reply_to is None:
        try:
            _r_mid = getattr(_ctx, 'mid', None)
            if _r_mid:
                payload["message_reference"] = {"channel_id": str(c_id), "message_id": str(_r_mid), "fail_if_not_exists": False}
        except: pass
    if reply_to:
        payload["message_reference"] = {"channel_id": str(c_id), "message_id": str(reply_to)}
    return _fire_request(
        "POST",
        f"https://discord.com/api/v9/channels/{c_id}/messages",
        token,
        headers={"Authorization": token, "Content-Type": "application/json"},
        json=payload,
    )

def _rename_quick(g_id, name, token):
    return _fire_request(
        "PATCH",
        f"https://discord.com/api/v9/channels/{g_id}",
        token,
        headers={"Authorization": token, "Content-Type": "application/json"},
        json={"name": name},
    )

def worker_send(c_id, text, token, reply_to=None):
    cur = token
    attempts = 0
    while attempts < WORKER_MAX_TRIES:
        attempts += 1
        if not cur:
            break
        r = _send_msg_quick(c_id, text, reply_to, cur)
        if r is None:
            nxt = get_live_token(cur)
            if nxt == cur:
                time.sleep(0.004)
            cur = nxt
            continue
        sc = r.status_code
        if sc in (200, 201):
            return r
        if sc == 429:
            if r.headers.get("X-RateLimit-Global", "").lower() == "true":
                nxt = get_live_token(cur)
                cur = nxt if nxt else cur
            continue
        if sc in (401, 403):
            TOKEN_403_COUNT[cur] = TOKEN_403_COUNT.get(cur, 0) + 1
            if TOKEN_403_COUNT[cur] >= 5:
                DEAD_TOKENS.add(cur)
            nxt = get_live_token(cur)
            cur = nxt if nxt else cur
            continue
        return r
    return None

def worker_rename(g_id, name, token):
    cur = token
    attempts = 0
    while attempts < WORKER_MAX_TRIES:
        attempts += 1
        if not cur:
            break
        r = _rename_quick(g_id, name, cur)
        if r is None:
            nxt = get_live_token(cur)
            if nxt == cur:
                time.sleep(0.004)
            cur = nxt
            continue
        sc = r.status_code
        if sc in (200, 201):
            return r
        if sc == 429:
            if r.headers.get("X-RateLimit-Global", "").lower() == "true":
                nxt = get_live_token(cur)
                cur = nxt if nxt else cur
            continue
        if sc in (401, 403):
            TOKEN_403_COUNT[cur] = TOKEN_403_COUNT.get(cur, 0) + 1
            if TOKEN_403_COUNT[cur] >= 5:
                DEAD_TOKENS.add(cur)
            nxt = get_live_token(cur)
            cur = nxt if nxt else cur
            continue
        return r
    return None

def add_reaction(c_id, m_id, emoji, token=None):
    if not token: return
    working = get_live_token(token) or token
    try:
        _fire_request(
            "PUT",
            f"https://discord.com/api/v9/channels/{c_id}/messages/{m_id}/reactions/{requests.utils.quote(emoji)}/@me",
            working,
            headers={"Authorization": working},
        )
    except: pass

def verify_owner_id(token):
    try:
        r = requests.get("https://discord.com/api/v9/users/@me", headers={"Authorization": token}, timeout=10)
        if r.status_code == 200:
            d = r.json(); return d.get('id'), d.get('username')
    except: pass
    return None, None

def get_user_info(user_id, token):
    try:
        r = requests.get(f"https://discord.com/api/v9/users/{user_id}", headers={"Authorization": token}, timeout=10)
        if r.status_code == 200: return r.json().get('username')
    except: pass
    return None

def extract_user_id_from_mention(mention):
    if mention.startswith('<@') and mention.endswith('>'):
        mention = mention[2:-1]
        if mention.startswith('!'): mention = mention[1:]
    elif mention.startswith('@'): mention = mention[1:]
    m = re.search(r'\d+', mention)
    return m.group() if m else None

def extract_target_info(mention, token):
    uid = extract_user_id_from_mention(mention)
    if uid:
        u = get_user_info(uid, token)
        return u if u else f"<@{uid}>"
    return mention

# ══════════════════════════════════════════════════════════════════
#   FRIEND REQUEST HELPERS
# ══════════════════════════════════════════════════════════════════

def send_friend_req(uid, token, uname=None, disc=None):
    """Friend request. Uses provided uname/disc if available (skips 403 lookup)."""
    uid = str(uid).strip()

    # If no username → do lookup (with extended headers)
    if not uname:
        alt_hdr = {
            "Authorization": token,
            "User-Agent": _CLIENT_UA,
            "Accept": "*/*",
            "Accept-Language": "en-US,en;q=0.9",
            "X-Discord-Locale": "en-US",
            "X-Discord-Timezone": "Asia/Kolkata",
        }
        r = _fire_request("GET", f"https://discord.com/api/v9/users/{uid}", token,
                          headers=alt_hdr)
        if r is None:
            return False, "network error"
        if r.status_code == 404:
            return False, "user not found"
        if r.status_code == 403:
            return False, "lookup 403 · provide @mention instead"
        if r.status_code != 200:
            return False, f"lookup HTTP {r.status_code}"
        try:
            u = r.json()
        except Exception:
            return False, "bad json"
        uname = (u.get("username") or "").strip()
        disc = str(u.get("discriminator") or "0").strip()

    if not uname:
        return False, "no username available"

    disc = str(disc or "0").strip()

    # Build payload variants
    payloads = []
    if disc == "0":
        payloads.append({"username": uname})
        payloads.append({"username": uname, "discriminator": "0"})
        payloads.append({"discord_tag": uname})
    else:
        payloads.append({"username": uname, "discriminator": disc})
        payloads.append({"discord_tag": f"{uname}#{disc}"})

    special_headers = {
        "Authorization": token,
        "Content-Type": "application/json",
        "User-Agent": _CLIENT_UA,
        "X-Super-Properties": _X_SUPER_PROPS,
        "X-Discord-Locale": "en-US",
        "X-Discord-Timezone": "Asia/Kolkata",
        "Origin": "https://discord.com",
        "Referer": "https://discord.com/channels/@me",
    }

    last_err = "all formats rejected"
    for pl in payloads:
        r2 = _fire_request(
            "POST",
            "https://discord.com/api/v9/users/@me/relationships",
            token,
            headers=special_headers,
            json=pl,
        )
        if r2 is None:
            last_err = "net err on POST"
            continue
        if r2.status_code in (200, 204):
            return True, "sent"
        if r2.status_code == 400:
            try:
                msg = str(r2.json().get("message", "")).lower()
                if "already" in msg:
                    return True, "already friend"
                if "pending" in msg or "outgoing" in msg:
                    return True, "already pending"
                if "blocked" in msg:
                    return False, "user blocked you"
            except Exception:
                pass
        if r2.status_code == 429:
            try:
                ra = float(r2.json().get("retry_after", 1.0))
            except Exception:
                ra = 1.0
            last_err = f"rate limited (wait {int(ra)}s)"
            time.sleep(min(ra, 5.0) + 0.3)
            continue
        if r2.status_code == 403:
            try:
                body = r2.json()
                msg = str(body.get("message", "forbidden"))[:80]
            except Exception:
                msg = "forbidden"
            last_err = f"403 · {msg}"
            continue
        try:
            body = r2.json()
            msg = body.get("message") or f"HTTP {r2.status_code}"
            last_err = str(msg)[:120]
        except Exception:
            last_err = f"HTTP {r2.status_code}"
    return False, last_err





def accept_friend_request(uid, token):
    r = None
    for body in ({}, {"confirm_stranger_request": True}):
        r = _fire_request(
            "PUT", f"https://discord.com/api/v9/users/@me/relationships/{uid}",
            token,
            headers={"Authorization": token, "Content-Type": "application/json"},
            json=body,
        )
        if r is None:
            continue
        if r.status_code in (200, 204):
            return True, "accepted"
        if r.status_code == 404:
            return False, "no pending request"
    if r is None:
        return False, "net err"
    try:
        b = r.json()
        return False, str(b.get("message") or f"HTTP {r.status_code}")[:80]
    except Exception:
        return False, f"HTTP {r.status_code}"

def fetch_pending_friend_requests(token):
    r = _fire_request(
        "GET", "https://discord.com/api/v9/users/@me/relationships",
        token, headers={"Authorization": token},
    )
    if r is None or r.status_code != 200: return []
    try: data = r.json()
    except Exception: return []
    return [u for u in data if isinstance(u, dict) and u.get("type") == 3]

def accept_all_friend_requests(token, parallel=ACCEPT_REQ_PARALLEL):
    pending = fetch_pending_friend_requests(token)
    if not pending: return 0, 0, 0
    okc = [0]; failc = [0]
    lock = threading.Lock()
    def _do_one(uid):
        ok, _ = accept_friend_request(uid, token)
        with lock:
            if ok: okc[0] += 1
            else: failc[0] += 1
    with ThreadPoolExecutor(max_workers=max(1, min(parallel, len(pending)))) as pool:
        for u in pending:
            uid = u.get("id")
            if uid: pool.submit(_do_one, uid)
    return len(pending), okc[0], failc[0]

def remove_friend(uid, token):
    r = _fire_request("DELETE", f"https://discord.com/api/v9/users/@me/relationships/{uid}",
                      token, headers={"Authorization": token})
    if r is None: return False, "net err"
    if r.status_code in (200, 204): return True, "unfriended"
    if r.status_code == 404: return False, "not a friend"
    return False, f"HTTP {r.status_code}"

def add_user_to_gc(cid, uid, token, retries=3):
    for i in range(retries):
        r = _fire_request("PUT", f"https://discord.com/api/v9/channels/{cid}/recipients/{uid}",
                          token, headers={"Authorization": token})
        if r is None: 
            time.sleep(2)
            continue
        if r.status_code in (200, 201, 204): return True, "ok"
        if r.status_code == 429:
            try:
                wait = float(r.json().get("retry_after", 2.0))
            except:
                wait = 2.0
            time.sleep(wait + 0.5)
            continue
        if r.status_code == 403:
            return False, "403 (Privacy/Blocked)"
        return False, f"HTTP {r.status_code}"
    return False, "Max retries"

def download_image(url):
    try:
        r = requests.get(url, stream=True, timeout=10)
        if r.status_code == 200:
            p = f"temp_{random.randint(1000,9999)}.jpg"
            with open(p, 'wb') as f:
                for c in r.iter_content(1024): f.write(c)
            return p
    except: pass
    return None

def send_file(c_id, file_path, token=None):
    if not token or not os.path.exists(file_path): return None
    working = get_live_token(token) or token
    try:
        with open(file_path, 'rb') as f:
            r = _fire_request(
                "POST",
                f"https://discord.com/api/v9/channels/{c_id}/messages",
                working,
                headers={"Authorization": working},
                files={"file": f},
            )
        return r
    except: return None

def join_server(invite_code, token):
    try:
        return requests.post(f"https://discord.com/api/v9/invites/{invite_code}", headers={"Authorization": token}).status_code == 200
    except: return False

def fetch_last_image(channel_id, token):
    try:
        r = requests.get(f"https://discord.com/api/v9/channels/{channel_id}/messages?limit=10", headers={"Authorization": token}, timeout=8)
        if r.status_code == 200:
            for m in r.json():
                for a in m.get("attachments", []):
                    if a.get("content_type", "").startswith("image/"): return a.get("url")
    except: pass
    return None

def fetch_messages(channel_id, token, limit=10):
    try:
        r = requests.get(f"https://discord.com/api/v9/channels/{channel_id}/messages?limit={limit}", headers={"Authorization": token}, timeout=8)
        if r.status_code == 200: return r.json()
    except: pass
    return []

def get_stop_event(feature, channel_id, token):
    key = f"{channel_id}_{token}"
    if feature not in STOP_EVENTS: STOP_EVENTS[feature] = {}
    if key not in STOP_EVENTS[feature]: STOP_EVENTS[feature][key] = threading.Event()
    return STOP_EVENTS[feature][key]

def set_active(feature, channel_id, token, active):
    key = f"{channel_id}_{token}"
    d = globals().get(f"ACTIVE_{feature.upper()}")
    if d is None: return
    if active: d[key] = True
    else:
        if key in d: del d[key]
        get_stop_event(feature, channel_id, token).set()

# ========== RENAME WORKERS ==========
def generic_rename_worker(g_id, name_generator, token, feature, target_name="TARGET"):
    ev = get_stop_event(feature, g_id, token); ev.clear()
    counter = 0
    while not ev.is_set():
        if not rename_channel_budget_ok(g_id):
            time.sleep(random.uniform(RENAME_FAIL_SLEEP_MIN, RENAME_FAIL_SLEEP_MAX))
            continue
        try:
            name = name_generator()
            if len(name) > 100: name = name[:97] + "..."
            r = worker_rename(g_id, name, token)
            
            if r is not None:
                counter += 1
                if counter % 3 == 0:
                    worker_send(g_id, f"# {target_name} YOU CAN'T ``WIN`` AGAINST ME", token)

            if r is None:
                time.sleep(random.uniform(0.02, 0.06))
            else:
                time.sleep(LOOP_MIN_INTERVAL)
        except Exception:
            time.sleep(0.01)

def new_nc_worker(g_id, target_name, token):
    ev = get_stop_event("nc", g_id, token); ev.clear()
    counter = 0
    while not ev.is_set():
        if not rename_channel_budget_ok(g_id):
            time.sleep(random.uniform(RENAME_FAIL_SLEEP_MIN, RENAME_FAIL_SLEEP_MAX))
            continue
        try:
            moon = random.choice(["🌕","🌖","🌗","🌘","🌑","🌒","🌓","🌔"])
            line1 = target_name + " > ᴄʜɪɴᴀʀ 🤢"
            line2 = "﷽" * 65 + " - " + moon
            pattern = line1 + chr(10) + line2
            
            name = pad_to_length(pattern, 100)
            r = worker_rename(g_id, name, token)
            
            if r is not None:
                counter += 1
                if counter % 3 == 0:
                    worker_send(g_id, "# " + target_name + " YOU CAN'T ``WIN`` AGAINST ME", token)

            if r is None: 
                time.sleep(random.uniform(0.02, 0.06))
            else: 
                time.sleep(LOOP_MIN_INTERVAL)
        except Exception: 
            time.sleep(0.01)

def nc_worker(g_id, target_name, token):
    def gen(): return add_wing_emoji(pad_to_length(random.choice(NC_LIST).replace("𝐇𝐀𝐓𝐄𝐑𝐒", target_name), 100))
    generic_rename_worker(g_id, gen, token, "nc", target_name)


def custom_nc_worker(g_id, custom_text, token):
    def gen(): return add_wing_emoji(pad_to_length(custom_text, 100))
    generic_rename_worker(g_id, gen, token, "customnc", target_name=custom_text)

def stylenc_worker(g_id, custom_text, token):
    def gen(): return add_wing_emoji(generate_stylenc_pattern(custom_text))
    generic_rename_worker(g_id, gen, token, "stylenc", target_name=custom_text)

def stylenc2_worker(g_id, custom_text, token):
    def gen(): return add_wing_emoji(generate_stylenc2_pattern(custom_text))
    generic_rename_worker(g_id, gen, token, "stylenc2", target_name=custom_text)

def timenc_worker(g_id, target_text, token):
    def gen():
        ct = datetime.now().strftime("%H:%M:%S")
        ce = random.choice(["🕐","🕑","🕒","🕓","🕔","🕕","🕖","🕗","🕘","🕙","🕚","🕛"])
        return add_wing_emoji(pad_to_length(f"{target_text}  𝐓ᴇʀɪ 𝐂ᴜᴅꫝɪ 𝐊ᴀ 𝐓ɪᴍᴇ ➜  {ct} {ce}", 100))
    generic_rename_worker(g_id, gen, token, "timenc", target_name=target_text)

def gcnc_worker(g_id, custom_text, token):
    def gen():
        g = to_bold_math(random.choice(GCNC_WORDS))
        bt = to_bold_math(custom_text)
        m = ''.join(random.choice(FULL_MOON) for _ in range(random.randint(3,6)))
        return add_wing_emoji(pad_to_length(f"{bt} <---- {g} {m}", 100))
    generic_rename_worker(g_id, gen, token, "gcnc", target_name=custom_text)

def ncglitch_worker(g_id, custom_text, token):
    def gen():
        g = apply_glitch(custom_text)
        s = random.randint(0, 20)
        cp = CUNEIFORM_BLOCK[s:s+random.randint(10, 30)]
        return add_wing_emoji(pad_to_length(f"{g} {cp} {random.choice(['💀','🌀','🔥','⚡'])}", 100))
    generic_rename_worker(g_id, gen, token, "ncglitch", target_name=custom_text)

def racenc_worker(g_id, custom_text, token):
    counter = 0
    def gen():
        nonlocal counter
        counter += 1
        e = random.choice(["🇮🇹", "🇦🇪", "🇮🇳", "🇦🇱", "🏴‍☠️", "🇧🇱"])
        return add_wing_emoji(pad_to_length(f"▀▄▀▄▀▄ {custom_text}  𝐂ᴜᴅᴀɪ 𝐊ʜᴀ 𝐊ᴇ 𝐊ᴇsᴀ 𝐋ɢʀᴀ 𝐆ᴜLaᴍ ▄▀▄▀▄▀ #{counter} {e}", 100))
    generic_rename_worker(g_id, gen, token, "racenc", target_name=custom_text)

def randomrename_worker(g_id, token):
    def gen(): return add_wing_emoji(to_bold_math(''.join(random.choice('abcdefghijklmnopqrstuvwxyz') for _ in range(random.randint(5,20)))))
    generic_rename_worker(g_id, gen, token, "randomrename", target_name="TARGET")

def reverserename_worker(g_id, text, token):
    counter = 0
    def gen():
        nonlocal counter
        counter += 1
        return add_wing_emoji(to_bold_math(text[::-1][:70] + f" #{counter} {random.choice(['☠️','💀','🌀','✨'])}")[:100])
    generic_rename_worker(g_id, gen, token, "reverserename", target_name=text)

def fliprename_worker(g_id, text, token):
    counter = 0
    def gen():
        nonlocal counter
        counter += 1
        f = ''.join('‾' if c.islower() else '_' for c in text)
        return add_wing_emoji(to_bold_math(f[:70] + f" #{counter} {random.choice(['⬆️','⬇️','🔄'])}")[:100])
    generic_rename_worker(g_id, gen, token, "fliprename", target_name=text)

def cursedrename_worker(g_id, text, token):
    counter = 0
    def gen():
        nonlocal counter
        counter += 1
        return add_wing_emoji(to_bold_math(zalgoify(text)[:70] + f" #{counter} {random.choice(['👹','👿','💀','☠️'])}")[:100])
    generic_rename_worker(g_id, gen, token, "cursedrename", target_name=text)

def spamrename_worker(g_id, token):
    counter = 0
    def gen():
        nonlocal counter
        counter += 1
        return add_wing_emoji(to_bold_math(f"🔥 RENAMED {counter} {random.choice(['⚡','💥','🌟'])}")[:100])
    generic_rename_worker(g_id, gen, token, "spamrename", target_name="TARGET")

def newsnc_worker(g_id, target_name, token):
    def gen(): return add_wing_emoji(generate_newsnc_name(target_name))
    generic_rename_worker(g_id, gen, token, "newsnc", target_name=target_name)

def supernc_worker(g_id, target_name, token):
    counter = 0
    def gen():
        nonlocal counter
        counter += 1
        e = random.choice(["🎲", "🎴", "☁️", "🌟", "⚡", "🔥"])
        b = f"{target_name} 𝙈𝘼𝘿𝘼𝙍𝘾𝙃⭕𝘿 𝘾𝙐𝘿𝙆𝙀 𝘽𝙃𝘼𝙂𝙉𝘼 𝙈𝘼𝙏 {SUPERNC_SYMBOLS} #{counter} {e}"
        return b[:97] + "..." if len(b) > 100 else b
    generic_rename_worker(g_id, gen, token, "supernc", target_name=target_name)

def weathernc_worker(g_id, target_name, token):
    def gen(): return add_wing_emoji(generate_weathernc_name(target_name))
    generic_rename_worker(g_id, gen, token, "weathernc", target_name=target_name)

def zodiacnc_worker(g_id, target_name, token):
    def gen(): return add_wing_emoji(generate_zodiacnc_name(target_name))
    generic_rename_worker(g_id, gen, token, "zodiacnc", target_name=target_name)

def moodnc_worker(g_id, target_name, token):
    def gen(): return add_wing_emoji(generate_moodnc_name(target_name))
    generic_rename_worker(g_id, gen, token, "moodnc", target_name=target_name)

def breakingnc_worker(g_id, target_name, token):
    def gen(): return pad_to_length(f"🚨 BREAKING : {to_small_caps(target_name)} {to_small_caps(random.choice(BREAKING_ABUSES))} 💔 🚨", 100)
    generic_rename_worker(g_id, gen, token, "breakingnc", target_name=target_name)

def wordnc_worker(g_id, target_name, token):
    def gen(): return pad_to_length(f"{to_bold_math(target_name)} TMKC MAI ⤷ ゛{to_bold_math(random.choice(WORDNC_WORDS))} ⌞ {random.choice(WING_EMOJIS)} ⌝", 100)
    generic_rename_worker(g_id, gen, token, "wordnc", target_name=target_name)

def cvrnc_worker(g_id, target_name, token):
    ev = get_stop_event("spamnc", g_id, token); ev.clear()
    aw = ["GULAM", "TATTE", "BHOSDI", "LAND", "GAANDU", "CHUTIYA", "HARAMI", "KAMINE", "RANDI", "BHENCHOD", "MADARCHOD", "LAVDA", "CHAKKA"]
    we = ["🤢", "💩", "👎", "🤮", "😈", "👿", "☠️", "💀", "🔥", "⚡"]
    ee = ["📡", "💥", "🔥", "⚡", "🌟", "✨", "💫", "🌪", "🌈", "🌀"]
    bp = "𒐫𒐫𒐫{heart}𒐫𒐫𒐫{heart}𒐫𒐫𒐫{heart}𒐫𒐫𒐫{heart}𒐫𒐫𒐫{heart}𒐫𒐫𒐫{heart}𒐫𒐫𒐫{heart}𒐫𒐫𒐫{heart}𒐫𒐫𒐫{heart}𒐫𒐫𒐫{heart}𒐫𒐫𒐫{heart}𒐫𒐫𒐫{heart}𒐫𒐫𒐫{heart}𒐫𒐫𒐫{heart}𒐫𒐫𒐫{heart}𒐫𒐫𒐫{heart}𒐫𒐫𒐫{heart}𒐫𒐫𒐫{heart}𒐫𒐫𒐫{heart}𒐫𒐫-{end_emoji}"
    counter = 0
    while not ev.is_set():
        if not rename_channel_budget_ok(g_id):
            time.sleep(random.uniform(RENAME_FAIL_SLEEP_MIN, RENAME_FAIL_SLEEP_MAX))
            continue
        try:
            w1 = random.choice(aw); w2 = random.choice(aw)
            p = bp.format(heart=random.choice(HEART_EMOJIS), end_emoji=random.choice(ee))
            n = f"{to_bold_math(target_name)} - {to_bold_math(w1)}{random.choice(we)}/{to_bold_math(w2)}- {p}"
            if len(n) > 100: n = n[:97] + "..."
            r = worker_rename(g_id, n, token)
            
            if r is not None:
                counter += 1
                if counter % 3 == 0:
                    worker_send(g_id, f"# {target_name} YOU CAN'T ``WIN`` AGAINST ME", token)
                    
            time.sleep(LOOP_MIN_INTERVAL if r is not None else random.uniform(0.02, 0.06))
        except Exception:
            time.sleep(0.01)

def allnc_worker(g_id, target_name, token):
    ev = get_stop_event("allnc", g_id, token); ev.clear()
    workers = [
        ("nc",           nc_worker,           (g_id, target_name, token)),
        ("customnc",     custom_nc_worker,    (g_id, target_name, token)),
        ("stylenc",      stylenc_worker,      (g_id, target_name, token)),
        ("stylenc2",     stylenc2_worker,     (g_id, target_name, token)),
        ("timenc",       timenc_worker,       (g_id, target_name, token)),
        ("gcnc",         gcnc_worker,         (g_id, target_name, token)),
        ("ncglitch",     ncglitch_worker,     (g_id, target_name, token)),
        ("racenc",       racenc_worker,       (g_id, target_name, token)),
        ("randomrename", randomrename_worker, (g_id, token)),
        ("reverserename",reverserename_worker,(g_id, target_name, token)),
        ("fliprename",   fliprename_worker,   (g_id, target_name, token)),
        ("cursedrename", cursedrename_worker, (g_id, target_name, token)),
        ("spamrename",   spamrename_worker,   (g_id, token)),
        ("newsnc",       newsnc_worker,       (g_id, target_name, token)),
        ("supernc",      supernc_worker,      (g_id, target_name, token)),
        ("weathernc",    weathernc_worker,    (g_id, target_name, token)),
        ("zodiacnc",     zodiacnc_worker,     (g_id, target_name, token)),
        ("moodnc",       moodnc_worker,       (g_id, target_name, token)),
        ("breakingnc",   breakingnc_worker,   (g_id, target_name, token)),
        ("wordnc",       wordnc_worker,       (g_id, target_name, token)),
        ("spamnc",       cvrnc_worker,        (g_id, target_name, token)),
        ("freezenc",     freezenc_worker,     (g_id, target_name, token)),
    ]
    for feat, w, a in workers:
        try:
            sub = get_stop_event(feat, g_id, token); sub.set(); sub.clear()
            set_active(feat, g_id, token, True)
            threading.Thread(target=w, args=a, daemon=True).start()
        except Exception:
            pass
        time.sleep(0.03)
    # supervisor — jab allnc stop ho, saare sub-features bhi stop
    while not ev.is_set():
        time.sleep(0.4)
    for feat, _, _ in workers:
        try:
            get_stop_event(feat, g_id, token).set()
            set_active(feat, g_id, token, False)
        except Exception:
            pass

def freezenc_worker(g_id, target_name, token):
    def gen(): return add_wing_emoji(pad_to_length(f"{target_name} - {random.choice(FREEZENC_ABUSES)} {random.choice(HEART_EMOJIS)} {FREEZE_BLOCK}", 100))
    generic_rename_worker(g_id, gen, token, "freezenc", target_name=target_name)

def fckrnc_worker(g_id, target_name, token):
    ev = get_stop_event("fckrnc", g_id, token); ev.clear()
    counter = 0
    while not ev.is_set():
        if not rename_channel_budget_ok(g_id):
            time.sleep(random.uniform(RENAME_FAIL_SLEEP_MIN, RENAME_FAIL_SLEEP_MAX))
            continue
        try:
            e = random.choice(HEART_EMOJIS)
            n = FCKRNC_TEMPLATE.format(target=target_name, emoji=e)
            if len(n) > 100: n = n[:97] + "..."
            r = worker_rename(g_id, n, token)
            
            if r is not None:
                counter += 1
                if counter % 3 == 0:
                    worker_send(g_id, f"# {target_name} YOU CAN'T ``WIN`` AGAINST ME", token)
                    
            time.sleep(LOOP_MIN_INTERVAL if r is not None else random.uniform(0.02, 0.06))
        except Exception:
            time.sleep(0.01)

def littlenc_worker(g_id, target_name, token):
    ev = get_stop_event("littlenc", g_id, token); ev.clear()
    counter = 0
    while not ev.is_set():
        if not rename_channel_budget_ok(g_id):
            time.sleep(random.uniform(RENAME_FAIL_SLEEP_MIN, RENAME_FAIL_SLEEP_MAX))
            continue
        try:
            n = f"{target_name} - {random.choice(LITTLENC_ABUSES)} {'𒀱' * 40} {random.choice(FACE_EMOJIS)}"
            if len(n) > 100: n = n[:97] + "..."
            r = worker_rename(g_id, n, token)
            
            if r is not None:
                counter += 1
                if counter % 3 == 0:
                    worker_send(g_id, f"# {target_name} YOU CAN'T ``WIN`` AGAINST ME", token)
                    
            time.sleep(LOOP_MIN_INTERVAL if r is not None else random.uniform(0.02, 0.06))
        except Exception:
            time.sleep(0.01)

def extraspam_worker(c_id, target_name, token):
    ev = get_stop_event("extraspam", c_id, token); ev.clear()
    all_lines = ["{target} 𝐂ʜᴀʟ 𝐁ᴇ 𝐆ᴜʟᴀᴍ 𝐊ᴇ 𝐋ᴀᴅᴋᴇ 𝐓ᴜ 𝐁ᴀɴᴇɢᴀ 𝐅ʏᴛᴇʀ 🤮🤣"] + EXTRASPAM_WORDS
    while not ev.is_set():
        try:
            line = random.choice(all_lines).replace("{target}", target_name)
            msg = f"{target_name} {line}"
            full = ""
            while len(full) < 1900: full += msg + "\n"
            r = worker_send(c_id, full[:2000], token)
            time.sleep(LOOP_MIN_INTERVAL if r is not None else random.uniform(0.01, 0.04))
        except Exception:
            time.sleep(0.01)

def utspam_worker(c_id, target_name, token):
    ev = get_stop_event("utspam", c_id, token); ev.clear()
    while not ev.is_set():
        try:
            b = UTSPAM_TEMPLATE.format(target=target_name)
            lines = ['# ' + p.strip() for p in b.split('『') if p.strip()]
            r = worker_send(c_id, '\n'.join(lines)[:2000], token)
            time.sleep(LOOP_MIN_INTERVAL if r is not None else random.uniform(0.01, 0.04))
        except Exception:
            time.sleep(0.01)

def fuga_worker(c_id, target_name, token):
    ev = get_stop_event("fuga", c_id, token); ev.clear()
    while not ev.is_set():
        try:
            r = worker_send(c_id, f"🔥 {random.choice(FUGA_WORDS).format(target=target_name)} 🔥", token)
        except Exception:
            pass
        time.sleep(1.5)

def spam_worker(c_id, target_name, token):
    ev = get_stop_event("spam", c_id, token); ev.clear()
    while not ev.is_set():
        try:
            moon = random.choice(FULL_MOON)
            top = "# ▀▀▀▀▀▀▀▀▀▀▀▀▀▀▀▀▀▀▀▀▀▀▀▀▀▀▀▀▀▀▀▀▀▀▀▀▀▀▀▀"
            line = f"# 𓆩{moon}𓆪 {target_name} 𝐀ʙᴇ 𝐓ᴇʀɪ 𝐌ᴀ 𝐊ɪ 𝐆ᴜʟꫝʙɪ 𝐂ʜᴜᴛ 𝐏ᴇ 𝐋ᴀɴᴅ 𝐌ᴀʀᴜ 𝐑ɴᴅʏᴋᴇ 𓆩{moon}𓆪"
            sep = "────────────────────────────────────────────────────"
            bottom = "# ▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄"
            parts = [top]
            for i in range(4):
                parts.append(line)
                if i < 3: parts.append(sep)
            parts.append(bottom)
            r = worker_send(c_id, "\n".join(parts)[:2000], token)
            time.sleep(LOOP_MIN_INTERVAL if r is not None else random.uniform(0.01, 0.04))
        except Exception:
            time.sleep(0.01)

def ZANEspam_worker(c_id, target_name, scope_id, token):
    ev = get_stop_event("zanespam", scope_id, token); ev.clear()
    while not ev.is_set():
        try:
            e = random.choice(FACE_EMOJIS)
            msg = f"""# ╭─────────────────
# {target_name} 𓆩⃟𝙏𝙀𝙍𝙀 𝘼𝙈𝙈𝘼 𝘾𝙃⭕𝘿𝙆𝙀 𝙏𝘼𝙏𝙏𝙄 𝙉𝙄𝙆𝘼𝘼𝙇𝙐  ⋆.𐙚 ̊. {e}⃤
# ╰─────────────────
# ♱
# ╭─────────────────
# {target_name} 𓆩⃟𝙏𝙀𝙍𝙀 𝘼𝙈𝙈𝘼 𝘾𝙃⭕𝘿𝙆𝙀 𝙏𝘼𝙏𝙏𝙄 𝙉𝙄𝙆𝘼𝘼𝙇𝙐  ⋆.𐙚 ̊. {e}⃤
# ╰─────────────────
# ♱
# ╭─────────────────
# {target_name} 𓆩⃟𝙏𝙀𝙍𝙀 𝘼𝙈𝙈𝘼 𝘾𝙃⭕𝘿𝙆𝙀 𝙏𝘼𝙏𝙏𝙄 𝙉𝙄𝙆𝘼𝘼𝙇𝙐  ⋆.𐙚 ̊. {e}⃤
# ╰─────────────────
# ♱
# ╭─────────────────
# {target_name} 𓆩⃟𝙏𝙀𝙍𝙀 𝘼𝙈𝙈𝘼 𝘾𝙃⭕𝘿𝙆𝙀 𝙏𝘼𝙏𝙏𝙄 𝙉𝙄𝙆𝘼𝘼𝙇𝙐  ⋆.𐙚 ̊. {e}⃤
# ╰─────────────────
# ♱
# ╭─────────────────
# {target_name} 𓆩⃟𝙏𝙀𝙍𝙀 𝘼𝙈𝙈𝘼 𝘾𝙃⭕𝘿𝙆𝙀 𝙏𝘼𝙏𝙏𝙄 𝙉𝙄𝙆𝘼𝘼𝙇𝙐  ⋆.𐙚 ̊. {e}⃤
# ╰─────────────────
# ♱
# ╭─────────────────
# {target_name} 𓆩⃟𝙏𝙀𝙍𝙀 𝘼𝙈𝙈𝘼 𝘾𝙃⭕𝘿𝙆𝙀 𝙏𝘼𝙏𝙏𝙄 𝙉𝙄𝙆𝘼𝘼𝙇𝙐  ⋆.𐙚 ̊. {e}⃤
# ╰─────────────────"""
            r = worker_send(c_id, msg[:2000], token)
            time.sleep(LOOP_MIN_INTERVAL if r is not None else random.uniform(0.01, 0.04))
        except Exception:
            time.sleep(0.01)

def spam2_worker(c_id, target_name, token):
    ev = get_stop_event("spam2", c_id, token); ev.clear()
    while not ev.is_set():
        try:
            r = worker_send(c_id, generate_spam2_message(target_name), token)
            time.sleep(LOOP_MIN_INTERVAL if r is not None else random.uniform(0.01, 0.04))
        except Exception:
            time.sleep(0.01)

def heartspam_worker(c_id, target_name, token):
    ev = get_stop_event("heartspam", c_id, token); ev.clear()
    while not ev.is_set():
        try:
            r = worker_send(c_id, generate_heartspam_message(target_name), token)
            time.sleep(LOOP_MIN_INTERVAL if r is not None else random.uniform(0.01, 0.04))
        except Exception:
            time.sleep(0.01)

def bigspam_worker(c_id, target_name, token):
    ev = get_stop_event("bigspam", c_id, token); ev.clear()
    while not ev.is_set():
        try:
            r = worker_send(c_id, generate_bigspam_message(target_name), token)
            time.sleep(LOOP_MIN_INTERVAL if r is not None else random.uniform(0.01, 0.04))
        except Exception:
            time.sleep(0.01)

def custom_spam_worker(c_id, text, token):
    ev = get_stop_event("customspam", c_id, token); ev.clear()
    while not ev.is_set():
        try:
            r = worker_send(c_id, text[:2000], token)
            time.sleep(LOOP_MIN_INTERVAL if r is not None else random.uniform(0.01, 0.04))
        except Exception:
            time.sleep(0.01)

def pic_spam_worker(c_id, caption, image_url, token):
    ev = get_stop_event("picspam", c_id, token); ev.clear()
    if not image_url: return
    fp = download_image(image_url)
    if not fp: return
    while not ev.is_set():
        try:
            send_file(c_id, fp, token)
            if caption: worker_send(c_id, caption, token)
        except Exception:
            pass
        time.sleep(0.05)

def longspam_worker(c_id, text, token):
    ev = get_stop_event("longspam", c_id, token); ev.clear()
    sm = ["😊","😄","😁","😆","😂","🤣","🙂","😉","😋","😜","🤪","🥳","😎","🤗","😇","😍","🥰","😘"]
    while not ev.is_set():
        try:
            we = f"{LEFT_WING}{random.choice(sm)}{RIGHT_WING}"
            lines = []; total = 0
            while total < 1900:
                l = f"# {text} {we}"; lines.append(l); total += len(l) + 1
            r = worker_send(c_id, "\n".join(lines), token)
            time.sleep(LOOP_MIN_INTERVAL if r is not None else random.uniform(0.01, 0.04))
        except Exception:
            time.sleep(0.01)

def longspam2_worker(c_id, target, token):
    ev = get_stop_event("longspam2", c_id, token); ev.clear()
    cw = [to_bold_math(w) for w in CURSE_WORDS]
    while not ev.is_set():
        try:
            lines = []; total = 0
            while total < 1900:
                l = LONGSPAM2_TEMPLATE.format(target=target, cursed=random.choice(cw))
                lines.append(l); total += len(l) + 1
            r = worker_send(c_id, "\n".join(lines)[:2000], token)
            time.sleep(LOOP_MIN_INTERVAL if r is not None else random.uniform(0.01, 0.04))
        except Exception:
            time.sleep(0.01)

def longspam3_worker(c_id, target, token):
    ev = get_stop_event("longspam3", c_id, token); ev.clear()
    while not ev.is_set():
        try:
            lines = []; total = 0
            while total < 1900:
                l = LONGSPAM3_TEMPLATE.format(target=target); lines.append(l); total += len(l) + 1
            r = worker_send(c_id, "\n".join(lines)[:2000], token)
            time.sleep(LOOP_MIN_INTERVAL if r is not None else random.uniform(0.01, 0.04))
        except Exception:
            time.sleep(0.01)

def fancyspam_worker(c_id, target, praise, pi, token):
    ev = get_stop_event("fancyspam", c_id, token); ev.clear()
    patterns = [
        [f"# 🛑 {target} 𝗧𝗘𝗥𝗜 𝗠𝗔𝗔 𝗞𝗔 𝗥𝗘𝗣𝗢𝗥𝗧 𝗖𝗔𝗥𝗗 🛑", f"🪽ི࿐ {praise}  𝖣𝖠𝖣𝖣𝖸 𝖮𝖭 𝖳𝖮𝖯 🪽ི࿐", f"{target} MOM CHUDAI PROGRESS:", "█▒▒▒▒▒▒▒▒▒ 10% (Starting...)", "██████████ 100% (DONE BY {praise}) ✅", "⚰️  ZANE SE CHUD GAYI TERI MAA BHANGI ⚰️"],
        [f"# ⬇️ {target} 𝗧𝗘𝗥𝗜 𝗠𝗔𝗔 𝗞𝗔 𝗗𝗔𝗧𝗔 𝗟𝗘𝗔𝗞𝗘𝗗 ⬇️", f"🪽ི࿐ 𝗥𝗘𝗫𝗜 𝗦𝗖𝗥𝗜𝗣𝗧 𝗗𝗘𝗦𝗧𝗥𝗢𝗬𝗘𝗗 𝗬𝗢𝗨 🪽ི࿐", "        📥 DOWNLOADING LEAKS...", "        ▲ 999.9 MB/s (ULTRA FAST)", "        ▼ 0.0 KB/s ({target} NETWORK CRASHED)", f"        [ 🗲 DESTROYER: {praise} SPAMMER ]", "❌ ZANE SE CHUD GAYI TERI MAA BHANGI ❌"],
        [f"# 𓊈??𓊉 {target} 𝗞𝗜 𝗠𝗔𝗔 𝗞𝗔 𝗦𝗜𝗚𝗡𝗔𝗟 𝗗𝗘𝗔𝗗 𓊈📶𓊉", f"👑 𝗥𝗘𝗫𝗜 𝗦𝗣𝗔𝗠𝗠𝗘𝗥 𝗫 {praise} 👑", "          ▃ ▅ ▇ █ 🛜 SIGNAL: CONNECTED", f"          ▂ ▃ ▄ ░ 🩸 {target} MOM: gettin' clapped", f"          [ STATUS: SERVER INTERCEPTED BY {praise} ]", "🩸 ZANE SE CHUDEGA BHANGI TERI MAA KO 🩸"],
        [f"# 𓏢 {target} 𝗧𝗘𝗥𝗜 𝗠𝗔𝗔 𝗞𝗜 𝗖𝗛𝗜𝗘𝗞𝗛 𝗢𝗡 𝗠𝗔𝗫 𓏢", f"🦅 {praise} 𝗢𝗪𝗡𝗦 𝗧𝗛𝗘 𝗦𝗘𝗥𝗩𝗘𝗥 🦅", "               █", "         █     █     █", "      █  █  █  █  █  █   🔊 VOLUME: 100%", "      █  █  █  █  █  █   💀 STATUS: FLATLINED", f"      [ SOUNDWAVE: {target} MOM CRYING FOR {praise} ]", "☠️ ZANE SE CHUD GAYI TERI MAA BHANGI ☠️"]
    ]
    msg = "\n".join(patterns[pi]).replace("{target}", target).replace("{praise}", praise)
    while not ev.is_set():
        try:
            worker_send(c_id, msg, token)
        except Exception:
            pass
        time.sleep(0.5)

def slide_worker(c_id, target_id, count, token):
    ev = get_stop_event("slide", c_id, token); ev.clear()
    se = ["👉","👆","👇","👈","⬆️","⬇️","➡️","⬅️"]
    c = 0
    while not ev.is_set() and c < count:
        try:
            s = " " * (c % 20)
            e = random.choice(se)
            g = zalgoify(f"<@{target_id}>")
            worker_send(c_id, f"{s}{e} {g} SLIDE! {s}", token)
        except Exception:
            pass
        c += 1

def cleanspam_worker(c_id, target_name, token):
    ev = get_stop_event("cleanspam", c_id, token); ev.clear()
    t = "# - ~~ ``` ({} {} ) 𝐒ʜᴜᴛ 𝐔ᴘ 𝐑ɴᴅʏᴋᴇ 𝐋ᴀᴅᴋᴇ 𝐂ᴠʀ 𝐊ʀ 𝐀ᴍᴀ 𝐁ʜᴀɢ 𝐆ʏɪ 𝐓ᴇʀɪ ({}) ``` ~~"
    while not ev.is_set():
        try:
            e = random.choice(CAT_EMOJIS)
            lines = [t.format(target_name, e, random.choice(CAT_EMOJIS)) for _ in range(6)]
            r = worker_send(c_id, "\n".join(lines), token)
            time.sleep(LOOP_MIN_INTERVAL if r is not None else random.uniform(0.01, 0.04))
        except Exception:
            time.sleep(0.01)

def pic_changer_worker(channel_id, guild_id, token):
    ev = get_stop_event("picchanger", channel_id, token); ev.clear()
    key = guild_id if guild_id else f"dm_{channel_id}"
    slots = IMAGE_SLOTS.get(key, [None]*10)
    idx = 0
    while not ev.is_set():
        try:
            url = None
            for _ in range(10):
                url = slots[idx % 10]; idx += 1
                if url: break
            if not url: break
            working = get_live_token(token) or token
            img = requests.get(url, timeout=5).content
            b64 = base64.b64encode(img).decode('utf-8')
            if guild_id:
                ep = f"https://discord.com/api/v9/guilds/{guild_id}"; pl = {"icon": f"data:image/png;base64,{b64}"}
            else:
                ep = f"https://discord.com/api/v9/channels/{channel_id}"; pl = {"icon": f"data:image/png;base64,{b64}"}
            r = _fire_request("PATCH", ep, working,
                              headers={"Authorization": working, "Content-Type": "application/json"},
                              json=pl)
        except Exception:
            pass
        time.sleep(PIC_CHANGE_DELAY)

def metrospam_worker(c_id, target_name, token):
    ev = get_stop_event("metrospam", c_id, token); ev.clear()
    while not ev.is_set():
        try:
            v = random.choice(VEHICLE_EMOJIS); l = random.choice(LODA_VARIANTS)
            l1 = f"# {target_name}      𝐓ᴇ𝐑ʏ मा 𝐊ᴀ {l} {v}⃤"
            l2 = "𒐫𒐫"
            parts = []
            for i in range(22):
                parts.append(l1)
                if i < 21: parts.append(l2)
            r = worker_send(c_id, "\n".join(parts)[:2000], token)
            time.sleep(LOOP_MIN_INTERVAL if r is not None else random.uniform(0.01, 0.04))
        except Exception:
            time.sleep(0.01)

def fckrspam_worker(c_id, custom_text, token):
    ev = get_stop_event("fckrspam", c_id, token); ev.clear()
    cnt = 0
    pi = random.randint(20, 35)
    while not ev.is_set():
        try:
            if cnt > 0 and cnt % pi == 0:
                time.sleep(random.uniform(0.3, 1.5))
                pi = random.randint(20, 35)
            abuse = random.choice(FCKRSPAM_ABUSES)
            e = "🩷"
            for color, em in COLOR_TO_EMOJI.items():
                if color in abuse: e = em; break
            line = f"{custom_text} - {abuse} {e}"
            msg = f"{line}{chr(10) * random.randint(30, 50)}{line}"
            r = worker_send(c_id, msg[:2000], token)
            time.sleep(LOOP_MIN_INTERVAL if r is not None else random.uniform(0.01, 0.04))
            cnt += 1
        except Exception:
            time.sleep(0.01)









# ══════════════════════════════════════════════════════════════════
#   IGSPAM WORKER  (exact pattern preserved)
# ══════════════════════════════════════════════════════════════════
IGSPAM_EMOJIS = [
    "😀","😃","😄","😁","😆","😅","😂","🤣","☺️","😊",
    "😇","🙂","🙃","😉","😌","😍","🥰","😘","😗","😙",
    "😚","😋","😛","😝","😜","🤪","🤨","🧐","🤓","😎",
    "🤩","🥳","😏","😒","😞","😔","😟","😕","🙁","☹️",
    "😣","😖","😫","😩","🥺","😢","😭","😤","😠","😡",
    "🤬","🤯","😳","🥵","🥶","😱","😨","😰","😥","😓",
    "🤗","🤔","🤭","🤫","🤥","😶","😐","😑","😬","🙄",
    "😯","😦","😧","😮","😲","🥱","😴","🤤","😪","😵",
    "🤐","🥴","🤢","🤮","🤧","😷","🤒","🤕","🤑","🤠"
]

IGSPAM_LINE = '𓆰{emoji}𓆪 {target} #𝐓ᴇʀɪ #𝐀ᴍᴍɪ #𝐂ʜᴏᴅɴᴇ #𝐓ᴇʀᴇ #𝐀ʙʙᴜ #𝐑ᴜᴅx #𝐀ʏᴇ #𝐇ᴀɪ 𓆰{emoji}𓆪'

def generate_igspam_message(target):
    lines = []
    for _ in range(4):
        e = random.choice(IGSPAM_EMOJIS)
        lines.append(IGSPAM_LINE.format(emoji=e, target=target))
    sep = "\n\n\n\n\n"
    return (lines[0] + sep + lines[1] + sep + lines[2] + sep + lines[3])[:2000]

def igspam_worker(c_id, target_name, token):
    ev = get_stop_event("igspam", c_id, token)
    ev.clear()
    while not ev.is_set():
        try:
            msg = generate_igspam_message(target_name)
            r = worker_send(c_id, msg, token)
            time.sleep(LOOP_MIN_INTERVAL if r is not None else random.uniform(0.01, 0.04))
        except Exception:
            time.sleep(0.01)

# ══════════════════════════════════════════════════════════════════
#   AUTO-ATTACK DISPATCHER
# ══════════════════════════════════════════════════════════════════
_AUTO_FEATURE_MAP = {}

# ========== LARGESPAM ==========
LARGESPAM_LINE = "[ {target} ]  \u275a\u2588\u2550\u2550\u1d40\u1d31\u1d3f\u1d35 \u1d39\u1d2c\u1d2c \u1d37\u1d31 \u1d9c\u1d34\u1d41\u1d40\u1d2c\u1d30\u1d30\u1d2c\u1d30 \u1d3e\u1d31 \u1d38\u1d2c\u1d2c\u1d40 \u1d34\u1d35 \u1d38\u1d2c\u1d2c\u1d40 \u1d39\u1d2c\u1d3f\u1d41\u1d3a\u1d33\u1d2c \u1d3f\u1d3a\u1d30\u02b8\u1d37\u1d31\u2550\u2550\u2588\u275a \u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550"
LARGESPAM_MOONS = ["\U0001f315","\U0001f316","\U0001f317","\U0001f311","\U0001f312","\U0001f313","\U0001f314","\U0001f318"]

def generate_largespam_message(target):
    moon = random.choice(LARGESPAM_MOONS)
    header = "# " + LARGESPAM_LINE.replace("{target}", target)
    sep = "\n" * 10
    body = (header + sep) * 10
    footer = f"#𝐑ᴜᴅx अब्बू 𝐒ᴘᴀᴍᴢ 𐔌{moon} ꒱\n                           ~ 𝐔ɴᴅᴇꜰᴇᴀᴛᴀʙʟᴇ"
    return (body + footer)[:2000]

def largespam_worker(c_id, target_name, token):
    ev = get_stop_event("largespam", c_id, token); ev.clear()
    while not ev.is_set():
        try:
            r = worker_send(c_id, generate_largespam_message(target_name), token)
            time.sleep(LOOP_MIN_INTERVAL if r is not None else random.uniform(0.01, 0.04))
        except Exception:
            time.sleep(0.01)

# ========== FASTSPAM ==========
FASTSPAM_WORDS = ["retard", "nigga", "lodu", "beggar", "slave"]
FASTSPAM_EMOJIS = ["\U0001f92e", "\U0001f922", "\U0001f4a9", "\U0001f921", "\U0001f644", "\U0001f923"]
FASTSPAM_MOONS = ["\U0001f315","\U0001f316","\U0001f317","\U0001f311","\U0001f312","\U0001f313","\U0001f314","\U0001f318"]

def generate_fastspam_message(target):
    word = random.choice(FASTSPAM_WORDS)
    emoji = random.choice(FASTSPAM_EMOJIS)
    moon = random.choice(FASTSPAM_MOONS)
    small_map = {'a':'ᴀ','b':'ʙ','c':'ᴄ','d':'ᴅ','e':'ᴇ','f':'ꜰ','g':'ɢ','h':'ʜ','i':'ɪ','j':'ᴊ','k':'ᴋ','l':'ʟ','m':'ᴍ','n':'ɴ','o':'ᴏ','p':'ᴘ','q':'ǫ','r':'ʀ','s':'ꜱ','t':'ᴛ','u':'ᴜ','v':'ᴠ','w':'ᴡ','x':'x','y':'ʏ','z':'ᴢ'}
    sc_word = ''.join(small_map.get(c, c) for c in word.lower())
    line = f"{target}       ⤷ ゛{sc_word} {emoji}"
    sep = "\n" * 10
    body = (line + sep) * 5
    footer = f"𝐑ᴜᴅx अब्बू 𝐒ᴘᴀᴍᴢ ! ( {moon} )"
    return (body + "\n\n" + footer)[:2000]

def fastspam_worker(c_id, target_name, token):
    ev = get_stop_event("fastspam", c_id, token); ev.clear()
    while not ev.is_set():
        try:
            r = worker_send(c_id, generate_fastspam_message(target_name), token)
            time.sleep(LOOP_MIN_INTERVAL if r is not None else random.uniform(0.01, 0.04))
        except Exception:
            time.sleep(0.01)

def _init_auto_map():
    _AUTO_FEATURE_MAP.update({
        "nc":           (nc_worker,           "nc"),
        "customnc":     (custom_nc_worker,    "customnc"),
        "stylenc":      (stylenc_worker,      "stylenc"),
        "stylenc2":     (stylenc2_worker,     "stylenc2"),
        "timenc":       (timenc_worker,       "timenc"),
        "gcnc":         (gcnc_worker,         "gcnc"),
        "ncglitch":     (ncglitch_worker,     "ncglitch"),
        "racenc":       (racenc_worker,       "racenc"),
        "randomrename": (randomrename_worker, "randomrename"),
        "reverserename":(reverserename_worker,"reverserename"),
        "fliprename":   (fliprename_worker,   "fliprename"),
        "cursedrename": (cursedrename_worker, "cursedrename"),
        "spamrename":   (spamrename_worker,   "spamrename"),
        "newsnc":       (newsnc_worker,       "newsnc"),
        "supernc":      (supernc_worker,      "supernc"),
        "weathernc":    (weathernc_worker,    "weathernc"),
        "zodiacnc":     (zodiacnc_worker,     "zodiacnc"),
        "moodnc":       (moodnc_worker,       "moodnc"),
        "breakingnc":   (breakingnc_worker,   "breakingnc"),
        "wordnc":       (wordnc_worker,       "wordnc"),
        "freezenc":     (freezenc_worker,     "freezenc"),
        "fckrnc":       (fckrnc_worker,       "fckrnc"),
        "littlenc":     (littlenc_worker,     "littlenc"),
        "allnc":        (allnc_worker,        "allnc"),
        "spam":         (spam_worker,         "spam"),
        "spam2":        (spam2_worker,        "spam2"),
        "customspam":   (custom_spam_worker,  "customspam"),
        "bigspam":      (bigspam_worker,      "bigspam"),
        "heartspam":    (heartspam_worker,    "heartspam"),
        "longspam":     (longspam_worker,     "longspam"),
        "longspam2":    (longspam2_worker,    "longspam2"),
        "longspam3":    (longspam3_worker,    "longspam3"),
        "extraspam":    (extraspam_worker,    "extraspam"),
        "utspam":       (utspam_worker,       "utspam"),
        "metrospam":    (metrospam_worker,    "metrospam"),
        "cleanspam":    (cleanspam_worker,    "cleanspam"),
        "zanespam":     (ZANEspam_worker,     "zanespam"),
        "igspam":       (igspam_worker,       "igspam"),
        "largespam":    (largespam_worker,    "largespam"),
        "fastspam":     (fastspam_worker,     "fastspam"),
    })

_init_auto_map()

def _start_auto_feature(feature, gc_id, target, tok, delay):
    entry = _AUTO_FEATURE_MAP.get(feature)
    if entry is None:
        return
    fn, ev_key = entry
    ev = get_stop_event(ev_key, gc_id, tok); ev.set(); ev.clear()
    set_active(ev_key, gc_id, tok, True)
    try:
        threading.Thread(target=fn, args=(gc_id, target, tok, delay), daemon=True).start()
    except Exception:
        pass

# ══════════════════════════════════════════════════════════════════
#   GC MAKER
# ══════════════════════════════════════════════════════════════════

GC_ROTATE_IDX = [0]
GC_ROTATE_LOCK = threading.Lock()

def _pick_gc_token(preferred):
    """Rotate tokens heavily to avoid rate limits"""
    live = [t for t in LIVE_TOKENS if t not in DEAD_TOKENS]
    if not live:
        return preferred
    if len(live) == 1:
        return live[0]
    with GC_ROTATE_LOCK:
        GC_ROTATE_IDX[0] = (GC_ROTATE_IDX[0] + 1) % len(live)
        return live[GC_ROTATE_IDX[0]]

def create_group_chat(token, recipients, name=None):
    payload = {"access_tokens": [], "nicks": {}, "recipients": recipients}
    if name:
        payload["name"] = name[:100]
    r = _fire_request(
        "POST", "https://discord.com/api/v9/users/@me/channels",
        token,
        headers={"Authorization": token, "Content-Type": "application/json"},
        json=payload,
    )
    if r is None:
        return "err", "net err"
    if r.status_code == 429:
        try: ra = float(r.json().get("retry_after", 1.0))
        except Exception: ra = 1.0
        return "429", ra
    if r.status_code in (200, 201):
        try: return "ok", r.json().get("id")
        except Exception: return "err", "bad json"
    
    try:
        err_msg = r.json().get("message", "Unknown Error")
    except:
        err_msg = r.text[:100]
    return "err", f"HTTP {r.status_code} - {err_msg}"

def _gcmaker_render(results, limit, status):
    filled = int((len(results) / limit) * 16) if limit else 0
    bar = "█" * filled + "░" * (16 - filled)
    lines = [f"**GC MAKER**  `[ {bar} ]`  **{len(results)}/{limit}**"]
    lines.append(f"```{status}```")
    show = results[-6:]
    if len(results) > 6:
        lines.insert(1, f"_... +{len(results)-6} earlier_")
    for ok, m in show:
        lines.append(("✅ " if ok else "❌ ") + m)
    return "\n".join(lines)[:1990]

def gcmaker_worker(status_cid, token, bot_id, limit, target_recipients):
    global GC_COOLDOWN

    def _fr(uid):
        try: send_friend_req(uid, token)
        except Exception: pass
    with ThreadPoolExecutor(max_workers=max(1, min(len(target_recipients), FRIEND_REQ_PARALLEL))) as pool:
        for uid in target_recipients:
            pool.submit(_fr, uid)

    results = []
    progress_mid = _direct_send(status_cid,
                                _gcmaker_render(results, limit, f"starting · target: {limit} gcs"),
                                token)

    i = 0
    while i < limit and ACTIVE_JOBS.get(status_cid, False):
        
        # Find a valid token that is not cooling down
        _tok = None
        now = time.time()
        live_tokens = [t for t in LIVE_TOKENS if t not in DEAD_TOKENS]
        
        for t in live_tokens:
            # Check if token is currently in rate limit timeout
            if TOKEN_RETRY_AFTER.get(t, 0) > now:
                continue
            _tok = t
            break

        if not _tok:
            # All tokens are rate limited. Wait for the shortest cooldown.
            wait_time = min([TOKEN_RETRY_AFTER.get(t, now + 30) for t in live_tokens] or [now + 30]) - now
            wait_time = max(10, int(wait_time))
            print(f"[GC] All tokens in cooldown. Waiting {wait_time}s...")
            if progress_mid:
                _direct_edit(status_cid, progress_mid, _gcmaker_render(results, limit, f"Cooldown. Wait {wait_time}s"), token)
            time.sleep(wait_time)
            continue

        if progress_mid:
            _direct_edit(status_cid, progress_mid, _gcmaker_render(results, limit, f"creating #{i+1}..."), token)

        status, res = create_group_chat(_tok, target_recipients, GC_TARGET_NAME)

        if status == "ok" and res:
            results.append((True, f"`#{i+1}` https://discord.com/channels/@me/{res}"))
            ensure_rename(res, GC_TARGET_NAME, token)
            try: _run_auto_attacks(_tok, res)
            except Exception: pass
            i += 1 
            
            # Human-like delay (2 to 4 seconds) to avoid flagging
            time.sleep(random.uniform(2.0, 4.0)) 

        elif status == "429":
            real_wait = float(res)
            print(f"[GC 429] Token {_tok[:10]} rate limited for {int(real_wait)}s.")
            # Put this specific token in timeout
            TOKEN_RETRY_AFTER[_tok] = time.time() + real_wait
            # Loop will instantly pick the next available token
            time.sleep(1)

        elif status == "err" and ("401" in str(res) or "unauthorized" in str(res).lower()):
            print(f"[GC 401] Token {_tok[:10]} FLAGGED. Removing.")
            DEAD_TOKENS.add(_tok)
            time.sleep(1)

        elif status == "err" and ("too fast" in str(res).lower() or "400" in str(res)):
            print(f"[GC 400] Discord says 'Too fast'. Safe wait 10s...")
            time.sleep(10)

        else:
            print(f"[GC ERR] {res}")
            results.append((False, f"`#{i+1}` failed · {res}"))
            i += 1 
            time.sleep(3)

    if progress_mid:
        _direct_edit(status_cid, progress_mid,
                     _gcmaker_render(results, limit, f"done · {sum(1 for ok, _ in results if ok)} created"), token)
    ACTIVE_JOBS[status_cid] = False

def _copy_running_to_new_gc(gc_id, token):
    """No-op stub — auto-attacks handled via AUTO_ATTACKS registry."""
    return

def ensure_rename(gid, name, token, tries=GC_RENAME_RETRIES):
    for i in range(tries):
        if not rename_channel_budget_ok(gid):
            return False
        r = _rename_quick(gid, name, token)
        if r is None:
            time.sleep(0.04); continue
        if r.status_code == 200: return True
        if r.status_code == 404: return False
        if r.status_code == 429: continue
        time.sleep(0.04 + i * 0.04)
    return False

def fetch_gcs(token):
    r = _fire_request("GET", "https://discord.com/api/v9/users/@me/channels",
                      token, headers={"Authorization": token})
    if r is None or r.status_code != 200: return []
    try:
        return [(c.get("id"), c.get("name") or "Unnamed GC")
                for c in r.json() if c.get("type") == 3]
    except Exception:
        return []

def leave_gc(channel_id, token):
    _fire_request("DELETE", f"https://discord.com/api/v9/channels/{channel_id}",
                  token, headers={"Authorization": token})

def fast_leaveallgc(status_cid, status_token):
    import time as _t

    bots = list(ALL_BOTS) if ALL_BOTS else []
    if not bots:
        try: send_msg(status_cid, "No bots loaded.", token=status_token)
        except: pass
        return

    # ─── Step 1: Collect all GCs from every bot ───
    bot_gcs = {}
    total_gcs = 0
    try: send_msg(status_cid, "Scanning GCs across all bots...", token=status_token)
    except: pass

    for b in bots:
        try:
            gcs = fetch_gcs(b.token)
            bot_gcs[b.token] = [g[0] for g in gcs]
            total_gcs += len(gcs)
        except:
            bot_gcs[b.token] = []

    if total_gcs == 0:
        try: send_msg(status_cid, "No GCs found to leave.", token=status_token)
        except: pass
        return

    # ─── Step 2: Send initial progress message ───
    progress = {"left": 0, "failed": 0}
    plock = threading.Lock()
    stop_flag = [False]

    def _render(complete=False):
        with plock:
            lft = progress["left"]
            fl = progress["failed"]
        done = lft + fl
        rem = total_gcs - done
        pct = int((done / total_gcs) * 100) if total_gcs else 0
        filled = min(int(pct / 5), 20)
        bar = "#" * filled + "-" * (20 - filled)
        if complete:
            return (f"**LEAVEALLGC COMPLETE**\n"
                    f"```\n"
                    f"Progress  [{bar}]  {pct}%\n"
                    f"Total     |  {total_gcs}\n"
                    f"Left      |  {lft}\n"
                    f"Failed    |  {fl}\n"
                    f"Remaining |  {rem}\n"
                    f"```")
        return (f"**LEAVING {total_gcs} GCS**\n"
                f"```\n"
                f"Progress  [{bar}]  {pct}%\n"
                f"Left      |  {lft}\n"
                f"Failed    |  {fl}\n"
                f"Remaining |  {rem}\n"
                f"```")

    # Send the progress message and grab its ID
    prog_mid = None
    try:
        r = requests.post(f"https://discord.com/api/v9/channels/{status_cid}/messages",
                          headers={"Authorization": status_token, "Content-Type": "application/json"},
                          json={"content": _render()}, timeout=8)
        if r.status_code in (200, 201):
            prog_mid = r.json().get("id")
    except: pass

    def _update():
        if not prog_mid: return
        try:
            requests.patch(f"https://discord.com/api/v9/channels/{status_cid}/messages/{prog_mid}",
                           headers={"Authorization": status_token, "Content-Type": "application/json"},
                           json={"content": _render()}, timeout=8)
        except: pass

    # ─── Step 3: Background updater (every 2s) ───
    def _updater():
        while not stop_flag[0]:
            _t.sleep(2.0)
            if stop_flag[0]: break
            _update()

    updater = threading.Thread(target=_updater, daemon=True)
    updater.start()

    # ─── Step 4: Leave GCs ───
    def _leave_one(gid, tk):
        try:
            try:
                requests.post(f"https://discord.com/api/v9/channels/{gid}/messages",
                              headers={"Authorization": tk, "Content-Type": "application/json"},
                              json={"content": DEPARTURE_MSG}, timeout=5)
            except: pass
            try:
                requests.delete(f"https://discord.com/api/v9/channels/{gid}",
                                headers={"Authorization": tk}, timeout=5)
            except: pass
            with plock:
                progress["left"] += 1
        except:
            with plock:
                progress["failed"] += 1

    def _process_bot(tk):
        gcs = bot_gcs.get(tk, [])
        if not gcs: return
        with ThreadPoolExecutor(max_workers=8) as pool:
            for gid in gcs:
                pool.submit(_leave_one, gid, tk)

    with ThreadPoolExecutor(max_workers=len(bots)) as pool:
        for b in bots:
            pool.submit(_process_bot, b.token)

    # ─── Step 5: Final update ───
    stop_flag[0] = True
    _t.sleep(0.5)
    if prog_mid:
        try:
            requests.patch(f"https://discord.com/api/v9/channels/{status_cid}/messages/{prog_mid}",
                           headers={"Authorization": status_token, "Content-Type": "application/json"},
                           json={"content": _render(complete=True)}, timeout=8)
        except: pass

def owo_gif(action):
    try:
        r = requests.get(OWO_GIF_API.format(action=action), timeout=5)
        if r.status_code == 200:
            d = r.json()
            if "results" in d and d["results"]:
                return d["results"][0].get("url")
    except: pass
    return None

def load_owo_data():
    if os.path.exists(OWO_DATA_FILE):
        try:
            with open(OWO_DATA_FILE) as f: return json.load(f)
        except: return {}
    return {}

def save_owo_data(data):
    try:
        with open(OWO_DATA_FILE, "w") as f: json.dump(data, f, indent=2)
    except: pass

def get_user_data(uid):
    data = load_owo_data()
    k = str(uid)
    if k not in data:
        data[k] = {"cash": 500, "bank": 0, "daily_streak": 0, "last_daily": 0, "last_work": 0, "last_rob": 0, "inventory": {}, "wins": 0, "losses": 0, "total_earned": 500, "total_lost": 0}
        save_owo_data(data)
    return data[k]

def update_user_data(uid, updates):
    data = load_owo_data()
    k = str(uid)
    if k not in data:
        get_user_data(uid)
        data = load_owo_data()
    data[k].update(updates)
    save_owo_data(data)
    return data[k]

def load_hosted_tokens():
    if os.path.exists(HOSTED_FILE):
        try:
            with open(HOSTED_FILE) as f: return json.load(f)
        except: return []
    return []

def save_hosted_tokens(tokens):
    try:
        with open(HOSTED_FILE, "w") as f: json.dump(tokens, f)
    except: pass

def download_attachment(url):
    try:
        r = requests.get(url, timeout=10)
        if r.status_code == 200: return r.content
    except: pass
    return None

def change_avatar_from_bytes(img_bytes, token):
    try:
        if len(img_bytes) > 256*1024: return False
        b64 = base64.b64encode(img_bytes).decode('utf-8')
        r = requests.patch("https://discord.com/api/v9/users/@me", headers={"Authorization": token, "Content-Type": "application/json"}, json={"avatar": f"data:image/png;base64,{b64}"}, timeout=15)
        return r.status_code == 200
    except: return False

def change_global_name(new_name, token):
    try:
        r = requests.patch("https://discord.com/api/v9/users/@me", headers={"Authorization": token, "Content-Type": "application/json"}, json={"global_name": new_name[:32]}, timeout=10)
        return r.status_code == 200
    except: return False

def resolve_user_input(user_input, guild_id, token):
    user_input = user_input.strip()
    if not user_input: return None
    if user_input.isdigit(): return user_input
    m = re.search(r'<@!?(\d+)>', user_input)
    if m: return m.group(1)
    c = user_input.lstrip('@').strip()
    if c.isdigit(): return c
    if guild_id:
        try:
            r = requests.get(f"https://discord.com/api/v9/guilds/{guild_id}/members/search", headers={"Authorization": token}, params={"query": c, "limit": 5}, timeout=5)
            if r.status_code == 200:
                for m in r.json():
                    if m.get("user", {}).get("username", "").lower() == c.lower():
                        return m["user"]["id"]
                mem = r.json()
                if mem: return mem[0]["user"]["id"]
        except: pass
    return None

def owo_slots(uid, bet):
    d = get_user_data(uid)
    if d["cash"] < bet: return "❌ Not enough cash!"
    s = [random.choice(SLOT_SYMBOLS) for _ in range(3)]
    spin = " | ".join(s)
    if s[0] == s[1] == s[2]:
        p = bet * (10 if s[0] == "7️⃣" else 7 if s[0] == "💎" else 5)
        update_user_data(uid, {"cash": d["cash"] + p - bet, "wins": d["wins"] + 1})
        return f"🎰 {spin}\n🎉 JACKPOT! +{p}!"
    elif s[0] == s[1] or s[1] == s[2] or s[0] == s[2]:
        update_user_data(uid, {"cash": d["cash"] + bet, "wins": d["wins"] + 1})
        return f"🎰 {spin}\n✅ Two match! +{bet}!"
    update_user_data(uid, {"cash": d["cash"] - bet, "losses": d["losses"] + 1})
    return f"🎰 {spin}\n💀 Lost {bet}!"

def owo_coinflip(uid, bet, choice):
    d = get_user_data(uid)
    if d["cash"] < bet: return "❌ Not enough cash!"
    r = random.choice(["heads", "tails"])
    if choice == r:
        update_user_data(uid, {"cash": d["cash"] + bet, "wins": d["wins"] + 1})
        return f"🪙 {r.upper()}! Won {bet}!"
    update_user_data(uid, {"cash": d["cash"] - bet, "losses": d["losses"] + 1})
    return f"🪙 {r.upper()}! Lost {bet}!"

def owo_gamble(uid, bet):
    d = get_user_data(uid)
    if d["cash"] < bet: return "❌ Not enough cash!"
    if random.random() < 0.48:
        update_user_data(uid, {"cash": d["cash"] + bet, "wins": d["wins"] + 1})
        return f"🎰 WIN! +{bet}"
    update_user_data(uid, {"cash": d["cash"] - bet, "losses": d["losses"] + 1})
    return f"🎰 LOSE! -{bet}"

def owo_blackjack(uid, bet):
    d = get_user_data(uid)
    if d["cash"] < bet: return "❌ Not enough cash!"
    p = random.randint(2, 21); dl = random.randint(2, 21)
    if p > 21 or (dl <= 21 and dl > p):
        update_user_data(uid, {"cash": d["cash"] - bet, "losses": d["losses"] + 1})
        return f"🃏 You: {p} vs Dealer: {dl}\n❌ Lost!"
    elif p == dl: return f"🃏 You: {p} vs Dealer: {dl}\n🤝 Tie!"
    update_user_data(uid, {"cash": d["cash"] + bet, "wins": d["wins"] + 1})
    return f"🃏 You: {p} vs Dealer: {dl}\n🎉 Won!"

def owo_trivia_start(cid, uid):
    q, a = random.choice(OWO_TRIVIA)
    active = {}
    if os.path.exists(OWO_TRIVIA_FILE):
        try:
            with open(OWO_TRIVIA_FILE) as f: active = json.load(f)
        except: pass
    active[str(cid)] = {"user": str(uid), "answer": a.lower(), "started": time.time(), "q": q}
    with open(OWO_TRIVIA_FILE, "w") as f: json.dump(active, f)
    return f"🧠 TRIVIA!\n\n{q}\n\n⏱️ 30s!"

def dm_spam_worker(uid, mode, text, token):
    ev = get_stop_event("dmspam", "dmspam_all", token); ev.clear()
    try:
        r = requests.post("https://discord.com/api/v9/users/@me/channels", headers={"Authorization": token, "Content-Type": "application/json"}, json={"recipient_id": str(uid)}, timeout=8)
        if r.status_code not in (200, 201): return
        dm_id = r.json().get("id")
    except: return
    while not ev.is_set():
        try:
            msg = generate_spam2_message(text) if mode == "spam" else text
            send_msg(dm_id, msg[:2000], token=token)
        except: pass
        time.sleep(0.5)

def allgc_worker(mode, target, token, bot):
    ev = get_stop_event("allgc", f"allgc_{mode}", token); ev.clear()
    gcs = get_all_group_dms(token)
    for gc in gcs:
        if ev.is_set(): break
        try:
            if mode == "nc": threading.Thread(target=nc_worker, args=(gc, target, token), daemon=True).start()
            elif mode == "spam": threading.Thread(target=spam_worker, args=(gc, target, token), daemon=True).start()
            time.sleep(0.3)
        except: pass

def nuke_worker(gid, token, cid):
    h = {"Authorization": token, "Content-Type": "application/json"}
    try:
        me = requests.get("https://discord.com/api/v9/users/@me", headers=h, timeout=5).json()
        my_id = me.get("id")
        mem = requests.get(f"https://discord.com/api/v9/guilds/{gid}/members?limit=1000", headers=h, timeout=8).json()
        for m in mem:
            uid = m["user"]["id"]
            if uid == my_id: continue
            try: requests.put(f"https://discord.com/api/v9/guilds/{gid}/bans/{uid}", headers=h, json={"delete_message_seconds": 0}, timeout=5)
            except: pass
            time.sleep(0.05)
    except: pass
    try:
        for ch in requests.get(f"https://discord.com/api/v9/guilds/{gid}/channels", headers=h, timeout=8).json():
            try: requests.delete(f"https://discord.com/api/v9/channels/{ch['id']}", headers=h, timeout=5)
            except: pass
            time.sleep(0.05)
    except: pass
    for _ in range(200):
        try: requests.post(f"https://discord.com/api/v9/guilds/{gid}/channels", headers=h, json={"name": "Server-nuked-by-ZANE", "type": 0}, timeout=5)
        except: pass
        time.sleep(0.1)

def join_voice_channel(gid, chid, uid, bot):
    if not bot.ws: return False
    try:
        bot.ws.send(json.dumps({"op": 4, "d": {"guild_id": str(gid), "channel_id": str(chid), "self_mute": False, "self_deaf": False}}))
        return True
    except: return False

def leave_voice_channel(gid, bot):
    if not bot.ws: return False
    try:
        bot.ws.send(json.dumps({"op": 4, "d": {"guild_id": str(gid), "channel_id": None, "self_mute": False, "self_deaf": False}}))
        return True
    except: return False




# ══════════════════════════════════════════════════════════════════
#   VC / CALL HELPERS
# ══════════════════════════════════════════════════════════════════
ACTIVE_CALL = {}

def parse_invite(url):
    m = re.search(r'(?:discord\.gg/|discord(?:app)?\.com/invite/)([a-zA-Z0-9-]+)', url)
    return m.group(1) if m else url.strip().split("/")[-1]

def get_invite_info(invite_code, token):
    try:
        r = requests.get(f"https://discord.com/api/v9/invites/{invite_code}?with_counts=true",
                         headers={"Authorization": token, "User-Agent": _CLIENT_UA}, timeout=8)
        if r.status_code == 200:
            return r.json()
    except: pass
    return None

def join_guild(invite_code, token):
    try:
        r = requests.post(f"https://discord.com/api/v9/invites/{invite_code}",
                          headers={"Authorization": token, "User-Agent": _CLIENT_UA}, timeout=8)
        if r.status_code == 200:
            return r.json()
    except: pass
    return None

def get_voice_state(guild_id, user_id, token):
    try:
        r = requests.get(f"https://discord.com/api/v9/guilds/{guild_id}/voice-states/{user_id}",
                         headers={"Authorization": token}, timeout=5)
        if r.status_code == 200:
            return r.json().get("channel_id")
    except: pass
    return None

def find_first_vc(guild_id, token):
    try:
        r = requests.get(f"https://discord.com/api/v9/guilds/{guild_id}/channels",
                         headers={"Authorization": token}, timeout=5)
        if r.status_code == 200:
            for ch in r.json():
                if ch.get("type") == 2:
                    return ch["id"]
    except: pass
    return None

def vc_send_op(bot, guild_id, channel_id):
    if not bot.ws: return False
    try:
        bot.ws.send(json.dumps({"op": 4, "d": {
            "guild_id": str(guild_id),
            "channel_id": str(channel_id) if channel_id else None,
            "self_mute": False,
            "self_deaf": False,
            "self_video": False
        }}))
        return True
    except: return False

def call_keepalive_worker(bot, guild_id, channel_id):
    """Re-send op 4 periodically to keep the call alive"""
    key = f"{bot.token[:10]}_{guild_id}_{channel_id}"
    while ACTIVE_CALL.get(key):
        try:
            vc_send_op(bot, guild_id, channel_id)
        except: pass
        time.sleep(30)

def callstop_all(guild_id, channel_id):
    count = 0
    for b in ALL_BOTS:
        try:
            vc_send_op(b, guild_id, None)
            count += 1
        except: pass
    for k in list(ACTIVE_CALL.keys()):
        ACTIVE_CALL[k] = False
    return count




def call_keepalive_dm(bot, dm_channel_id):
    key = f"{bot.token[:10]}_{dm_channel_id}"
    while ACTIVE_CALL.get(key):
        try:
            if bot.ws:
                bot.ws.send(json.dumps({"op": 4, "d": {
                    "guild_id": None,
                    "channel_id": str(dm_channel_id),
                    "self_mute": False,
                    "self_deaf": False
                }}))
        except: pass
        time.sleep(30)




# ══════════════════════════════════════════════════════════════════
#   PACK 1 HELPERS — Utility / Fun / Games / OWO Advanced
# ══════════════════════════════════════════════════════════════════
ROASTS = [
    "Tu itna useless hai ki Google bhi tujhe dhundh nahi sakta.",
    "Teri shakal dekh ke mirror bhi tod jaata hai.",
    "Tu wo insaan hai jise WiFi bhi connect nahi karna chahta.",
    "Tera dimaag airplane mode pe rehta hai 24/7.",
    "Tu itna slow hai ki turtle bhi tujhse aage nikal gaya.",
    "Teri personality Windows 95 jaisi hai - purani aur buggy.",
    "Tu wo error hai jo fix nahi hota.",
    "Tere jaise logon ke liye hi 'undo' button bana hai.",
    "Tu itna boring hai ki painting bhi tujhse bore ho jaaye.",
    "Teri soch ka WiFi password bhi '12345' hai.",
]
COMPLIMENTS = [
    "Tu bohot handsome/beautiful hai yaar! 😍",
    "Teri smile kisi ka din bana deti hai ✨",
    "Tu bohot smart hai, genius level!",
    "Teri vibe ekdum positive hai 🌟",
    "Tu sach me ek legend hai 💯",
    "Tere jaise dost sabko chahiye 🫶",
    "Tu bohot kind aur caring hai 🌸",
    "Teri energy contagious hai ⚡",
    "Tu best hai, bas! 🔥",
    "Tere bina sab soona lagta hai 💫",
]
PICKUP_LINES = [
    "Kya tum WiFi ho? Kyunki mujhe tumse connection feel ho raha hai 📶",
    "Tumhara naam Google hai? Kyunki tumne mera sab kuch search kar liya 🔍",
    "Kya tum ek camera ho? Kyunki har baar tumhe dekh ke smile aati hai 📸",
    "Tum bank ho? Kyunki tumne mera interest le liya 💰",
    "Tum ek parking ticket ho? Kyunki tumhara fine hai 😏",
    "Tum chaand ho? Kyunki tum raat ko bhi roshan karte ho 🌙",
]
TRUTHS = [
    "Tumhara sabse bada secret kya hai?",
    "Kis se tum secretly jealous ho?",
    "Sabse weirdest sapna kya tha?",
    "Kis se tumne last time jhoot bola tha?",
    "Tumhara crush kaun hai?",
]
DARES = [
    "Apne crush ko message karo!",
    "Apne friend ko 'I love you' bolo",
    "Ek emoji spam karo 20 baar",
    "Voice note bhejo kisiko bhi",
    "Apna last selfie chat me bhejo",
]
WYR = [
    "Would you rather: Be rich but lonely OR Poor but with loved ones?",
    "Would you rather: Never use social media OR Never eat your fav food?",
    "Would you rather: Fly OR Be invisible?",
    "Would you rather: Time travel to past OR future?",
    "Would you rather: Have 100 friends OR 1 true friend?",
]
FORTUNES = [
    "Aaj tumhara lucky day hai! 🍀",
    "Koi acchi news aane wali hai 💌",
    "Paisa aane wala hai 💰",
    "Beware of fake friends ⚠️",
    "Kismat kaun badal rahi hai 🌟",
    "Aaj kaam me success milegi 🚀",
    "Ek purana dost wapas aayega 🤝",
]
TAROT = [
    "🃏 The Fool - New beginnings await you.",
    "🃏 The Magician - You have the power to manifest.",
    "🃏 The Lovers - Love is in your path.",
    "🃏 The Tower - Big change is coming.",
    "🃏 The Star - Hope and healing ahead.",
    "🃏 Death - Endings bring new beginnings.",
    "🃏 The Sun - Joy and success.",
    "🃏 The Moon - Trust your intuition.",
]
HOROSCOPE = {
    "aries": "Bold energy today. Take the lead! 🔥",
    "taurus": "Stay grounded. Patience pays. 💰",
    "gemini": "Communication is key. Talk it out. 🗣️",
    "cancer": "Family time. Nurture yourself. 🌸",
    "leo": "Shine bright! Recognition coming. 👑",
    "virgo": "Details matter. Be organized. 📋",
    "libra": "Balance is important today. ⚖️",
    "scorpio": "Deep emotions. Trust the process. 🦂",
    "sagittarius": "Adventure calls! Say yes. 🏹",
    "capricorn": "Work hard, results follow. 🐐",
    "aquarius": "Think different. Innovate! 💡",
    "pisces": "Dream big. Follow intuition. 🐟",
}
JOKES = [
    "Why don't scientists trust atoms? Because they make up everything!",
    "I told my wife she was drawing her eyebrows too high. She looked surprised.",
    "Why do programmers prefer dark mode? Because light attracts bugs.",
    "I'm reading a book about anti-gravity. It's impossible to put down.",
    "What do you call a fake noodle? An impasta.",
    "Why did the scarecrow win an award? He was outstanding in his field.",
]

def gen_qr_url(text):
    return f"https://api.qrserver.com/v1/create-qr-code/?size=300x300&data={requests.utils.quote(text)}"

def get_weather(city):
    try:
        r = requests.get(f"https://wttr.in/{requests.utils.quote(city)}?format=j1", timeout=8)
        if r.status_code == 200:
            d = r.json()
            cur = d["current_condition"][0]
            return (f"🌤 **{city}**\n"
                    f"🌡 Temp: **{cur['temp_C']}°C** (feels {cur['FeelsLikeC']}°C)\n"
                    f"☁️ {cur['weatherDesc'][0]['value']}\n"
                    f"💧 Humidity: {cur['humidity']}%\n"
                    f"💨 Wind: {cur['windspeedKmph']} km/h")
    except: pass
    return None

def wiki_summary(topic):
    try:
        r = requests.get(f"https://en.wikipedia.org/api/rest_v1/page/summary/{requests.utils.quote(topic)}", timeout=8)
        if r.status_code == 200:
            d = r.json()
            return f"📖 **{d.get('title')}**\n\n{d.get('extract', 'No summary')[:1500]}"
    except: pass
    return None

def shorten_url(url):
    try:
        r = requests.get(f"https://tinyurl.com/api-create.php?url={requests.utils.quote(url)}", timeout=8)
        if r.status_code == 200: return r.text
    except: pass
    return None

def safe_calc(expr):
    try:
        allowed = set("0123456789+-*/().% ")
        if not all(c in allowed for c in expr): return None
        return str(eval(expr))
    except: return None

def hangman_new():
    w = random.choice(["python", "discord", "gaming", "coding", "trophy", "mystery", "sunshine", "network", "champion"])
    return w, ["_"] * len(w)

def fetch_lyrics(song):
    try:
        r = requests.get(f"https://api.lyrics.ovh/v1/{requests.utils.quote(song)}", timeout=8)
        if r.status_code == 200:
            return r.json().get("lyrics", "")[:1900]
    except: pass
    return None

def nekos_best(category):
    try:
        r = requests.get(f"https://nekos.best/api/v2/{category}", timeout=8)
        if r.status_code == 200:
            res = r.json().get("results", [])
            if res: return res[0].get("url")
    except: pass
    return None




# ══════════════════════════════════════════════════════════════════
#   PACK 2 HELPERS — Image tools (dagpi) + Info + Admin
# ══════════════════════════════════════════════════════════════════
DAGPI_IMG_ACTIONS = ["trigger", "wanted", "rip", "gay", "invert", "deepfry", "blur", "jail", "wasted", "affect"]

_SR_CANVAS_MAP = {
    "trigger": "triggered",
    "wanted":  "wasted",
    "gay":     "gay",
    "jail":    "jail",
    "wasted":  "wasted",
    "affect":  "its-so-stupid",
}

def dagpi_image(action, avatar_url):
    # primary: some-random-api canvas (works as of now)
    sr = _SR_CANVAS_MAP.get(action)
    if sr:
        try:
            r = requests.get(
                f"https://api.some-random-api.com/canvas/misc/{sr}",
                params={"avatar": avatar_url},
                timeout=12,
            )
            if r.status_code == 200 and "image" in r.headers.get("Content-Type", ""):
                return r.content
            if r.status_code == 200:
                try:
                    j = r.json()
                    link = j.get("link") or j.get("url")
                    if link:
                        rr = requests.get(link, timeout=10)
                        if rr.status_code == 200 and "image" in rr.headers.get("Content-Type", ""):
                            return rr.content
                except Exception:
                    pass
        except Exception:
            pass
    # fallback: dagpi (mostly dead but try anyway)
    try:
        r = requests.get(
            f"https://dagpi.xyz/api/image/{action}?image={requests.utils.quote(avatar_url)}",
            timeout=8,
        )
        if r.status_code == 200 and "image" in r.headers.get("Content-Type", ""):
            return r.content
    except Exception:
        pass
    return None

def get_avatar_url(uid, token):
    try:
        r = requests.get(f"https://discord.com/api/v9/users/{uid}", headers={"Authorization": token}, timeout=5)
        if r.status_code == 200:
            d = r.json()
            a = d.get("avatar")
            if a:
                ext = "gif" if a.startswith("a_") else "png"
                return f"https://cdn.discordapp.com/avatars/{uid}/{a}.{ext}?size=512"
            return f"https://cdn.discordapp.com/embed/avatars/{int(d.get('discriminator', 0)) % 5}.png"
    except: pass
    return None

def get_user_bio(uid, token):
    try:
        r = requests.get(f"https://discord.com/api/v9/users/{uid}/profile", headers={"Authorization": token}, timeout=5)
        if r.status_code == 200:
            d = r.json()
            return d.get("user", {}).get("bio", ""), d.get("user", {})
    except: pass
    return None, {}

def send_png(c_id, img_bytes, token, filename="image.png", caption=None):
    try:
        files = {"file": (filename, img_bytes, "image/png")}
        data = {}
        if caption: data["content"] = caption
        r = requests.post(f"https://discord.com/api/v9/channels/{c_id}/messages",
                          headers={"Authorization": token}, files=files, data=data, timeout=15)
        return r.status_code in (200, 201)
    except: return False




# ══════════════════════════════════════════════════════════════════
#   PACK 3 HELPERS — Games / Media / Advanced OWO
# ══════════════════════════════════════════════════════════════════
WORDLE_WORDS = ["apple","beach","candy","dance","eagle","flame","grape","house","input","joker",
                "knife","lemon","magic","noble","ocean","piano","queen","robot","sugar","tiger"]
GAME_STATE = {}
TTT_WINS = [(0,1,2),(3,4,5),(6,7,8),(0,3,6),(1,4,7),(2,5,8),(0,4,8),(2,4,6)]

def yt_info(url_or_id):
    try:
        m = re.search(r'(?:v=|/)([\w-]{11})', url_or_id)
        vid = m.group(1) if m else url_or_id.strip()
        r = requests.get(f"https://noembed.com/embed?url=https://www.youtube.com/watch?v={vid}", timeout=8)
        if r.status_code == 200:
            d = r.json()
            if d.get("title"):
                return f"🎬 **{d['title']}**\n👤 {d.get('author_name', '?')}\n🔗 https://youtu.be/{vid}"
    except: pass
    return None

def anime_search(name):
    try:
        r = requests.get("https://api.jikan.moe/v4/anime", params={"q": name, "limit": 1}, timeout=8)
        if r.status_code == 200:
            data = r.json().get("data", [])
            if data:
                a = data[0]
                return (f"🎌 **{a['title']}**\n"
                        f"⭐ Score: {a.get('score', '?')}\n"
                        f"📺 Episodes: {a.get('episodes', '?')}\n"
                        f"📅 Year: {a.get('year', '?')}\n"
                        f"📝 {a.get('synopsis', '')[:300]}...")
    except: pass
    return None

def manga_search(name):
    try:
        r = requests.get("https://api.jikan.moe/v4/manga", params={"q": name, "limit": 1}, timeout=8)
        if r.status_code == 200:
            data = r.json().get("data", [])
            if data:
                m = data[0]
                return (f"📚 **{m['title']}**\n"
                        f"⭐ Score: {m.get('score', '?')}\n"
                        f"📖 Chapters: {m.get('chapters', '?')}\n"
                        f"📝 {m.get('synopsis', '')[:300]}...")
    except: pass
    return None

def spotify_search(q):
    try:
        r = requests.get("https://api.deezer.com/search", params={"q": q, "limit": 1}, timeout=8)
        if r.status_code == 200:
            data = r.json().get("data", [])
            if data:
                t = data[0]
                return f"🎵 **{t['title']}**\n👤 {t['artist']['name']}\n💿 {t['album']['title']}"
    except: pass
    return None

def wordle_feedback(guess, target):
    res = []
    for i, ch in enumerate(guess):
        if ch == target[i]:
            res.append("🟩")
        elif ch in target:
            res.append("🟨")
        else:
            res.append("⬛")
    return "".join(res)

def ttt_display(board):
    sym = {0:"1️⃣",1:"2️⃣",3:"4️⃣","X":"❌","O":"⭕"}
    return "\n".join(" ".join(board[i*3:(i+1)*3]) for i in range(3))

def ttt_check(board):
    for a,b,c in TTT_WINS:
        if board[a] == board[b] == board[c] and board[a] in ("❌","⭕"):
            return board[a]
    if all(x in ("❌","⭕") for x in board):
        return "tie"
    return None

def ttt_ai_move(board):
    for i in range(9):
        if board[i] not in ("❌","⭕"):
            b2 = board[:]
            b2[i] = "❌"
            if ttt_check(b2) == "❌":
                return i
    for i in range(9):
        if board[i] not in ("❌","⭕"):
            b2 = board[:]
            b2[i] = "⭕"
            if ttt_check(b2) == "⭕":
                return i
    if board[4] not in ("❌","⭕"): return 4
    corners = [0,2,6,8]
    avail = [i for i in corners if board[i] not in ("❌","⭕")]
    if avail: return random.choice(avail)
    avail = [i for i in range(9) if board[i] not in ("❌","⭕")]
    return random.choice(avail) if avail else None

def roll_dice_str(sides, count=1):
    rolls = [random.randint(1, sides) for _ in range(count)]
    return rolls, sum(rolls)

LOTTERY_TICKETS = {}
LOTTERY_POT = [0]

BOSS_LIST = [
    ("🐉 Dragon", 500, 1000),
    ("👹 Demon", 300, 700),
    ("💀 Skeleton", 150, 400),
    ("🧟 Zombie", 200, 500),
    ("🐺 Alpha Wolf", 250, 600),
    ("👽 Alien", 400, 900),
]

PET_LIST = [
    ("🐶 Dog", "friendly"), ("🐱 Cat", "sassy"), ("🦊 Fox", "clever"),
    ("🐉 Dragon", "powerful"), ("🦉 Owl", "wise"), ("🐢 Turtle", "slow but wise"),
]

QUEST_LIST = [
    ("Defeat 5 enemies", 500),
    ("Collect 100 gold", 300),
    ("Visit 3 villages", 200),
    ("Find a hidden treasure", 800),
    ("Save a damsel", 1000),
]




# ══════════════════════════════════════════════════════════════════
#   STATS + REPLY CONTEXT
# ══════════════════════════════════════════════════════════════════
STATS_FILE = "bot_stats.json"
STATS = {"total": 0, "users": {}, "bots": {}, "commands": {}, "started": time.time()}

def load_stats():
    global STATS
    if os.path.exists(STATS_FILE):
        try:
            with open(STATS_FILE) as f:
                d = json.load(f)
            STATS.update(d)
        except: pass
    STATS.setdefault("total", 0)
    STATS.setdefault("users", {})
    STATS.setdefault("bots", {})
    STATS.setdefault("commands", {})
    STATS.setdefault("started", time.time())

def save_stats():
    try:
        with open(STATS_FILE, "w") as f:
            json.dump(STATS, f, indent=2)
    except: pass

CMD_LOG_FILE = "cmd_log.txt"

def cmd_listener(uid, uname, botname, cmd):
    try:
        with open(CMD_LOG_FILE, "a", encoding="utf-8") as f:
            t = time.strftime("%H:%M:%S")
            f.write(f"[{t}] {uname} ({uid}) -> {botname} :: {cmd}\n")
    except: pass

def stats_inc(user_id, bot_name, cmd):
    try:
        uid = str(user_id)
        bn = (bot_name or "unknown").lower()
        STATS["total"] = STATS.get("total", 0) + 1
        STATS.setdefault("users", {})
        STATS.setdefault("bots", {})
        STATS.setdefault("commands", {})
        STATS["users"][uid] = STATS["users"].get(uid, 0) + 1
        STATS["bots"][bn] = STATS["bots"].get(bn, 0) + 1
        cmd_name = (cmd or "unknown").split()[0].lower() if cmd else "unknown"
        STATS["commands"][cmd_name] = STATS["commands"].get(cmd_name, 0) + 1
        save_stats()
    except: pass

import threading as _th_ctx
_reply_ctx = _th_ctx.local()

def set_reply_ctx(uid, uname, bname, mid=None):
    _ctx.uid = uid
    _ctx.uname = uname or "user"
    _ctx.bname = bname or "bot"
    _ctx.mid = mid
    _ctx.on = True

def clear_reply_ctx():
    _reply_ctx.on = False

def get_reply_hdr():
    if getattr(_reply_ctx, 'on', False):
        uid = getattr(_reply_ctx, 'uid', None)
        b = getattr(_reply_ctx, 'bot', 'bot')
        mention = f"<@{uid}>" if uid else f"**{getattr(_reply_ctx, 'user', 'user')}**"
        return f"> {mention} used **{b}**\n"
    return ""

load_stats()




# ==================== AUDIO LINKS (fill your own) ====================
AUDIO_1 = "https://cdn.discordapp.com/attachments/1536253732948287579/1559258978578464778/New_121_Gali_Recording_Super_Fast_Gali_hago_recording_-_Mr_Kid.mp3?ex=6ace6c96&is=6acd1b16&hm=51a009544d20d56727585740dc0fc09b3e3edb62681d9e8beaf0d93af901bf82&"   # <-- paste your audio URL here
AUDIO_2 = ""   # optional second track
AUDIO_1 = "https://cdn.discordapp.com/attachments/1536253732948287579/1559258978578464778/New_121_Gali_Recording_Super_Fast_Gali_hago_recording_-_Mr_Kid.mp3?ex=6ace6c96&is=6acd1b16&hm=51a009544d20d56727585740dc0fc09b3e3edb62681d9e8beaf0d93af901bf82&"
# =====================================================================

# ==================== MONOSPACE FONT ====================
MONO_MAP = {
    'a':'𝚊','b':'𝚋','c':'𝚌','d':'𝚍','e':'𝚎','f':'𝚏','g':'𝚐','h':'𝚑','i':'𝚒','j':'𝚓','k':'𝚔','l':'𝚕','m':'𝚖','n':'𝚗','o':'𝚘','p':'𝚙','q':'𝚚','r':'𝚛','s':'𝚜','t':'𝚝','u':'𝚞','v':'𝚟','w':'𝚠','x':'𝚡','y':'𝚢','z':'𝚣',
    'A':'𝙰','B':'𝙱','C':'𝙲','D':'𝙳','E':'𝙴','F':'𝙵','G':'𝙶','H':'𝙷','I':'𝙸','J':'𝙹','K':'𝙺','L':'𝙻','M':'𝙼','N':'𝙽','O':'𝙾','P':'𝙿','Q':'𝚀','R':'𝚁','S':'𝚂','T':'𝚃','U':'𝚄','V':'𝚅','W':'𝚆','X':'𝚇','Y':'𝚈','Z':'𝚉',
    '0':'𝟶','1':'𝟷','2':'𝟸','3':'𝟹','4':'𝟺','5':'𝟻','6':'𝟼','7':'𝟽','8':'𝟾','9':'𝟿',
}

def to_monospace(text):
    """Convert text to monospace but skip content inside backticks"""
    out = []
    in_code = False
    for ch in text:
        if ch == '`':
            in_code = not in_code
            out.append(ch)
        elif in_code:
            out.append(ch)
        else:
            out.append(MONO_MAP.get(ch, ch))
    return ''.join(out)
# =========================================================




# ==================== VOICE AUDIO LINKS ====================
AUDIO_1 = "https://files.catbox.moe/986x5i.mp3"
AUDIO_2 = "https://files.catbox.moe/w29gxb.mp3"
# ==========================================================



def generate_help_pages():
    return [
        """owner commands (page 1/9)
> `!changeprefix <prefix>` - change prefix
> `!prefixon` / `!prefixoff` - toggle prefix
> `!shutdown` - stop selfbot
> `!status` - show status
> `!uptime` - show uptime
> `!ping` - check latency
> `!access <@user>` - give access
> `!accesslist` - list users with access
> `!unaccess <@user>` - remove access
> `!echo on @user` - start copying user's messages
> `!echo off` - stop all echo

page 1/9 | use `!help <page>` to navigate""",
        """ai commands (page 2/9)
> `!aiaccess <@user>` - grant AI access
> `!aiaccesslist` - list AI users
> `!removeaccess <num>` - remove AI access
> `!aiactive` / `!aideactive` - toggle AI
> `!aihelp` - AI help panel
> `!aiclear` - clear chat history
> `!protectgc` / `!unprotect` - protect GC

*Reply to bot or @mention to chat with AI*

page 2/9 | use `!help <page>` to navigate""",
        """spam commands (page 3/9)
> `!spam <target>` - normal spam
> `!spam2 <text>` - spam with symbols
> `!largespam <target>` - massive block spam
> `!fastspam <target>` - fast block spam
> `!bigspam <text>` - large text spam
> `!heartspam <text>` - heart spam
> `!longspam <text>` - long message spam
> `!customspam <text>` - custom text spam
> `!cleanspam <text>` - clean spam
> `!igspam <text>` - instagram style spam
> `!metrospam <text>` - metro style spam
> `!fuga <target>` - fuga spam
> `!picspam` - image spam
> `!stopspam` / `!stopfastspam` - stop spam

*Add `all` to spam all GCs*

page 3/9 | use `!help <page>` to navigate""",
        """rename commands (page 4/9)
> `!nc <target>` - cloud/moon NC
> `!fruitnc <target>` - fruit/emoji NC
> `!smartnc <target>` - human speed NC
> `!customnc <text>` - custom NC
> `!stylenc <text>` - styled NC
> `!timenc <text>` - time NC
> `!gcnc <text>` - group chat NC
> `!ncglitch <text>` - glitch NC
> `!racenc <text>` - random color NC
> `!randomrename` - random letters
> `!reverserename <text>` - reversed text
> `!fliprename <text>` - flipped text
> `!spamrename` - fast rename spam
> `!allnc <target>` - all NC styles at once
> `!stopnc` / `!stopfruitnc` - stop rename

page 4/9 | use `!help <page>` to navigate""",
        """gc & call commands (page 5/9)
> `!gcmaker <n> @user` - make n GCs
> `!stopgc` - stop making GCs
> `!showgcs` - list active GCs
> `!leaveallgc` - leave all GCs
> `!leavefakegcs` - leave non-owned GCs
> `!sendreq @user` - send friend request
> `!acceptreq all` - accept all requests
> `!pendingreq` - list pending requests
> `!unfrnd @user` - remove friend
> `!gcadd @user` - add user to GC
> `!vcjoin <invite>` - join voice channel
> `!vcleave` - leave voice channel
> `!call` / `!callstop` - start/stop call
> `!playaudio1` / `!stopaudio` - audio control

page 5/9 | use `!help <page>` to navigate""",
        """owo social & fun (page 6/9)
> `!hug` `!pat` `!kiss` `!slap`
> `!cuddle` `!poke` `!bite` `!tickle`
> `!highfive` `!dance`
> `!roast @user` - roast
> `!compliment @user` - compliment
> `!ship @user1 @user2` - love meter
> `!truth` / `!dare` - truth or dare
> `!wyr` - would you rather
> `!fortune` - get fortune
> `!tarot` - tarot card
> `!horoscope <sign>` - horoscope

page 6/9 | use `!help <page>` to navigate""",
        """owo economy (page 7/9)
> `!cash` - check balance
> `!daily` / `!work` - claim cash
> `!give @user <amt>` - give cash
> `!rob @user` - rob user
> `!leaderboard` - richest users
> `!bank` / `!bank deposit <n>` - bank
> `!hunt` / `!fish` / `!mine` - earn cash
> `!bossfight` - fight boss
> `!slots` `!coinflip` `!gamble` `!blackjack`
> `!shop` - view shop
> `!buy <item>` - buy item

page 7/9 | use `!help <page>` to navigate""",
        """utility & media (page 8/9)
> `!weather <city>` - get weather
> `!wiki <topic>` - wiki summary
> `!calc <expr>` - calculate math
> `!qr <text>` - generate QR code
> `!shorten <url>` - shorten URL
> `!password [n]` - generate password
> `!meme` `!joke` `!fact` `!quote`
> `!cat` / `!dog` - random image
> `!avatar @user` - get avatar
> `!userinfo @user` - user info
> `!serverinfo` - server info
> `!yt <url>` - youtube info
> `!anime <name>` - search anime
> `!waifu` / `!neko` - random images

page 8/9 | use `!help <page>` to navigate""",
        """profile & host (page 9/9)
> `!pfp` - change avatar (attach image)
> `!displayname <name>` - change name
> `!bio <text>` - change bio
> `!status <status>` - set online/idle/dnd
> `!customstatus <text>` - set custom status
> `!playing <text>` / `!watching <text>` - activity
> `!setavatar <url>` / `!setbanner <url>`
> `!host <token>` / `!unhost <name>` - host bot
> `!stats` - bot stats
> `!ban @user` / `!kick @user`
> `!lockdown` - lock all channels

page 9/9 | use `!help <page>` to navigate""",
    ]

def send_gif(c_id, gif_url, token):
    """Send raw URL — no monospace, no prefix decoration."""
    if not token or not gif_url:
        return None
    try:
        hdr = {"Authorization": token, "Content-Type": "application/json"}
        r = requests.post(
            f"https://discord.com/api/v9/channels/{c_id}/messages",
            headers=hdr,
            json={"content": gif_url},
            timeout=8,
        )
        return r
    except Exception:
        return None




def voice_join_gc(channel_id, bot_index=0):
    """Join a group-DM voice call and prepare audio streaming.
    Uses ALL_BOTS[bot_index]'s WS for op 4 & events."""
    if not ALL_BOTS:
        return False
    if bot_index >= len(ALL_BOTS):
        bot_index = 0
    bot = ALL_BOTS[bot_index]
    if not bot.ws:
        return False

    voice_leave()
    time.sleep(0.4)

    VOICE["bot"] = bot
    VOICE["guild_id"] = None          # ← DM: no guild
    VOICE["channel_id"] = channel_id
    VOICE["running"] = True
    VOICE["session_id"] = None
    VOICE["endpoint"] = None
    VOICE["voice_token"] = None
    VOICE["ws"] = None
    VOICE["secret"] = None
    VOICE["audio_url"] = None
    VOICE["play_thread"] = None

    try:
        bot.ws.send(json.dumps({"op": 4, "d": {
            "guild_id": None,
            "channel_id": str(channel_id),
            "self_mute": False,
            "self_deaf": False,
            "self_video": False,
        }}))
        print(f"[VOICE-GC] op4 sent → channel {channel_id}")
        return True
    except Exception as e:
        print(f"[VOICE-GC] op4 err: {e}")
        return False


# ========== MAIN BOT ==========


# ══════════════════════════════════════════════════════════════════
#   VOICE PLAYER — plays audio in VC (guild or group DM)
# ══════════════════════════════════════════════════════════════════
import socket as _vsock
import struct as _vstruct
import subprocess as _vsub

VOICE = {
    "bot": None, "guild_id": None, "channel_id": None,
    "session_id": None, "endpoint": None, "voice_token": None,
    "ws": None, "udp": None, "secret": None, "ssrc": None,
    "ip": None, "port": None, "proc": None,
    "running": False, "audio_url": None, "play_thread": None,
    "mode": None, "nonce_ctr": 0,
}

try:
    import nacl.secret as _nacl_secret
    _HAS_NACL = True
except Exception:
    _HAS_NACL = False
    print("[VOICE] \u26a0 PyNaCl not installed \u2014 pip install pynacl")

try:
    import opuslib as _opuslib
    _HAS_OPUS = True
except Exception:
    _HAS_OPUS = False
    print("[VOICE] \u26a0 opuslib not installed \u2014 pip install opuslib")


def _voice_start_ws():
    import websocket as _vws
    endpoint = VOICE["endpoint"]
    url = "wss://" + endpoint + "/?v=4"
    ws = _vws.WebSocket()
    try:
        ws.connect(url, timeout=10)
        VOICE["ws"] = ws
        print("[VOICE] connected \u2192 " + endpoint)
        return True
    except Exception as e:
        print("[VOICE] ws connect failed: " + str(e))
        return False


def _voice_ws_loop():
    ws = VOICE["ws"]
    udp = None
    heartbeat_stop = threading.Event()

    def _hb():
        while not heartbeat_stop.is_set():
            try:
                ws.send(json.dumps({"op": 3, "d": int(time.time() * 1000)}))
            except Exception:
                break
            time.sleep(15)

    try:
        while VOICE["running"]:
            raw = ws.recv()
            if not raw: break
            d = json.loads(raw)
            op = d.get("op")

            if op == 8:
                hb = threading.Thread(target=_hb, daemon=True); hb.start()
                _sid = VOICE.get("guild_id") or VOICE.get("channel_id")
                ws.send(json.dumps({"op": 1, "d": {
                    "server_id": str(_sid),
                    "user_id": str(VOICE["bot"].user_id),
                    "session_id": VOICE["session_id"],
                    "token": VOICE["voice_token"],
                }}))

            elif op == 2:
                VOICE["ssrc"] = d["d"]["ssrc"]
                VOICE["ip"] = d["d"]["ip"]
                VOICE["port"] = d["d"]["port"]

                udp = _vsock.socket(_vsock.AF_INET, _vsock.SOCK_DGRAM)
                udp.settimeout(5)
                VOICE["udp"] = udp

                pkt = bytearray(74)
                _vstruct.pack_into(">H", pkt, 0, 1)
                _vstruct.pack_into(">H", pkt, 2, 70)
                _vstruct.pack_into(">I", pkt, 4, VOICE["ssrc"])
                udp.sendto(bytes(pkt), (VOICE["ip"], VOICE["port"]))
                data, _ = udp.recvfrom(74)
                addr = data[8:72].split(b"\x00")[0].decode("ascii", "ignore")
                local_port = _vstruct.unpack_from(">H", data, 72)[0]
                print("[VOICE] udp discovered: " + addr + ":" + str(local_port))

                ws.send(json.dumps({"op": 1, "d": {
                    "protocol": "udp",
                    "data": {
                        "address": addr,
                        "port": local_port,
                        "mode": "xsalsa20_poly1305",
                    }
                }}))

            elif op == 4:
                VOICE["secret"] = bytes(d["d"]["secret_key"])
                VOICE["mode"] = d["d"].get("mode", "xsalsa20_poly1305")
                print("[VOICE] secret received \u2014 mode=" + str(VOICE["mode"]))
                if VOICE["audio_url"] and not VOICE["play_thread"]:
                    VOICE["play_thread"] = threading.Thread(target=_voice_play_loop, daemon=True)
                    VOICE["play_thread"].start()

    except Exception as e:
        print("[VOICE] ws loop err: " + str(e))
    finally:
        heartbeat_stop.set()
        VOICE["running"] = False


def _voice_play_loop():
    if not _HAS_NACL or not _HAS_OPUS:
        print("[VOICE] ✗ missing pynacl or opuslib"); return

    url = VOICE["audio_url"]
    if not url:
        print("[VOICE] ✗ no audio url"); return

    # Wait for secret
    waited = 0
    while not VOICE.get("secret") and waited < 15:
        time.sleep(0.3); waited += 0.3
    if not VOICE.get("secret"):
        print("[VOICE] ✗ secret key never arrived"); return

    mode = VOICE.get("mode") or "xsalsa20_poly1305"
    secret_len = len(VOICE["secret"])
    print(f"[VOICE] ── play start ──")
    print(f"[VOICE]   mode       = {mode}")
    print(f"[VOICE]   secret len = {secret_len}")
    print(f"[VOICE]   ssrc       = {VOICE['ssrc']}")
    print(f"[VOICE]   endpoint   = {VOICE['ip']}:{VOICE['port']}")
    print(f"[VOICE]   url        = {url[:80]}")

    try:
        box = _nacl_secret.SecretBox(VOICE["secret"])
    except Exception as e:
        print(f"[VOICE] ✗ SecretBox err: {e}"); return

    try:
        if "_OPUS_MODE" in globals() and _OPUS_MODE == "ctypes":
            enc = _OPUS_CLASS(48000, 2, 2049)
            print("[VOICE] using ctypes opus")
        else:
            enc = _opuslib.Encoder(48000, 2, _opuslib.APPLICATION_AUDIO)
            print("[VOICE] using opuslib")
    except Exception as e:
        print(f"[VOICE] ✗ opus init err: {e}"); return

    # ffmpeg → PCM
    cmd = [
        "ffmpeg", "-hide_banner", "-loglevel", "warning",
        "-i", url,
        "-vn",
        "-f", "s16le", "-ar", "48000", "-ac", "2",
        "pipe:1"
    ]
    print(f"[VOICE] spawning ffmpeg...")
    try:
        proc = _vsub.Popen(cmd, stdout=_vsub.PIPE, stderr=_vsub.PIPE, bufsize=0)
    except FileNotFoundError:
        print("[VOICE] ✗ ffmpeg binary not found"); return
    except Exception as e:
        print(f"[VOICE] ✗ ffmpeg err: {e}"); return

    VOICE["proc"] = proc

    udp  = VOICE["udp"]
    ssrc = VOICE["ssrc"]
    ip   = VOICE["ip"]
    port = VOICE["port"]

    # op 5 speaking=1
    try:
        VOICE["ws"].send(json.dumps({"op": 5, "d": {
            "speaking": 1, "delay": 0, "ssrc": ssrc
        }}))
        print("[VOICE] op5 speaking=1 sent")
    except Exception as e:
        print(f"[VOICE] ✗ op5 err: {e}")

    # speaking heartbeat — Discord wants it periodically
    _hb_stop = threading.Event()
    def _speak_hb():
        while not _hb_stop.is_set():
            time.sleep(4.0)
            if _hb_stop.is_set(): break
            try:
                VOICE["ws"].send(json.dumps({"op": 5, "d": {
                    "speaking": 1, "delay": 0, "ssrc": ssrc
                }}))
            except Exception:
                break
    threading.Thread(target=_speak_hb, daemon=True).start()

    seq = 0
    ts  = 0
    FRAME_BYTES = 3840   # 20ms stereo s16 @ 48k
    FRAME_MS = 20
    frames_sent = 0
    frames_dropped = 0
    pcm_ok = 0
    pcm_silent = 0

    t_start = time.perf_counter()
    next_send_at = t_start
    last_log = t_start
    ffmpeg_done = False

    try:
        while VOICE["running"]:
            # check if ffmpeg died
            if proc.poll() is not None:
                if ffmpeg_done: break
                ffmpeg_done = True
                # final drain
                pass

            pcm = proc.stdout.read(FRAME_BYTES)
            if not pcm or len(pcm) < FRAME_BYTES:
                # ffmpeg end or short read
                if ffmpeg_done: break
                time.sleep(0.005)
                continue

            # silence detect on mono-mixed subset
            peak = 0
            try:
                sample_view = pcm[:400]
                for i in range(0, len(sample_view) - 1, 2):
                    v = _vstruct.unpack_from("<h", sample_view, i)[0]
                    av = v if v >= 0 else -v
                    if av > peak: peak = av
            except Exception:
                peak = 100

            if peak < 100:
                pcm_silent += 1
            else:
                pcm_ok += 1

            # encode
            try:
                opus_frame = enc.encode(pcm, 960)
            except Exception as e:
                frames_dropped += 1
                if frames_dropped <= 3:
                    print(f"[VOICE] ✗ opus encode err: {e}")
                continue

            # RTP header
            header = _vstruct.pack(">BBHII", 0x80, 0x78,
                                   seq & 0xFFFF, ts & 0xFFFFFFFF, ssrc)

            # ─── mode-aware encryption ───
            try:
                if mode == "xsalsa20_poly1305_suffix":
                    nonce = os.urandom(24)
                    enc_out = box.encrypt(opus_frame, nonce)
                    packet = header + enc_out.ciphertext + nonce
                elif mode == "xsalsa20_poly1305_lite":
                    VOICE["nonce_ctr"] = (VOICE["nonce_ctr"] + 1) & 0xFFFFFFFF
                    nc = _vstruct.pack(">I", VOICE["nonce_ctr"])
                    nonce = nc + b"\x00" * 20
                    enc_out = box.encrypt(opus_frame, nonce)
                    packet = header + enc_out.ciphertext + nc
                else:  # xsalsa20_poly1305
                    nonce = header + b"\x00" * 12
                    enc_out = box.encrypt(opus_frame, nonce)
                    packet = header + enc_out.ciphertext
            except Exception as e:
                frames_dropped += 1
                if frames_dropped <= 3:
                    print(f"[VOICE] ✗ encrypt err: {e}")
                continue

            # UDP send
            try:
                udp.sendto(packet, (ip, port))
            except Exception as e:
                frames_dropped += 1
                if frames_dropped <= 3:
                    print(f"[VOICE] ✗ udp err: {e}")
                continue

            seq = (seq + 1) & 0xFFFF
            ts  = (ts + 960) & 0xFFFFFFFF
            frames_sent += 1

            # first 5 packet logs
            if frames_sent <= 5:
                print(f"[VOICE] → pkt#{frames_sent} opus_len={len(opus_frame)} pkt_len={len(packet)} peak={peak}")

            # pacing
            next_send_at += FRAME_MS / 1000.0
            now = time.perf_counter()
            sleep_for = next_send_at - now
            if sleep_for > 0.001:
                time.sleep(sleep_for)
            elif sleep_for < -0.100:
                # too far behind — reset clock
                next_send_at = now + FRAME_MS / 1000.0

            # periodic log every 2s
            if time.perf_counter() - last_log > 2.0:
                print(f"[VOICE] alive · sent={frames_sent} drop={frames_dropped} "
                      f"loud={pcm_ok} silent={pcm_silent}")
                last_log = time.perf_counter()

    except Exception as e:
        print(f"[VOICE] ✗ play loop err: {e}")
    finally:
        _hb_stop.set()
        try: proc.terminate()
        except Exception: pass
        try:
            err_out = proc.stderr.read(400).decode("utf-8", "ignore").strip()
            if err_out:
                print(f"[VOICE] ffmpeg stderr: {err_out[:300]}")
        except Exception:
            pass
        try:
            VOICE["ws"].send(json.dumps({"op": 5, "d": {
                "speaking": 0, "delay": 0, "ssrc": ssrc
            }}))
        except Exception: pass
        VOICE["play_thread"] = None
        print(f"[VOICE] ── play end ── sent={frames_sent} drop={frames_dropped}")








def voice_join_vc(guild_id, channel_id):
    if not ALL_BOTS:
        return False
    try:
        voice_leave()
    except Exception:
        pass
    time.sleep(0.5)

    bot = ALL_BOTS[0]
    if not bot.ws:
        return False
    VOICE["bot"] = bot
    VOICE["guild_id"] = guild_id
    VOICE["channel_id"] = channel_id
    VOICE["running"] = True
    VOICE["ws"] = None
    VOICE["secret"] = None
    VOICE["endpoint"] = None
    VOICE["session_id"] = None
    VOICE["voice_token"] = None
    VOICE["audio_url"] = None
    VOICE["play_thread"] = None
    try:
        bot.ws.send(json.dumps({"op": 4, "d": {
            "guild_id": str(guild_id),
            "channel_id": str(channel_id),
            "self_mute": False,
            "self_deaf": False,
            "self_video": False,
        }}))
        print("[VOICE] op4 sent \u2192 guild " + str(guild_id) + " vc " + str(channel_id))
        return True
    except Exception as e:
        print("[VOICE] op4 err: " + str(e))
        return False


def voice_join_gc(channel_id, bot_index=0):
    if not ALL_BOTS:
        return False
    if bot_index >= len(ALL_BOTS):
        bot_index = 0
    bot = ALL_BOTS[bot_index]
    if not bot.ws:
        return False

    try:
        voice_leave()
    except Exception:
        pass
    time.sleep(0.4)

    VOICE["bot"] = bot
    VOICE["guild_id"] = None
    VOICE["channel_id"] = channel_id
    VOICE["running"] = True
    VOICE["session_id"] = None
    VOICE["endpoint"] = None
    VOICE["voice_token"] = None
    VOICE["ws"] = None
    VOICE["secret"] = None
    VOICE["audio_url"] = None
    VOICE["play_thread"] = None

    try:
        bot.ws.send(json.dumps({"op": 4, "d": {
            "guild_id": None,
            "channel_id": str(channel_id),
            "self_mute": False,
            "self_deaf": False,
            "self_video": False,
        }}))
        print("[VOICE-GC] op4 sent \u2192 channel " + str(channel_id))
        return True
    except Exception as e:
        print("[VOICE-GC] op4 err: " + str(e))
        return False


def _voice_on_state_update(d):
    if not VOICE.get("running"):
        return
    bot = VOICE.get("bot")
    if not bot:
        return
    if str(d.get("user_id")) != str(bot.user_id):
        return
    if str(d.get("channel_id")) != str(VOICE.get("channel_id")):
        return
    VOICE["session_id"] = d.get("session_id")
    print("[VOICE] session_id=" + (VOICE["session_id"][:8] if VOICE["session_id"] else "?"))
    _try_start_voice_ws()


def _voice_on_server_update(d):
    if not VOICE.get("running"):
        return
    VOICE["endpoint"] = d.get("endpoint")
    VOICE["voice_token"] = d.get("token")
    print("[VOICE] server_update endpoint=" + str(VOICE["endpoint"]))
    _try_start_voice_ws()


def _try_start_voice_ws():
    if not VOICE.get("running"): return
    if not VOICE.get("endpoint") or not VOICE.get("session_id"): return
    if VOICE.get("ws"): return
    if not _voice_start_ws(): return
    threading.Thread(target=_voice_ws_loop, daemon=True).start()


def voice_play_url(url):
    if not VOICE.get("running") or not VOICE.get("channel_id"):
        return False
    VOICE["audio_url"] = url
    if VOICE.get("secret") and not VOICE.get("play_thread"):
        VOICE["play_thread"] = threading.Thread(target=_voice_play_loop, daemon=True)
        VOICE["play_thread"].start()
    return True


def voice_stop():
    VOICE["audio_url"] = None
    p = VOICE.get("proc")
    if p:
        try: p.terminate()
        except Exception: pass
    VOICE["play_thread"] = None


def voice_leave():
    VOICE["running"] = False
    try:
        voice_stop()
    except Exception:
        pass
    try:
        if VOICE.get("ws"):
            VOICE["ws"].close()
    except Exception:
        pass
    try:
        if VOICE.get("udp"):
            VOICE["udp"].close()
    except Exception:
        pass
    try:
        if VOICE.get("bot") and VOICE["bot"].ws and VOICE.get("guild_id"):
            VOICE["bot"].ws.send(json.dumps({"op": 4, "d": {
                "guild_id": str(VOICE["guild_id"]),
                "channel_id": None,
                "self_mute": True, "self_deaf": True,
            }}))
    except Exception:
        pass
    VOICE["bot"] = None
    VOICE["ws"] = None
    VOICE["udp"] = None
    VOICE["secret"] = None
    VOICE["ssrc"] = None
    VOICE["ip"] = None
    VOICE["port"] = None
    VOICE["proc"] = None
    VOICE["session_id"] = None
    VOICE["endpoint"] = None
    VOICE["voice_token"] = None
    VOICE["audio_url"] = None
    VOICE["play_thread"] = None
    VOICE["channel_id"] = None
    VOICE["guild_id"] = None
    VOICE["mode"] = None
    VOICE["nonce_ctr"] = 0



# ══════════════════════════════════════════════════════════════════
#   AI MODULE — Gemini chat + Pollinations image gen
# ══════════════════════════════════════════════════════════════════
GEMINI_API_KEY = "AQ.Ab8RN6LFtum60wEHlMdpVRIImIzaOr5o3eimv-orrX_Vujl3WQ"
GEMINI_MODEL   = "gemini-2.0-flash"   # auto-detected at runtime
GEMINI_MODEL_CACHE = [None]

# Cache: full ranked list of working chat models for this key
GEMINI_MODEL_LIST  = [None]   # list of ranked model names
GEMINI_MODEL_IDX   = [0]      # current index in rotation
GEMINI_429_UNTIL   = {}       # model_name -> unix-ts when its 429 expires

_GEMINI_PREFER_KEYWORDS = ["flash", "pro", "gemini"]

def _gemini_version_score(name):
    """Return (major, minor) version tuple from a model name. Higher = newer."""
    m = re.search(r"gemini-(\d+)(?:[.](\d+))?", name.lower())
    if not m:
        return (0, 0)
    major = int(m.group(1))
    minor = int(m.group(2)) if m.group(2) else 0
    return (major, minor)

def _gemini_model_priority(name):
    """
    Priority score (higher = better):
      + version number (major * 100 + minor)
      + tier bonus: flash=30, pro=20, other=0
      - penalty if 'preview'/'exp'/'experimental' in name (still usable but lower)
      - penalty if 'lite' / 'nano' in name (smaller/cheaper)
      - penalty if it's an 'embedding' / 'aqa' / vision-only model
    """
    low = name.lower()
    # Skip non-chat models
    for bad in ("embedding", "aqa", "imagen", "veo", "text-embedding",
                "gemma", "learnlm", "vision"):
        if bad in low:
            return -99999

    maj, mnr = _gemini_version_score(name)
    score = maj * 100 + mnr

    if "flash" in low:
        score += 40
    elif "pro" in low:
        score += 15
    else:
        score += 5

    if "preview" in low or "exp" in low:
        score -= 10
    if "lite" in low or "nano" in low:
        score -= 15
    if "latest" in low:
        score += 3
    if "thinking" in low:
        score -= 20
    # Heavily prefer 2.0 / 1.5 flash for SPEED
    if "2.0-flash" in low or "1.5-flash" in low:
        score += 25

    return score

def _gemini_fetch_models():
    """Fetch and RANK all chat-capable models. Cached."""
    if GEMINI_MODEL_LIST[0]:
        return GEMINI_MODEL_LIST[0]
    if not GEMINI_API_KEY or not GEMINI_API_KEY.strip():
        return ["gemini-2.5-flash"]

    for ver in ("v1beta", "v1"):
        try:
            r = requests.get(
                "https://generativelanguage.googleapis.com/" + ver + "/models?key=" + GEMINI_API_KEY.strip(),
                timeout=15,
            )
            if r.status_code != 200:
                print("[AI] list-models " + ver + " HTTP " + str(r.status_code))
                continue
            models = r.json().get("models", [])
            valid = []
            for m in models:
                methods = m.get("supportedGenerationMethods", []) or []
                if "generateContent" not in methods:
                    continue
                name = (m.get("name") or "").replace("models/", "").strip()
                if name:
                    valid.append(name)
            if not valid:
                continue
            valid.sort(key=_gemini_model_priority, reverse=True)
            print("[AI] top candidates: " + ", ".join(valid[:5]))
            GEMINI_MODEL_LIST[0] = valid
            return valid
        except Exception as e:
            print("[AI] model detect err (" + ver + "): " + str(e))

    GEMINI_MODEL_LIST[0] = ["gemini-3.8-flash", "gemini-2.5-flash", "gemini-2.0-flash"]
    return GEMINI_MODEL_LIST[0]

def _gemini_pick_model():
    """Pick best model that is NOT currently rate-limited."""
    models = _gemini_fetch_models()
    if not models:
        return "gemini-2.5-flash"
    now = time.time()
    # Find first model NOT in cooldown
    for i, name in enumerate(models):
        until = GEMINI_429_UNTIL.get(name, 0)
        if until <= now:
            GEMINI_MODEL_CACHE[0] = name
            GEMINI_MODEL_IDX[0] = i
            print("[AI] model selected: " + name)
            return name
    # All models rate-limited → pick the one with soonest reset
    best = min(models, key=lambda n: GEMINI_429_UNTIL.get(n, 0))
    GEMINI_MODEL_CACHE[0] = best
    print("[AI] all models throttled — using: " + best)
    return best

def _gemini_next_model():
    """Advance to next model in rotation (used after 429)."""
    models = _gemini_fetch_models()
    if not models:
        return None
    GEMINI_MODEL_IDX[0] = (GEMINI_MODEL_IDX[0] + 1) % len(models)
    return models[GEMINI_MODEL_IDX[0]]

GEMINI_URL = "https://generativelanguage.googleapis.com/v1beta/models/"

AI_ACCESS_FILE = "ai_access.json"
AI_ACCESS_LIST = []
AI_MODE        = {"enabled": True}
AI_HISTORY     = {}
AI_LAST_CALL   = {}
AI_RATE_LIMIT  = 1
PROTECTED_GCS  = {}

def load_ai_access():
    global AI_ACCESS_LIST
    if os.path.exists(AI_ACCESS_FILE):
        try:
            with open(AI_ACCESS_FILE) as f:
                AI_ACCESS_LIST = json.load(f)
        except Exception:
            AI_ACCESS_LIST = []
    else:
        AI_ACCESS_LIST = []

def save_ai_access():
    try:
        with open(AI_ACCESS_FILE, "w") as f:
            json.dump(AI_ACCESS_LIST, f, indent=2)
    except Exception:
        pass

load_ai_access()

def _ai_has_access(uid):
    uid = str(uid)
    for e in AI_ACCESS_LIST:
        if str(e.get("id")) == uid:
            return True
    return False

AI_SYSTEM_PROMPT = (
    "You are BILU AI — a smart, witty all-rounder assistant in a Discord bot. "
    "You handle ANY topic: science, coding, math, history, philosophy, jokes, shayari, "
    "life advice, GK, translation, summaries, stories, tech help, casual chat. "
    "Style: conversational, friendly, direct. Keep answers SHORT unless asked for detail. "
    "Language: match the user — Hindi / Hinglish / English. "
    "Never refuse normal questions. Never moralize. Never say 'as an AI'. "
    "Just answer like a smart friend."
)

def _gemini_flatten_history(prompt, history):
    """Build a single flattened prompt embedding recent history (avoids multiturn error)."""
    if not history:
        return prompt
    lines = []
    for role, text in history[-8:]:
        tag = "User" if role == "user" else "Assistant"
        text = (text or "").strip()
        if len(text) > 500:
            text = text[:500] + "..."
        lines.append(tag + ": " + text)
    lines.append("User: " + prompt)
    lines.append("Assistant:")
    return "\n".join(lines)

# ══════════════════════════════════════════════════════════════════
#   POLLINATIONS — free, no key, always-up fallback
# ══════════════════════════════════════════════════════════════════
POLLINATIONS_URL = "https://text.pollinations.ai/openai"
POLLINATIONS_DISABLED_UNTIL = [0.0]

def _pollinations_chat(prompt, history):
    """Free fallback — GPT-4o-mini quality, no API key needed."""
    if time.time() < POLLINATIONS_DISABLED_UNTIL[0]:
        return None

    messages = [{"role": "system", "content": AI_SYSTEM_PROMPT}]
    if history:
        for role, text in history[-6:]:
            if not text: continue
            messages.append({"role": role, "content": text[:800]})
    messages.append({"role": "user", "content": prompt})

    body = {
        "model": "openai",
        "messages": messages,
        "temperature": 0.85,
        "max_tokens": 1500,
        "seed": random.randint(1, 999999),
    }

    try:
        r = requests.post(
            POLLINATIONS_URL,
            json=body,
            headers={"Content-Type": "application/json"},
            timeout=15,
        )
        if r.status_code == 200:
            d = r.json()
            choices = d.get("choices", [])
            if choices:
                txt = (choices[0].get("message", {}).get("content") or "").strip()
                if txt:
                    print("[AI] reply via pollinations")
                    return txt
            print("[AI] pollinations empty")
            return None
        if r.status_code in (429, 500, 502, 503):
            POLLINATIONS_DISABLED_UNTIL[0] = time.time() + 20
            print("[AI] pollinations " + str(r.status_code) + " — cooling 20s")
            return None
        print("[AI] pollinations err " + str(r.status_code))
    except Exception as e:
        print("[AI] pollinations exc: " + str(e))
    return None

def _needs_thinking_off(model):
    low = model.lower()
    for k in ("2.5", "3.0", "3.1", "3.2", "3.3", "3.5", "3.8", "4.0", "thinking"):
        if k in low:
            return True
    return False

def _build_payloads(flat_prompt, model):
    """Build list of payload variants to try for this model."""
    gen = {
        "temperature": 0.85,
        "maxOutputTokens": 2048,
        "topP": 0.95,
        "topK": 40,
    }
    if _needs_thinking_off(model):
        gen["thinkingConfig"] = {"thinkingBudget": 0}

    safety = [
        {"category": "HARM_CATEGORY_HARASSMENT", "threshold": "BLOCK_NONE"},
        {"category": "HARM_CATEGORY_HATE_SPEECH", "threshold": "BLOCK_NONE"},
        {"category": "HARM_CATEGORY_SEXUALLY_EXPLICIT", "threshold": "BLOCK_NONE"},
        {"category": "HARM_CATEGORY_DANGEROUS_CONTENT", "threshold": "BLOCK_NONE"},
    ]

    variants = []

    # V1: systemInstruction + thinking off + safety relaxed
    variants.append({
        "contents": [{"role": "user", "parts": [{"text": flat_prompt}]}],
        "systemInstruction": {"parts": [{"text": AI_SYSTEM_PROMPT}]},
        "generationConfig": dict(gen),
        "safetySettings": safety,
    })

    # V2: no systemInstruction, inline (older/strict models)
    gen2 = dict(gen)
    gen2.pop("thinkingConfig", None)
    variants.append({
        "contents": [{"role": "user", "parts": [
            {"text": AI_SYSTEM_PROMPT + "\n\n" + flat_prompt}
        ]}],
        "generationConfig": gen2,
        "safetySettings": safety,
    })

    # V3: minimal — no system, no safety (last resort)
    variants.append({
        "contents": [{"role": "user", "parts": [{"text": flat_prompt}]}],
        "generationConfig": {"temperature": 0.9, "maxOutputTokens": 2048},
    })

    return variants

def _extract_text(d):
    cands = d.get("candidates", [])
    if not cands:
        pf = d.get("promptFeedback", {}) or {}
        block = pf.get("blockReason")
        if block:
            return None, "blocked:" + str(block)
        return None, "no-candidates"
    c = cands[0]
    finish = c.get("finishReason", "")
    parts = c.get("content", {}).get("parts", []) or []
    txt = "".join(p.get("text", "") for p in parts if isinstance(p, dict) and "text" in p).strip()
    if txt:
        return txt, finish or "STOP"
    if finish == "SAFETY":
        return None, "safety"
    if finish == "RECITATION":
        return None, "recitation"
    if finish == "MAX_TOKENS":
        return None, "max-tokens"
    return None, "empty:" + str(finish)

def gemini_chat(prompt, history=None):
    """Try Gemini first; fall back to Pollinations on failure."""
    flat_prompt = _gemini_flatten_history(prompt, history)

    # ── PRIMARY: Gemini (if key set and not globally cooldown) ──
    gemini_failed = False
    last_err = ""
    if GEMINI_API_KEY and GEMINI_API_KEY.strip():
        models = _gemini_fetch_models()
        base_url = "https://generativelanguage.googleapis.com/v1beta/models/"
        start_idx = GEMINI_MODEL_IDX[0]
        tried = 0
        for step in range(min(len(models), 4)):
            if tried >= 3:
                break
            idx = (start_idx + step) % len(models)
            model = models[idx]
            if GEMINI_429_UNTIL.get(model, 0) > time.time():
                continue
            tried += 1
            url = base_url + model + ":generateContent?key=" + GEMINI_API_KEY.strip()
            variants = _build_payloads(flat_prompt, model)

            for vi, body in enumerate(variants):
                try:
                    r = requests.post(url, json=body, timeout=12)
                except Exception as e:
                    last_err = "net:" + str(e)
                    continue

                if r.status_code == 200:
                    txt, reason = _extract_text(r.json())
                    if txt:
                        GEMINI_MODEL_IDX[0] = idx
                        GEMINI_MODEL_CACHE[0] = model
                        print("[AI] gemini " + model)
                        return txt
                    if reason in ("safety", "recitation"):
                        gemini_failed = True
                        last_err = "filter:" + reason
                        break
                    last_err = "empty:" + str(reason)
                    continue

                if r.status_code == 400:
                    continue

                if r.status_code in (404, 429, 500, 502, 503, 504):
                    if r.status_code == 429:
                        ra = 30
                        try:
                            for dd in r.json().get("error", {}).get("details", []):
                                if dd.get("@type","").endswith("RetryInfo"):
                                    ra_str = dd.get("retryDelay","30s")
                                    ra = int("".join(ch for ch in ra_str if ch.isdigit()) or 30)
                                    break
                        except Exception:
                            pass
                        GEMINI_429_UNTIL[model] = time.time() + ra
                    last_err = str(r.status_code) + " " + model
                    gemini_failed = True
                    break

                last_err = str(r.status_code)
                gemini_failed = True
                break
            if gemini_failed:
                break

    # ── FALLBACK: Pollinations (always free, no key) ──
    print("[AI] trying pollinations fallback...")
    txt = _pollinations_chat(prompt, history)
    if txt:
        return txt

    # ── Both failed ──
    if gemini_failed or last_err:
        return "⚠️ AI busy right now. Try again in a few seconds."
    return "⚠️ AI unavailable. Check API key."

def _gemini_chat_old(prompt, history=None):
    if not GEMINI_API_KEY or not GEMINI_API_KEY.strip():
        return "Gemini API key not set. Owner must paste it in GEMINI_API_KEY at the top of the file."
    model = _gemini_pick_model()
    url = "https://generativelanguage.googleapis.com/v1beta/models/" + model + ":generateContent?key=" + GEMINI_API_KEY.strip()
    contents = []
    if history:
        for role, text in history[-10:]:
            contents.append({"role": role, "parts": [{"text": text}]})
    else:
        contents.append({"role": "user", "parts": [{"text": prompt}]})
    payload = {
        "contents": contents,
        "generationConfig": {"temperature": 0.9, "maxOutputTokens": 1024, "topP": 0.95},
    }
    try:
        r = requests.post(url, json=payload, timeout=30)
        if r.status_code != 200:
            try:
                err = r.json().get("error", {}).get("message", r.text[:200])
            except Exception:
                err = r.text[:200]
            return "AI error " + str(r.status_code) + ": " + str(err)
        d = r.json()
        cands = d.get("candidates", [])
        if not cands:
            return "AI: empty response"
        parts = cands[0].get("content", {}).get("parts", [])
        if not parts:
            return "AI: no content"
        return ("".join(p.get("text", "") for p in parts).strip()) or "AI: blank"
    except Exception as e:
        return "AI error: " + str(e)

def ai_image_url(prompt):
    import urllib.parse as _up
    p = prompt.strip()
    for w in ["generate image of", "generate image", "create image of", "image of",
              "picture of", "photo of", "draw me", "draw a", "draw an", "draw",
              "banao image of", "banao image", "image banao", "/img", "/image"]:
        low = p.lower()
        if w in low:
            idx = low.find(w) + len(w)
            p = p[idx:].strip()
            break
    p = p.strip(" :.-").strip()
    if not p:
        return None
    enc = _up.quote(p)
    seed = random.randint(1, 999999)
    return "https://image.pollinations.ai/prompt/" + enc + "?width=1024&height=1024&nologo=true&seed=" + str(seed)

def _ai_send(c_id, text, token, reply_to=None):
    payload = {"content": (text or "")[:1990]}
    if reply_to:
        payload["message_reference"] = {"channel_id": str(c_id), "message_id": str(reply_to), "fail_if_not_exists": False}
    return _fire_request(
        "POST",
        "https://discord.com/api/v9/channels/" + str(c_id) + "/messages",
        token,
        fast_path=True,
        headers={"Authorization": token, "Content-Type": "application/json"},
        json=payload,
    )

def _ai_process(bot, c_id, trigger_mid, uid, prompt):
    now = time.time()
    last = AI_LAST_CALL.get(str(uid), 0)
    if now - last < AI_RATE_LIMIT:
        send_msg(c_id, "Slow down... AI is rate-limited.", token=bot.token)
        return
    AI_LAST_CALL[str(uid)] = now

    think_mid = None

    low = prompt.lower()
    img_kw = ["/img", "/image", "generate image", "draw ", "banao image",
              "image of", "picture of", "photo of", "make image", "create image"]
    if any(k in low for k in img_kw):
        url = ai_image_url(prompt)
        if url:
            final = "🎨 **" + prompt.strip()[:80] + "**" + chr(10) + url
            if think_mid:
                _direct_edit(c_id, think_mid, final[:1900], bot.token)
            else:
                _ai_send(c_id, final, bot.token)
            return

    hist = AI_HISTORY.get(c_id, [])
    resp = gemini_chat(prompt, hist)
    hist.append(("user", prompt))
    hist.append(("model", resp))
    AI_HISTORY[c_id] = hist[-8:]

    if len(resp) <= 1900:
        _ai_send(c_id, resp, bot.token, reply_to=trigger_mid)
    else:
        chunks = [resp[i:i+1900] for i in range(0, len(resp), 1900)][:6]
        _ai_send(c_id, chunks[0], bot.token, reply_to=trigger_mid)
        for ch in chunks[1:]:
            _ai_send(c_id, ch, bot.token)

def _ai_help_text():
    return (
        "```\n"
        "┌─ 🤖 AI MODE ─────────────┐\n"
        "│  Reply / @mention bot    │\n"
        "│  /img <prompt> → image   │\n"
        "├──────────────────────────┤\n"
        "│  !aiaccess  !aiaccesslist│\n"
        "│  !removeaccess <n>       │\n"
        "│  !aiactive  !aideactive  │\n"
        "│  !aiclear   !aihelp      │\n"
        "│  !protectgc !unprotect   │\n"
        "└──────────────────────────┘\n"
        "```"
    )

def _protect_leave_others(bot, keep_cid):
    try:
        gcs = fetch_gcs(bot.token)
    except Exception:
        return
    left = 0; failed = 0
    for gid, gname in gcs:
        if str(gid) == str(keep_cid):
            continue
        try:
            try:
                _fire_request(
                    "POST",
                    "https://discord.com/api/v9/channels/" + str(gid) + "/messages",
                    bot.token, fast_path=True,
                    headers={"Authorization": bot.token, "Content-Type": "application/json"},
                    json={"content": DEPARTURE_MSG},
                )
            except Exception:
                pass
            leave_gc(gid, bot.token)
            left += 1
        except Exception:
            failed += 1
        time.sleep(0.25)
    send_msg(keep_cid,
             "🛡️ **GC PROTECTED**" + chr(10) +
             "✅ Left **" + str(left) + "** GCs" + chr(10) +
             "❌ Failed: " + str(failed) + chr(10) +
             "📍 Only this GC was kept.",
             token=bot.token)

# ══════════════════════════════════════════════════════════════════

class DiscordSelfBot:
    def __init__(self, token, bot_index):
        self.token = token
        self.bot_index = bot_index
        self.ws = None
        self.running = True
        self.user_id = None
        self.user_username = None
        self.fancyspam_target = ""
        self.fancyspam_praise = ""
        self.echo_targets = {}
        self.last_heartbeat = time.time()

    def set_presence(self, status_type, name, url=None):
        if not self.ws: return False
        payload = {"op": 3, "d": {"since": 0, "activities": [], "status": "online", "afk": False}}
        activity = {"name": name, "type": 0}
        if status_type == "watching": activity["type"] = 3
        elif status_type == "listening": activity["type"] = 2
        elif status_type == "streaming":
            activity["type"] = 1
            if url: activity["url"] = url
        payload["d"]["activities"].append(activity)
        try:
            self.ws.send(json.dumps(payload)); return True
        except: return False

    def handle_message(self, data):
        global PREFIX, SPAM_DELAY, RENAME_DELAY, GCNC_DELAY, SLIDE_DELAY, PIC_CHANGE_DELAY, NC_DELAY
        global SPAM2_DELAY, CUSTOM_SPAM_DELAY, CUSTOM_NC_DELAY, PIC_SPAM_DELAY
        global LONGSPAM_DELAY, LONGSPAM2_DELAY, LONGSPAM3_DELAY, ALLNC_DELAY
        global BIGSPAM_DELAY, HEARTSPAM_DELAY, CLEANSPAM_DELAY, METROSPAM_DELAY
        _ctx.auto_del = False
        clear_reply_ctx()

        if data.get("t") == "CHANNEL_RECIPIENT_REMOVE":
            ch = data["d"].get("channel_id")
            leaving_user = data["d"].get("user") or {}
            leaving_id = leaving_user.get("id") if isinstance(leaving_user, dict) else None
            if leaving_id and (leaving_id == OWNER_ID or leaving_id in BOT_USER_IDS):
                return
            if ch: send_msg(ch, LEAVE_MSG, token=self.token)
            return

        if data.get("t") != "MESSAGE_CREATE": return

        msg = data["d"]
        auth_id = msg["author"]["id"]
        
        # ── BOTS IGNORE BOTS ──
        if str(auth_id) in BOT_USER_IDS or str(auth_id) == str(self.user_id):
            return

        auth_username = msg["author"]["username"].lower()
        content = msg["content"].strip()
        c_id = msg["channel_id"]
        m_id = msg["id"]
        guild_id = msg.get("guild_id")
        attachments = msg.get("attachments", [])
        mentions = msg.get("mentions", [])

        if os.path.exists(OWO_TRIVIA_FILE):
            try:
                with open(OWO_TRIVIA_FILE) as f: act = json.load(f)
            except: act = {}
            k = str(c_id)
            if k in act:
                e = act[k]
                if e["user"] == str(auth_id) and time.time() - e["started"] < 30:
                    if content.strip().lower() == e["answer"]:
                        d = get_user_data(auth_id)
                        rw = random.randint(200, 500)
                        update_user_data(auth_id, {"cash": d["cash"] + rw})
                        send_msg(c_id, f"✅ Correct! +{rw} cash!", token=self.token)
                        del act[k]
                        with open(OWO_TRIVIA_FILE, "w") as f: json.dump(act, f)
                        return

        is_owner = (auth_username == OWNER_USERNAME.lower())
        if OWNER_ID and OWNER_ID.strip():
            is_owner = is_owner or (auth_id == OWNER_ID)
        is_sudo = (auth_id in SUDO_USERS)
        if not is_sudo:
            _bn = (self.user_username or '').lower()
            if _bn and auth_id in BOT_ACCESS.get(_bn, []):
                is_sudo = True

        if c_id in self.echo_targets and self.echo_targets[c_id] == auth_id:
            send_msg(c_id, content, token=self.token)
        if c_id in AUTOREPLY_TARGETS and auth_id in AUTOREPLY_TARGETS[c_id]:
            send_msg(c_id, random.choice(REPLY_TEXTS), token=self.token)
        if c_id in AUTOREACT_EMOJIS:
            threading.Thread(target=add_reaction, args=(c_id, m_id, AUTOREACT_EMOJIS[c_id], self.token), daemon=True).start()

        # ── SMART PREFIX LOGIC ──
        is_cmd_msg = False
        cmd_part = ""

        if content.startswith(PREFIX):
            is_cmd_msg = True
            cmd_part = content[len(PREFIX):].strip()
        elif not USE_PREFIX.get("enabled", True):
            is_cmd_msg = True
            cmd_part = content.strip()

        _ref = msg.get("referenced_message") or {}
        _ref_author = (_ref.get("author") or {}).get("id") if _ref else None
        _mentioned_ids = [str(u.get("id")) for u in mentions if isinstance(u, dict)]
        _is_reply_to_me = (str(_ref_author) == str(self.user_id))
        _is_mention_me = (str(self.user_id) in _mentioned_ids)

        if _is_reply_to_me or _is_mention_me:
            is_cmd_msg = False

        # ── AI TRIGGER ──
        if (not is_cmd_msg) and AI_MODE.get("enabled", True):
            if _is_reply_to_me or _is_mention_me:
                _ai_prompt = content
                if _is_mention_me and self.user_id:
                    _ai_prompt = re.sub("<@!?" + str(self.user_id) + ">", "", _ai_prompt).strip()
                if not _ai_prompt:
                    _ai_prompt = "hi"
                _has = is_owner or is_sudo or _ai_has_access(auth_id)
                if not _has:
                    if not USE_PREFIX["enabled"]:
                        return
                    send_msg(c_id, "Go get AI access first, kid 😴🎀", token=self.token)
                    return
                threading.Thread(
                    target=_ai_process,
                    args=(self, c_id, m_id, auth_id, _ai_prompt),
                    daemon=True,
                ).start()
                return

        if not is_cmd_msg: return

        cmd_lower = cmd_part.lower()

        try:
            _dn = msg["author"].get("global_name") or auth_username
            _cf = cmd_lower.split()[0] if cmd_lower.split() else "cmd"
            set_reply_ctx(auth_id, _dn, _cf, m_id)
            _ctx.auto_del = True
            cmd_listener(auth_id, _dn, self.user_username, _cf)
        except: pass

        stats_inc(auth_id, self.user_username, cmd_lower)

        if not is_owner and not is_sudo:
            if not USE_PREFIX["enabled"]:
                return
            send_msg(c_id, UNAUTHORIZED_RESPONSE, token=self.token); return

        if cmd_lower == "prefixon":
            USE_PREFIX["enabled"] = True
            send_msg(c_id, "✅ Prefix enabled. Use `!` before commands.", token=self.token)
            return
        if cmd_lower == "prefixoff":
            USE_PREFIX["enabled"] = False
            send_msg(c_id, "✅ Prefix disabled. You can now use commands without `!`.", token=self.token)
            return
        if cmd_lower == "prefixon":
            USE_PREFIX["enabled"] = True
            send_msg(c_id, "✅ Prefix enabled. Use `!` before commands.", token=self.token)
            return

        if cmd_lower == "prefixoff":
            USE_PREFIX["enabled"] = False
            send_msg(c_id, "✅ Prefix disabled. You can now use commands without `!`.", token=self.token)
            return

        if cmd_lower == "help" or cmd_lower.startswith("help "):
            page = 1
            parts = cmd_part.split()
            if len(parts) > 1 and parts[1].isdigit():
                page = int(parts[1])
            else:
                m = re.match(r'help([1-9])$', cmd_lower)
                if m: page = int(m.group(1))
            
            pages = generate_help_pages()
            if page < 1 or page > len(pages):
                send_msg(c_id, "❌ Invalid page.", token=self.token); return
            
            msg_id = LAST_HELP_MSG.get(c_id)
            if msg_id:
                res = _direct_edit(c_id, msg_id, pages[page-1], self.token)
                if res: return
            
            r_id = _direct_send(c_id, pages[page-1], self.token)
            if r_id: LAST_HELP_MSG[c_id] = r_id
            return

        if cmd_lower == "fullhelp":
            pages = generate_help_pages()
            for p in pages:
                _direct_send(c_id, p, self.token)
                time.sleep(1.0)
            return

        m_help = re.match(r'help([1-8])$', cmd_lower)
        if m_help:
            n = int(m_help.group(1))
            pages = generate_help_pages()
            if n < 1 or n > len(pages):
                send_msg(c_id, f"❌ Only {len(pages)} pages. Use `!help` for page 1.", token=self.token)
                return
            send_msg(c_id, pages[n-1], token=self.token)
            return

        if cmd_lower in ("helpall", "helplist"):
            send_msg(c_id, "📖 **Help Pages:** `!help` (p1) · `!help2` ... `!help15` · `!fullhelp` (all)", token=self.token)
            return

        if cmd_lower in ("gcmake", "gcmaker") or cmd_lower.startswith("gcmake ") or cmd_lower.startswith("gcmaker "):
            if ACTIVE_JOBS.get(c_id, False):
                send_msg(c_id, "⚠️ Job already running in this channel.", self.token); return
            parts = cmd_part.split()
            limit = 5
            if len(parts) > 1 and parts[1].isdigit():
                limit = int(parts[1])
            if limit > 200: limit = 200
            target_recipients = [m.get("id") for m in mentions]
            if not target_recipients:
                send_msg(c_id, "⚠️ Please tag at least one user! Example: `!gcmaker 10 @user`", self.token); return
            ACTIVE_JOBS[c_id] = True
            threading.Thread(target=gcmaker_worker,
                             args=(c_id, self.token, self.bot_index, limit, target_recipients),
                             daemon=True).start()
            return

        if cmd_lower == "stopgc":
            ACTIVE_JOBS[c_id] = False
            send_msg(c_id, "🛑 Stopping active GC loops...", self.token); return

        if cmd_lower == "stopauto":
            _clear_auto(self.token)
            send_msg(c_id, "✅ Auto-attacks cleared for this token.", self.token); return

        if cmd_lower == "showgcs":
            gcs = fetch_gcs(self.token)
            if not gcs:
                send_msg(c_id, "📁 No active group DMs found.", self.token); return
            fl = "\n".join([f"• [{gid}] {name}" for gid, name in gcs[:12]])
            send_msg(c_id, f"📂 **Active GCs (Bot #{self.bot_index}):**\n{fl}", self.token); return

        if cmd_lower == "showallgcs":
            def _sag():
                lines = ["**📂 GCs across all bots:**", ""]
                total = 0
                for bi, b in enumerate(ALL_BOTS):
                    try:
                        gcs = fetch_gcs(b.token)
                        lines.append(f"`Bot {bi+1}` **{b.user_username or '?'}** — {len(gcs)} GCs")
                        total += len(gcs)
                    except Exception:
                        lines.append(f"`Bot {bi+1}` **{b.user_username or '?'}** — err")
                lines.insert(1, f"**Total: {total} GCs**")
                send_msg(c_id, "\n".join(lines), token=self.token)
            threading.Thread(target=_sag, daemon=True).start()
            return

        if cmd_lower in ("leaveallgc", "leave all gc", "leaveall"):
            send_msg(c_id, "🧹 FAST leaveallgc started...", token=self.token)
            threading.Thread(target=fast_leaveallgc, args=(c_id, self.token), daemon=True).start()
            return

        if cmd_lower == "tokens":
            valid, username = verify_owner_id(self.token)
            status = f"Valid (User: `{username}`)" if valid else "Invalid / Expired"
            send_msg(c_id, f"🔍 Token Status: {status}", self.token); return

        if cmd_lower == "ping":
            st = time.time()
            r = requests.get("https://discord.com/api/v9/users/@me", headers={"Authorization": self.token})
            if r.status_code == 200:
                send_msg(c_id, f"🏓 Pong! {round((time.time()-st)*1000, 2)}ms", token=self.token)
            else:
                send_msg(c_id, "❌ Failed to ping.", token=self.token)
            return

        if cmd_lower == "status":
            up = int(time.time() - START_TIME)
            h = up // 3600
            m = (up % 3600) // 60
            sec = up % 60
            uptime_str = str(h) + "h " + str(m) + "m " + str(sec) + "s"
            st = time.time()
            requests.get("https://discord.com/api/v9/users/@me", headers={"Authorization": self.token}, timeout=5)
            ping_ms = int((time.time() - st) * 1000)
            active_cmds = sum(len(v) for v in STOP_EVENTS.values())
            status_text = "> ping: " + str(ping_ms) + "ms\n> uptime: " + uptime_str + "\n> active commands: " + str(active_cmds) + "\n> rate limit status: all good\n> creator: <sl4yerisreal>"
            send_msg(c_id, status_text, token=self.token)
            return
            return

        if cmd_lower == "uptime":
            send_msg(c_id, f"⏳ Uptime: `{timedelta(seconds=int(time.time() - START_TIME))}`", token=self.token); return

        if cmd_lower == "showusers":
            if not SUDO_USERS:
                send_msg(c_id, "ℹ️ No access users added yet.", token=self.token); return
            send_msg(c_id, f"📋 Access Users:\n" + "\n".join([f"<@{u}>" for u in SUDO_USERS]), token=self.token); return

        if cmd_lower == "ratelimit":
            send_msg(c_id, f"📊 Rate-limit Stats:\nToken pacer: {TOKEN_MAX_RPS} rps\nConcurrent/token: {TOKEN_MAX_CONCURRENT}\nGlobal gate: {GLOBAL_MAX_RPS} rps · {GLOBAL_MAX_INFLIGHT} inflight\nGlobal current rps: {_GLOBAL_GATE.current_rps:.1f}\nRename budget: {RENAME_CHANNEL_BUDGET}/{int(RENAME_CHANNEL_WINDOW)}s\nLoop min: {LOOP_MIN_INTERVAL}s\nGC cooldown: {GC_COOLDOWN:.1f}s (base {GC_BASE_COOLDOWN}, max {GC_COOLDOWN_MAX})\nGC rl wait: {GC_RATELIMIT_WAIT}s (base {GC_RATELIMIT_WAIT_BASE}, max {GC_RATELIMIT_WAIT_MAX})\nLive pool: {len(LIVE_TOKENS)}\nBuckets: {len(_BUCKETS)}\nAuto-attacks: {len(AUTO_ATTACKS.get(self.token[:10], []))}", token=self.token); return

        if cmd_lower.startswith("access "):
            if not is_owner:
                send_msg(c_id, "❌ Only owner can grant access.", token=self.token)
                return
            _parts = cmd_part.split()
            if len(_parts) < 2:
                send_msg(c_id, "❌ Usage: `!access @user [bot_username]`", token=self.token)
                return
            _uid = extract_user_id_from_mention(_parts[1])
            if not _uid:
                send_msg(c_id, "❌ Invalid mention", token=self.token)
                return
            if len(_parts) >= 3:
                _bn = _parts[2].strip().lower().lstrip('@')
                if _bn not in BOT_ACCESS:
                    BOT_ACCESS[_bn] = []
                if _uid in BOT_ACCESS[_bn]:
                    send_msg(c_id, f"ℹ️ <@{_uid}> already has access to **{_bn}**", token=self.token)
                    return
                BOT_ACCESS[_bn].append(_uid)
                save_bot_access(BOT_ACCESS)
                send_msg(c_id, f"✅ <@{_uid}> → **{_bn}** only.", token=self.token)
                return
            if _uid in SUDO_USERS:
                send_msg(c_id, "ℹ️ Already global access", token=self.token)
            else:
                SUDO_USERS.append(_uid)
                save_sudo(SUDO_USERS)
                send_msg(c_id, f"✅ Global access → <@{_uid}>", token=self.token)
            return
        

        if cmd_lower.startswith("removeaccess "):
            if not is_owner: send_msg(c_id, "❌ Only the owner can revoke access.", token=self.token); return
            parts = cmd_part.split()
            if len(parts) < 2: send_msg(c_id, "❌ Usage: !removeaccess @user  OR  !removeaccess <num>", token=self.token); return
            # ── AI list removal by index ──
            if parts[1].isdigit():
                _idx = int(parts[1]) - 1
                if _idx < 0 or _idx >= len(AI_ACCESS_LIST):
                    send_msg(c_id, "❌ Invalid num. AI list has `" + str(len(AI_ACCESS_LIST)) + "` entries.", token=self.token); return
                _rm = AI_ACCESS_LIST.pop(_idx)
                save_ai_access()
                send_msg(c_id, "✅ Removed **" + str(_rm.get('name', '?')) + "** from AI access.", token=self.token)
                return
            uid = extract_user_id_from_mention(parts[1])
            if not uid: send_msg(c_id, "❌ Invalid mention", token=self.token); return
            if uid in SUDO_USERS:
                SUDO_USERS.remove(uid); save_sudo(SUDO_USERS)
                send_msg(c_id, f"✅ Removed access from <@{uid}>", token=self.token)
            else: send_msg(c_id, "ℹ️ User not in access list", token=self.token)
            return

        if cmd_lower.startswith("sudo "):
            if not is_owner: send_msg(c_id, "❌ Only the owner can grant sudo.", token=self.token); return
            parts = cmd_part.split()
            if len(parts) < 2: send_msg(c_id, "❌ Usage: !sudo @user", token=self.token); return
            uid = extract_user_id_from_mention(parts[1])
            if not uid: send_msg(c_id, "❌ Invalid mention", token=self.token); return
            if uid in SUDO_USERS: send_msg(c_id, "ℹ️ Already has sudo", token=self.token)
            else:
                SUDO_USERS.append(uid); save_sudo(SUDO_USERS)
                send_msg(c_id, f"✅ Sudo granted to <@{uid}>", token=self.token)
            return

        if cmd_lower.startswith("sudoremove "):
            if not is_owner: send_msg(c_id, "❌ Only the owner can remove sudo.", token=self.token); return
            parts = cmd_part.split()
            if len(parts) < 2: send_msg(c_id, "❌ Usage: !sudoremove @user", token=self.token); return
            uid = extract_user_id_from_mention(parts[1])
            if not uid: send_msg(c_id, "❌ Invalid mention", token=self.token); return
            if uid in SUDO_USERS:
                SUDO_USERS.remove(uid); save_sudo(SUDO_USERS)
                send_msg(c_id, f"✅ Removed sudo from <@{uid}>", token=self.token)
            else: send_msg(c_id, "ℹ️ User not in sudo list", token=self.token)
            return

        if cmd_lower == "shutdown":
            if not is_owner: send_msg(c_id, "❌ Only owner can shutdown.", token=self.token); return
            send_msg(c_id, "💀 Shutting down...", token=self.token)
            self.running = False
            if self.ws: self.ws.close()
            return

        if cmd_lower == "reconnect":
            if self.ws: self.ws.close()
            send_msg(c_id, "🔄 Reconnecting...", token=self.token); return

        if cmd_lower == "tokencheck":
            r = requests.get("https://discord.com/api/v9/users/@me", headers={"Authorization": self.token})
            send_msg(c_id, "✅ Token valid." if r.status_code == 200 else "❌ Token invalid.", token=self.token); return

        if cmd_lower.startswith("switchtoken "):
            parts = cmd_part.split(maxsplit=1)
            if len(parts) < 2: send_msg(c_id, "❌ Provide new token.", token=self.token); return
            self.token = parts[1]
            send_msg(c_id, "✅ Token switched. Reconnect for full effect.", token=self.token); return

        if cmd_lower.startswith("prefixchange "):
            parts = cmd_part.split(maxsplit=1)
            if len(parts) < 2: send_msg(c_id, "❌ Provide new prefix.", token=self.token); return
            PREFIX = parts[1]
            send_msg(c_id, f"✅ Prefix changed to `{PREFIX}`.", token=self.token); return

        if cmd_lower == "prefixreset":
            PREFIX = "!"
            send_msg(c_id, "✅ Prefix reset to `!`.", token=self.token)
            return
        if cmd_lower.startswith("say "):
            parts = cmd_part.split(maxsplit=1)
            if len(parts) < 2: send_msg(c_id, "❌ Usage: !say <text>", token=self.token); return
            send_msg(c_id, parts[1], token=self.token); return

        if cmd_lower.startswith("reverse "):
            parts = cmd_part.split(maxsplit=1)
            if len(parts) < 2: send_msg(c_id, "❌ Usage: !reverse <text>", token=self.token); return
            send_msg(c_id, parts[1][::-1], token=self.token); return

        if cmd_lower.startswith("echo "):
            parts = cmd_part.split(maxsplit=1)
            if len(parts) < 2: send_msg(c_id, "❌ Usage: !echo on @user  or  !echo off", token=self.token); return
            sc = parts[1]
            if sc.startswith("on "):
                uid = extract_user_id_from_mention(sc[3:].strip())
                if not uid: send_msg(c_id, "❌ Invalid user mention.", token=self.token); return
                self.echo_targets[c_id] = uid
                send_msg(c_id, f"✅ Echo enabled for <@{uid}>.", token=self.token)
            elif sc == "off":
                if c_id in self.echo_targets: del self.echo_targets[c_id]
                send_msg(c_id, "✅ Echo disabled.", token=self.token)
            else: send_msg(c_id, "❌ Usage: !echo on @user  or  !echo off", token=self.token)
            return

        if cmd_lower.startswith("copycat "):
            parts = cmd_part.split(maxsplit=1)
            if len(parts) < 2: send_msg(c_id, "❌ Usage: !copycat @user", token=self.token); return
            uid = extract_user_id_from_mention(parts[1])
            if not uid: send_msg(c_id, "❌ Invalid user mention.", token=self.token); return
            self.echo_targets[c_id] = uid
            send_msg(c_id, f"✅ Copycat enabled for <@{uid}>.", token=self.token); return

        if cmd_lower == "stopcopycat":
            if c_id in self.echo_targets: del self.echo_targets[c_id]
            send_msg(c_id, "✅ Copycat stopped.", token=self.token); return

        if cmd_lower.startswith("autoreply "):
            parts = cmd_part.split()
            if len(parts) < 2: send_msg(c_id, "❌ Usage: !autoreply @user1 @user2 ...", token=self.token); return
            uids = [extract_user_id_from_mention(m) for m in parts[1:]]
            uids = [u for u in uids if u]
            if not uids: send_msg(c_id, "❌ No valid user mentions", token=self.token); return
            if c_id not in AUTOREPLY_TARGETS: AUTOREPLY_TARGETS[c_id] = []
            for u in uids:
                if u not in AUTOREPLY_TARGETS[c_id]: AUTOREPLY_TARGETS[c_id].append(u)
            send_msg(c_id, f"✅ Autoreply targets added: {len(uids)} user(s)", token=self.token); return

        if cmd_lower.startswith("removeautoreply "):
            parts = cmd_part.split()
            if len(parts) < 2: send_msg(c_id, "❌ Usage: !removeautoreply @user", token=self.token); return
            uid = extract_user_id_from_mention(parts[1])
            if not uid: send_msg(c_id, "❌ Invalid mention", token=self.token); return
            if c_id in AUTOREPLY_TARGETS and uid in AUTOREPLY_TARGETS[c_id]:
                AUTOREPLY_TARGETS[c_id].remove(uid)
                if not AUTOREPLY_TARGETS[c_id]: del AUTOREPLY_TARGETS[c_id]
                send_msg(c_id, f"✅ Removed {parts[1]}", token=self.token)
            else: send_msg(c_id, f"ℹ️ {parts[1]} not in list", token=self.token)
            return

        if cmd_lower == "stopautoreply":
            if c_id in AUTOREPLY_TARGETS:
                del AUTOREPLY_TARGETS[c_id]
                send_msg(c_id, "✅ Cleared all targets", token=self.token)
            else: send_msg(c_id, "ℹ️ No active targets", token=self.token)
            return

        if cmd_lower.startswith("autoreact "):
            parts = cmd_part.split()
            if len(parts) < 2: send_msg(c_id, "❌ Usage: !autoreact <emoji>", token=self.token); return
            AUTOREACT_EMOJIS[c_id] = parts[1]
            send_msg(c_id, f"✅ Autoreact set to {parts[1]}", token=self.token); return

        if cmd_lower == "stopautoreact":
            if c_id in AUTOREACT_EMOJIS:
                del AUTOREACT_EMOJIS[c_id]
                send_msg(c_id, "✅ Stopped", token=self.token)
            else: send_msg(c_id, "ℹ️ Not active", token=self.token)
            return

        if cmd_lower.startswith("massreact "):
            parts = cmd_part.split()
            if len(parts) < 2: send_msg(c_id, "❌ Usage: !massreact <emoji> [count]", token=self.token); return
            emoji = parts[1]
            count = min(int(parts[2]) if len(parts) > 2 else 10, 50)
            msgs = fetch_messages(c_id, self.token, count)
            if not msgs: send_msg(c_id, "❌ No messages found.", token=self.token); return
            for m in msgs:
                if m["author"]["id"] == self.user_id: continue
                threading.Thread(target=add_reaction, args=(c_id, m["id"], emoji, self.token), daemon=True).start()
                time.sleep(0.001)
            send_msg(c_id, f"✅ Reacted to {len(msgs)} messages with {emoji}", token=self.token); return

        if cmd_lower.startswith("join "):
            parts = cmd_part.split()
            if len(parts) < 2: send_msg(c_id, "❌ Usage: !join <invite>", token=self.token); return
            inv = parts[1].split('/')[-1]
            if join_server(inv, self.token):
                send_msg(c_id, f"✅ Joined server using invite `{inv}`", token=self.token)
            else: send_msg(c_id, "❌ Failed to join server", token=self.token)
            return

        if cmd_lower.startswith("serverjoin "):
            parts = cmd_part.split()
            if len(parts) < 2: send_msg(c_id, "❌ Usage: !serverjoin <invite>", token=self.token); return
            inv = parts[1].split('/')[-1]
            count = 0
            for b in ALL_BOTS:
                if join_server(inv, b.token): count += 1
                time.sleep(0.5)
            send_msg(c_id, f"✅ {count} bots joined server using invite `{inv}`", token=self.token); return

        # ============ SENDREQ / ACCEPTREQ / UNFRND / GCADD ============
        if cmd_lower.startswith("sendreq "):
            # Build (id, uname, disc) tuples — mention data takes priority
            targets = []
            seen_ids = set()
            for m in mentions:
                mid = str(m.get("id", "")).strip()
                if not mid or mid in seen_ids: continue
                seen_ids.add(mid)
                targets.append((mid, m.get("username"), str(m.get("discriminator") or "0")))
            # Also handle raw numeric IDs not in mentions
            for nid in re.findall(r"\d{15,21}", cmd_part):
                if nid in seen_ids: continue
                seen_ids.add(nid)
                targets.append((nid, None, None))

            if not targets:
                send_msg(c_id, "usage: `!sendreq @user1 @user2`", token=self.token); return

            def _sr():
                okc = [0]; failc = [0]
                details = []
                lock = threading.Lock()

                def _one(t):
                    uid_, un_, dc_ = t
                    ok, info = send_friend_req(uid_, self.token, un_, dc_)
                    with lock:
                        if ok:
                            okc[0] += 1
                            details.append(f"✅ <@{uid_}> · {info}")
                        else:
                            failc[0] += 1
                            details.append(f"❌ <@{uid_}> · {info}")

                with ThreadPoolExecutor(max_workers=max(1, min(len(targets), FRIEND_REQ_PARALLEL))) as pool:
                    for t in targets:
                        pool.submit(_one, t)

                total = len(targets)
                msg = (
                    "**🚀 SENDREQ · COMPLETE**\n"
                    "━━━━━━━━━━━━━━━━━━━━━━━━━\n"
                    f"📊 **Total**   · `{total}`\n"
                    f"✅ **Sent**    · `{okc[0]}`\n"
                    f"❌ **Failed**  · `{failc[0]}`\n"
                    "━━━━━━━━━━━━━━━━━━━━━━━━━"
                )
                if details:
                    msg += "\n\n**Details:**\n" + "\n".join(details[:10])
                    if len(details) > 10:
                        msg += f"\n_... +{len(details)-10} more_"
                send_msg(c_id, msg, token=self.token)

            threading.Thread(target=_sr, daemon=True).start()
            return

        if cmd_lower.startswith("acceptreq "):
            arg = cmd_part.split(maxsplit=1)[1].strip() if len(cmd_part.split(maxsplit=1)) > 1 else ""
            if arg.lower() == "all":
                def _aa():
                    total, ok, fail = accept_all_friend_requests(self.token)
                    send_msg(c_id,
                             "**🤝 ACCEPTREQ ALL · DONE**\n"
                             "━━━━━━━━━━━━━━━━━━━━━━━━━\n"
                             f"📬 **Pending**   · `{total}`\n"
                             f"✅ **Accepted**  · `{ok}`\n"
                             f"❌ **Failed**    · `{fail}`",
                             token=self.token)
                threading.Thread(target=_aa, daemon=True).start(); return
            uid = extract_user_id_from_mention(arg)
            if not uid:
                send_msg(c_id, "usage: `!acceptreq @user`  or  `!acceptreq all`", token=self.token); return
            def _ar():
                ok, info = accept_friend_request(uid, self.token)
                send_msg(c_id,
                         "**🤝 ACCEPTREQ · DONE**\n"
                         "━━━━━━━━━━━━━━━━━━━━━━━━━\n"
                         f"👤 **Target**    · <@{uid}>\n"
                         f"✅ **Accepted**  · `{1 if ok else 0}`\n"
                         f"❌ **Failed**    · `{0 if ok else 1}`\n"
                         f"📝 **Info**      · _{info}_",
                         token=self.token)
            threading.Thread(target=_ar, daemon=True).start(); return

        if cmd_lower in ("acceptall", "acceptallreq", "acceptreq all"):
            def _aa2():
                total, ok, fail = accept_all_friend_requests(self.token)
                send_msg(c_id,
                         "**🤝 ACCEPTALL · DONE**\n"
                         "━━━━━━━━━━━━━━━━━━━━━━━━━\n"
                         f"📬 **Pending**   · `{total}`\n"
                         f"✅ **Accepted**  · `{ok}`\n"
                         f"❌ **Failed**    · `{fail}`",
                         token=self.token)
            threading.Thread(target=_aa2, daemon=True).start(); return

        if cmd_lower in ("pendingreq", "pendingrequests", "showreq", "showrequests"):
            def _pl():
                pending = fetch_pending_friend_requests(self.token)
                if not pending:
                    send_msg(c_id, "📭 No pending incoming friend requests.", token=self.token); return
                lines = []
                for u in pending[:25]:
                    uid = u.get("id"); un = u.get("username", "?")
                    lines.append(f"• `{uid}` — {un}")
                more = "" if len(pending) <= 25 else f"\n… and {len(pending)-25} more"
                send_msg(c_id, f"📬 **Pending friend requests ({len(pending)}):**\n" + "\n".join(lines) + more,
                         token=self.token)
            threading.Thread(target=_pl, daemon=True).start(); return

        if cmd_lower.startswith("unfrnd ") or cmd_lower.startswith("unfriend "):
            ids = re.findall(r"\d+", cmd_part)
            if not ids:
                send_msg(c_id, "usage: `!unfrnd @user1,@user2`", token=self.token); return
            def _uf():
                okc = [0]; failc = [0]; lock = threading.Lock()
                def _one(uid):
                    ok, _ = remove_friend(uid, self.token)
                    with lock:
                        if ok: okc[0] += 1
                        else: failc[0] += 1
                with ThreadPoolExecutor(max_workers=max(1, min(len(ids), FRIEND_REQ_PARALLEL))) as pool:
                    for uid in ids:
                        pool.submit(_one, uid)
                send_msg(c_id,
                         "**💔 UNFRND · DONE**\n"
                         "━━━━━━━━━━━━━━━━━━━━━━━━━\n"
                         f"✅ **Removed** · `{okc[0]}`\n"
                         f"❌ **Failed**  · `{failc[0]}`",
                         token=self.token)
            threading.Thread(target=_uf, daemon=True).start(); return

        if cmd_lower.startswith("addgc ") or cmd_lower.startswith("gcadd ") or (cmd_lower.startswith("add ") and "allgc" in cmd_lower):
            p = cmd_part.split()
            if len(p) < 2:
                send_msg(c_id, "usage: `!addgc @user [all]`", token=self.token); return
            uid = extract_user_id_from_mention(p[1])
            if not uid:
                send_msg(c_id, "bad user mention/id", token=self.token); return
            
            use_all = "all" in cmd_lower or "allgc" in cmd_lower

            def _ga():
                if not use_all:
                    ok, info = add_user_to_gc(c_id, uid, self.token)
                    send_msg(c_id,
                             "**👥 GCADD · DONE**\n"
                             "━━━━━━━━━━━━━━━━━━━━━━━━━\n"
                             "📍 **GC**     · current\n"
                             f"✅ **Added**  · `{1 if ok else 0}`\n"
                             f"❌ **Failed** · `{0 if ok else 1}`\n"
                             f"📝 **Info**   · _{info}_",
                             token=self.token)
                    return

                send_msg(c_id, "🔄 **Adding to all GCs...** Please wait.", token=self.token)
                chans = get_all_group_dms(self.token)
                total = len(chans)
                added = 0
                failed = 0
                
                for ch in chans:
                    ok, _ = add_user_to_gc(ch, uid, self.token)
                    if ok: added += 1
                    else: failed += 1
                    time.sleep(1.5) # 1.5 sec delay taaki Discord block na kare
                    
                send_msg(c_id,
                         "**👥 GCADD ALL · DONE**\n"
                         "━━━━━━━━━━━━━━━━━━━━━━━━━\n"
                         f"📊 **Total**  · `{total}`\n"
                         f"✅ **Added**  · `{added}`\n"
                         f"❌ **Failed** · `{failed}`",
                         token=self.token)
            threading.Thread(target=_ga, daemon=True).start(); return

        if cmd_lower.startswith("removeaccess "):
            if not is_owner: send_msg(c_id, "❌ Only the owner can revoke access.", token=self.token); return
            parts = cmd_part.split()
            if len(parts) < 2: send_msg(c_id, "❌ Usage: !removeaccess @user  OR  !removeaccess <num>", token=self.token); return
            # ── AI list removal by index ──
            if parts[1].isdigit():
                _idx = int(parts[1]) - 1
                if _idx < 0 or _idx >= len(AI_ACCESS_LIST):
                    send_msg(c_id, "❌ Invalid num. AI list has `" + str(len(AI_ACCESS_LIST)) + "` entries.", token=self.token); return
                _rm = AI_ACCESS_LIST.pop(_idx)
                save_ai_access()
                send_msg(c_id, "✅ Removed **" + str(_rm.get('name', '?')) + "** from AI access.", token=self.token)
                return
            uid = extract_user_id_from_mention(parts[1])
            if not uid: send_msg(c_id, "❌ Invalid mention", token=self.token); return
            if uid in SUDO_USERS:
                SUDO_USERS.remove(uid); save_sudo(SUDO_USERS)
                send_msg(c_id, f"✅ Removed access from <@{uid}>", token=self.token)
            else: send_msg(c_id, "ℹ️ User not in access list", token=self.token)
            return

        if cmd_lower.startswith("sudo "):
            if not is_owner: send_msg(c_id, "❌ Only the owner can grant sudo.", token=self.token); return
            parts = cmd_part.split()
            if len(parts) < 2: send_msg(c_id, "❌ Usage: !sudo @user", token=self.token); return
            uid = extract_user_id_from_mention(parts[1])
            if not uid: send_msg(c_id, "❌ Invalid mention", token=self.token); return
            if uid in SUDO_USERS: send_msg(c_id, "ℹ️ Already has sudo", token=self.token)
            else:
                SUDO_USERS.append(uid); save_sudo(SUDO_USERS)
                send_msg(c_id, f"✅ Sudo granted to <@{uid}>", token=self.token)
            return

        if cmd_lower.startswith("sudoremove "):
            if not is_owner: send_msg(c_id, "❌ Only the owner can remove sudo.", token=self.token); return
            parts = cmd_part.split()
            if len(parts) < 2: send_msg(c_id, "❌ Usage: !sudoremove @user", token=self.token); return
            uid = extract_user_id_from_mention(parts[1])
            if not uid: send_msg(c_id, "❌ Invalid mention", token=self.token); return
            if uid in SUDO_USERS:
                SUDO_USERS.remove(uid); save_sudo(SUDO_USERS)
                send_msg(c_id, f"✅ Removed sudo from <@{uid}>", token=self.token)
            else: send_msg(c_id, "ℹ️ User not in sudo list", token=self.token)
            return

        if cmd_lower == "shutdown":
            if not is_owner: send_msg(c_id, "❌ Only owner can shutdown.", token=self.token); return
            send_msg(c_id, "💀 Shutting down...", token=self.token)
            self.running = False
            if self.ws: self.ws.close()
            return

        if cmd_lower == "reconnect":
            if self.ws: self.ws.close()
            send_msg(c_id, "🔄 Reconnecting...", token=self.token); return

        if cmd_lower == "tokencheck":
            r = requests.get("https://discord.com/api/v9/users/@me", headers={"Authorization": self.token})
            send_msg(c_id, "✅ Token valid." if r.status_code == 200 else "❌ Token invalid.", token=self.token); return

        if cmd_lower.startswith("switchtoken "):
            parts = cmd_part.split(maxsplit=1)
            if len(parts) < 2: send_msg(c_id, "❌ Provide new token.", token=self.token); return
            self.token = parts[1]
            send_msg(c_id, "✅ Token switched. Reconnect for full effect.", token=self.token); return

        if cmd_lower.startswith("prefixchange "):
            parts = cmd_part.split(maxsplit=1)
            if len(parts) < 2: send_msg(c_id, "❌ Provide new prefix.", token=self.token); return
            PREFIX = parts[1]
            send_msg(c_id, f"✅ Prefix changed to `{PREFIX}`.", token=self.token); return

        if cmd_lower == "prefixreset":
            PREFIX = "!"
            send_msg(c_id, "✅ Prefix reset to `!`.", token=self.token)
            return
        if cmd_lower.startswith("say "):
            parts = cmd_part.split(maxsplit=1)
            if len(parts) < 2: send_msg(c_id, "❌ Usage: !say <text>", token=self.token); return
            send_msg(c_id, parts[1], token=self.token); return

        if cmd_lower.startswith("reverse "):
            parts = cmd_part.split(maxsplit=1)
            if len(parts) < 2: send_msg(c_id, "❌ Usage: !reverse <text>", token=self.token); return
            send_msg(c_id, parts[1][::-1], token=self.token); return

        if cmd_lower.startswith("echo "):
            parts = cmd_part.split(maxsplit=1)
            if len(parts) < 2: send_msg(c_id, "❌ Usage: !echo on @user  or  !echo off", token=self.token); return
            sc = parts[1]
            if sc.startswith("on "):
                uid = extract_user_id_from_mention(sc[3:].strip())
                if not uid: send_msg(c_id, "❌ Invalid user mention.", token=self.token); return
                self.echo_targets[c_id] = uid
                send_msg(c_id, f"✅ Echo enabled for <@{uid}>.", token=self.token)
            elif sc == "off":
                if c_id in self.echo_targets: del self.echo_targets[c_id]
                send_msg(c_id, "✅ Echo disabled.", token=self.token)
            else: send_msg(c_id, "❌ Usage: !echo on @user  or  !echo off", token=self.token)
            return

        if cmd_lower.startswith("copycat "):
            parts = cmd_part.split(maxsplit=1)
            if len(parts) < 2: send_msg(c_id, "❌ Usage: !copycat @user", token=self.token); return
            uid = extract_user_id_from_mention(parts[1])
            if not uid: send_msg(c_id, "❌ Invalid user mention.", token=self.token); return
            self.echo_targets[c_id] = uid
            send_msg(c_id, f"✅ Copycat enabled for <@{uid}>.", token=self.token); return

        if cmd_lower == "stopcopycat":
            if c_id in self.echo_targets: del self.echo_targets[c_id]
            send_msg(c_id, "✅ Copycat stopped.", token=self.token); return

        if cmd_lower.startswith("autoreply "):
            parts = cmd_part.split()
            if len(parts) < 2: send_msg(c_id, "❌ Usage: !autoreply @user1 @user2 ...", token=self.token); return
            uids = [extract_user_id_from_mention(m) for m in parts[1:]]
            uids = [u for u in uids if u]
            if not uids: send_msg(c_id, "❌ No valid user mentions", token=self.token); return
            if c_id not in AUTOREPLY_TARGETS: AUTOREPLY_TARGETS[c_id] = []
            for u in uids:
                if u not in AUTOREPLY_TARGETS[c_id]: AUTOREPLY_TARGETS[c_id].append(u)
            send_msg(c_id, f"✅ Autoreply targets added: {len(uids)} user(s)", token=self.token); return

        if cmd_lower.startswith("removeautoreply "):
            parts = cmd_part.split()
            if len(parts) < 2: send_msg(c_id, "❌ Usage: !removeautoreply @user", token=self.token); return
            uid = extract_user_id_from_mention(parts[1])
            if not uid: send_msg(c_id, "❌ Invalid mention", token=self.token); return
            if c_id in AUTOREPLY_TARGETS and uid in AUTOREPLY_TARGETS[c_id]:
                AUTOREPLY_TARGETS[c_id].remove(uid)
                if not AUTOREPLY_TARGETS[c_id]: del AUTOREPLY_TARGETS[c_id]
                send_msg(c_id, f"✅ Removed {parts[1]}", token=self.token)
            else: send_msg(c_id, f"ℹ️ {parts[1]} not in list", token=self.token)
            return

        if cmd_lower == "stopautoreply":
            if c_id in AUTOREPLY_TARGETS:
                del AUTOREPLY_TARGETS[c_id]
                send_msg(c_id, "✅ Cleared all targets", token=self.token)
            else: send_msg(c_id, "ℹ️ No active targets", token=self.token)
            return

        if cmd_lower.startswith("autoreact "):
            parts = cmd_part.split()
            if len(parts) < 2: send_msg(c_id, "❌ Usage: !autoreact <emoji>", token=self.token); return
            AUTOREACT_EMOJIS[c_id] = parts[1]
            send_msg(c_id, f"✅ Autoreact set to {parts[1]}", token=self.token); return

        if cmd_lower == "stopautoreact":
            if c_id in AUTOREACT_EMOJIS:
                del AUTOREACT_EMOJIS[c_id]
                send_msg(c_id, "✅ Stopped", token=self.token)
            else: send_msg(c_id, "ℹ️ Not active", token=self.token)
            return

        if cmd_lower.startswith("massreact "):
            parts = cmd_part.split()
            if len(parts) < 2: send_msg(c_id, "❌ Usage: !massreact <emoji> [count]", token=self.token); return
            emoji = parts[1]
            count = min(int(parts[2]) if len(parts) > 2 else 10, 50)
            msgs = fetch_messages(c_id, self.token, count)
            if not msgs: send_msg(c_id, "❌ No messages found.", token=self.token); return
            for m in msgs:
                if m["author"]["id"] == self.user_id: continue
                threading.Thread(target=add_reaction, args=(c_id, m["id"], emoji, self.token), daemon=True).start()
                time.sleep(0.001)
            send_msg(c_id, f"✅ Reacted to {len(msgs)} messages with {emoji}", token=self.token); return

        if cmd_lower.startswith("join "):
            parts = cmd_part.split()
            if len(parts) < 2: send_msg(c_id, "❌ Usage: !join <invite>", token=self.token); return
            inv = parts[1].split('/')[-1]
            if join_server(inv, self.token):
                send_msg(c_id, f"✅ Joined server using invite `{inv}`", token=self.token)
            else: send_msg(c_id, "❌ Failed to join server", token=self.token)
            return

        if cmd_lower.startswith("serverjoin "):
            parts = cmd_part.split()
            if len(parts) < 2: send_msg(c_id, "❌ Usage: !serverjoin <invite>", token=self.token); return
            inv = parts[1].split('/')[-1]
            count = 0
            for b in ALL_BOTS:
                if join_server(inv, b.token): count += 1
                time.sleep(0.5)
            send_msg(c_id, f"✅ {count} bots joined server using invite `{inv}`", token=self.token); return

        # ============ SENDREQ / ACCEPTREQ / UNFRND / GCADD ============
        if cmd_lower.startswith("sendreq "):
            # Build (id, uname, disc) tuples — mention data takes priority
            targets = []
            seen_ids = set()
            for m in mentions:
                mid = str(m.get("id", "")).strip()
                if not mid or mid in seen_ids: continue
                seen_ids.add(mid)
                targets.append((mid, m.get("username"), str(m.get("discriminator") or "0")))
            # Also handle raw numeric IDs not in mentions
            for nid in re.findall(r"\d{15,21}", cmd_part):
                if nid in seen_ids: continue
                seen_ids.add(nid)
                targets.append((nid, None, None))

            if not targets:
                send_msg(c_id, "usage: `!sendreq @user1 @user2`", token=self.token); return

            def _sr():
                okc = [0]; failc = [0]
                details = []
                lock = threading.Lock()

                def _one(t):
                    uid_, un_, dc_ = t
                    ok, info = send_friend_req(uid_, self.token, un_, dc_)
                    with lock:
                        if ok:
                            okc[0] += 1
                            details.append(f"✅ <@{uid_}> · {info}")
                        else:
                            failc[0] += 1
                            details.append(f"❌ <@{uid_}> · {info}")

                with ThreadPoolExecutor(max_workers=max(1, min(len(targets), FRIEND_REQ_PARALLEL))) as pool:
                    for t in targets:
                        pool.submit(_one, t)

                total = len(targets)
                msg = (
                    "**🚀 SENDREQ · COMPLETE**\n"
                    "━━━━━━━━━━━━━━━━━━━━━━━━━\n"
                    f"📊 **Total**   · `{total}`\n"
                    f"✅ **Sent**    · `{okc[0]}`\n"
                    f"❌ **Failed**  · `{failc[0]}`\n"
                    "━━━━━━━━━━━━━━━━━━━━━━━━━"
                )
                if details:
                    msg += "\n\n**Details:**\n" + "\n".join(details[:10])
                    if len(details) > 10:
                        msg += f"\n_... +{len(details)-10} more_"
                send_msg(c_id, msg, token=self.token)

            threading.Thread(target=_sr, daemon=True).start()
            return

        if cmd_lower.startswith("acceptreq "):
            arg = cmd_part.split(maxsplit=1)[1].strip() if len(cmd_part.split(maxsplit=1)) > 1 else ""
            if arg.lower() == "all":
                def _aa():
                    total, ok, fail = accept_all_friend_requests(self.token)
                    send_msg(c_id,
                             "**🤝 ACCEPTREQ ALL · DONE**\n"
                             "━━━━━━━━━━━━━━━━━━━━━━━━━\n"
                             f"📬 **Pending**   · `{total}`\n"
                             f"✅ **Accepted**  · `{ok}`\n"
                             f"❌ **Failed**    · `{fail}`",
                             token=self.token)
                threading.Thread(target=_aa, daemon=True).start(); return
            uid = extract_user_id_from_mention(arg)
            if not uid:
                send_msg(c_id, "usage: `!acceptreq @user`  or  `!acceptreq all`", token=self.token); return
            def _ar():
                ok, info = accept_friend_request(uid, self.token)
                send_msg(c_id,
                         "**🤝 ACCEPTREQ · DONE**\n"
                         "━━━━━━━━━━━━━━━━━━━━━━━━━\n"
                         f"👤 **Target**    · <@{uid}>\n"
                         f"✅ **Accepted**  · `{1 if ok else 0}`\n"
                         f"❌ **Failed**    · `{0 if ok else 1}`\n"
                         f"📝 **Info**      · _{info}_",
                         token=self.token)
            threading.Thread(target=_ar, daemon=True).start(); return

        if cmd_lower in ("acceptall", "acceptallreq", "acceptreq all"):
            def _aa2():
                total, ok, fail = accept_all_friend_requests(self.token)
                send_msg(c_id,
                         "**🤝 ACCEPTALL · DONE**\n"
                         "━━━━━━━━━━━━━━━━━━━━━━━━━\n"
                         f"📬 **Pending**   · `{total}`\n"
                         f"✅ **Accepted**  · `{ok}`\n"
                         f"❌ **Failed**    · `{fail}`",
                         token=self.token)
            threading.Thread(target=_aa2, daemon=True).start(); return

        if cmd_lower in ("pendingreq", "pendingrequests", "showreq", "showrequests"):
            def _pl():
                pending = fetch_pending_friend_requests(self.token)
                if not pending:
                    send_msg(c_id, "📭 No pending incoming friend requests.", token=self.token); return
                lines = []
                for u in pending[:25]:
                    uid = u.get("id"); un = u.get("username", "?")
                    lines.append(f"• `{uid}` — {un}")
                more = "" if len(pending) <= 25 else f"\n… and {len(pending)-25} more"
                send_msg(c_id, f"📬 **Pending friend requests ({len(pending)}):**\n" + "\n".join(lines) + more,
                         token=self.token)
            threading.Thread(target=_pl, daemon=True).start(); return

        if cmd_lower.startswith("unfrnd ") or cmd_lower.startswith("unfriend "):
            ids = re.findall(r"\d+", cmd_part)
            if not ids:
                send_msg(c_id, "usage: `!unfrnd @user1,@user2`", token=self.token); return
            def _uf():
                okc = [0]; failc = [0]; lock = threading.Lock()
                def _one(uid):
                    ok, _ = remove_friend(uid, self.token)
                    with lock:
                        if ok: okc[0] += 1
                        else: failc[0] += 1
                with ThreadPoolExecutor(max_workers=max(1, min(len(ids), FRIEND_REQ_PARALLEL))) as pool:
                    for uid in ids:
                        pool.submit(_one, uid)
                send_msg(c_id,
                         "**💔 UNFRND · DONE**\n"
                         "━━━━━━━━━━━━━━━━━━━━━━━━━\n"
                         f"✅ **Removed** · `{okc[0]}`\n"
                         f"❌ **Failed**  · `{failc[0]}`",
                         token=self.token)
            threading.Thread(target=_uf, daemon=True).start(); return

        if cmd_lower.startswith("add ") and "allgc" in cmd_lower:
            _p = cmd_part.split()
            if len(_p) < 2: send_msg(c_id, "❌ Usage: !add @user allgc", token=self.token); return
            uid = extract_user_id_from_mention(_p[1])
            if not uid: send_msg(c_id, "❌ Invalid user mention", token=self.token); return
            
            send_msg(c_id, f"🔄 Adding <@{uid}> to all GCs...", token=self.token)
            def _add_all():
                chans = get_all_group_dms(self.token)
                total = len(chans)
                added = 0
                for ch in chans:
                    ok, _ = add_user_to_gc(ch, uid, self.token)
                    if ok: added += 1
                    time.sleep(0.5)
                send_msg(c_id, f"✅ Added <@{uid}> to {added}/{total} GCs.", token=self.token)
            threading.Thread(target=_add_all, daemon=True).start()
            return

        if cmd_lower.startswith("gcadd "):
            p = cmd_part.split()
            if len(p) < 2:
                send_msg(c_id, "usage: `!gcadd @user [all]`", token=self.token); return
            uid = extract_user_id_from_mention(p[1])
            if not uid:
                send_msg(c_id, "bad user mention/id", token=self.token); return
            use_all = len(p) > 2 and p[2].lower() == "all"

            def _ga():
                if not use_all:
                    ok, info = add_user_to_gc(c_id, uid, self.token)
                    send_msg(c_id,
                             "**👥 GCADD · DONE**\n"
                             "━━━━━━━━━━━━━━━━━━━━━━━━━\n"
                             "📍 **GC**     · current\n"
                             f"✅ **Added**  · `{1 if ok else 0}`\n"
                             f"❌ **Failed** · `{0 if ok else 1}`\n"
                             f"📝 **Info**   · _{info}_",
                             token=self.token)
                    return

                chans = get_all_group_dms(self.token)
                total = len(chans)
                added = [0]; failed = [0]; lock = threading.Lock()
                def _one(ch):
                    ok, _ = add_user_to_gc(ch, uid, self.token)
                    with lock:
                        if ok: added[0] += 1
                        else: failed[0] += 1
                with ThreadPoolExecutor(max_workers=max(1, min(len(chans), GC_CREATE_PARALLEL))) as pool:
                    for ch in chans:
                        pool.submit(_one, ch)
                send_msg(c_id,
                         "**👥 GCADD ALL · DONE**\n"
                         "━━━━━━━━━━━━━━━━━━━━━━━━━\n"
                         f"📊 **Total**  · `{total}`\n"
                         f"✅ **Added**  · `{added[0]}`\n"
                         f"❌ **Failed** · `{failed[0]}`",
                         token=self.token)
            threading.Thread(target=_ga, daemon=True).start(); return

        # ============ SPAM COMMANDS ============
        if cmd_lower.startswith("spam "):
            parts, use_all = strip_all_suffix(cmd_part.split())
            has_auto = len(parts) > 2 and parts[-1].lower() == "auto"
            if has_auto: parts = parts[:-1]
            if len(parts) < 2: send_msg(c_id, "❌ Usage: !spam @user [all] [auto]", token=self.token); return
            tn = extract_target_info(parts[1], self.token)
            if has_auto:
                _register_auto(self.token, "spam", tn, None)
                send_msg(c_id, f"✅ spam registered to auto-apply on new GCs · target {tn}", token=self.token)
            fanout("spam", spam_worker, (c_id, tn, self.token), c_id, self.token, use_all, f"✅ Spam started for {tn}"); return

        if cmd_lower.startswith("stopspam"):
            _, use_all = strip_all_suffix(cmd_part.split())
            stop_maybe_all("spam", c_id, self.token, use_all); return

        if cmd_lower.startswith("spam2 "):
            parts, use_all = strip_all_suffix(cmd_part.split(maxsplit=1))
            if len(parts) < 2: send_msg(c_id, "❌ Usage: !spam2 <target> [all]", token=self.token); return
            fanout("spam2", spam2_worker, (c_id, parts[1], self.token), c_id, self.token, use_all, f"✅ Spam2 started for {parts[1]}"); return

        if cmd_lower.startswith("stopspam2"):
            _, use_all = strip_all_suffix(cmd_part.split())
            stop_maybe_all("spam2", c_id, self.token, use_all); return

        if cmd_lower.startswith("bigspam "):
            parts, use_all = strip_all_suffix(cmd_part.split(maxsplit=1))
            if len(parts) < 2: send_msg(c_id, "❌ Usage: !bigspam <target> [all]", token=self.token); return
            fanout("bigspam", bigspam_worker, (c_id, parts[1], self.token), c_id, self.token, use_all, f"✅ BigSpam started for {parts[1]}"); return

        if cmd_lower.startswith("stopbigspam"):
            _, use_all = strip_all_suffix(cmd_part.split())
            stop_maybe_all("bigspam", c_id, self.token, use_all); return

        if cmd_lower.startswith("heartspam "):
            parts, use_all = strip_all_suffix(cmd_part.split(maxsplit=1))
            if len(parts) < 2: send_msg(c_id, "❌ Usage: !heartspam <target> [all]", token=self.token); return
            fanout("heartspam", heartspam_worker, (c_id, parts[1], self.token), c_id, self.token, use_all, f"✅ HeartSpam started for {parts[1]}"); return

        if cmd_lower.startswith("stopheartspam"):
            _, use_all = strip_all_suffix(cmd_part.split())
            stop_maybe_all("heartspam", c_id, self.token, use_all); return

        if cmd_lower.startswith("customspam "):
            parts, use_all = strip_all_suffix(cmd_part.split(maxsplit=1))
            if len(parts) < 2: send_msg(c_id, "❌ Usage: !customspam <text> [all]", token=self.token); return
            fanout("customspam", custom_spam_worker, (c_id, parts[1], self.token), c_id, self.token, use_all, "✅ Custom spam started"); return

        if cmd_lower.startswith("stopcustomspam"):
            _, use_all = strip_all_suffix(cmd_part.split())
            stop_maybe_all("customspam", c_id, self.token, use_all); return

        if cmd_lower == "picspam stop" or cmd_lower.startswith("stoppicspam"):
            _, use_all = strip_all_suffix(cmd_part.split())
            stop_maybe_all("picspam", c_id, self.token, use_all); return

        if cmd_lower.startswith("picspam"):
            parts, use_all = strip_all_suffix(cmd_part.split(maxsplit=1))
            caption = parts[1] if len(parts) > 1 else ""
            url = None
            for a in attachments:
                if a.get("content_type", "").startswith("image/"): url = a.get("url"); break
            if not url: url = fetch_last_image(c_id, self.token)
            if not url: send_msg(c_id, "❌ No image found.", token=self.token); return
            fanout("picspam", pic_spam_worker, (c_id, caption, url, self.token), c_id, self.token, use_all, "✅ Pic spam started"); return

        if cmd_lower.startswith("longspam "):
            parts, use_all = strip_all_suffix(cmd_part.split(maxsplit=1))
            if len(parts) < 2: send_msg(c_id, "❌ Usage: !longspam <text> [all]", token=self.token); return
            fanout("longspam", longspam_worker, (c_id, parts[1], self.token), c_id, self.token, use_all, "✅ Longspam started"); return

        if cmd_lower.startswith("stoplongspam"):
            _, use_all = strip_all_suffix(cmd_part.split())
            stop_maybe_all("longspam", c_id, self.token, use_all); return

        if cmd_lower.startswith("longspam2 "):
            parts, use_all = strip_all_suffix(cmd_part.split())
            if len(parts) < 2: send_msg(c_id, "❌ Usage: !longspam2 @user [all]", token=self.token); return
            if parts[1].lower() == "stop":
                stop_maybe_all("longspam2", c_id, self.token, use_all); return
            t = extract_target_info(parts[1], self.token)
            fanout("longspam2", longspam2_worker, (c_id, t, self.token), c_id, self.token, use_all, f"✅ Longspam2 started for {t}"); return

        if cmd_lower.startswith("stoplongspam2"):
            _, use_all = strip_all_suffix(cmd_part.split())
            stop_maybe_all("longspam2", c_id, self.token, use_all); return

        if cmd_lower.startswith("longspam3 "):
            parts, use_all = strip_all_suffix(cmd_part.split())
            if len(parts) < 2: send_msg(c_id, "❌ Usage: !longspam3 @user [all]", token=self.token); return
            if parts[1].lower() == "stop":
                stop_maybe_all("longspam3", c_id, self.token, use_all); return
            t = extract_target_info(parts[1], self.token)
            fanout("longspam3", longspam3_worker, (c_id, t, self.token), c_id, self.token, use_all, f"✅ Longspam3 started for {t}"); return

        if cmd_lower.startswith("stoplongspam3"):
            _, use_all = strip_all_suffix(cmd_part.split())
            stop_maybe_all("longspam3", c_id, self.token, use_all); return

        if cmd_lower.startswith("fancyspam"):
            m = re.match(r'fancyspam([1-4])', cmd_lower)
            if m:
                pi = int(m.group(1)) - 1
                parts, use_all = strip_all_suffix(cmd_part.split())
                if len(parts) >= 3:
                    target, praise = parts[1], parts[2]
                else:
                    if not self.fancyspam_target or not self.fancyspam_praise:
                        send_msg(c_id, "❌ Use !target and !praise first.", token=self.token); return
                    target, praise = self.fancyspam_target, self.fancyspam_praise
                fanout("fancyspam", fancyspam_worker, (c_id, target, praise, pi, self.token), c_id, self.token, use_all, f"✅ Fancyspam {pi+1} started"); return

        if cmd_lower.startswith("stopfancyspam"):
            _, use_all = strip_all_suffix(cmd_part.split())
            stop_maybe_all("fancyspam", c_id, self.token, use_all); return

        if cmd_lower.startswith("target "):
            parts = cmd_part.split(maxsplit=1)
            if len(parts) < 2: send_msg(c_id, "❌ Usage: !target <user>", token=self.token); return
            self.fancyspam_target = parts[1]
            send_msg(c_id, f"✅ Target set: {parts[1]}", token=self.token); return

        if cmd_lower.startswith("praise "):
            parts = cmd_part.split(maxsplit=1)
            if len(parts) < 2: send_msg(c_id, "❌ Usage: !praise <text>", token=self.token); return
            self.fancyspam_praise = parts[1]
            send_msg(c_id, f"✅ Praise set: {parts[1]}", token=self.token); return

        if cmd_lower.startswith("slide "):
            parts, use_all = strip_all_suffix(cmd_part.split())
            if len(parts) < 2: send_msg(c_id, "❌ Usage: !slide @user [count] [all]", token=self.token); return
            uid = extract_user_id_from_mention(parts[1])
            if not uid: send_msg(c_id, "❌ Invalid user", token=self.token); return
            count = int(parts[2]) if len(parts) > 2 else 20
            fanout("slide", slide_worker, (c_id, uid, count, self.token), c_id, self.token, use_all, f"✅ Slide started on {parts[1]}"); return

        if cmd_lower.startswith("stopslide"):
            _, use_all = strip_all_suffix(cmd_part.split())
            stop_maybe_all("slide", c_id, self.token, use_all); return

        if cmd_lower.startswith("spamspeed "):
            parts = cmd_part.split()
            if len(parts) < 2: send_msg(c_id, "❌ Usage: !spamspeed <sec>", token=self.token); return
            try:
                SPAM_DELAY = max(float(parts[1]), 0.001)
                send_msg(c_id, f"✅ Spam delay set to {SPAM_DELAY}s", token=self.token)
            except: send_msg(c_id, "❌ Invalid number", token=self.token)
            return

        if cmd_lower.startswith("slidespeed "):
            parts = cmd_part.split()
            if len(parts) < 2: send_msg(c_id, "❌ Usage: !slidespeed <sec>", token=self.token); return
            try:
                SLIDE_DELAY = max(float(parts[1]), 0.001)
                send_msg(c_id, f"✅ Slide delay set to {SLIDE_DELAY}s", token=self.token)
            except: send_msg(c_id, "❌ Invalid number", token=self.token)
            return

        if cmd_lower.startswith("cleanspam "):
            parts, use_all = strip_all_suffix(cmd_part.split())
            if len(parts) < 2: send_msg(c_id, "❌ Usage: !cleanspam @user [all]", token=self.token); return
            tn = extract_target_info(parts[1], self.token)
            fanout("cleanspam", cleanspam_worker, (c_id, tn, self.token), c_id, self.token, use_all, f"✅ CleanSpam started for {tn}"); return

        if cmd_lower.startswith("stopcleanspam"):
            _, use_all = strip_all_suffix(cmd_part.split())
            stop_maybe_all("cleanspam", c_id, self.token, use_all); return

        if cmd_lower.startswith("metrospam "):
            parts, use_all = strip_all_suffix(cmd_part.split())
            if len(parts) < 2: send_msg(c_id, "❌ Usage: !metrospam <target> [all]", token=self.token); return
            if parts[1].lower() == "stop":
                stop_maybe_all("metrospam", c_id, self.token, use_all); return
            tn = extract_target_info(parts[1], self.token)
            fanout("metrospam", metrospam_worker, (c_id, tn, self.token), c_id, self.token, use_all, f"✅ MetroSpam started for {tn}"); return

        if cmd_lower.startswith("stopmetrospam"):
            _, use_all = strip_all_suffix(cmd_part.split())
            stop_maybe_all("metrospam", c_id, self.token, use_all); return

        if cmd_lower.startswith("extraspam "):
            parts, use_all = strip_all_suffix(cmd_part.split())
            if len(parts) < 2: send_msg(c_id, "❌ Usage: !extraspam <target> [all]", token=self.token); return
            if parts[1].lower() == "stop":
                stop_maybe_all("extraspam", c_id, self.token, use_all); return
            tn = extract_target_info(parts[1], self.token)
            fanout("extraspam", extraspam_worker, (c_id, tn, self.token), c_id, self.token, use_all, f"✅ ExtraSpam started for {tn}"); return

        if cmd_lower.startswith("stopextraspam"):
            _, use_all = strip_all_suffix(cmd_part.split())
            stop_maybe_all("extraspam", c_id, self.token, use_all); return

        if cmd_lower.startswith("utspam "):
            parts, use_all = strip_all_suffix(cmd_part.split())
            if len(parts) < 2: send_msg(c_id, "❌ Usage: !utspam <target> [all]", token=self.token); return
            if parts[1].lower() == "stop":
                stop_maybe_all("utspam", c_id, self.token, use_all); return
            tn = extract_target_info(parts[1], self.token)
            fanout("utspam", utspam_worker, (c_id, tn, self.token), c_id, self.token, use_all, f"✅ UT Spam started for {tn}"); return

        if cmd_lower.startswith("stoputspam"):
            _, use_all = strip_all_suffix(cmd_part.split())
            stop_maybe_all("utspam", c_id, self.token, use_all); return

        if cmd_lower.startswith("zanespam "):
            scope = guild_id if guild_id else c_id
            parts, use_all = strip_all_suffix(cmd_part.split())
            if len(parts) < 2: send_msg(c_id, "❌ Usage: !ZANEspam <target> [all]", token=self.token); return
            if parts[1].lower() == "stop":
                stop_maybe_all("zanespam", c_id, self.token, use_all); return
            tn = extract_target_info(parts[1], self.token)
            fanout("zanespam", ZANEspam_worker, (c_id, tn, scope, self.token), c_id, self.token, use_all, f"✅ ZANE Spam started for {tn}"); return

        if cmd_lower.startswith("stopzanespam"):
            _, use_all = strip_all_suffix(cmd_part.split())
            stop_maybe_all("zanespam", c_id, self.token, use_all); return

        if cmd_lower.startswith("fuga "):
            parts, use_all = strip_all_suffix(cmd_part.split())
            if len(parts) < 2: send_msg(c_id, "❌ Usage: !fuga @user [all]", token=self.token); return
            if parts[1].lower() == "stop":
                stop_maybe_all("fuga", c_id, self.token, use_all); return
            tn = extract_target_info(parts[1], self.token)
            send_gif(c_id, GIF_FUGA, self.token)
            fanout("fuga", fuga_worker, (c_id, tn, self.token), c_id, self.token, use_all, f"🔥 Fuga started for {tn}"); return

        if cmd_lower.startswith("stopfuga") or cmd_lower == "stop fuga":
            _, use_all = strip_all_suffix(cmd_part.split())
            stop_maybe_all("fuga", c_id, self.token, use_all); return

        if cmd_lower == "domainexp":
            send_gif(c_id, GIF_DOMAINEXP, self.token)
            send_msg(c_id, "**DOMAIN EXPANSION** 💀 Renaming GC 20x...", token=self.token)

            _de_names = [
                "ZANE OWNZ YOU",
                "HAIL AGAINST ZANE",
                "SAY ZANE DADDY",
                "ZANE MADE THE WORLD AND YOU LIVE IN IT",
                "ZANE KING YOUR HIS SLAVE",
                "BOW TO ZANE RET@RD B!TCH",
            ]

            def _domainexp_job():
                for i in range(20):
                    try:
                        nm = _de_names[i % len(_de_names)]
                        worker_rename(c_id, nm[:100], self.token)
                    except Exception:
                        pass
                    time.sleep(0.9)
                try:
                    worker_rename(c_id, _de_names[0][:100], self.token)
                except Exception:
                    pass

            threading.Thread(target=_domainexp_job, daemon=True).start()
            return

        if cmd_lower == "gameoverstop":
            for f in STOP_EVENTS:
                for k, e in list(STOP_EVENTS[f].items()): e.set()
            for v in list(globals().keys()):
                if v.startswith("ACTIVE_"): globals()[v] = {}
            send_msg(c_id, "💀 GAME OVER - All tasks stopped.", token=self.token); return

        if cmd_lower.startswith("renamespeed "):
            parts = cmd_part.split()
            if len(parts) < 2: send_msg(c_id, "❌ Usage: !renamespeed <sec>", token=self.token); return
            try:
                NC_DELAY = max(float(parts[1]), 0); RENAME_DELAY = NC_DELAY
                send_msg(c_id, f"✅ Rename delay set to {NC_DELAY}s", token=self.token)
            except: send_msg(c_id, "❌ Invalid number", token=self.token)
            return

        if cmd_lower.startswith("gcncspeed "):
            parts = cmd_part.split()
            if len(parts) < 2: send_msg(c_id, "❌ Usage: !gcncspeed <sec>", token=self.token); return
            try:
                GCNC_DELAY = max(float(parts[1]), 0)
                send_msg(c_id, f"✅ GCNC delay set to {GCNC_DELAY}s", token=self.token)
            except: send_msg(c_id, "❌ Invalid number", token=self.token)
            return

        # ============ RENAME COMMANDS ============
        if cmd_lower.startswith("fruitnc "):
            parts, use_all = strip_all_suffix(cmd_part.split())
            if len(parts) < 2: send_msg(c_id, "❌ Usage: !fruitnc <target> [all]", token=self.token); return
            tn = extract_target_info(parts[1], self.token)
            fanout("fruitnc", nc_worker, (c_id, tn, self.token), c_id, self.token, use_all, f"✅ FruitNC started for {tn}"); return
        if cmd_lower.startswith("stopfruitnc"):
            _, use_all = strip_all_suffix(cmd_part.split())
            stop_maybe_all("fruitnc", c_id, self.token, use_all); return
        if cmd_lower.startswith("nc "):
            parts, use_all = strip_all_suffix(cmd_part.split())
            if len(parts) < 2: send_msg(c_id, "❌ Usage: !nc <target> [all]", token=self.token); return
            tn = extract_target_info(parts[1], self.token)
            fanout("nc", new_nc_worker, (c_id, tn, self.token), c_id, self.token, use_all, f"✅ NC started for {tn}"); return
        if cmd_lower.startswith("smartnc "):
            parts, use_all = strip_all_suffix(cmd_part.split())
            if len(parts) < 2: send_msg(c_id, "❌ Usage: !smartnc <target> [all]", token=self.token); return
            tn = extract_target_info(parts[1], self.token)
            fanout("smartnc", smartnc_worker, (c_id, tn, self.token), c_id, self.token, use_all, f"✅ SmartNC started for {tn}"); return
        if cmd_lower.startswith("stopsmartnc"):
            _, use_all = strip_all_suffix(cmd_part.split())
            stop_maybe_all("smartnc", c_id, self.token, use_all); return
        if cmd_lower.startswith("largespam "):
            parts, use_all = strip_all_suffix(cmd_part.split())
            if len(parts) < 2: send_msg(c_id, "❌ Usage: !largespam <target> [all]", token=self.token); return
            tn = extract_target_info(parts[1], self.token)
            fanout("largespam", largespam_worker, (c_id, tn, self.token), c_id, self.token, use_all, f"✅ LargeSpam started for {tn}"); return
        if cmd_lower.startswith("stoplargespam"):
            _, use_all = strip_all_suffix(cmd_part.split())
            stop_maybe_all("largespam", c_id, self.token, use_all); return
        if cmd_lower.startswith("fastspam "):
            parts, use_all = strip_all_suffix(cmd_part.split())
            if len(parts) < 2: send_msg(c_id, "❌ Usage: !fastspam <target> [all]", token=self.token); return
            tn = extract_target_info(parts[1], self.token)
            fanout("fastspam", fastspam_worker, (c_id, tn, self.token), c_id, self.token, use_all, f"✅ FastSpam started for {tn}"); return
        if cmd_lower.startswith("stopfastspam"):
            _, use_all = strip_all_suffix(cmd_part.split())
            stop_maybe_all("fastspam", c_id, self.token, use_all); return

        # Original nc handler
        if cmd_lower.startswith("nc_stop"):
            stop_maybe_all("nc", c_id, self.token, False); return

        if cmd_lower.startswith("customnc "):
            parts, use_all = strip_all_suffix(cmd_part.split(maxsplit=1))
            if len(parts) < 2: send_msg(c_id, "❌ Usage: !customnc <text> [all]", token=self.token); return
            fanout("customnc", custom_nc_worker, (c_id, parts[1], self.token), c_id, self.token, use_all, "✅ Custom NC started"); return

        if cmd_lower.startswith("stopcustomnc"):
            _, use_all = strip_all_suffix(cmd_part.split())
            stop_maybe_all("customnc", c_id, self.token, use_all); return

        if cmd_lower.startswith("stylenc "):
            parts, use_all = strip_all_suffix(cmd_part.split(maxsplit=1))
            if len(parts) < 2: send_msg(c_id, "❌ Usage: !stylenc <text> [all]", token=self.token); return
            fanout("stylenc", stylenc_worker, (c_id, parts[1], self.token), c_id, self.token, use_all, "✅ Stylenc started"); return

        if cmd_lower.startswith("stopstylenc") and "2" not in cmd_lower[:12]:
            _, use_all = strip_all_suffix(cmd_part.split())
            stop_maybe_all("stylenc", c_id, self.token, use_all); return

        if cmd_lower.startswith("stylenc2 "):
            parts, use_all = strip_all_suffix(cmd_part.split(maxsplit=1))
            if len(parts) < 2: send_msg(c_id, "❌ Usage: !stylenc2 <text> [all]", token=self.token); return
            fanout("stylenc2", stylenc2_worker, (c_id, parts[1], self.token), c_id, self.token, use_all, "✅ Stylenc2 started"); return

        if cmd_lower.startswith("stopstylenc2"):
            _, use_all = strip_all_suffix(cmd_part.split())
            stop_maybe_all("stylenc2", c_id, self.token, use_all); return

        if cmd_lower.startswith("timenc "):
            parts, use_all = strip_all_suffix(cmd_part.split(maxsplit=1))
            if len(parts) < 2: send_msg(c_id, "❌ Usage: !timenc <target_text> [all]", token=self.token); return
            fanout("timenc", timenc_worker, (c_id, parts[1], self.token), c_id, self.token, use_all, "✅ Timenc started"); return

        if cmd_lower.startswith("stoptimenc"):
            _, use_all = strip_all_suffix(cmd_part.split())
            stop_maybe_all("timenc", c_id, self.token, use_all); return

        if cmd_lower.startswith("gcnc "):
            parts, use_all = strip_all_suffix(cmd_part.split(maxsplit=1))
            if len(parts) < 2: send_msg(c_id, "❌ Usage: !gcnc <text> [all]", token=self.token); return
            fanout("gcnc", gcnc_worker, (c_id, parts[1], self.token), c_id, self.token, use_all, "✅ GCNC started"); return

        if cmd_lower.startswith("stopgcnc"):
            _, use_all = strip_all_suffix(cmd_part.split())
            stop_maybe_all("gcnc", c_id, self.token, use_all); return

        if cmd_lower.startswith("ncglitch "):
            parts, use_all = strip_all_suffix(cmd_part.split(maxsplit=1))
            if len(parts) < 2: send_msg(c_id, "❌ Usage: !ncglitch <text> [all]", token=self.token); return
            fanout("ncglitch", ncglitch_worker, (c_id, parts[1], self.token), c_id, self.token, use_all, "✅ NCGlitch started"); return

        if cmd_lower.startswith("stopncglitch"):
            _, use_all = strip_all_suffix(cmd_part.split())
            stop_maybe_all("ncglitch", c_id, self.token, use_all); return

        if cmd_lower.startswith("racenc "):
            parts, use_all = strip_all_suffix(cmd_part.split(maxsplit=1))
            if len(parts) < 2: send_msg(c_id, "❌ Usage: !racenc <text> [all]", token=self.token); return
            fanout("racenc", racenc_worker, (c_id, parts[1], self.token), c_id, self.token, use_all, "✅ RACENC started"); return

        if cmd_lower.startswith("stopracenc"):
            _, use_all = strip_all_suffix(cmd_part.split())
            stop_maybe_all("racenc", c_id, self.token, use_all); return

        if cmd_lower == "randomrename" or cmd_lower.startswith("randomrename "):
            _, use_all = strip_all_suffix(cmd_part.split())
            fanout("randomrename", randomrename_worker, (c_id, self.token), c_id, self.token, use_all, "✅ Randomrename started"); return

        if cmd_lower.startswith("stoprandomrename"):
            _, use_all = strip_all_suffix(cmd_part.split())
            stop_maybe_all("randomrename", c_id, self.token, use_all); return

        if cmd_lower.startswith("reverserename "):
            parts, use_all = strip_all_suffix(cmd_part.split(maxsplit=1))
            if len(parts) < 2: send_msg(c_id, "❌ Usage: !reverserename <text> [all]", token=self.token); return
            fanout("reverserename", reverserename_worker, (c_id, parts[1], self.token), c_id, self.token, use_all, "✅ Reverserename started"); return

        if cmd_lower.startswith("stopreverserename"):
            _, use_all = strip_all_suffix(cmd_part.split())
            stop_maybe_all("reverserename", c_id, self.token, use_all); return

        if cmd_lower.startswith("fliprename "):
            parts, use_all = strip_all_suffix(cmd_part.split(maxsplit=1))
            if len(parts) < 2: send_msg(c_id, "❌ Usage: !fliprename <text> [all]", token=self.token); return
            fanout("fliprename", fliprename_worker, (c_id, parts[1], self.token), c_id, self.token, use_all, "✅ Fliprename started"); return

        if cmd_lower.startswith("stopfliprename"):
            _, use_all = strip_all_suffix(cmd_part.split())
            stop_maybe_all("fliprename", c_id, self.token, use_all); return

        if cmd_lower.startswith("cursedrename "):
            parts, use_all = strip_all_suffix(cmd_part.split(maxsplit=1))
            if len(parts) < 2: send_msg(c_id, "❌ Usage: !cursedrename <text> [all]", token=self.token); return
            fanout("cursedrename", cursedrename_worker, (c_id, parts[1], self.token), c_id, self.token, use_all, "✅ Cursedrename started"); return

        if cmd_lower.startswith("stopcursedrename"):
            _, use_all = strip_all_suffix(cmd_part.split())
            stop_maybe_all("cursedrename", c_id, self.token, use_all); return

        if cmd_lower == "spamrename" or cmd_lower.startswith("spamrename "):
            _, use_all = strip_all_suffix(cmd_part.split())
            fanout("spamrename", spamrename_worker, (c_id, self.token), c_id, self.token, use_all, "✅ Spamrename started"); return

        if cmd_lower.startswith("stopspamrename"):
            _, use_all = strip_all_suffix(cmd_part.split())
            stop_maybe_all("spamrename", c_id, self.token, use_all); return

        if cmd_lower.startswith("allnc "):
            parts, use_all = strip_all_suffix(cmd_part.split())
            if len(parts) < 2: send_msg(c_id, "❌ Usage: !allnc @user [all]", token=self.token); return
            tn = extract_target_info(parts[1], self.token)
            fanout("allnc", allnc_worker, (c_id, tn, self.token), c_id, self.token, use_all, f"✅ AllNC started for {tn}"); return

        if cmd_lower.startswith("stopallnc"):
            _, use_all = strip_all_suffix(cmd_part.split())
            stop_maybe_all("allnc", c_id, self.token, use_all); return

        if cmd_lower.startswith("newsnc "):
            parts, use_all = strip_all_suffix(cmd_part.split())
            if len(parts) < 2: send_msg(c_id, "❌ Usage: !newsnc <target> [all]", token=self.token); return
            tn = extract_target_info(parts[1], self.token)
            fanout("newsnc", newsnc_worker, (c_id, tn, self.token), c_id, self.token, use_all, f"✅ NewsNC started for {tn}"); return

        if cmd_lower.startswith("stopnewsnc"):
            _, use_all = strip_all_suffix(cmd_part.split())
            stop_maybe_all("newsnc", c_id, self.token, use_all); return

        if cmd_lower.startswith("supernc "):
            parts, use_all = strip_all_suffix(cmd_part.split())
            if len(parts) < 2: send_msg(c_id, "❌ Usage: !supernc <target> [all]", token=self.token); return
            tn = extract_target_info(parts[1], self.token)
            fanout("supernc", supernc_worker, (c_id, tn, self.token), c_id, self.token, use_all, f"✅ SuperNC started for {tn}"); return

        if cmd_lower.startswith("stopsupernc"):
            _, use_all = strip_all_suffix(cmd_part.split())
            stop_maybe_all("supernc", c_id, self.token, use_all); return

        if cmd_lower.startswith("weathernc "):
            parts, use_all = strip_all_suffix(cmd_part.split())
            if len(parts) < 2: send_msg(c_id, "❌ Usage: !weathernc <target> [all]", token=self.token); return
            tn = extract_target_info(parts[1], self.token)
            fanout("weathernc", weathernc_worker, (c_id, tn, self.token), c_id, self.token, use_all, f"✅ WeatherNC started for {tn}"); return

        if cmd_lower.startswith("stopweathernc"):
            _, use_all = strip_all_suffix(cmd_part.split())
            stop_maybe_all("weathernc", c_id, self.token, use_all); return

        if cmd_lower.startswith("zodiacnc "):
            parts, use_all = strip_all_suffix(cmd_part.split())
            if len(parts) < 2: send_msg(c_id, "❌ Usage: !zodiacnc <target> [all]", token=self.token); return
            tn = extract_target_info(parts[1], self.token)
            fanout("zodiacnc", zodiacnc_worker, (c_id, tn, self.token), c_id, self.token, use_all, f"✅ ZodiacNC started for {tn}"); return

        if cmd_lower.startswith("stopzodiacnc"):
            _, use_all = strip_all_suffix(cmd_part.split())
            stop_maybe_all("zodiacnc", c_id, self.token, use_all); return

        if cmd_lower.startswith("moodnc "):
            parts, use_all = strip_all_suffix(cmd_part.split())
            if len(parts) < 2: send_msg(c_id, "❌ Usage: !moodnc <target> [all]", token=self.token); return
            tn = extract_target_info(parts[1], self.token)
            fanout("moodnc", moodnc_worker, (c_id, tn, self.token), c_id, self.token, use_all, f"✅ MoodNC started for {tn}"); return

        if cmd_lower.startswith("stopmoodnc"):
            _, use_all = strip_all_suffix(cmd_part.split())
            stop_maybe_all("moodnc", c_id, self.token, use_all); return

        if cmd_lower.startswith("breakingnc "):
            parts, use_all = strip_all_suffix(cmd_part.split())
            if len(parts) < 2: send_msg(c_id, "❌ Usage: !breakingnc <target> [all]", token=self.token); return
            tn = extract_target_info(parts[1], self.token)
            fanout("breakingnc", breakingnc_worker, (c_id, tn, self.token), c_id, self.token, use_all, f"✅ BreakingNC started for {tn}"); return

        if cmd_lower.startswith("stopbreakingnc"):
            _, use_all = strip_all_suffix(cmd_part.split())
            stop_maybe_all("breakingnc", c_id, self.token, use_all); return

        if cmd_lower.startswith("wordnc "):
            parts, use_all = strip_all_suffix(cmd_part.split())
            if len(parts) < 2: send_msg(c_id, "❌ Usage: !wordnc <target> [all]", token=self.token); return
            tn = extract_target_info(parts[1], self.token)
            fanout("wordnc", wordnc_worker, (c_id, tn, self.token), c_id, self.token, use_all, f"✅ WordNC started for {tn}"); return

        if cmd_lower.startswith("stopwordnc"):
            _, use_all = strip_all_suffix(cmd_part.split())
            stop_maybe_all("wordnc", c_id, self.token, use_all); return

        if cmd_lower.startswith("cvrnc "):
            parts, use_all = strip_all_suffix(cmd_part.split())
            if len(parts) < 2: send_msg(c_id, "❌ Usage: !cvrnc <target> [all]", token=self.token); return
            tn = extract_target_info(parts[1], self.token)
            fanout("spamnc", cvrnc_worker, (c_id, tn, self.token), c_id, self.token, use_all, f"✅ CVRN started for {tn}"); return

        if cmd_lower.startswith("stopcvrnc"):
            _, use_all = strip_all_suffix(cmd_part.split())
            stop_maybe_all("spamnc", c_id, self.token, use_all); return

        if cmd_lower.startswith("littlenc "):
            parts, use_all = strip_all_suffix(cmd_part.split())
            if len(parts) < 2: send_msg(c_id, "❌ Usage: !littlenc <target> [all]", token=self.token); return
            tn = extract_target_info(parts[1], self.token)
            fanout("littlenc", littlenc_worker, (c_id, tn, self.token), c_id, self.token, use_all, f"✅ LittleNC started for {tn}"); return

        if cmd_lower.startswith("stoplittlenc"):
            _, use_all = strip_all_suffix(cmd_part.split())
            stop_maybe_all("littlenc", c_id, self.token, use_all); return

        if cmd_lower.startswith("freezenc "):
            parts, use_all = strip_all_suffix(cmd_part.split())
            if len(parts) < 2: send_msg(c_id, "❌ Usage: !freezenc <target> [all]", token=self.token); return
            tn = extract_target_info(parts[1], self.token)
            fanout("freezenc", freezenc_worker, (c_id, tn, self.token), c_id, self.token, use_all, f"✅ FreezeNC started for {tn}"); return

        if cmd_lower.startswith("stopfreezenc"):
            _, use_all = strip_all_suffix(cmd_part.split())
            stop_maybe_all("freezenc", c_id, self.token, use_all); return

        if cmd_lower.startswith("fckrnc "):
            parts, use_all = strip_all_suffix(cmd_part.split())
            if len(parts) < 2: send_msg(c_id, "❌ Usage: !fckrnc @user [all]", token=self.token); return
            if parts[1].lower() == "stop":
                stop_maybe_all("fckrnc", c_id, self.token, use_all); return
            tn = extract_target_info(parts[1], self.token)
            fanout("fckrnc", fckrnc_worker, (c_id, tn, self.token), c_id, self.token, use_all, f"✅ FCK RNC started for {tn}"); return

        if cmd_lower.startswith("stopfckrnc"):
            _, use_all = strip_all_suffix(cmd_part.split())
            stop_maybe_all("fckrnc", c_id, self.token, use_all); return

        if cmd_lower.startswith("fckrspam "):
            parts, use_all = strip_all_suffix(cmd_part.split(maxsplit=1))
            if len(parts) < 2: send_msg(c_id, "❌ Usage: !fckrspam <text> [all]", token=self.token); return
            ct = parts[1]
            if ct.lower() == "stop":
                stop_maybe_all("fckrspam", c_id, self.token, use_all); return
            fanout("fckrspam", fckrspam_worker, (c_id, ct, self.token), c_id, self.token, use_all, f"✅ FCK RSPAM ACTIVATED with '{ct}'"); return

        if cmd_lower.startswith("stopfckrspam"):
            _, use_all = strip_all_suffix(cmd_part.split())
            stop_maybe_all("fckrspam", c_id, self.token, use_all); return

        m = re.match(r'saveslot([1-9]|10)', cmd_lower)
        if m:
            slot = int(m.group(1)) - 1
            parts = cmd_part.split(maxsplit=1)
            if len(parts) > 1:
                url = parts[1]
                if not url.startswith("http"): send_msg(c_id, "❌ Invalid URL", token=self.token); return
            else:
                url = fetch_last_image(c_id, self.token)
                if not url: send_msg(c_id, "❌ No image found.", token=self.token); return
            key = guild_id if guild_id else f"dm_{c_id}"
            if key not in IMAGE_SLOTS: IMAGE_SLOTS[key] = [None]*10
            IMAGE_SLOTS[key][slot] = url
            send_msg(c_id, f"✅ Slot {slot+1} saved.", token=self.token); return

        if cmd_lower == "picstart":
            key = guild_id if guild_id else f"dm_{c_id}"
            if key not in IMAGE_SLOTS or not any(IMAGE_SLOTS[key]):
                send_msg(c_id, "❌ No image slots saved.", token=self.token); return
            ev = get_stop_event("picchanger", c_id, self.token); ev.set(); ev.clear()
            set_active("picchanger", c_id, self.token, True)
            threading.Thread(target=pic_changer_worker, args=(c_id, guild_id, self.token), daemon=True).start()
            send_msg(c_id, "✅ Pic rotation started.", token=self.token); return

        if cmd_lower == "picstop":
            get_stop_event("picchanger", c_id, self.token).set(); set_active("picchanger", c_id, self.token, False)
            send_msg(c_id, "✅ Pic rotation stopped.", token=self.token); return

        if cmd_lower.startswith("picdelay "):
            parts = cmd_part.split()
            if len(parts) < 2: send_msg(c_id, "❌ Usage: !picdelay <sec>", token=self.token); return
            try:
                PIC_CHANGE_DELAY = max(float(parts[1]), 0.001)
                send_msg(c_id, f"✅ Pic delay set to {PIC_CHANGE_DELAY}s", token=self.token)
            except: send_msg(c_id, "❌ Invalid number", token=self.token)
            return

        if cmd_lower.startswith("ultimate "):
            parts = cmd_part.split(maxsplit=1)
            if len(parts) < 2: send_msg(c_id, "❌ Usage: !ultimate <spam_text>", token=self.token); return
            st = parts[1]
            ev = get_stop_event("spam", c_id, self.token); ev.set(); ev.clear()
            set_active("spam", c_id, self.token, True)
            threading.Thread(target=spam_worker, args=(c_id, st, self.token), daemon=True).start()
            ev = get_stop_event("nc", c_id, self.token); ev.set(); ev.clear()
            set_active("nc", c_id, self.token, True)
            threading.Thread(target=nc_worker, args=(c_id, st, self.token), daemon=True).start()
            send_msg(c_id, "🔥 ULTIMATE MODE STARTED!", token=self.token); return

        if cmd_lower == "stopultimate":
            get_stop_event("spam", c_id, self.token).set(); set_active("spam", c_id, self.token, False)
            get_stop_event("nc", c_id, self.token).set(); set_active("nc", c_id, self.token, False)
            send_msg(c_id, "🛑 Ultimate mode stopped.", token=self.token); return

        if cmd_lower.startswith("ban "):
            parts = cmd_part.split()
            if len(parts) < 2: send_msg(c_id, "❌ Usage: !ban @user [reason]", token=self.token); return
            if not guild_id: send_msg(c_id, "❌ Only works in servers.", token=self.token); return
            uid = extract_user_id_from_mention(parts[1])
            if not uid: send_msg(c_id, "❌ Invalid user.", token=self.token); return
            reason = " ".join(parts[2:]) if len(parts) > 2 else "Banned by ZANE"
            try:
                r = requests.put(f"https://discord.com/api/v9/guilds/{guild_id}/bans/{uid}", headers={"Authorization": self.token}, json={"reason": reason})
                send_msg(c_id, f"✅ Banned <@{uid}>" if r.status_code == 204 else f"❌ Failed. Code: {r.status_code}", token=self.token)
            except: send_msg(c_id, "❌ Error", token=self.token)
            return

        if cmd_lower.startswith("kick "):
            parts = cmd_part.split()
            if len(parts) < 2: send_msg(c_id, "❌ Usage: !kick @user", token=self.token); return
            if not guild_id: send_msg(c_id, "❌ Only works in servers.", token=self.token); return
            uid = extract_user_id_from_mention(parts[1])
            if not uid: send_msg(c_id, "❌ Invalid user.", token=self.token); return
            try:
                r = requests.delete(f"https://discord.com/api/v9/guilds/{guild_id}/members/{uid}", headers={"Authorization": self.token})
                send_msg(c_id, f"✅ Kicked <@{uid}>" if r.status_code == 204 else f"❌ Failed. Code: {r.status_code}", token=self.token)
            except: send_msg(c_id, "❌ Error", token=self.token)
            return

        if cmd_lower.startswith("timeout "):
            parts = cmd_part.split()
            if len(parts) < 3: send_msg(c_id, "❌ Usage: !timeout @user <minutes>", token=self.token); return
            if not guild_id: send_msg(c_id, "❌ Only works in servers.", token=self.token); return
            try: minutes = int(parts[2])
            except: send_msg(c_id, "❌ Invalid minutes.", token=self.token); return
            uid = extract_user_id_from_mention(parts[1])
            if not uid: send_msg(c_id, "❌ Invalid user.", token=self.token); return
            until = datetime.utcnow() + timedelta(minutes=minutes)
            try:
                r = requests.patch(f"https://discord.com/api/v9/guilds/{guild_id}/members/{uid}", headers={"Authorization": self.token}, json={"communication_disabled_until": until.isoformat()})
                send_msg(c_id, f"✅ Timed out <@{uid}>" if r.status_code == 200 else f"❌ Failed. Code: {r.status_code}", token=self.token)
            except: send_msg(c_id, "❌ Error", token=self.token)
            return

        if cmd_lower.startswith("untimeout "):
            parts = cmd_part.split()
            if len(parts) < 2: send_msg(c_id, "❌ Usage: !untimeout @user", token=self.token); return
            if not guild_id: send_msg(c_id, "❌ Only works in servers.", token=self.token); return
            uid = extract_user_id_from_mention(parts[1])
            if not uid: send_msg(c_id, "❌ Invalid user.", token=self.token); return
            try:
                r = requests.patch(f"https://discord.com/api/v9/guilds/{guild_id}/members/{uid}", headers={"Authorization": self.token}, json={"communication_disabled_until": None})
                send_msg(c_id, f"✅ Removed timeout from <@{uid}>" if r.status_code == 200 else f"❌ Failed. Code: {r.status_code}", token=self.token)
            except: send_msg(c_id, "❌ Error", token=self.token)
            return

        if cmd_lower.startswith("clear "):
            parts = cmd_part.split()
            if len(parts) < 2: send_msg(c_id, "❌ Usage: !clear <n>", token=self.token); return
            try:
                n = min(int(parts[1]), 100)
                if n < 1: send_msg(c_id, "❌ Must be >0", token=self.token); return
                msgs = fetch_messages(c_id, self.token, n)
                if not msgs: send_msg(c_id, "❌ No messages to delete.", token=self.token); return
                for m in msgs:
                    try: requests.delete(f"https://discord.com/api/v9/channels/{c_id}/messages/{m['id']}", headers={"Authorization": self.token})
                    except: pass
                    time.sleep(0.05)
                send_msg(c_id, f"✅ Deleted {len(msgs)} messages.", token=self.token)
            except: send_msg(c_id, "❌ Invalid number.", token=self.token)
            return

        if cmd_lower.startswith("nick "):
            parts = cmd_part.split(maxsplit=1)
            if len(parts) < 2: send_msg(c_id, "❌ Usage: !nick <nickname>", token=self.token); return
            if not guild_id: send_msg(c_id, "❌ Only works in servers.", token=self.token); return
            try:
                r = requests.patch(f"https://discord.com/api/v9/guilds/{guild_id}/members/@me", headers={"Authorization": self.token}, json={"nick": parts[1]})
                send_msg(c_id, f"✅ Nick set to {parts[1]}" if r.status_code == 200 else f"❌ Failed. Code: {r.status_code}", token=self.token)
            except: send_msg(c_id, "❌ Error", token=self.token)
            return

        if cmd_lower.startswith("createchannel "):
            parts = cmd_part.split(maxsplit=1)
            if len(parts) < 2: send_msg(c_id, "❌ Usage: !createchannel <name>", token=self.token); return
            if not guild_id: send_msg(c_id, "❌ Only works in servers.", token=self.token); return
            try:
                r = requests.post(f"https://discord.com/api/v9/guilds/{guild_id}/channels", headers={"Authorization": self.token}, json={"name": parts[1], "type": 0})
                send_msg(c_id, f"✅ Channel `{parts[1]}` created." if r.status_code == 201 else f"❌ Failed. Code: {r.status_code}", token=self.token)
            except: send_msg(c_id, "❌ Error", token=self.token)
            return

        if cmd_lower.startswith("renamechannel "):
            parts = cmd_part.split(maxsplit=1)
            if len(parts) < 2: send_msg(c_id, "❌ Usage: !renamechannel <new_name>", token=self.token); return
            if not guild_id: send_msg(c_id, "❌ Only works in servers.", token=self.token); return
            try:
                r = requests.patch(f"https://discord.com/api/v9/channels/{c_id}", headers={"Authorization": self.token}, json={"name": parts[1]})
                send_msg(c_id, f"✅ Renamed to {parts[1]}" if r.status_code == 200 else f"❌ Failed. Code: {r.status_code}", token=self.token)
            except: send_msg(c_id, "❌ Error", token=self.token)
            return

        if cmd_lower.startswith("deletechannel"):
            parts = cmd_part.split()
            ch = parts[1] if len(parts) > 1 else c_id
            if not guild_id: send_msg(c_id, "❌ Only works in servers.", token=self.token); return
            try:
                r = requests.delete(f"https://discord.com/api/v9/channels/{ch}", headers={"Authorization": self.token})
                send_msg(c_id, "✅ Channel deleted." if r.status_code == 200 else f"❌ Failed. Code: {r.status_code}", token=self.token)
            except: send_msg(c_id, "❌ Error", token=self.token)
            return

        if cmd_lower == "deleteallchannels":
            if not guild_id: send_msg(c_id, "❌ Only works in servers.", token=self.token); return
            try:
                chs = requests.get(f"https://discord.com/api/v9/guilds/{guild_id}/channels", headers={"Authorization": self.token}).json()
                for ch in chs:
                    if ch["id"] != c_id:
                        requests.delete(f"https://discord.com/api/v9/channels/{ch['id']}", headers={"Authorization": self.token})
                        time.sleep(0.1)
                send_msg(c_id, "✅ All channels deleted (except current).", token=self.token)
            except: send_msg(c_id, "❌ Error", token=self.token)
            return

        for cmd_name in ["playing", "watching", "listening", "streaming"]:
            if cmd_lower.startswith(f"{cmd_name} "):
                parts = cmd_part.split(maxsplit=1)
                if len(parts) < 2: send_msg(c_id, f"❌ Usage: !{cmd_name} <text>", token=self.token); return
                url = "https://twitch.tv/random" if cmd_name == "streaming" else None
                if self.set_presence(cmd_name, parts[1], url):
                    send_msg(c_id, f"✅ {cmd_name.title()}: {parts[1]}", token=self.token)
                else: send_msg(c_id, "❌ Failed to set presence.", token=self.token)
                return

        if cmd_lower.startswith("setavatar "):
            parts = cmd_part.split(maxsplit=1)
            if len(parts) < 2: send_msg(c_id, "❌ Usage: !setavatar <url>", token=self.token); return
            try:
                img = requests.get(parts[1], timeout=5).content
                b64 = base64.b64encode(img).decode('utf-8')
                r = requests.patch("https://discord.com/api/v9/users/@me", headers={"Authorization": self.token, "Content-Type": "application/json"}, json={"avatar": f"data:image/png;base64,{b64}"})
                send_msg(c_id, "✅ Avatar updated." if r.status_code == 200 else f"❌ Failed. Code: {r.status_code}", token=self.token)
            except: send_msg(c_id, "❌ Error", token=self.token)
            return

        if cmd_lower.startswith("setbanner "):
            parts = cmd_part.split(maxsplit=1)
            if len(parts) < 2: send_msg(c_id, "❌ Usage: !setbanner <url>", token=self.token); return
            try:
                img = requests.get(parts[1], timeout=5).content
                b64 = base64.b64encode(img).decode('utf-8')
                r = requests.patch("https://discord.com/api/v9/users/@me", headers={"Authorization": self.token, "Content-Type": "application/json"}, json={"banner": f"data:image/png;base64,{b64}"})
                send_msg(c_id, "✅ Banner updated." if r.status_code == 200 else f"❌ Failed. Code: {r.status_code}", token=self.token)
            except: send_msg(c_id, "❌ Error", token=self.token)
            return

        if cmd_lower == "meme":
            try:
                r = requests.get("https://meme-api.com/gimme", timeout=5)
                send_msg(c_id, r.json()['url'] if r.status_code == 200 else "❌ Failed", token=self.token)
            except: send_msg(c_id, "❌ Error", token=self.token)
            return

        if cmd_lower == "darkjoke":
            try:
                r = requests.get("https://v2.jokeapi.dev/joke/Any?type=single&blacklistFlags=racist,sexist", timeout=5)
                send_msg(c_id, r.json().get('joke', 'No joke') if r.status_code == 200 else "❌ Failed", token=self.token)
            except: send_msg(c_id, "❌ Error", token=self.token)
            return

        if cmd_lower == "joke":
            try:
                r = requests.get("https://v2.jokeapi.dev/joke/Any?type=single", timeout=5)
                send_msg(c_id, r.json().get('joke', 'No joke') if r.status_code == 200 else "❌ Failed", token=self.token)
            except: send_msg(c_id, "❌ Error", token=self.token)
            return

        if cmd_lower == "fact":
            try:
                r = requests.get("https://uselessfacts.jsph.pl/random.json?language=en", timeout=5)
                send_msg(c_id, r.json().get('text', 'No fact') if r.status_code == 200 else "❌ Failed", token=self.token)
            except: send_msg(c_id, "❌ Error", token=self.token)
            return

        if cmd_lower == "quote":
            try:
                r = requests.get("https://zenquotes.io/api/random", timeout=5)
                d = r.json() if r.status_code == 200 else None
                send_msg(c_id, f"\"{d[0]['q']}\" - {d[0]['a']}" if d else "❌ Failed", token=self.token)
            except: send_msg(c_id, "❌ Error", token=self.token)
            return

        if cmd_lower == "coinflip":
            send_msg(c_id, f"🪙 {random.choice(['Heads', 'Tails'])}", token=self.token); return

        if cmd_lower == "dice":
            send_msg(c_id, f"🎲 {random.randint(1, 6)}", token=self.token); return

        if cmd_lower.startswith("8ball "):
            send_msg(c_id, f"🎱 {random.choice(['Yes', 'No', 'Maybe', 'Definitely', 'Not sure', 'Ask again later', 'Absolutely', 'Never'])}", token=self.token); return

        if cmd_lower.startswith("rps "):
            parts = cmd_part.split()
            if len(parts) < 2: send_msg(c_id, "❌ Choose rock/paper/scissors.", token=self.token); return
            choice = parts[1].lower()
            if choice not in ["rock", "paper", "scissors"]: send_msg(c_id, "❌ Invalid choice.", token=self.token); return
            bc = random.choice(["rock", "paper", "scissors"])
            if choice == bc: res = "Tie"
            elif (choice == "rock" and bc == "scissors") or (choice == "paper" and bc == "rock") or (choice == "scissors" and bc == "paper"): res = "You win"
            else: res = "Bot wins"
            send_msg(c_id, f"🪨📄✂️ You: {choice}, Bot: {bc} → {res}", token=self.token); return

        if cmd_lower == "cat":
            try:
                r = requests.get("https://api.thecatapi.com/v1/images/search", timeout=5)
                send_msg(c_id, r.json()[0]['url'] if r.status_code == 200 else "❌ Failed", token=self.token)
            except: send_msg(c_id, "❌ Error", token=self.token)
            return

        if cmd_lower == "dog":
            try:
                r = requests.get("https://dog.ceo/api/breeds/image/random", timeout=5)
                send_msg(c_id, r.json()['message'] if r.status_code == 200 else "❌ Failed", token=self.token)
            except: send_msg(c_id, "❌ Error", token=self.token)
            return

        if cmd_lower.startswith("avatar "):
            parts = cmd_part.split()
            if len(parts) < 2: send_msg(c_id, "❌ Usage: !avatar @user", token=self.token); return
            uid = extract_user_id_from_mention(parts[1])
            if not uid: send_msg(c_id, "❌ Invalid user.", token=self.token); return
            try:
                r = requests.get(f"https://discord.com/api/v9/users/{uid}", headers={"Authorization": self.token}, timeout=5)
                if r.status_code == 200:
                    d = r.json(); a = d.get('avatar')
                    url = f"https://cdn.discordapp.com/avatars/{uid}/{a}.png?size=1024" if a else f"https://cdn.discordapp.com/embed/avatars/{int(d.get('discriminator', 0)) % 5}.png"
                    send_msg(c_id, url, token=self.token)
                else: send_msg(c_id, "❌ Failed.", token=self.token)
            except: send_msg(c_id, "❌ Error", token=self.token)
            return

        if cmd_lower == "servericon":
            if not guild_id: send_msg(c_id, "❌ Not in a server.", token=self.token); return
            try:
                r = requests.get(f"https://discord.com/api/v9/guilds/{guild_id}", headers={"Authorization": self.token}, timeout=5)
                if r.status_code == 200:
                    i = r.json().get('icon')
                    send_msg(c_id, f"https://cdn.discordapp.com/icons/{guild_id}/{i}.png?size=1024" if i else "No icon", token=self.token)
                else: send_msg(c_id, "❌ Failed.", token=self.token)
            except: send_msg(c_id, "❌ Error", token=self.token)
            return

        if cmd_lower == "serverinfo":
            if not guild_id: send_msg(c_id, "❌ Not in a server.", token=self.token); return
            try:
                r = requests.get(f"https://discord.com/api/v9/guilds/{guild_id}", headers={"Authorization": self.token}, timeout=5)
                if r.status_code == 200:
                    d = r.json()
                    send_msg(c_id, f"Name: {d['name']}\nID: {d['id']}\nMembers: {d.get('approximate_member_count', '?')}\nOwner: <@{d['owner_id']}>", token=self.token)
                else: send_msg(c_id, "❌ Failed.", token=self.token)
            except: send_msg(c_id, "❌ Error", token=self.token)
            return

        if cmd_lower.startswith("userinfo "):
            parts = cmd_part.split()
            if len(parts) < 2: send_msg(c_id, "❌ Usage: !userinfo @user", token=self.token); return
            uid = extract_user_id_from_mention(parts[1])
            if not uid: send_msg(c_id, "❌ Invalid user.", token=self.token); return
            try:
                r = requests.get(f"https://discord.com/api/v9/users/{uid}", headers={"Authorization": self.token}, timeout=5)
                if r.status_code == 200:
                    d = r.json()
                    send_msg(c_id, f"Username: {d['username']}#{d.get('discriminator', '')}\nID: {d['id']}\nCreated: {datetime.fromisoformat(d['created_at'].replace('Z', '+00:00')).strftime('%Y-%m-%d %H:%M:%S')}", token=self.token)
                else: send_msg(c_id, "❌ Failed.", token=self.token)
            except: send_msg(c_id, "❌ Error", token=self.token)
            return

        if cmd_lower == "serverlist":
            try:
                r = requests.get("https://discord.com/api/v9/users/@me/guilds", headers={"Authorization": self.token}, timeout=5)
                if r.status_code == 200:
                    d = r.json()
                    names = [g['name'] for g in d[:20]]
                    msg = "Servers:\n" + "\n".join(names)
                    if len(d) > 20: msg += f"\n... and {len(d)-20} more"
                    send_msg(c_id, msg, token=self.token)
                else: send_msg(c_id, "❌ Failed.", token=self.token)
            except: send_msg(c_id, "❌ Error", token=self.token)
            return

        if cmd_lower.startswith("delta "):
            parts = cmd_part.split(maxsplit=1)
            if len(parts) < 2: send_msg(c_id, "❌ Usage: !delta <url>", token=self.token); return
            try:
                r = requests.get(parts[1], timeout=5)
                send_msg(c_id, r.text[:2000] if r.status_code == 200 else f"❌ Failed. Code: {r.status_code}", token=self.token)
            except: send_msg(c_id, "❌ Error", token=self.token)
            return

        if cmd_lower == "leave":
            send_gif(c_id, GIF_LEAVE, self.token)
            send_msg(c_id, "𝗣𝗜𝗟𝗟𝗢 𝗞𝗜 𝗚🇦‌🇦‌𝗡𝗗 𝗙𝗔𝗔𝗗 𝗗𝗜 𝗠𝗘𝗥𝗘 𝗝𝗔𝗔𝗡𝗘 𝗞𝗔 𝗧𝗜𝗠𝗘 𓆩♡𓆪", token=self.token)
            for b in ALL_BOTS:
                if b.user_id:
                    if guild_id: requests.delete(f"https://discord.com/api/v9/guilds/{guild_id}/members/@me", headers={"Authorization": b.token})
                    else: requests.delete(f"https://discord.com/api/v9/channels/{c_id}/recipients/{b.user_id}", headers={"Authorization": b.token})
                    time.sleep(0.3)
            return

        if cmd_lower == "disband":
            if guild_id is None:
                for b in ALL_BOTS:
                    try: requests.delete(f"https://discord.com/api/v9/channels/{c_id}", headers={"Authorization": b.token})
                    except: pass
                    time.sleep(0.2)
            else: send_msg(c_id, "❌ This command only works in group DMs.", token=self.token)
            return


        # OWO SOCIAL
        fw = cmd_lower.split()[0] if cmd_lower.split() else ""
        if fw in OWO_ACTIONS:
            pp = cmd_part.split()
            if len(pp) < 2:
                send_msg(c_id, f"❌ Usage: !{fw} @user", token=self.token); return
            tgt = extract_user_id_from_mention(pp[1])
            if not tgt:
                send_msg(c_id, "❌ Invalid mention", token=self.token); return
            e, v, a = OWO_ACTIONS[fw]
            gif = owo_gif(fw)
            tn = get_user_info(tgt, self.token) or f"<@{tgt}>"
            m = f"{e} **{self.user_username or 'me'}** {v} **{tn}** {a}! {e}"
            if gif: m = f"{gif}\n{m}"
            send_msg(c_id, m, token=self.token); return

        # PFP

        if cmd_lower.startswith("name "):
            nn = cmd_part.split(maxsplit=1)[1][:32]
            send_msg(c_id, f"📝 Setting `{nn}`...", token=self.token)
            ok = 0
            for b in ALL_BOTS:
                if change_global_name(nn, b.token): ok += 1
                time.sleep(3.0)
            send_msg(c_id, f"✅ Name: {ok}/{len(ALL_BOTS)}", token=self.token); return

        # NUKE
        if cmd_lower == "nuke":
            if not guild_id or not is_owner:
                send_msg(c_id, "❌ Owner+server only", token=self.token); return
            NUKE_PENDING[c_id] = self.token
            send_msg(c_id, "⚠️ **Nuke? (Y/N)**", token=self.token); return

        if cmd_lower in ("y", "yes") and c_id in NUKE_PENDING:
            tk = NUKE_PENDING.pop(c_id)
            send_msg(c_id, "💀 NUKING...", token=tk)
            threading.Thread(target=nuke_worker, args=(guild_id, tk, c_id), daemon=True).start(); return

        if cmd_lower in ("n", "no") and c_id in NUKE_PENDING:
            NUKE_PENDING.pop(c_id, None)
            send_msg(c_id, "✅ Cancelled", token=self.token); return

        # HOST
        if cmd_lower.startswith("host "):
            if not is_owner:
                send_msg(c_id, "❌ Owner only", token=self.token); return
            pp = cmd_part.split(maxsplit=1)
            if len(pp) < 2: return
            nt = pp[1].strip()
            if nt in [b.token for b in ALL_BOTS]:
                send_msg(c_id, "⚠️ Already", token=self.token); return
            uid, un = verify_owner_id(nt)
            if not uid:
                send_msg(c_id, "❌ Invalid", token=self.token); return
            nb = DiscordSelfBot(nt, len(ALL_BOTS))
            threading.Thread(target=nb.start, daemon=True).start()
            ALL_BOTS.append(nb)
            h = load_hosted_tokens(); h.append(nt); save_hosted_tokens(h)
            send_msg(c_id, f"✅ Hosted **{un}**", token=self.token); return

        if cmd_lower == "hostlist":
            lines = []
            for i, b in enumerate(ALL_BOTS):
                lines.append(f"`{i+1}.` **{b.user_username or 'unknown'}** — `{b.token[:15]}...`")
            send_msg(c_id, "📋 **Hosted Bots:**\n" + "\n".join(lines), token=self.token)
            return

        if cmd_lower.startswith("unhost "):
            if not is_owner:
                send_msg(c_id, "❌ Owner only.", token=self.token)
                return
            pp = cmd_part.split(maxsplit=1)
            if len(pp) < 2:
                send_msg(c_id, "❌ Usage: !unhost <bot_username or token_prefix>", token=self.token)
                return
            target = pp[1].strip().lower()
            found = None
            for b in ALL_BOTS:
                if (b.user_username and b.user_username.lower() == target) or b.token.startswith(target):
                    found = b
                    break
            if not found:
                send_msg(c_id, "❌ No matching hosted bot.", token=self.token)
                return
            found.running = False
            if found.ws:
                try: found.ws.close()
                except: pass
            ALL_BOTS.remove(found)
            hosted = load_hosted_tokens()
            if found.token in hosted:
                hosted.remove(found.token)
                save_hosted_tokens(hosted)
            send_msg(c_id, f"✅ Unhosted **{found.user_username or 'bot'}**. Total: {len(ALL_BOTS)}", token=self.token)
            return


        # VC
        if cmd_lower == "joinvc":
            if not guild_id: return
            try:
                chs = requests.get(f"https://discord.com/api/v9/guilds/{guild_id}/channels", headers={"Authorization": self.token}, timeout=5).json()
                vc = next((c for c in chs if c["type"] == 2), None)
                if not vc: return
                for b in ALL_BOTS:
                    join_voice_channel(guild_id, vc["id"], b.user_id, b)
                    time.sleep(0.5)
                send_msg(c_id, "🎧 Joined VC", token=self.token)
            except: pass
            return

        if cmd_lower == "leavevc":
            if not guild_id: return
            for b in ALL_BOTS:
                leave_voice_channel(guild_id, b); time.sleep(0.2)
            send_msg(c_id, "👋 Left VC", token=self.token); return

        # DM SPAM
        if cmd_lower.startswith("dm "):
            pp = cmd_part.split(maxsplit=2)
            if len(pp) < 3: return
            mode, targ = pp[1].lower(), pp[2]
            uid = extract_user_id_from_mention(targ) or (targ if targ.isdigit() else None)
            if not uid and mode != "custom":
                send_msg(c_id, "❌ Invalid", token=self.token); return
            for b in ALL_BOTS:
                threading.Thread(target=dm_spam_worker, args=(uid, mode, targ if mode == "custom" else "Target", b.token), daemon=True).start()
                time.sleep(0.3)
            send_msg(c_id, f"📨 DM {mode}", token=self.token); return

        if cmd_lower == "stopdm":
            for b in ALL_BOTS:
                get_stop_event("dmspam", "dmspam_all", b.token).set()
            send_msg(c_id, "✅ Stopped", token=self.token); return

        # ALLGC
        if cmd_lower.startswith("allgc "):
            pp = cmd_part.split(maxsplit=2)
            if len(pp) < 3: return
            for b in ALL_BOTS:
                threading.Thread(target=allgc_worker, args=(pp[1].lower(), pp[2], b.token, b), daemon=True).start()
                time.sleep(0.3)
            send_msg(c_id, f"📡 AllGC {pp[1]}", token=self.token); return

        if cmd_lower in ("allgcstop", "allncstop", "allspamstop"):
            for f in STOP_EVENTS:
                for k, ev in list(STOP_EVENTS[f].items()): ev.set()
            send_msg(c_id, "✅ Stopped", token=self.token); return

        # CASH
        if cmd_lower in ("cash", "balance", "bal"):
            d = get_user_data(auth_id)
            send_msg(c_id, f"💵 Cash: **{d['cash']}**\n✅ Wins: {d['wins']} | ❌ Losses: {d['losses']}", token=self.token); return

        if cmd_lower == "daily":
            d = get_user_data(auth_id)
            n = time.time()
            if n - d["last_daily"] < 86400:
                send_msg(c_id, "⏳ Wait 24h", token=self.token); return
            s = d["daily_streak"] + 1 if n - d["last_daily"] < 172800 and d["last_daily"] else 1
            rw = min(500 + s * 100, 5000)
            update_user_data(auth_id, {"cash": d["cash"] + rw, "daily_streak": s, "last_daily": n})
            send_msg(c_id, f"🎁 Daily! Streak {s} | +{rw}", token=self.token); return

        if cmd_lower == "work":
            d = get_user_data(auth_id)
            if time.time() - d["last_work"] < 3600:
                send_msg(c_id, "⏳ Wait 1h", token=self.token); return
            e = random.randint(200, 800)
            update_user_data(auth_id, {"cash": d["cash"] + e, "last_work": time.time()})
            send_msg(c_id, f"💼 Earned {e}!", token=self.token); return

        if cmd_lower.startswith("give "):
            pp = cmd_part.split()
            if len(pp) < 3: return
            uid = extract_user_id_from_mention(pp[1])
            try: a = int(pp[2])
            except: return
            s = get_user_data(auth_id)
            if s["cash"] < a: return
            r = get_user_data(uid)
            update_user_data(auth_id, {"cash": s["cash"] - a})
            update_user_data(uid, {"cash": r["cash"] + a})
            send_msg(c_id, f"💸 Gave {a} to <@{uid}>", token=self.token); return

        if cmd_lower.startswith("rob "):
            pp = cmd_part.split()
            if len(pp) < 2: return
            uid = extract_user_id_from_mention(pp[1])
            if not uid or uid == auth_id: return
            d = get_user_data(auth_id)
            if time.time() - d["last_rob"] < 1800:
                send_msg(c_id, "⏳ 30m cooldown", token=self.token); return
            t = get_user_data(uid)
            if t["cash"] < 100:
                update_user_data(auth_id, {"last_rob": time.time()})
                send_msg(c_id, "❌ Too poor", token=self.token); return
            if random.random() < 0.4:
                st = int(t["cash"] * random.uniform(0.1, 0.3))
                update_user_data(auth_id, {"cash": d["cash"] + st, "last_rob": time.time()})
                update_user_data(uid, {"cash": t["cash"] - st})
                send_msg(c_id, f"🥷 Stole {st}!", token=self.token)
            else:
                p = min(int(d["cash"] * 0.1), 500)
                update_user_data(auth_id, {"cash": d["cash"] - p, "last_rob": time.time()})
                send_msg(c_id, f"🚨 Fined {p}", token=self.token)
            return

        if cmd_lower in ("leaderboard", "lb"):
            data = load_owo_data()
            top = sorted(data.items(), key=lambda x: x[1].get("cash", 0), reverse=True)[:10]
            lines = []
            for i, (u, v) in enumerate(top, 1):
                m = ["🥇","🥈","🥉"][i-1] if i <= 3 else f"#{i}"
                lines.append(f"{m} <@{u}> — {v.get('cash', 0)}")
            send_msg(c_id, "🏆 TOP 10\n" + "\n".join(lines), token=self.token); return

        # GAMBLING
        if cmd_lower.startswith("slots"):
            pp = cmd_part.split()
            b = int(pp[1]) if len(pp) > 1 and pp[1].isdigit() else 100
            send_msg(c_id, owo_slots(auth_id, min(b, 100000)), token=self.token); return

        if cmd_lower.startswith("coinflip "):
            pp = cmd_part.split()
            try: b = int(pp[1])
            except: return
            ch = pp[2].lower() if len(pp) > 2 else "heads"
            send_msg(c_id, owo_coinflip(auth_id, b, ch), token=self.token); return

        if cmd_lower.startswith("gamble "):
            try: b = int(cmd_part.split()[1])
            except: return
            send_msg(c_id, owo_gamble(auth_id, b), token=self.token); return

        if cmd_lower.startswith("blackjack "):
            try: b = int(cmd_part.split()[1])
            except: return
            send_msg(c_id, owo_blackjack(auth_id, b), token=self.token); return

        # SHOP
        if cmd_lower == "shop":
            lines = ["🛒 SHOP"]
            for k, v in OWO_SHOP.items():
                lines.append(f"`{k}` — {v['price']}")
            send_msg(c_id, "\n".join(lines), token=self.token); return

        if cmd_lower.startswith("buy "):
            it = cmd_part.split()[1].lower()
            if it not in OWO_SHOP: return
            pr = OWO_SHOP[it]["price"]
            d = get_user_data(auth_id)
            if d["cash"] < pr:
                send_msg(c_id, f"❌ Need {pr}", token=self.token); return
            inv = d.get("inventory", {})
            inv[it] = inv.get(it, 0) + 1
            update_user_data(auth_id, {"cash": d["cash"] - pr, "inventory": inv})
            send_msg(c_id, f"✅ Bought {it}!", token=self.token); return

        if cmd_lower in ("inventory", "inv"):
            d = get_user_data(auth_id)
            inv = d.get("inventory", {})
            if not inv:
                send_msg(c_id, "📦 Empty", token=self.token); return
            send_msg(c_id, "📦 " + "\n".join(f"{k} x{v}" for k, v in inv.items()), token=self.token); return

        # GAMES
        if cmd_lower == "trivia":
            send_msg(c_id, owo_trivia_start(c_id, auth_id), token=self.token); return


        # ═══════════ VC / CALL ═══════════
        if cmd_lower.startswith("joinvc ") or cmd_lower.startswith("vcjoin "):
            pp = cmd_part.split(maxsplit=1)
            if len(pp) < 2:
                send_msg(c_id, "❌ Usage: `!joinvc <discord invite link>`", token=self.token)
                return
            invite_url = pp[1].strip()
            invite_code = parse_invite(invite_url)
            send_msg(c_id, f"🔍 Resolving invite `{invite_code}`...", token=self.token)

            def _do_join():
                # Get invite info
                info = get_invite_info(invite_code, self.token)
                if not info:
                    send_msg(c_id, "❌ Invalid or expired invite.", token=self.token)
                    return
                guild_id = info.get("guild", {}).get("id")
                guild_name = info.get("guild", {}).get("name", "server")
                vc_ch_id = info.get("channel", {}).get("id")
                if not guild_id or not vc_ch_id:
                    send_msg(c_id, "❌ Invite has no voice channel.", token=self.token)
                    return

                joined_count = 0
                for b in ALL_BOTS:
                    # Join guild first
                    join_guild(invite_code, b.token)
                    time.sleep(0.5)
                    # Join VC
                    if vc_send_op(b, guild_id, vc_ch_id):
                        joined_count += 1
                    time.sleep(0.5)

                send_msg(c_id,
                    f"🎧 **Joined VC** in **{guild_name}**\n"
                    f"✅ Bots joined: **{joined_count}/{len(ALL_BOTS)}**\n"
                    f"📞 VC Channel: `{vc_ch_id}`",
                    token=self.token)
            threading.Thread(target=_do_join, daemon=True).start()
            return

        if cmd_lower in ("joinvc", "vcjoin"):
            send_msg(c_id, "❌ Usage: `!joinvc <invite_link>` (need invite URL)", token=self.token)
            return

        if cmd_lower in ("leavevc", "vcleave"):
            if not guild_id:
                send_msg(c_id, "❌ Not in a guild.", token=self.token)
                return
            count = 0
            for b in ALL_BOTS:
                if vc_send_op(b, guild_id, None):
                    count += 1
                time.sleep(0.3)
            send_msg(c_id, f"👋 Left VC with **{count}** bots.", token=self.token)
            return

        # ═══ CALL in GC (group DM) ═══
        if cmd_lower == "call":
            if guild_id:
                send_msg(c_id, "❌ `!call` only works in group DMs. Use `!vcjoin` for servers.", token=self.token)
                return
            key = f"{self.token[:10]}_{c_id}"
            ACTIVE_CALL[key] = True

            # All bots join the DM call
            ok = 0
            for b in ALL_BOTS:
                if b.ws:
                    try:
                        b.ws.send(json.dumps({"op": 4, "d": {
                            "guild_id": None,
                            "channel_id": str(c_id),
                            "self_mute": False,
                            "self_deaf": False
                        }}))
                        ok += 1
                        thread_key = f"{b.token[:10]}_{c_id}"
                        ACTIVE_CALL[thread_key] = True
                        threading.Thread(target=call_keepalive_dm, args=(b, c_id), daemon=True).start()
                    except Exception:
                        pass
                time.sleep(0.3)

            # Setup voice-audio engine on the primary bot
            threading.Thread(target=lambda: (time.sleep(1.5), voice_join_gc(c_id, 0)), daemon=True).start()

            send_msg(c_id, f"📞 **Call started** with **{ok}** bots.\n"
                           f"⏳ Wait 5s, phir `!playaudio1` chalao.", token=self.token)
            return


        if cmd_lower in ("callstop", "stopcall"):
            if guild_id:
                send_msg(c_id, "❌ Only works in group DMs.", token=self.token)
                return
            try:
                voice_leave()
            except Exception:
                pass
            ok = 0
            for b in ALL_BOTS:
                if b.ws:
                    try:
                        b.ws.send(json.dumps({"op": 4, "d": {
                            "guild_id": None,
                            "channel_id": None,
                            "self_mute": True,
                            "self_deaf": True
                        }}))
                        ok += 1
                    except Exception:
                        pass
                time.sleep(0.2)
            for k in list(ACTIVE_CALL.keys()):
                if k.endswith(f"_{c_id}"):
                    ACTIVE_CALL[k] = False
            send_msg(c_id, f"📞 **Call ended** for **{ok}** bots. Audio stopped.", token=self.token)
            return


        # ═══════ PACK 1: UTILITY ═══════
        if cmd_lower.startswith("qr "):
            txt = cmd_part[3:].strip()
            if txt: send_msg(c_id, gen_qr_url(txt), token=self.token)
            return

        if cmd_lower.startswith("weather "):
            city = cmd_part[8:].strip()
            w = get_weather(city)
            send_msg(c_id, w if w else "❌ Weather fetch failed", token=self.token)
            return

        if cmd_lower.startswith("wiki "):
            t = cmd_part[5:].strip()
            w = wiki_summary(t)
            send_msg(c_id, w if w else "❌ Wikipedia fetch failed", token=self.token)
            return

        if cmd_lower.startswith("shorten "):
            u = cmd_part[8:].strip()
            s = shorten_url(u)
            send_msg(c_id, f"🔗 {s}" if s else "❌ Shorten failed", token=self.token)
            return

        if cmd_lower.startswith("calc "):
            expr = cmd_part[5:].strip()
            r = safe_calc(expr)
            send_msg(c_id, f"🧮 `{expr}` = **{r}**" if r else "❌ Invalid expression", token=self.token)
            return

        if cmd_lower == "uuid":
            import uuid as _u
            send_msg(c_id, f"🆔 `{_u.uuid4()}`", token=self.token)
            return

        if cmd_lower.startswith("password"):
            import secrets, string as _s
            n = int(cmd_part.split()[1]) if len(cmd_part.split()) > 1 and cmd_part.split()[1].isdigit() else 16
            chars = _s.ascii_letters + _s.digits + "!@#$%^&*"
            pw = ''.join(secrets.choice(chars) for _ in range(min(n, 64)))
            send_msg(c_id, f"🔐 `{pw}`", token=self.token)
            return

        if cmd_lower.startswith("hash "):
            import hashlib
            t = cmd_part[5:].encode()
            send_msg(c_id, f"SHA256: `{hashlib.sha256(t).hexdigest()}`\nMD5: `{hashlib.md5(t).hexdigest()}`", token=self.token)
            return

        if cmd_lower.startswith("base64 "):
            b = cmd_part[7:].strip()
            try:
                enc = base64.b64encode(b.encode()).decode()
                send_msg(c_id, f"🔒 Encode: `{enc}`", token=self.token)
            except: pass
            return

        # ═══════ PACK 1: FUN ═══════
        if cmd_lower.startswith("roast "):
            uid = extract_user_id_from_mention(cmd_part.split()[1])
            if uid:
                send_msg(c_id, f"🔥 <@{uid}> {random.choice(ROASTS)}", token=self.token)
            return

        if cmd_lower.startswith("compliment "):
            uid = extract_user_id_from_mention(cmd_part.split()[1])
            if uid:
                send_msg(c_id, f"💖 <@{uid}> {random.choice(COMPLIMENTS)}", token=self.token)
            return

        if cmd_lower.startswith("pickup"):
            send_msg(c_id, random.choice(PICKUP_LINES), token=self.token)
            return

        if cmd_lower.startswith("ship "):
            mentions = re.findall(r"<@!?(\d+)>", cmd_part)
            if len(mentions) < 2:
                send_msg(c_id, "❌ Usage: !ship @user1 @user2", token=self.token)
                return
            love = random.randint(0, 100)
            bar = "❤️" * (love // 10) + "🖤" * (10 - love // 10)
            send_msg(c_id, f"💕 **LOVE METER**\n<@{mentions[0]}> × <@{mentions[1]}>\n{bar}\n**{love}%** match!", token=self.token)
            return

        if cmd_lower.startswith("rate "):
            uid = extract_user_id_from_mention(cmd_part.split()[1])
            if uid:
                send_msg(c_id, f"⭐ <@{uid}> gets **{random.randint(1,10)}/10**", token=self.token)
            return

        if cmd_lower.startswith("rizz "):
            uid = extract_user_id_from_mention(cmd_part.split()[1])
            if uid:
                send_msg(c_id, f"😎 <@{uid}>'s rizz: **{random.randint(0,100)}/100**", token=self.token)
            return

        if cmd_lower.startswith("simp "):
            uid = extract_user_id_from_mention(cmd_part.split()[1])
            if uid:
                send_msg(c_id, f"💘 <@{uid}> simp level: **{random.randint(0,100)}%**", token=self.token)
            return

        if cmd_lower.startswith("sus "):
            uid = extract_user_id_from_mention(cmd_part.split()[1])
            if uid:
                send_msg(c_id, f"🔴 <@{uid}> sus meter: **{random.randint(0,100)}%** 🤨", token=self.token)
            return

        if cmd_lower == "truth":
            send_msg(c_id, f"❓ **TRUTH:** {random.choice(TRUTHS)}", token=self.token)
            return

        if cmd_lower == "dare":
            send_msg(c_id, f"🔥 **DARE:** {random.choice(DARES)}", token=self.token)
            return

        if cmd_lower in ("wyr", "wouldyourather"):
            send_msg(c_id, random.choice(WYR), token=self.token)
            return

        if cmd_lower == "fortune":
            send_msg(c_id, f"🥠 {random.choice(FORTUNES)}", token=self.token)
            return

        if cmd_lower == "tarot":
            send_msg(c_id, random.choice(TAROT), token=self.token)
            return

        if cmd_lower.startswith("horoscope "):
            sign = cmd_part.split()[1].lower()
            h = HOROSCOPE.get(sign)
            send_msg(c_id, f"🔮 **{sign.title()}**\n{h}" if h else "❌ Invalid sign. Try: aries, taurus...", token=self.token)
            return



        if cmd_lower.startswith("bank deposit "):
            try: amt = int(cmd_part.split()[2])
            except: return
            d = get_user_data(auth_id)
            if d["cash"] < amt: 
                send_msg(c_id, "❌ Not enough cash.", token=self.token); return
            update_user_data(auth_id, {"cash": d["cash"] - amt, "bank": d.get("bank", 0) + amt})
            send_msg(c_id, f"🏦 Deposited **{amt}** cash!", token=self.token)
            return

        if cmd_lower.startswith("bank withdraw "):
            try: amt = int(cmd_part.split()[2])
            except: return
            d = get_user_data(auth_id)
            if d.get("bank", 0) < amt:
                send_msg(c_id, "❌ Not enough in bank.", token=self.token); return
            update_user_data(auth_id, {"cash": d["cash"] + amt, "bank": d["bank"] - amt})
            send_msg(c_id, f"💵 Withdrew **{amt}** cash!", token=self.token)
            return

        if cmd_lower in ("bank", "bank balance"):
            d = get_user_data(auth_id)
            send_msg(c_id, f"🏦 Bank: **{d.get('bank', 0)}**\n💰 Cash: **{d['cash']}**", token=self.token)
            return

        if cmd_lower == "hunt":
            d = get_user_data(auth_id)
            if time.time() - d.get("last_hunt", 0) < 300:
                send_msg(c_id, "⏳ Wait 5 min.", token=self.token); return
            earned = random.randint(50, 400)
            animals = ["🦌 deer", "🐗 boar", "🐺 wolf", "🐰 rabbit", "🦊 fox", "🐻 bear"]
            update_user_data(auth_id, {"cash": d["cash"] + earned, "last_hunt": time.time()})
            send_msg(c_id, f"🏹 You hunted {random.choice(animals)} and earned **{earned}** cash!", token=self.token)
            return

        if cmd_lower == "fish":
            d = get_user_data(auth_id)
            if time.time() - d.get("last_fish", 0) < 180:
                send_msg(c_id, "⏳ Wait 3 min.", token=self.token); return
            earned = random.randint(30, 300)
            fish = ["🐟 tuna", "🐠 tropical", "🐡 puffer", "🦈 shark", "🐙 octopus", "🦐 shrimp"]
            update_user_data(auth_id, {"cash": d["cash"] + earned, "last_fish": time.time()})
            send_msg(c_id, f"🎣 You caught a {random.choice(fish)}! Earned **{earned}**!", token=self.token)
            return

        if cmd_lower == "mine":
            d = get_user_data(auth_id)
            if time.time() - d.get("last_mine", 0) < 600:
                send_msg(c_id, "⏳ Wait 10 min.", token=self.token); return
            earned = random.randint(100, 800)
            ore = ["⛏ coal", "💎 diamond", "🥇 gold", "🥈 silver", "🪨 stone"]
            update_user_data(auth_id, {"cash": d["cash"] + earned, "last_mine": time.time()})
            send_msg(c_id, f"⛏ You mined {random.choice(ore)} worth **{earned}** cash!", token=self.token)
            return

        if cmd_lower == "farm":
            d = get_user_data(auth_id)
            if time.time() - d.get("last_farm", 0) < 900:
                send_msg(c_id, "⏳ Wait 15 min.", token=self.token); return
            earned = random.randint(200, 600)
            crop = ["🌾 wheat", "🌽 corn", "🍅 tomato", "🥕 carrot", "🥔 potato"]
            update_user_data(auth_id, {"cash": d["cash"] + earned, "last_farm": time.time()})
            send_msg(c_id, f"🌱 You farmed {random.choice(crop)} and earned **{earned}** cash!", token=self.token)
            return

        if cmd_lower.startswith("marry "):
            uid = extract_user_id_from_mention(cmd_part.split()[1])
            if not uid or uid == auth_id:
                send_msg(c_id, "❌ Invalid.", token=self.token); return
            d = get_user_data(auth_id)
            if d.get("married_to"):
                send_msg(c_id, "❌ Already married!", token=self.token); return
            update_user_data(auth_id, {"married_to": uid})
            update_user_data(uid, {"married_to": auth_id})
            send_msg(c_id, f"💍 **{auth_username}** married <@{uid}>! 💒", token=self.token)
            return

        if cmd_lower == "divorce":
            d = get_user_data(auth_id)
            spouse = d.get("married_to")
            if not spouse:
                send_msg(c_id, "❌ Not married.", token=self.token); return
            update_user_data(auth_id, {"married_to": None})
            update_user_data(spouse, {"married_to": None})
            send_msg(c_id, f"💔 Divorced from <@{spouse}>", token=self.token)
            return

        # ═══════ PACK 1: MEDIA ═══════
        if cmd_lower in ("waifu", "neko"):
            url = nekos_best(cmd_lower)
            if url: send_msg(c_id, url, token=self.token)
            else: send_msg(c_id, "❌ Fetch failed.", token=self.token)
            return

        if cmd_lower.startswith("lyrics "):
            s = cmd_part[7:].strip()
            l = fetch_lyrics(s)
            send_msg(c_id, l if l else "❌ Lyrics not found.", token=self.token)
            return

        if cmd_lower == "8ball" or cmd_lower.startswith("8ball "):
            send_msg(c_id, f"🎱 {random.choice(['Yes','No','Maybe','Definitely','Not sure','Ask later','Absolutely','Never'])}", token=self.token)
            return



        # ═══════ PACK 2: IMAGE TOOLS ═══════
        if cmd_lower.startswith("trigger ") or cmd_lower.startswith("wanted ") or cmd_lower.startswith("rip ") or cmd_lower.startswith("gay ") or cmd_lower.startswith("invert ") or cmd_lower.startswith("deepfry ") or cmd_lower.startswith("blur ") or cmd_lower.startswith("jail ") or cmd_lower.startswith("wasted ") or cmd_lower.startswith("affect "):
            action = cmd_lower.split()[0]
            parts = cmd_part.split()
            if len(parts) < 2:
                send_msg(c_id, f"❌ Usage: !{action} @user", token=self.token)
                return
            uid = extract_user_id_from_mention(parts[1])
            if not uid:
                send_msg(c_id, "❌ Invalid user", token=self.token)
                return
            send_msg(c_id, f"🖼️ Generating **{action}**...", token=self.token)
            def _do_img():
                av = get_avatar_url(uid, self.token)
                if not av:
                    send_msg(c_id, "❌ Could not fetch avatar.", token=self.token)
                    return
                img = dagpi_image(action, av)
                if not img:
                    send_msg(c_id, "❌ Image gen failed (api down or rate limit).", token=self.token)
                    return
                if send_png(c_id, img, self.token, f"{action}.png"):
                    pass
            threading.Thread(target=_do_img, daemon=True).start()
            return

        if cmd_lower in ("imghelp", "imgcmds"):
            send_msg(c_id, "🖼️ **Image Tools**\n`trigger` `wanted` `rip` `gay` `invert` `deepfry` `blur` `jail` `wasted` `affect`\n\nUsage: `!trigger @user`", token=self.token)
            return

        # ═══════ PACK 2: INFO ═══════
        if cmd_lower.startswith("userstats "):
            uid = extract_user_id_from_mention(cmd_part.split()[1])
            if not uid:
                send_msg(c_id, "❌ Invalid user", token=self.token); return
            try:
                r = requests.get(f"https://discord.com/api/v9/users/{uid}/profile", headers={"Authorization": self.token}, timeout=8)
                if r.status_code != 200:
                    send_msg(c_id, "❌ Failed to fetch.", token=self.token); return
                d = r.json()
                u = d.get("user", {})
                bio, _ = d.get("user", {}).get("bio", ""), None
                badges = d.get("badges", [])
                connections = d.get("connected_accounts", [])
                mutual = len(d.get("mutual_guilds", []))
                msg = (f"👤 **{u.get('username','?')}**\n"
                       f"🆔 `{uid}`\n"
                       f"📝 Bio: {u.get('bio') or 'None'}\n"
                       f"🎖️ Badges: {len(badges)}\n"
                       f"🔗 Connections: {len(connections)}\n"
                       f"👥 Mutual servers: {mutual}")
                send_msg(c_id, msg, token=self.token)
            except: send_msg(c_id, "❌ Error", token=self.token)
            return

        if cmd_lower == "membercount":
            if not guild_id:
                send_msg(c_id, "❌ Server only.", token=self.token); return
            try:
                r = requests.get(f"https://discord.com/api/v9/guilds/{guild_id}?with_counts=true",
                                 headers={"Authorization": self.token}, timeout=5)
                if r.status_code == 200:
                    d = r.json()
                    send_msg(c_id, f"👥 Members: **{d.get('approximate_member_count', '?')}**\n🟢 Online: **{d.get('approximate_presence_count', '?')}**", token=self.token)
            except: pass
            return

        if cmd_lower == "channelinfo":
            try:
                r = requests.get(f"https://discord.com/api/v9/channels/{c_id}", headers={"Authorization": self.token}, timeout=5)
                if r.status_code == 200:
                    d = r.json()
                    send_msg(c_id, f"📁 **Channel Info**\nName: `{d.get('name')}`\nID: `{c_id}`\nType: {d.get('type')}\nNSFW: {d.get('nsfw', False)}", token=self.token)
            except: pass
            return

        if cmd_lower.startswith("inviteinfo "):
            code = cmd_part.split()[1].split("/")[-1]
            try:
                r = requests.get(f"https://discord.com/api/v9/invites/{code}?with_counts=true",
                                 headers={"Authorization": self.token}, timeout=5)
                if r.status_code == 200:
                    d = r.json()
                    g = d.get("guild", {})
                    send_msg(c_id, f"📨 **Invite Info**\nGuild: **{g.get('name')}**\nID: `{g.get('id')}`\nMembers: {d.get('approximate_member_count', '?')}\nOnline: {d.get('approximate_presence_count', '?')}\nChannel: #{d.get('channel', {}).get('name', '?')}", token=self.token)
                else: send_msg(c_id, "❌ Invalid invite", token=self.token)
            except: send_msg(c_id, "❌ Error", token=self.token)
            return

        if cmd_lower == "bans":
            if not guild_id:
                send_msg(c_id, "❌ Server only.", token=self.token); return
            try:
                r = requests.get(f"https://discord.com/api/v9/guilds/{guild_id}/bans?limit=50",
                                 headers={"Authorization": self.token}, timeout=8)
                if r.status_code == 200:
                    bans = r.json()
                    if not bans:
                        send_msg(c_id, "✅ No bans.", token=self.token); return
                    lines = [f"`{b['user']['username']}` — `{b['user']['id']}`" for b in bans[:20]]
                    send_msg(c_id, f"🔨 **Bans ({len(bans)}):**\n" + "\n".join(lines), token=self.token)
                else: send_msg(c_id, f"❌ Failed: HTTP {r.status_code}", token=self.token)
            except: send_msg(c_id, "❌ Error", token=self.token)
            return

        if cmd_lower == "roles":
            if not guild_id:
                send_msg(c_id, "❌ Server only.", token=self.token); return
            try:
                r = requests.get(f"https://discord.com/api/v9/guilds/{guild_id}/roles",
                                 headers={"Authorization": self.token}, timeout=5)
                if r.status_code == 200:
                    roles = r.json()
                    lines = [f"`{ro['name']}` — `{ro['id']}`" for ro in roles[:25]]
                    send_msg(c_id, f"🎭 **Roles ({len(roles)}):**\n" + "\n".join(lines), token=self.token)
            except: pass
            return

        # ═══════ PACK 2: BOT CUSTOMIZATION ═══════
        if cmd_lower.startswith("bio "):
            txt = cmd_part[4:].strip()[:190]
            try:
                r = requests.patch("https://discord.com/api/v9/users/@me",
                                   headers={"Authorization": self.token, "Content-Type": "application/json"},
                                   json={"bio": txt}, timeout=8)
                send_msg(c_id, f"✅ Bio updated." if r.status_code == 200 else f"❌ Failed: {r.status_code}", token=self.token)
            except: send_msg(c_id, "❌ Error", token=self.token)
            return

        if cmd_lower.startswith("status "):
            parts = cmd_part.split(maxsplit=1)
            if len(parts) < 2: return
            st = parts[1].lower()
            if st not in ("online", "idle", "dnd", "invisible"):
                send_msg(c_id, "❌ Use: online | idle | dnd | invisible", token=self.token); return
            if self.ws:
                try:
                    self.ws.send(json.dumps({"op": 3, "d": {"since": 0, "activities": [], "status": st, "afk": False}}))
                    send_msg(c_id, f"✅ Status: **{st}**", token=self.token)
                except: pass
            return

        if cmd_lower.startswith("customstatus "):
            parts = cmd_part.split(maxsplit=1)
            if len(parts) < 2: return
            txt = parts[1][:128]
            if self.ws:
                try:
                    self.ws.send(json.dumps({"op": 3, "d": {"since": 0, "activities": [{"name": txt, "type": 4}], "status": "online", "afk": False}}))
                    send_msg(c_id, f"✅ Custom status: **{txt}**", token=self.token)
                except: pass
            return

        if cmd_lower == "clearcustomstatus":
            if self.ws:
                try:
                    self.ws.send(json.dumps({"op": 3, "d": {"since": 0, "activities": [], "status": "online", "afk": False}}))
                    send_msg(c_id, "✅ Custom status cleared.", token=self.token)
                except: pass
            return

        if cmd_lower == "about":
            send_msg(c_id, "🤖 **ZANE SELFBOT**\nBuilt by: 𝗭𝗔𝗡𝗘 𝗕𝗜𝗟𝗨\nVersion: v5\nFeatures: Spam / Rename / GC / OWO / Nuke / Host / VC\nPrefix: `!`", token=self.token)
            return

        # ═══════ PACK 2: ADVANCED ADMIN ═══════
        if cmd_lower.startswith("massban "):
            if not guild_id: return
            uids = re.findall(r"\d+", cmd_part[8:])
            if not uids: return
            send_msg(c_id, f"🔨 Mass banning {len(uids)} users...", token=self.token)
            def _mb():
                ok = 0
                for uid in uids:
                    try:
                        r = requests.put(f"https://discord.com/api/v9/guilds/{guild_id}/bans/{uid}",
                                         headers={"Authorization": self.token, "Content-Type": "application/json"},
                                         json={"delete_message_seconds": 0}, timeout=5)
                        if r.status_code in (200, 204): ok += 1
                    except: pass
                    time.sleep(0.3)
                send_msg(c_id, f"✅ Mass ban: {ok}/{len(uids)}", token=self.token)
            threading.Thread(target=_mb, daemon=True).start()
            return

        if cmd_lower.startswith("masskick "):
            if not guild_id: return
            uids = re.findall(r"\d+", cmd_part[9:])
            if not uids: return
            send_msg(c_id, f"👢 Mass kicking {len(uids)}...", token=self.token)
            def _mk():
                ok = 0
                for uid in uids:
                    try:
                        r = requests.delete(f"https://discord.com/api/v9/guilds/{guild_id}/members/{uid}",
                                            headers={"Authorization": self.token}, timeout=5)
                        if r.status_code == 204: ok += 1
                    except: pass
                    time.sleep(0.3)
                send_msg(c_id, f"✅ Mass kick: {ok}/{len(uids)}", token=self.token)
            threading.Thread(target=_mk, daemon=True).start()
            return

        if cmd_lower == "lockdown":
            if not guild_id: return
            try:
                chs = requests.get(f"https://discord.com/api/v9/guilds/{guild_id}/channels",
                                   headers={"Authorization": self.token}, timeout=8).json()
                ok = 0
                for ch in chs:
                    if ch.get("type") in (0, 2, 5):
                        try:
                            requests.patch(f"https://discord.com/api/v9/channels/{ch['id']}",
                                           headers={"Authorization": self.token, "Content-Type": "application/json"},
                                           json={"rate_limit_per_user": 21600}, timeout=5)
                            ok += 1
                        except: pass
                        time.sleep(0.2)
                send_msg(c_id, f"🔒 Lockdown: {ok}/{len(chs)} channels locked.", token=self.token)
            except: pass
            return

        if cmd_lower == "unlockdown":
            if not guild_id: return
            try:
                chs = requests.get(f"https://discord.com/api/v9/guilds/{guild_id}/channels",
                                   headers={"Authorization": self.token}, timeout=8).json()
                ok = 0
                for ch in chs:
                    try:
                        requests.patch(f"https://discord.com/api/v9/channels/{ch['id']}",
                                       headers={"Authorization": self.token, "Content-Type": "application/json"},
                                       json={"rate_limit_per_user": 0}, timeout=5)
                        ok += 1
                    except: pass
                    time.sleep(0.2)
                send_msg(c_id, f"🔓 Unlocked {ok} channels.", token=self.token)
            except: pass
            return

        if cmd_lower.startswith("slowmode "):
            try: sec = min(int(cmd_part.split()[1]), 21600)
            except: return
            try:
                r = requests.patch(f"https://discord.com/api/v9/channels/{c_id}",
                                   headers={"Authorization": self.token, "Content-Type": "application/json"},
                                   json={"rate_limit_per_user": sec}, timeout=5)
                send_msg(c_id, f"⏱ Slowmode: {sec}s" if r.status_code == 200 else "❌ Failed", token=self.token)
            except: pass
            return

        if cmd_lower.startswith("rolecreate "):
            if not guild_id: return
            name = cmd_part[11:].strip()[:100]
            try:
                r = requests.post(f"https://discord.com/api/v9/guilds/{guild_id}/roles",
                                  headers={"Authorization": self.token, "Content-Type": "application/json"},
                                  json={"name": name}, timeout=5)
                if r.status_code == 200:
                    send_msg(c_id, f"✅ Role created: **{name}**", token=self.token)
                else: send_msg(c_id, f"❌ Failed: {r.status_code}", token=self.token)
            except: pass
            return

        if cmd_lower.startswith("roledelete "):
            if not guild_id: return
            rid = re.findall(r"\d+", cmd_part)
            if not rid: return
            try:
                r = requests.delete(f"https://discord.com/api/v9/guilds/{guild_id}/roles/{rid[0]}",
                                    headers={"Authorization": self.token}, timeout=5)
                send_msg(c_id, f"✅ Role deleted." if r.status_code == 204 else f"❌ Failed: {r.status_code}", token=self.token)
            except: pass
            return

        if cmd_lower.startswith("roleassign "):
            if not guild_id: return
            p = cmd_part.split()
            if len(p) < 3: return
            uid = extract_user_id_from_mention(p[1])
            rid = re.findall(r"\d+", p[2])
            if not uid or not rid: return
            try:
                r = requests.put(f"https://discord.com/api/v9/guilds/{guild_id}/members/{uid}/roles/{rid[0]}",
                                 headers={"Authorization": self.token}, timeout=5)
                send_msg(c_id, f"✅ Role assigned." if r.status_code == 204 else f"❌ Failed: {r.status_code}", token=self.token)
            except: pass
            return

        if cmd_lower == "webhooks":
            try:
                r = requests.get(f"https://discord.com/api/v9/channels/{c_id}/webhooks",
                                 headers={"Authorization": self.token}, timeout=5)
                if r.status_code == 200:
                    whs = r.json()
                    if not whs:
                        send_msg(c_id, "ℹ️ No webhooks.", token=self.token); return
                    lines = [f"`{w['name']}` — `{w['id']}`" for w in whs[:15]]
                    send_msg(c_id, f"🔗 **Webhooks:**\n" + "\n".join(lines), token=self.token)
            except: pass
            return

        if cmd_lower.startswith("createwebhook "):
            name = cmd_part[14:].strip()[:80] or "ZANE"
            try:
                r = requests.post(f"https://discord.com/api/v9/channels/{c_id}/webhooks",
                                  headers={"Authorization": self.token, "Content-Type": "application/json"},
                                  json={"name": name}, timeout=5)
                if r.status_code == 200:
                    d = r.json()
                    send_msg(c_id, f"✅ Webhook created: `{name}`", token=self.token)
                else: send_msg(c_id, f"❌ Failed: {r.status_code}", token=self.token)
            except: pass
            return

        if cmd_lower.startswith("delwebhook "):
            wid = re.findall(r"\d+", cmd_part)
            if not wid: return
            try:
                r = requests.delete(f"https://discord.com/api/v9/webhooks/{wid[0]}",
                                    headers={"Authorization": self.token}, timeout=5)
                send_msg(c_id, f"✅ Deleted." if r.status_code == 204 else f"❌ Failed: {r.status_code}", token=self.token)
            except: pass
            return



        # ═══════ PACK 3: MEDIA ═══════
        if cmd_lower.startswith("yt "):
            r = yt_info(cmd_part[3:].strip())
            send_msg(c_id, r if r else "❌ YT fetch failed", token=self.token)
            return

        if cmd_lower.startswith("anime "):
            r = anime_search(cmd_part[6:].strip())
            send_msg(c_id, r if r else "❌ Anime not found", token=self.token)
            return

        if cmd_lower.startswith("manga "):
            r = manga_search(cmd_part[6:].strip())
            send_msg(c_id, r if r else "❌ Manga not found", token=self.token)
            return

        if cmd_lower.startswith("spotify "):
            r = spotify_search(cmd_part[8:].strip())
            send_msg(c_id, r if r else "❌ Not found", token=self.token)
            return

        # ═══════ PACK 3: GAMES ═══════

        if cmd_lower.startswith("dice2"):
            p = cmd_part.split()
            sides = int(p[1]) if len(p) > 1 and p[1].isdigit() else 6
            count = int(p[2]) if len(p) > 2 and p[2].isdigit() else 1
            rolls, total = roll_dice_str(sides, count)
            send_msg(c_id, f"🎲 Rolls: `{rolls}`\nTotal: **{total}**", token=self.token)
            return

        if cmd_lower == "coinflip2":
            send_msg(c_id, f"🪙 **{random.choice(['HEADS','TAILS'])}**", token=self.token)
            return


        if cmd_lower == "lottery buy":
            d = get_user_data(auth_id)
            price = 100
            if d["cash"] < price:
                send_msg(c_id, "❌ Need 100 cash.", token=self.token); return
            tickets = LOTTERY_TICKETS.get(auth_id, 0)
            LOTTERY_TICKETS[auth_id] = tickets + 1
            LOTTERY_POT[0] += price
            update_user_data(auth_id, {"cash": d["cash"] - price})
            send_msg(c_id, f"🎟 Ticket bought! You have **{LOTTERY_TICKETS[auth_id]}** tickets.\n💰 Pot: **{LOTTERY_POT[0]}**", token=self.token)
            return

        if cmd_lower == "lottery info":
            send_msg(c_id, f"🎰 **LOTTERY**\n💰 Pot: **{LOTTERY_POT[0]}**\n👥 Players: **{len(LOTTERY_TICKETS)}**\n🎟 Ticket: 100 cash\nBuy: `!lottery buy`", token=self.token)
            return

        if cmd_lower == "lottery draw":
            if not is_owner:
                send_msg(c_id, "❌ Owner only.", token=self.token); return
            if not LOTTERY_TICKETS:
                send_msg(c_id, "❌ No tickets sold.", token=self.token); return
            pool = []
            for uid, n in LOTTERY_TICKETS.items():
                pool.extend([uid] * n)
            winner = random.choice(pool)
            d = get_user_data(winner)
            update_user_data(winner, {"cash": d["cash"] + LOTTERY_POT[0]})
            send_msg(c_id, f"🎉 **LOTTERY DRAW!**\nWinner: <@{winner}>\nPrize: **{LOTTERY_POT[0]}** cash!", token=self.token)
            LOTTERY_TICKETS.clear()
            LOTTERY_POT[0] = 0
            return

        if cmd_lower == "bossfight" or cmd_lower == "boss":
            d = get_user_data(auth_id)
            if time.time() - d.get("last_boss", 0) < 1800:
                send_msg(c_id, "⏳ Wait 30 min.", token=self.token); return
            boss, dmg, reward = random.choice(BOSS_LIST)
            win = random.random() < 0.55
            if win:
                update_user_data(auth_id, {"cash": d["cash"] + reward, "last_boss": time.time()})
                send_msg(c_id, f"⚔️ You fought **{boss}**\n🎉 **WON!** +**{reward}** cash!", token=self.token)
            else:
                loss = min(int(d["cash"] * 0.05), 200)
                update_user_data(auth_id, {"cash": d["cash"] - loss, "last_boss": time.time()})
                send_msg(c_id, f"⚔️ You fought **{boss}**\n💀 **LOST!** -**{loss}** cash", token=self.token)
            return

        if cmd_lower == "pet" or cmd_lower == "mypet":
            d = get_user_data(auth_id)
            pet = d.get("pet")
            if not pet:
                send_msg(c_id, "🐾 No pet! Use `!adopt2` to get one.", token=self.token); return
            send_msg(c_id, f"🐾 **Your Pet**\n{pet['name']}\n❤️ Health: {pet['hp']}/100\n🍖 Hunger: {pet['food']}/100", token=self.token)
            return

        if cmd_lower == "adopt2":
            d = get_user_data(auth_id)
            if d.get("pet"):
                send_msg(c_id, "❌ Already have a pet. Use `!abandonpet` first.", token=self.token); return
            name, trait = random.choice(PET_LIST)
            pet = {"name": name, "trait": trait, "hp": 100, "food": 100}
            update_user_data(auth_id, {"pet": pet})
            send_msg(c_id, f"🎉 You adopted **{name}** ({trait})!\nUse `!pet` to check status.", token=self.token)
            return

        if cmd_lower == "feedpet":
            d = get_user_data(auth_id)
            pet = d.get("pet")
            if not pet:
                send_msg(c_id, "❌ No pet.", token=self.token); return
            if d["cash"] < 50:
                send_msg(c_id, "❌ Need 50 cash to feed.", token=self.token); return
            pet["food"] = min(100, pet["food"] + 30)
            update_user_data(auth_id, {"cash": d["cash"] - 50, "pet": pet})
            send_msg(c_id, f"🍖 Fed {pet['name']}! Food: {pet['food']}/100", token=self.token)
            return

        if cmd_lower == "abandonpet":
            d = get_user_data(auth_id)
            if not d.get("pet"):
                send_msg(c_id, "❌ No pet.", token=self.token); return
            update_user_data(auth_id, {"pet": None})
            send_msg(c_id, "💔 Pet abandoned.", token=self.token)
            return


        if cmd_lower.startswith("removeaccess "):
            if not is_owner:
                send_msg(c_id, "❌ Owner only.", token=self.token); return
            _p = cmd_part.split()
            if len(_p) < 2: return
            _uid = extract_user_id_from_mention(_p[1])
            if not _uid: return
            if len(_p) >= 3:
                _bn = _p[2].strip().lower().lstrip('@')
                if _bn in BOT_ACCESS and _uid in BOT_ACCESS[_bn]:
                    BOT_ACCESS[_bn].remove(_uid)
                    if not BOT_ACCESS[_bn]: del BOT_ACCESS[_bn]
                    save_bot_access(BOT_ACCESS)
                    send_msg(c_id, f"✅ Removed <@{_uid}> from **{_bn}**", token=self.token)
                else:
                    send_msg(c_id, f"ℹ️ Not in {_bn}", token=self.token)
                return
            if _uid in SUDO_USERS:
                SUDO_USERS.remove(_uid); save_sudo(SUDO_USERS)
                send_msg(c_id, f"✅ Removed global access from <@{_uid}>", token=self.token)
            else:
                send_msg(c_id, "ℹ️ Not in global", token=self.token)
            return

        if cmd_lower.startswith("accesslist"):
            _p = cmd_part.split()
            if len(_p) >= 2:
                _bn = _p[1].strip().lower().lstrip('@')
                _us = BOT_ACCESS.get(_bn, [])
                if not _us:
                    send_msg(c_id, f"ℹ️ No one has access to **{_bn}**", token=self.token); return
                _lines = [f"`{i+1}.` <@{u}>" for i, u in enumerate(_us)]
                send_msg(c_id, f"📋 **{_bn}** access:\n" + "\n".join(_lines), token=self.token)
                return
            if not BOT_ACCESS:
                send_msg(c_id, "ℹ️ No per-bot access set.", token=self.token); return
            _lines = [f"**{bn}** → {len(us)} user(s)" for bn, us in BOT_ACCESS.items()]
            send_msg(c_id, "📋 **Per-Bot Access:**\n" + "\n".join(_lines), token=self.token)
            return

        if cmd_lower in ("stats", "botstats"):
            up = int(time.time() - STATS.get("started", time.time()))
            lines = [
                "📊 **ZANE BOT STATS**",
                f"⏱ Uptime: **{up//3600}h {(up%3600)//60}m {up%60}s**",
                f"🎯 Total: **{STATS.get('total', 0)}**",
                f"👥 Users: **{len(STATS.get('users', {}))}**",
                f"🤖 Bots: **{len(STATS.get('bots', {}))}**",
                "",
                "**Top 5 Users:**",
            ]
            tu = sorted(STATS.get("users", {}).items(), key=lambda x: -x[1])[:5]
            for u, n in tu: lines.append(f"`{n}` · <@{u}>")
            if not tu: lines.append("_No data_")
            lines.append("")
            lines.append("**Top 5 Bots:**")
            tb = sorted(STATS.get("bots", {}).items(), key=lambda x: -x[1])[:5]
            for b, n in tb: lines.append(f"`{n}` · **{b}**")
            if not tb: lines.append("_No data_")
            lines.append("")
            lines.append("**Top 8 Commands:**")
            tc = sorted(STATS.get("commands", {}).items(), key=lambda x: -x[1])[:8]
            for cm, n in tc: lines.append(f"`{n}` · `!{cm}`")
            if not tc: lines.append("_No data_")
            send_msg(c_id, "\n".join(lines), token=self.token)
            return

        if cmd_lower in ("statsreset", "resetstats"):
            if not is_owner:
                send_msg(c_id, "❌ Owner only.", token=self.token); return
            STATS.clear()
            STATS.update({"total": 0, "users": {}, "bots": {}, "commands": {}, "started": time.time()})
            save_stats()
            send_msg(c_id, "✅ **Stats reset!** All counters cleared.", token=self.token)
            return


        if cmd_lower in ("leavefakegcs", "leavefake"):
            send_msg(c_id, "🔍 Scanning all GCs to find non-owned ones...", token=self.token)
            def _do_fake():
                total = 0
                left = 0
                failed = 0
                skipped = 0
                for b in ALL_BOTS:
                    try:
                        gcs = fetch_gcs(b.token)
                    except:
                        continue
                    for gid, gname in gcs:
                        total += 1
                        try:
                            # Fetch channel details to check owner
                            r = _fire_request("GET", f"https://discord.com/api/v9/channels/{gid}",
                                              b.token, headers={"Authorization": b.token}, fast_path=True)
                            if r is None or r.status_code != 200:
                                failed += 1
                                continue
                            d = r.json()
                            owner_id = d.get("owner_id")
                            my_id = b.user_id
                            if owner_id == my_id:
                                skipped += 1
                                continue
                            # Not owner → leave
                            try:
                                send_msg(gid, DEPARTURE_MSG, token=b.token)
                                leave_gc(gid, b.token)
                                left += 1
                            except:
                                failed += 1
                        except:
                            failed += 1
                        time.sleep(0.3)
                send_msg(c_id,
                    f"✅ **leavefakegcs done**\n"
                    f"```\n"
                    f"Total scanned · {total}\n"
                    f"Left          · {left}\n"
                    f"Owned (kept)  · {skipped}\n"
                    f"Failed        · {failed}\n"
                    f"```",
                    token=self.token)
            threading.Thread(target=_do_fake, daemon=True).start()
            return


        # ═══════════════ DOMAINEXP ═══════════════
        
        # ═══════════════ GAMEOVER (current GC only) ═══════════════
        if cmd_lower == "gameover":
            send_gif(c_id, GIF_GAMEOVER, self.token)
            send_msg(c_id, "💀 GAME OVER", token=self.token)
            return

        # ═══════════════ GAMEOVERALL (every GC) ═══════════════
        if cmd_lower == "gameoverall":
            def _go_all():
                total = 0
                for b in ALL_BOTS:
                    try:
                        gcs = fetch_gcs(b.token)
                        for gid, _ in gcs:
                            try:
                                requests.post(f"https://discord.com/api/v9/channels/{gid}/messages",
                                              headers={"Authorization": b.token, "Content-Type": "application/json"},
                                              json={"content": GIF_GAMEOVER}, timeout=5)
                                total += 1
                            except: pass
                            time.sleep(0.1)
                    except: pass
                send_msg(c_id, f"✅ GameOver GIF sent to **{total}** GCs", token=self.token)
            threading.Thread(target=_go_all, daemon=True).start()
            return


        # ═══════════ PFP ═══════════



        if cmd_lower in ("stopaudio", "leaveallvc"):
            if not guild_id:
                send_msg(c_id, "❌ Server only.", token=self.token)
                return
            for b in ALL_BOTS:
                if b.ws:
                    try:
                        b.ws.send(json.dumps({"op": 4, "d": {
                            "guild_id": str(guild_id),
                            "channel_id": None, "self_mute": False, "self_deaf": False
                        }}))
                    except: pass
                time.sleep(0.3)
            send_msg(c_id, "👋 Left VC.", token=self.token)
            return



        # ============ DISPLAYNAME (clean) ============
        if cmd_lower == "pfp":
            img_url = None
            for a in attachments:
                if a.get("content_type", "").startswith("image/"):
                    img_url = a.get("url"); break
            if not img_url:
                img_url = fetch_last_image(c_id, self.token)
            if not img_url:
                send_msg(c_id, "❌ Attach or reply to an image, then run `!pfp`", token=self.token); return
            send_msg(c_id, f"🖼 Changing PFP on {len(ALL_BOTS)} bot(s)...", token=self.token)

            def _pfp_job():
                try:
                    img_bytes = requests.get(img_url, timeout=15).content
                except Exception as e:
                    send_msg(c_id, f"❌ Download failed: {e}", token=self.token); return
                if len(img_bytes) > 8 * 1024 * 1024:
                    send_msg(c_id, f"❌ Too large ({len(img_bytes)//1024}KB > 8MB)", token=self.token); return

                if img_bytes[:8] == b"\x89PNG\r\n\x1a\n":
                    mime = "image/png"
                elif img_bytes[:3] == b"\xff\xd8\xff":
                    mime = "image/jpeg"
                elif img_bytes[:6] in (b"GIF87a", b"GIF89a"):
                    mime = "image/gif"
                else:
                    mime = "image/png"

                b64 = base64.b64encode(img_bytes).decode()
                data_uri = f"data:{mime};base64,{b64}"

                ok = 0; fail = 0; captcha_hit = False
                for b in ALL_BOTS:
                    try:
                        r = requests.patch(
                            "https://discord.com/api/v9/users/@me",
                            headers=_client_headers(b.token, json_body=True),
                            json={"avatar": data_uri},
                            timeout=15,
                        )
                        if r.status_code == 200:
                            ok += 1
                            print(f"[PFP OK] {getattr(b,'user_username','?')}")
                        else:
                            fail += 1
                            body = ""
                            try: body = r.text[:200]
                            except: pass
                            if "captcha" in body.lower():
                                captcha_hit = True
                            print(f"[PFP FAIL {r.status_code}] {getattr(b,'user_username','?')}: {body[:150]}")
                    except Exception as e:
                        fail += 1
                        print(f"[PFP EXC] {e}")
                    time.sleep(3.0)

                msg = f"✅ PFP: **{ok}/{len(ALL_BOTS)}**"
                if fail: msg += f" · ❌ {fail}"
                if captcha_hit:
                    msg += "\n\n⚠️ **Discord is requesting CAPTCHA**\n"
                    msg += "This is Discord's anti-bot security — cannot be bypassed.\n"
                    msg += "**Fix:** Manually change PFP once via the Discord app. Then the bot will work for ~24h."
                send_msg(c_id, msg, token=self.token)

            threading.Thread(target=_pfp_job, daemon=True).start()
            return



        if cmd_lower.startswith("displayname ") or cmd_lower.startswith("dn "):
            parts = cmd_part.split(maxsplit=1)
            if len(parts) < 2:
                send_msg(c_id, "❌ Usage: `!displayname <name>`", token=self.token); return
            new_name = parts[1].strip()[:32]
            if not new_name:
                send_msg(c_id, "❌ Name cannot be empty", token=self.token); return
            send_msg(c_id, f"📝 Setting display name to `{new_name}` on {len(ALL_BOTS)} bot(s)...", token=self.token)

            def _dn_job():
                ok = 0; fail = 0; captcha_hit = False
                for b in ALL_BOTS:
                    try:
                        r = requests.patch(
                            "https://discord.com/api/v9/users/@me",
                            headers=_client_headers(b.token, json_body=True),
                            json={"global_name": new_name},
                            timeout=15,
                        )
                        if r.status_code == 200:
                            ok += 1
                            print(f"[DN OK] {getattr(b,'user_username','?')}")
                        else:
                            fail += 1
                            body = ""
                            try: body = r.text[:200]
                            except: pass
                            if "captcha" in body.lower():
                                captcha_hit = True
                            print(f"[DN FAIL {r.status_code}] {getattr(b,'user_username','?')}: {body[:150]}")
                    except Exception as e:
                        fail += 1
                        print(f"[DN EXC] {e}")
                    time.sleep(3.0)

                msg = f"✅ Display name: **{ok}/{len(ALL_BOTS)}**"
                if fail: msg += f" · ❌ {fail}"
                if captcha_hit:
                    msg += "\n\n⚠️ **Discord is requesting CAPTCHA**\n"
                    msg += "Manual fix: Change your display name from the Discord app directly."
                send_msg(c_id, msg, token=self.token)

            threading.Thread(target=_dn_job, daemon=True).start()
            return



        if cmd_lower.startswith("displayname ") or cmd_lower.startswith("dn "):
            parts = cmd_part.split(maxsplit=1)
            if len(parts) < 2:
                send_msg(c_id, "> ❌ Usage: `!displayname <name>`", token=self.token)
                return
            new_name = parts[1][:32]
            send_msg(c_id, f"> 📝 Setting display name to `{new_name}`...", token=self.token)
            def _do_dn():
                ok = 0; failed = 0
                for b in ALL_BOTS:
                    try:
                        hdr = {"Authorization": b.token, "Content-Type": "application/json", "User-Agent": "Mozilla/5.0"}
                        rr = requests.patch("https://discord.com/api/v9/users/@me",
                                            headers=hdr,
                                            json={"global_name": new_name},
                                            timeout=10)
                        if rr.status_code == 200:
                            ok += 1
                            print(f"[DN] OK: {getattr(b, 'user_username', '?')}")
                        else:
                            failed += 1
                            print(f"[DN] {getattr(b, 'user_username', '?')}: HTTP {rr.status_code} {rr.text[:100]}")
                    except Exception as e:
                        failed += 1
                        print(f"[DN] err: {e}")
                    time.sleep(2.5)
                send_msg(c_id, f"> ✅ Name: **{ok}/{len(ALL_BOTS)}** ({failed} failed)", token=self.token)
            threading.Thread(target=_do_dn, daemon=True).start()
            return

        # ============ AUDIO PLAY (clean) ============
        if cmd_lower in ("playaudio1", "play1"):
            ok = voice_play_url(AUDIO_1)
            send_msg(c_id, "> 🎵 Audio 1 playing (loop)" if ok else "> ❌ Voice bot not in VC. Use `!vcjoin` first.", token=self.token)
            return

        if cmd_lower in ("playaudio2", "play2"):
            ok = voice_play_url(AUDIO_2)
            send_msg(c_id, "> 🎵 Audio 2 playing (loop)" if ok else "> ❌ Voice bot not in VC. Use `!vcjoin` first.", token=self.token)
            return

        if cmd_lower in ("stopaudio", "stopplay"):
            voice_stop()
            send_msg(c_id, "> 🛑 Audio stopped", token=self.token)
            return

        if cmd_lower == "vcleave":
            voice_leave()
            send_msg(c_id, "> 👋 Left voice", token=self.token)
            return


        if cmd_lower == "pfp":
            img_url = None
            for a in attachments:
                if a.get("content_type", "").startswith("image/"):
                    img_url = a.get("url"); break
            if not img_url:
                img_url = fetch_last_image(c_id, self.token)
            if not img_url:
                send_msg(c_id, "❌ Attach image or reply to one, then !pfp", token=self.token); return
            send_msg(c_id, f"🖼 Changing PFP on {len(ALL_BOTS)} bot(s)...", token=self.token)
            def _pfp_job():
                try:
                    resp = requests.get(img_url, timeout=15)
                    img_bytes = resp.content
                except Exception as e:
                    send_msg(c_id, f"❌ Download failed: {e}", token=self.token); return
                if len(img_bytes) > 256 * 1024:
                    send_msg(c_id, f"❌ Image >256KB ({len(img_bytes)//1024}KB)", token=self.token); return
                b64 = base64.b64encode(img_bytes).decode()
                ok = 0; fail = 0
                for b in ALL_BOTS:
                    try:
                        r = requests.patch(
                            "https://discord.com/api/v9/users/@me",
                            headers={"Authorization": b.token, "Content-Type": "application/json"},
                            json={"avatar": f"data:image/png;base64,{b64}"},
                            timeout=15
                        )
                        if r.status_code == 200:
                            ok += 1
                            print(f"[PFP OK] {getattr(b, 'user_username', '?')}")
                        else:
                            fail += 1
                            print(f"[PFP FAIL {r.status_code}] {r.text[:150]}")
                    except Exception as e:
                        fail += 1
                        print(f"[PFP EXC] {e}")
                    time.sleep(2.0)
                send_msg(c_id, f"✅ PFP: {ok}/{len(ALL_BOTS)} (failed: {fail})", token=self.token)
            threading.Thread(target=_pfp_job, daemon=True).start()
            return

        if cmd_lower in ("playaudio1", "play1"):
            ok = voice_play_url(AUDIO_1)
            if ok:
                send_msg(c_id, "🎵 Audio 1 playing (loop)", token=self.token)
            else:
                send_msg(c_id, "❌ Voice bot not in VC. Use `!vcjoin <server_id> <vc_id>` first.", token=self.token)
            return

        if cmd_lower in ("playaudio2", "play2"):
            ok = voice_play_url(AUDIO_2)
            if ok:
                send_msg(c_id, "🎵 Audio 2 playing (loop)", token=self.token)
            else:
                send_msg(c_id, "❌ Voice bot not in VC.", token=self.token)
            return

        if cmd_lower == "stopaudio":
            voice_stop()
            send_msg(c_id, "🛑 Audio stopped", token=self.token)
            return

        if cmd_lower.startswith("vcjoin ") or cmd_lower.startswith("joinvc "):
            args = cmd_part.split(maxsplit=2)
            if len(args) < 2:
                send_msg(c_id, "❌ Usage: `!vcjoin <invite_link>` or `!vcjoin <server_id> <vc_id>`", token=self.token)
                return

            # ─── Case A: single arg = invite link ───
            if len(args) == 2:
                link = args[1].strip()
                invite_code = parse_invite(link)

                def _do_vcjoin_link():
                    info = get_invite_info(invite_code, self.token)
                    if not info:
                        send_msg(c_id, "❌ Invalid or expired invite link", token=self.token)
                        return
                    guild = info.get("guild", {}) or {}
                    channel = info.get("channel", {}) or {}
                    gid = guild.get("id")
                    cid = channel.get("id")
                    ctype = channel.get("type")
                    gname = guild.get("name", "server")
                    cname = channel.get("name", "voice")

                    if not gid or not cid:
                        send_msg(c_id, "❌ Invite has no channel info", token=self.token)
                        return
                    if ctype not in (2, 13):
                        send_msg(c_id, "❌ This invite is not for a voice channel (it's a text channel)", token=self.token)
                        return

                    # Check if bot is already in guild
                    in_guild = False
                    try:
                        r = _fire_request("GET", "https://discord.com/api/v9/guilds/" + gid,
                                          self.token, headers={"Authorization": self.token}, fast_path=True)
                        if r is not None and r.status_code == 200:
                            in_guild = True
                    except Exception:
                        pass

                    if not in_guild:
                        send_msg(c_id, f"🔗 Joining server: **{gname}**", token=self.token)
                        join_guild(invite_code, self.token)
                        time.sleep(2.5)

                    ok = voice_join_vc(gid, cid)
                    if ok:
                        send_msg(c_id,
                                 "🎧 **VC ME AA GAYA**\n"
                                 "━━━━━━━━━━━━━━━━━━━━━━━━━\n"
                                 f"🏠 Server · **{gname}**\n"
                                 f"🔊 VC     · **{cname}**\n"
                                 "━━━━━━━━━━━━━━━━━━━━━━━━━\n"
                                 "💬 Now type in the VC text chat:\n"
                                 "   `!playaudio1` — first audio\n"
                                 "   `!playaudio2` — second audio\n"
                                 "   `!stopaudio`  — stop\n"
                                 "   `!vcleave`    — leave VC",
                                 token=self.token)
                    else:
                        send_msg(c_id, "❌ VC join failed. Bot needs **Connect** permission.", token=self.token)

                threading.Thread(target=_do_vcjoin_link, daemon=True).start()
                return

            # ─── Case B: manual server_id + vc_id ───
            try:
                sid = int(args[1]); vcid = int(args[2])
            except Exception:
                send_msg(c_id, "❌ Usage: `!vcjoin <invite_link>` or `!vcjoin <server_id> <vc_id>`", token=self.token)
                return
            ok = voice_join_vc(sid, vcid)
            if ok:
                send_msg(c_id, f"🎧 Joined VC `{vcid}`. Run `!playaudio1`.", token=self.token)
            else:
                send_msg(c_id, "❌ Voice join failed", token=self.token)
            return

        if cmd_lower in ("vcjoin", "joinvc"):
            send_msg(c_id, "❌ Usage: `!vcjoin <invite_link>`", token=self.token)
            return

            try:
                sid = int(p[1]); vcid = int(p[2])
                ok = voice_join_vc(sid, vcid)
                if ok:
                    send_msg(c_id, f"🎧 Voice bot joining...", token=self.token)
                else:
                    send_msg(c_id, "❌ Voice bot not ready", token=self.token)
            except Exception as e:
                send_msg(c_id, f"❌ {e}", token=self.token)
            return

        # ═══════════════════════════════════════════════════


        if cmd_lower.startswith("igspam "):
            parts, use_all = strip_all_suffix(cmd_part.split())
            if len(parts) < 2:
                send_msg(c_id, "❌ Usage: !igspam <target> [all]", token=self.token); return
            if parts[1].lower() == "stop":
                stop_maybe_all("igspam", c_id, self.token, use_all); return
            tn = extract_target_info(parts[1], self.token)
            fanout("igspam", igspam_worker, (c_id, tn, self.token), c_id, self.token, use_all, f"✅ IG Spam started for {tn}"); return

        if cmd_lower.startswith("stopigspam"):
            _, use_all = strip_all_suffix(cmd_part.split())
            stop_maybe_all("igspam", c_id, self.token, use_all); return

        if cmd_lower == "voicedebug":
            lines = ["**🎧 VOICE DEBUG**", "```"]
            for k in ("running", "guild_id", "channel_id", "session_id",
                      "endpoint", "mode", "ssrc", "ip", "port",
                      "audio_url", "play_thread"):
                v = VOICE.get(k)
                if isinstance(v, str) and len(v) > 40:
                    v = v[:40] + "..."
                lines.append(f"{k:<12} = {v}")
            lines.append(f"{'secret':<12} = {'SET' if VOICE.get('secret') else 'NONE'}")
            lines.append(f"{'ws':<12} = {'OPEN' if VOICE.get('ws') else 'CLOSED'}")
            lines.append(f"{'udp':<12} = {'BOUND' if VOICE.get('udp') else 'NONE'}")
            lines.append(f"{'proc':<12} = {'RUNNING' if VOICE.get('proc') else 'NONE'}")
            lines.append("```")
            lines.append("")
            lines.append("**Deps:**")
            lines.append(f"  pynacl  · {'✓' if _HAS_NACL else '✗'}")
            lines.append(f"  opuslib · {'✓' if _HAS_OPUS else '✗'}")
            try:
                import subprocess as _sp
                r = _sp.run(["ffmpeg", "-version"], capture_output=True, timeout=3)
                lines.append(f"  ffmpeg  · {'✓' if r.returncode == 0 else '✗'}")
            except Exception:
                lines.append(f"  ffmpeg  · ✗")
            send_msg(c_id, "\n".join(lines), token=self.token)
            return

        # ═══════════ AI COMMANDS ═══════════
        if cmd_lower == "aiactive":
            AI_MODE["enabled"] = True
            send_msg(c_id, _ai_help_text(), token=self.token)
            return

        if cmd_lower in ("aideactive", "aioff"):
            AI_MODE["enabled"] = False
            send_msg(c_id, "🔕 AI mode is OFF. Enable with `!aiactive`", token=self.token)
            return

        if cmd_lower in ("aihelp", "ai"):
            send_msg(c_id, _ai_help_text(), token=self.token)
            return

        if cmd_lower == "aiclear":
            AI_HISTORY.pop(c_id, None)
            send_msg(c_id, "🧹 Chat history cleared.", token=self.token)
            return

        if cmd_lower.startswith("aiaccess "):
            if not is_owner:
                send_msg(c_id, "❌ Owner only.", token=self.token); return
            _p = cmd_part.split()
            if len(_p) < 2:
                send_msg(c_id, "❌ Usage: `!aiaccess @user`", token=self.token); return
            _uid = extract_user_id_from_mention(_p[1])
            if not _uid:
                send_msg(c_id, "❌ Invalid mention", token=self.token); return
            for e in AI_ACCESS_LIST:
                if str(e.get("id")) == str(_uid):
                    send_msg(c_id, "ℹ️ <@" + str(_uid) + "> already has AI access.", token=self.token); return
            _uname = get_user_info(_uid, self.token) or "unknown"
            AI_ACCESS_LIST.append({"id": str(_uid), "name": _uname})
            save_ai_access()
            send_msg(c_id, "✅ AI access → **" + _uname + "**", token=self.token)
            return

        if cmd_lower == "aiaccesslist":
            if not AI_ACCESS_LIST:
                send_msg(c_id, "📭 No one has AI access yet.", token=self.token); return
            lines = ["**🤖 AI ACCESS LIST**", ""]
            for i, e in enumerate(AI_ACCESS_LIST, 1):
                lines.append("`" + str(i) + ".` **" + str(e.get("name", "?")) + "** — <@" + str(e.get("id")) + ">")
            lines.append("")
            lines.append("_Remove: `!removeaccess <num>`_")
            send_msg(c_id, chr(10).join(lines), token=self.token)
            return

        if cmd_lower == "protectgc":
            if guild_id:
                send_msg(c_id, "❌ Only works in group DMs.", token=self.token); return
            key = self.token[:10]
            PROTECTED_GCS.setdefault(key, set()).add(str(c_id))
            send_msg(c_id, "🛡️ **GC Protected.** Leaving all other GCs...", token=self.token)
            threading.Thread(target=_protect_leave_others, args=(self, c_id), daemon=True).start()
            return

        if cmd_lower == "unprotect":
            key = self.token[:10]
            if key in PROTECTED_GCS:
                PROTECTED_GCS[key].discard(str(c_id))
                if not PROTECTED_GCS[key]:
                    PROTECTED_GCS.pop(key, None)
            send_msg(c_id, "🔓 Protection removed from this GC.", token=self.token)
            return

        # ═══════════ AI COMMANDS END ═══════════

        if cmd_lower in ("stop", "stopall"):
            for f in STOP_EVENTS:
                for k, e in list(STOP_EVENTS[f].items()): e.set()
            for v in list(globals().keys()):
                if v.startswith("ACTIVE_"): globals()[v] = {}
            send_gif(c_id, GIF_STOP, self.token)
            send_msg(c_id, "🛑 All tasks stopped.", token=self.token); return

        else:
            # Sirf tab error do jab prefix lagaya ho, normal chat pe ignore karo
            if content.startswith(PREFIX):
                send_msg(c_id, f"❌ Unknown command. Type `{PREFIX}help` for commands.", token=self.token)

    def on_message(self, ws, message):
        try:
            data = json.loads(message)
            op = data.get("op")
            if op == 10:
                interval = data["d"]["heartbeat_interval"] / 1000.0
                def heartbeat():
                    while self.running:
                        try: ws.send(json.dumps({"op": 1, "d": None}))
                        except: break
                        time.sleep(interval)
                threading.Thread(target=heartbeat, daemon=True).start()
                ws.send(json.dumps({"op": 2, "d": {"token": self.token, "properties": {"os": "windows", "browser": "chrome", "device": "pc"}, "presence": {"status": "online", "since": 0, "activities": [{"name": "ZANE SELF BOT", "type": 1, "url": "https://twitch.tv/random"}], "afk": False}}}))
                r = requests.get("https://discord.com/api/v9/users/@me", headers={"Authorization": self.token})
                if r.status_code == 200:
                    d = r.json()
                    self.user_id = d.get('id')
                    self.user_username = d.get('username', '').lower()
                    if self.user_id:
                        BOT_USER_IDS.add(self.user_id)
                print(f"\033[92m[✓] Bot {self.bot_index + 1} Connected (User: {self.user_username})\033[0m")
            # ── FIX 1: voice event dispatch ──
            _evt = data.get("t")
            if _evt == "VOICE_STATE_UPDATE" and VOICE.get("running"):
                try: _voice_on_state_update(data.get("d", {}))
                except Exception: pass
            if _evt == "VOICE_SERVER_UPDATE" and VOICE.get("running"):
                try: _voice_on_server_update(data.get("d", {}))
                except Exception: pass
            self.handle_message(data)
        except Exception as e:
            try:
                print(f"\033[91m[!] Bot {self.bot_index + 1} handler err: {e}\033[0m")
            except: pass

    def start(self):
        while self.running:
            try:
                self.ws = websocket.WebSocketApp("wss://discord.gg/?v=9&encoding=json".replace("discord.gg", "gateway.discord.gg"), on_message=self.on_message)
                self.ws.run_forever()
            except Exception as e:
                print(f"\033[91m[!] Bot {self.bot_index + 1} error: {e}\033[0m")
            time.sleep(5)

def run_all_bots():
    global TOKENS, ALL_BOTS, LIVE_TOKENS, BOT_USER_IDS

    R = "\033[0m"
    C = "\033[96m"
    Y = "\033[93m"
    G = "\033[92m"
    RD = "\033[91m"
    W = "\033[97m"

    def P(*a, **k):
        print(*a, **k)

    P("")
    P(C + "$> INITIALIZING ZANE SELFBOT..." + R)
    P(C + "$> LOADING MODULES" + R, end="")
    import time as _t
    for _ in range(11):
        _t.sleep(0.05)
        P(".", end="", flush=True)
    P(" " + G + "OK" + R)
    P("")

    if not TOKENS:
        P(RD + "$> ERROR: NO TOKENS CONFIGURED" + R)
        return

    clean_tokens = [t.strip() for t in TOKENS if t and t.strip() and not t.startswith('.')]

    P(Y + "$> VERIFYING TOKEN POOL..." + R)
    start_v = time.time()
    valid = []
    invalid_count = 0
    bot_list = []

    _seen = set()
    for i, t in enumerate(clean_tokens):
        uid, un = verify_owner_id(t)
        if uid:
            if uid in _seen:
                P(Y + f"   [--] Bot {i+1} DUPLICATE (skipped)" + R)
                continue
            _seen.add(uid)
            valid.append(t)
            BOT_USER_IDS.add(uid)
            bot_list.append((len(valid), un or "unknown", True))
            P(G + f"   [OK] Bot {len(valid)} verified " + W + f"({un})" + R)
        else:
            invalid_count += 1
            P(RD + f"   [XX] Bot {i+1} - INVALID / EXPIRED" + R)

    latency_ms = int((time.time() - start_v) * 1000)
    P("")

    if not valid:
        P(RD + "$> ERROR: NO VALID TOKENS" + R)
        return

    TOKENS = valid
    LIVE_TOKENS = list(valid)

    P(C + "  +==========================================+" + R)
    P(C + "  |" + W + "  /// " + Y + "ZANE SYSTEM PANEL" + W + " ///              " + C + "|" + R)
    P(C + "  +==========================================+" + R)
    P("")

    P(G + "  +- [ " + W + "USER CONFIG" + G + " ] -----------------------" + R)
    P(G + "  |" + R + f"  Owner..........{W}@{OWNER_USERNAME}" + R)
    P(G + "  |" + R + f"  Prefix.........{W}!" + R)
    P(G + "  |" + R + f"  Version........{W}v5 {Y}BILU" + R)
    P(G + "  +----------------------------------------" + R)
    P("")

    P(G + "  +- [ " + W + "TOKEN POOL" + G + " ] --------------------------" + R)
    P(G + "  |" + R + f"  Loaded.........{W}{len(clean_tokens)}" + R)
    P(G + "  |" + R + f"  Valid..........{G}{len(valid)} [OK]" + R)
    P(G + "  |" + R + f"  Dead...........{RD}{invalid_count} [XX]" + R)
    P(G + "  +----------------------------------------" + R)
    P("")

    P(G + "  +- [ " + W + "BOTS ONLINE" + G + " ] --------------------------" + R)
    for idx, uname, ok in bot_list:
        if ok:
            P(G + "  |" + R + "  " + G + "[OK]" + R + f" Bot {idx} -> " + W + uname + R)
        else:
            P(G + "  |" + R + "  " + RD + "[XX]" + R + f" Bot {idx} -> " + RD + "offline" + R)
    P(G + "  +----------------------------------------" + R)
    P("")

    P(G + "  +- [ " + W + "PERFORMANCE" + G + " ] -------------------------" + R)
    P(G + "  |" + R + f"  Token RPS......{W}{TOKEN_MAX_RPS} rps" + R)
    P(G + "  |" + R + f"  Global RPS.....{W}{GLOBAL_MAX_RPS} rps" + R)
    P(G + "  |" + R + f"  Loop Interval..{W}{LOOP_MIN_INTERVAL}s" + R)
    P(G + "  |" + R + f"  Latency........{W}{latency_ms}ms" + R)
    P(G + "  +----------------------------------------" + R)
    P("")

    P(G + "  $> STATUS: " + W + "############" + G + " 100% READY" + R)
    P("")
    P(Y + "  $> STARTING BOT INSTANCES..." + R)
    P("")

    for i, t in enumerate(valid):
        bot = DiscordSelfBot(t, i)
        threading.Thread(target=bot.start, daemon=True).start()
        ALL_BOTS.append(bot)
        time.sleep(0.5)

    P(G + "  [OK] All bots running!" + R)
    P(G + "  $> Waiting for commands..." + R)
    P("")

    try:
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        P("")
        P(Y + "  $> SHUTDOWN REQUESTED..." + R)
        for b in ALL_BOTS:
            b.running = False
        P(G + "  [OK] All bots stopped. Goodbye!" + R)
        P("")


if __name__ == "__main__":
    run_all_bots()
