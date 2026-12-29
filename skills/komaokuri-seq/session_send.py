#!/usr/bin/env python3
"""コマ送り手順書に書いた文を、決めた Claude Code のセッションへ送るサーバー（標準ライブラリのみ）。

  python3 session_send.py add <名前> <HTML>    今のセッションを送り先にして登録する（Claude Code の中で動かす）
  python3 session_send.py serve               http://127.0.0.1:4332/<名前>/ で配る

端末の管理に herdr を使っていて、送り先の Claude Code が herdr の中で動いていることが条件。
送り先は設定ファイルで決め、ページからは選べない。

  GET  /<名前>/        登録した HTML（送信の印を足して返す）
  GET  /<名前>/target  送り先のセッションの名前と様子
  POST /<名前>/send    書かれた文をセッションへ送る

設定は ~/.config/komaokuri-seq/send.json。ほかの端末から使うときだけ、public_host と owner を足す
（tailscale serve で出す場合。owner は Tailscale のログイン名で、その人だけが使える）。
  {"public_host": "<ホスト名:ポート>", "owner": "<ログイン名>",
   "targets": {"<名前>": {"file": "<HTML のパス>", "session": "<セッションの ID>"}}}

ほかの HTML も置いてある Web サーバーと、同じホスト名・同じポートで出さないこと。
そこにある別の HTML の JavaScript からも、セッションへ指示を送れてしまう。
"""
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
import threading
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import unquote, urlsplit

PORT = int(os.environ.get("SEND_PORT", "4332"))
HERDR = os.environ.get("HERDR_BIN") or shutil.which("herdr") or "/opt/homebrew/bin/herdr"
CONFIG = os.environ.get("SEND_CONFIG") or os.path.expanduser("~/.config/komaokuri-seq/send.json")
MAX_TEXT = 4000
MAX_BODY = 64 * 1024
MARK = '<meta name="session-send" content="1">'
ID_RE = re.compile(r"^[a-z0-9][a-z0-9-]{0,63}$")
RID_RE = re.compile(r"^[A-Za-z0-9-]{8,64}$")
# 改行とタブ以外の制御文字。ESC が残ると、貼り付けの囲みを抜けて端末を操作できてしまう
CTRL_RE = re.compile(r"[\x00-\x08\x0b-\x1f\x7f-\x9f\u2028\u2029]")

_lock = threading.Lock()
_recent = {}  # （登録名, 送り先, 手順, 文）→ 送れた時刻。別のタブや端末から続けて同じ文が来たときに使う
SAME_SECONDS = 10
_done = {}  # 送信の番号 → 結果。同じ番号の2回目は送らない


def load_config():
    with open(CONFIG, encoding="utf-8") as f:
        return json.load(f)


def clean(value, limit, oneline=False):
    s = value if isinstance(value, str) else ""
    s = CTRL_RE.sub("", s.replace("\r\n", "\n").replace("\r", "\n"))
    if oneline:
        s = " ".join(s.split())
    return s.strip()[:limit]


def build_message(data):
    """見出しの行を必ず先頭に置く。/ や ! で始まる文が、コマンドとして動くのも防ぐ。"""
    c = lambda k, n: clean(data.get(k), n, True)
    return (
        f"【手順書から】{c('doc', 100)} ＞ {c('scene', 100)} ＞ {c('label', 200)}（{c('key', 120)}）\n"
        f"{c('field', 40) or 'すること'}: {c('does', 600)}\n\n依頼:\n{clean(data.get('text'), MAX_TEXT)}"
    )


def herdr(*args, timeout=20):
    return subprocess.run([HERDR, *args], capture_output=True, text=True, timeout=timeout, stdin=subprocess.DEVNULL)


def find_agent(session):
    r = herdr("agent", "list", timeout=10)
    agents = json.loads(r.stdout)["result"]["agents"]
    hits = [a for a in agents if a.get("agent") == "claude" and (a.get("agent_session") or {}).get("value") == session]
    return hits[0] if len(hits) == 1 else None


def target_id(session):
    """ページが見ている送り先と、今の設定の送り先が同じかを確かめるための印。"""
    return hashlib.sha256(session.encode("utf-8")).hexdigest()[:16]


def describe(session):
    """送り先の名前と様子。送る前に、どこへ届くかを見せるため。"""
    try:
        agent = find_agent(session)
    except (OSError, ValueError, KeyError, subprocess.SubprocessError):
        return {"result": "error", "message": "端末の管理（herdr）につながりません。"}
    if not agent:
        return {"result": "no_session", "message": "送り先のセッションが開いていません。"}
    state = {"working": "作業中", "blocked": "確認の返事待ち", "idle": "待機中", "done": "待機中"}.get(agent.get("agent_status"), "様子は不明")
    title = clean(agent.get("terminal_title_stripped"), 60, True) or "名前なし"
    return {"result": "ok", "message": f"送り先は「{title}」（{state}）"}


def deliver(session, message):
    """（HTTP の番号, 結果）を返す。送り先が見つからなくても、ほかのセッションへは送らない。"""
    try:
        agent = find_agent(session)
    except (OSError, ValueError, KeyError, subprocess.SubprocessError):
        return 502, {"result": "error", "message": "端末の管理（herdr）につながりません。送っていません。"}
    if not agent:
        return 409, {"result": "no_session", "message": "送り先のセッションが開いていません。送っていません。"}
    if agent.get("agent_status") == "blocked":
        return 409, {"result": "blocked", "message": "セッションが確認の返事を待っています。先にそちらへ答えてください。送っていません。"}
    try:
        r = herdr("agent", "prompt", agent["pane_id"], message)
    except subprocess.TimeoutExpired:
        return 504, {"result": "unknown", "message": "届いたか確認できませんでした。セッションを見てから、送り直してください。"}
    except OSError:
        return 502, {"result": "error", "message": "端末の管理（herdr）を動かせません。送っていません。"}
    if r.returncode != 0:
        if "agent_blocked" in r.stdout + r.stderr:
            return 409, {"result": "blocked", "message": "セッションが確認の返事を待っています。先にそちらへ答えてください。送っていません。"}
        return 502, {"result": "unknown", "message": "送信でエラーが出ました。セッションを見てから、送り直してください。"}
    if agent.get("agent_status") == "working":
        return 200, {"result": "sent", "message": "送りました。セッションは作業中なので、順番が来たら始まります。"}
    return 200, {"result": "sent", "message": "送りました。"}


class Handler(BaseHTTPRequestHandler):
    server_version = "session-send"
    timeout = 30

    def log_message(self, fmt, *args):
        sys.stderr.write("%s %s\n" % (self.log_date_time_string(), fmt % args))

    def reply(self, code, body, ctype="application/json; charset=utf-8"):
        raw = body.encode("utf-8") if isinstance(body, str) else json.dumps(body, ensure_ascii=False).encode("utf-8")
        self.send_response(code)
        for k, v in (("Content-Type", ctype), ("Content-Length", str(len(raw))), ("Cache-Control", "no-store"),
                     ("X-Content-Type-Options", "nosniff"), ("Referrer-Policy", "same-origin"),
                     ("Content-Security-Policy", "frame-ancestors 'none'; connect-src 'self'")):
            self.send_header(k, v)
        self.end_headers()
        self.wfile.write(raw)

    def deny(self, code, msg):
        self.close_connection = True
        self.reply(code, {"result": "denied", "message": msg})

    def origin_ok(self, cfg):
        """来た道ごとに、正しいホスト名と送り元を決める。通れば送り元（Origin）を返す。"""
        host = self.headers.get("Host", "")
        proxied = any(k.lower().startswith(("x-forwarded-", "tailscale-")) for k in self.headers.keys())
        if proxied:
            if not cfg.get("owner") or host != cfg.get("public_host"):
                return None
            return "https://" + host if self.headers.get("Tailscale-User-Login") == cfg["owner"] else None
        return "http://" + host if host == f"127.0.0.1:{PORT}" else None

    def do_GET(self):
        cfg = load_config()
        if not self.origin_ok(cfg):
            return self.deny(403, "この端末からは開けません。")
        path = unquote(urlsplit(self.path).path)
        m = re.match(r"^/([a-z0-9-]+)/target$", path)
        if m and m.group(1) in cfg["targets"]:
            session = cfg["targets"][m.group(1)]["session"]
            return self.reply(200, dict(describe(session), to=target_id(session)))
        target = cfg["targets"].get(path.strip("/"))
        if not target or not path.endswith("/"):   # 末尾の / が無いと、送り先の場所がずれる
            return self.deny(404, "ページがありません。")
        try:
            with open(target["file"], encoding="utf-8") as f:
                page = f.read()
        except OSError:
            return self.deny(404, "ページのファイルを読めません。")
        self.reply(200, page.replace("<head>", "<head>\n" + MARK, 1), "text/html; charset=utf-8")

    def do_POST(self):
        cfg = load_config()
        origin = self.origin_ok(cfg)
        if not origin or self.headers.get("Origin") != origin:
            return self.deny(403, "この画面からは送れません。")
        if self.headers.get("Content-Type", "").split(";")[0].strip() != "application/json":
            return self.deny(415, "形式が違います。")
        m = re.match(r"^/([a-z0-9-]+)/send$", self.path)
        target = cfg["targets"].get(m.group(1)) if m else None
        if not target:
            return self.deny(404, "送り先がありません。")
        try:
            size = int(self.headers.get("Content-Length", ""))
        except ValueError:
            return self.deny(411, "長さが分かりません。")
        if not 0 < size <= MAX_BODY:
            return self.deny(413, "文が長すぎます。")
        try:
            data = json.loads(self.rfile.read(size))
        except ValueError:
            return self.deny(400, "読み取れません。")
        if not isinstance(data, dict) or not RID_RE.match(str(data.get("rid", ""))):
            return self.deny(400, "読み取れません。")
        if not clean(data.get("text"), MAX_TEXT + 1):
            return self.deny(400, "文が空です。")
        if len(clean(data["text"], MAX_TEXT + 1)) > MAX_TEXT:
            return self.deny(413, f"文が長すぎます（{MAX_TEXT}字まで）。")
        if data.get("to") != target_id(target["session"]):
            return self.reply(409, {"result": "target_changed", "message": "送り先が変わったか、確かめられていません。下の送り先を見てから、もう一度押してください。送っていません。"})
        with _lock:
            done = _done.get(data["rid"])
            same = (m.group(1), target["session"], clean(data.get("key"), 120, True), clean(data["text"], MAX_TEXT))
            if not done and time.monotonic() - _recent.get(same, float("-inf")) < SAME_SECONDS:
                done = 200, {"result": "sent", "message": "同じ文を送ったばかりなので、1回分だけ届けました。"}
            if not done:
                done = deliver(target["session"], build_message(data))
                if done[1]["result"] == "sent":
                    _recent[same] = time.monotonic()
                    while len(_recent) > 500:
                        _recent.pop(next(iter(_recent)))
                if done[1]["result"] in ("sent", "unknown"):
                    _done[data["rid"]] = done
                    while len(_done) > 500:
                        _done.pop(next(iter(_done)))
                # 文の中身はログに残さない
                sys.stderr.write(f"send {m.group(1)} {clean(data.get('key'), 120, True)} {done[1]['result']}\n")
        self.reply(*done)


def add(name, path):
    session = os.environ.get("CLAUDE_CODE_SESSION_ID")
    full = os.path.abspath(path)
    if not ID_RE.match(name) or not full.endswith(".html") or not os.path.isfile(full):
        sys.exit("名前は半角の英小文字・数字・-、ファイルは今ある .html を指定してください。")
    if not session:
        sys.exit("Claude Code のセッションの中で動かしてください（送り先が決まりません）。")
    cfg = load_config() if os.path.exists(CONFIG) else {}
    cfg.setdefault("targets", {})[name] = {"file": full, "session": session}
    os.makedirs(os.path.dirname(CONFIG), exist_ok=True)
    with open(os.open(CONFIG + ".tmp", os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600), "w", encoding="utf-8") as f:
        json.dump(cfg, f, ensure_ascii=False, indent=2)
    os.replace(CONFIG + ".tmp", CONFIG)
    print(f"登録しました: http://127.0.0.1:{PORT}/{name}/ → このセッション")


def serve():
    srv = ThreadingHTTPServer(("127.0.0.1", PORT), Handler)
    srv.daemon_threads = True
    print(f"session-send: http://127.0.0.1:{PORT}/", flush=True)
    srv.serve_forever()


if __name__ == "__main__":
    if len(sys.argv) == 4 and sys.argv[1] == "add":
        add(sys.argv[2], sys.argv[3])
    elif sys.argv[1:] == ["serve"]:
        serve()
    else:
        sys.exit(__doc__)
