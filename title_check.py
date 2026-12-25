# 作品名のチェック（2026-12-08 YOU「虎に翼の劇場版・アイカツの～に気がつける仕組みを、アプリで作成するとき」）
# 映画.com の作品ページを読み、原稿の作品名とくらべる（AIは使わない・お金はかからない）
#  ① 字のちがい（スペース・記号を外してくらべる）＝「劇場版」の付け忘れ など
#  ② 年齢制限 R15+・R18+ が映画.comにあるのに原稿に無い／ちがう（PG12 は知らせない・12/08 YOU）
#  ③ 作品名の中にスペースがある＝副題の区切り（～・／・：など）は公式サイトで確かめる、の声かけ（公式サイトの題も出す）
import re, html, unicodedata, urllib.parse
from concurrent.futures import ThreadPoolExecutor
import cinema_ai as ai

RATE = re.compile(r"[（(]?\s*(PG12|R15\+|R18\+)\s*[）)]?")
def nfc(s): return unicodedata.normalize("NFC", s or "")
def core(s):
    s = unicodedata.normalize("NFKC", nfc(s))
    s = RATE.sub("", s)
    s = re.sub(r"[（(]午前十時の映画祭\d*[）)]", "", s)
    return re.sub(r"[\s・:：／/～〜~\-－‐「」『』!！?？☆★.,、。・“”\"'’]", "", s).lower()
def rate_of(s):
    m = RATE.search(unicodedata.normalize("NFKC", nfc(s))); return m.group(1) if m else ""

def _official_title(page):
    """映画.comの「オフィシャルサイト」の飛び先（u=）を開き、<title> を返す"""
    m = re.search(r'<a class="icon official"[^>]*href="([^"]+)"', page)
    if not m: return "", ""
    q = urllib.parse.parse_qs(urllib.parse.urlparse(html.unescape(m.group(1))).query)
    url = (q.get("u") or [""])[0]
    if not url: return "", ""
    try:
        h = ai._get(url, timeout=12)
        t = re.search(r"(?is)<title[^>]*>(.*?)</title>", h)
        return (re.sub(r"\s+", " ", html.unescape(t.group(1))).strip() if t else ""), url
    except Exception:
        return "", url

SEP = "～〜~／/：:「」『』"
def seps(s): return [c.replace("〜", "～").replace("~", "～").replace("/", "／").replace(":", "：") for c in unicodedata.normalize("NFC", s) if c in SEP]

def one(title):
    q = re.sub(r"[（(]午前十時の映画祭\d*[）)]", "", RATE.sub("", nfc(title))).replace("　", " ").strip()
    r = {"原稿": title, "映画.com": "", "url": "", "公式サイトの題": "", "注意": []}
    try:
        h = ai._get("https://eiga.com/search/" + urllib.parse.quote(q) + "/")
        m = re.search(r'href="(/movie/\d+/)"', h)
        if not m:
            r["注意"].append("映画.comで見つからない（作品名を確かめる）"); return r
        r["url"] = "https://eiga.com" + m.group(1); p = ai._get(r["url"])
        h1 = re.search(r"<h1[^>]*>(.*?)</h1>", p, re.S)
        web = html.unescape(re.sub(r"<[^>]+>", "", h1.group(1))).strip() if h1 else ""
        r["映画.com"] = web
        info = re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", p))
        mr = re.search(r"\d{4}年製作／[^劇]*?／(PG12|R15\+|R18\+)／", info)
        wr = mr.group(1) if mr else ""
        # 作品名が映画.comと同じときだけ、画面に「付ける」ボタンを出す（別の作品のページを拾うことがあるため）
        if wr.startswith("R") and wr != rate_of(title) and core(web) == core(title): r["付ける"] = wr
        if core(web) != core(title):
            r["注意"].append(f"作品名の字がちがう（映画.com：{web}）")
        # 12/08 YOU「PGは指摘なくてOK・Rだけ教えてほしい」→ R15+・R18+ だけ知らせる（PG12 は知らせない）
        if wr.startswith("R") and wr != rate_of(title):
            r["注意"].append(f"年齢制限：映画.comは {wr}・原稿は {rate_of(title) or 'なし'}")
        ot, ou = _official_title(p)
        r["公式サイトの題"] = ot; r["公式サイト"] = ou
        # 公式サイトの題に作品名が入っていて、区切りの記号（～／：「」）がちがうときだけ知らせる
        if ot and core(title) and core(title) in core(ot):
            name = ot
            for inner in re.findall(r"『([^』]+)』", ot) + re.findall(r"「([^」]+)」", ot):
                if core(title) in core(inner): name = inner; break      # 映画『◯◯』公式サイト → ◯◯ だけをくらべる
            if seps(name) != seps(RATE.sub("", nfc(title))):
                r["注意"].append(f"区切りの記号が公式サイトとちがうかも（公式サイトの題：{ot}）")
        if any(x.startswith("作品名の字がちがう") for x in r["注意"]) and ot:
            r["注意"].append(f"公式サイトの題：{ot}")
    except Exception as e:
        r["注意"].append(f"映画.comを読めなかった（{type(e).__name__}）"); r["読めない"] = True
    return r

def check_titles(titles):
    seen, todo = set(), []
    for t in titles:
        k = core(t)
        if t.strip() and k not in seen: seen.add(k); todo.append(t)
    with ThreadPoolExecutor(max_workers=6) as ex:
        return list(ex.map(one, todo))

# ---- 裏で自動チェック（2026-12-25 YOU「それをアプリのときにやってほしい」）。画面を止めない・同じ作品名は半日のあいだ調べ直さない
import time, threading
_POOL = ThreadPoolExecutor(max_workers=6)
_JOBS, _LOCK = {}, threading.Lock()
KEEP = 12 * 3600

def auto(titles, again=False):
    """作品名の一覧 → (終わった結果, まだ調べている本数)。初めての作品名だけ裏で調べ始める"""
    now, seen, todo = time.time(), set(), []
    for t in titles:
        k = core(t)
        if k and k not in seen: seen.add(k); todo.append(t)
    rows, wait = [], 0
    with _LOCK:
        for t in [t for t, (at, _) in _JOBS.items() if now - at > KEEP]: _JOBS.pop(t)
        for t in todo:
            if again: _JOBS.pop(t, None)
            if t not in _JOBS: _JOBS[t] = (now, _POOL.submit(one, t))
            f = _JOBS[t][1]
            if f.done(): rows.append(f.result())
            else: wait += 1
    return rows, wait

_loaded_mtime = __import__('os').path.getmtime(__file__)
