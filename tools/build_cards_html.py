"""把 COF-C03_背诵卡.md 转成能翻卡的 COF-C03_背诵卡.html（单文件，离线可用）。

用法（在项目根目录）：python tools/build_cards_html.py
背诵卡.md 改了、加了新卡，重新跑一遍就行。网页里标的 ✔ / 🔴 存在浏览器里，按卡号记，重新生成不会丢。
"""
import html
import json
import re
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "COF-C03_背诵卡.md"
OUT = ROOT / "COF-C03_背诵卡.html"

DOMAINS = {
    "1": "D1 架构与功能 31%",
    "2": "D2 账号与治理 20%",
    "3": "D3 加载与连接 18%",
    "4": "D4 性能与查询 21%",
    "5": "D5 数据协作 10%",
}

CARD_RE = re.compile(r"^\*\*((?:S\d+|JP)-\d+)\s*(?:🔴)?\s*\*\*\s*(?:🔴)?\s*(?:`(\d+\.\d+)`)?\s*(.*)$")
LIST_RE = re.compile(r"^\s*([-*]|\d+\.)\s+(.*)$")


def inline(text):
    """行内 markdown：`code`、**粗体**、[链接](url) → 只留文字、〔出处〕。"""
    codes = []

    def keep_code(m):
        codes.append("<code>" + html.escape(m.group(1), quote=False) + "</code>")
        return f"\x00{len(codes) - 1}\x00"

    t = re.sub(r"`([^`]+)`", keep_code, text)
    t = html.escape(t, quote=False)
    t = re.sub(r"\[([^\]]+)\]\([^)]*\)", r"\1", t)
    t = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", t)
    t = re.sub(r"〔([^〕]*)〕", r'<span class="src">〔\1〕</span>', t)
    return re.sub(r"\x00(\d+)\x00", lambda m: codes[int(m.group(1))], t)


def split_row(row):
    row = row.strip()
    if row.startswith("|"):
        row = row[1:]
    if row.endswith("|"):
        row = row[:-1]
    return [c.strip() for c in row.split("|")]


def table(rows):
    head = split_row(rows[0])
    body = [split_row(r) for r in rows[1:] if not set(r.strip()) <= set("|-: ")]

    def td(c):
        if c == "?":
            return '<td class="blank">?</td>'
        return f"<td>{inline(c)}</td>"

    h = "".join(f"<th>{inline(c)}</th>" for c in head)
    b = "".join("<tr>" + "".join(td(c) for c in r) + "</tr>" for r in body)
    return f'<div class="tbl"><table><thead><tr>{h}</tr></thead><tbody>{b}</tbody></table></div>'


def blocks(lines):
    """块级 markdown：段落、表格、列表（不嵌套）。"""
    out, para, i = [], [], 0

    def flush():
        if para:
            out.append("<p>" + "<br>".join(inline(x) for x in para) + "</p>")
            para.clear()

    while i < len(lines):
        ln = lines[i].rstrip()
        if not ln.strip():
            flush()
            i += 1
            continue
        if ln.lstrip().startswith("|"):
            flush()
            rows = []
            while i < len(lines) and lines[i].strip().startswith("|"):
                rows.append(lines[i].strip())
                i += 1
            out.append(table(rows))
            continue
        m = LIST_RE.match(ln)
        if m:
            flush()
            ordered = m.group(1)[0].isdigit()
            items = []
            while i < len(lines):
                m2 = LIST_RE.match(lines[i].rstrip())
                if not m2 or m2.group(1)[0].isdigit() != ordered:
                    break
                items.append(m2.group(2))
                i += 1
            tag = "ol" if ordered else "ul"
            out.append(f"<{tag}>" + "".join(f"<li>{inline(x)}</li>" for x in items) + f"</{tag}>")
            continue
        para.append(ln.strip())
        i += 1
    flush()
    return "\n".join(out)


def section_label(title):
    m = re.match(r"(S\d+|JP)", title)
    label = m.group(1) if m else title
    part = re.search(r"（(前半|后半)", title)
    return f"{label} {part.group(1)}" if part else label


def parse(text):
    sections, cards = [], []
    section = sub = None
    card = None
    in_answer = False

    def finish():
        if card:
            card["qbody"] = blocks(card.pop("_q"))
            card["a"] = blocks(card.pop("_a"))
            cards.append(card)

    for raw in text.splitlines():
        line = raw.rstrip()
        if in_answer:
            if line.strip() == "</details>":
                in_answer = False
            else:
                card["_a"].append(line)
            continue
        if line.startswith("## "):
            finish()
            card = None
            title = line[3:].strip()
            section = {"key": section_label(title), "label": section_label(title), "title": title}
            sections.append(section)
            sub = ""
            continue
        if line.startswith("### "):
            finish()
            card = None
            sub = line[4:].strip()
            continue
        m = CARD_RE.match(line)
        if m and section:
            finish()
            obj = m.group(2) or ""
            card = {
                "id": m.group(1),
                "obj": obj,
                "domain": obj.split(".")[0] if obj else "",
                "section": section["key"],
                "sub": sub,
                "red": "🔴" in line,
                "q": inline(m.group(3).replace("🔴", "").strip()),
                "_q": [],
                "_a": [],
            }
            continue
        if card is None:
            continue
        if line.strip().startswith("<details>"):
            in_answer = True
            continue
        if line.strip() == "---":
            continue
        card["_q"].append(line)
    finish()
    return sections, cards


def main():
    sections, cards = parse(SRC.read_text(encoding="utf-8"))
    used = sorted({c["domain"] for c in cards if c["domain"]})
    meta = {
        "built": datetime.now().strftime("%Y-%m-%d %H:%M"),
        "sections": [s for s in sections if any(c["section"] == s["key"] for c in cards)],
        "domains": [{"n": d, "label": DOMAINS.get(d, "D" + d)} for d in used],
    }

    def js(obj):
        return json.dumps(obj, ensure_ascii=False).replace("</", "<\\/")

    page = TEMPLATE.replace("__CARDS__", js(cards)).replace("__META__", js(meta))
    OUT.write_text(page, encoding="utf-8", newline="\n")

    empty = [c["id"] for c in cards if not c["a"]]
    print(f"{len(cards)} 张卡 → {OUT.name}")
    for s in meta["sections"]:
        print(f"  {s['label']}: {sum(c['section'] == s['key'] for c in cards)} 张")
    if empty:
        print("  ⚠ 没有答案的卡：", "、".join(empty))


TEMPLATE = r"""<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>COF-C03 背诵卡</title>
<style>
:root{--bg:#f5f4f0;--card:#fff;--text:#1f2328;--muted:#6b6f76;--line:#e3e0d9;--accent:#2f5fd0;--accent-bg:#e8eefc;
  --red:#c62f2f;--red-bg:#fdecec;--ok:#1d7a3e;--ok-bg:#e7f5ec;--blank:#efede7;--code:#f0eee8}
@media (prefers-color-scheme:dark){:root{--bg:#16181c;--card:#1f2228;--text:#e4e4e4;--muted:#9aa0a6;--line:#33373e;--accent:#7aa2f7;--accent-bg:#26304a;
  --red:#f07878;--red-bg:#3a2224;--ok:#5cc983;--ok-bg:#1f3427;--blank:#2a2d34;--code:#2c2f36}}
*{box-sizing:border-box}
body{margin:0;background:var(--bg);color:var(--text);font:17px/1.75 "Segoe UI","Microsoft YaHei","PingFang SC","Hiragino Sans",sans-serif}
.wrap{max-width:800px;margin:0 auto;padding:24px 16px 64px}
h1{font-size:26px;margin:0 0 4px}
h2{font-size:15px;color:var(--muted);font-weight:600;margin:26px 0 10px}
.muted{color:var(--muted)}
button{font:inherit;color:inherit;cursor:pointer}
button:disabled{opacity:.4;cursor:default}
.big{display:block;width:100%;padding:14px 18px;border-radius:12px;border:1px solid var(--line);background:var(--card);font-size:18px;font-weight:600;margin-top:12px}
.big.primary{background:var(--accent);border-color:var(--accent);color:#fff}
.big.red{background:var(--red-bg);border-color:var(--red);color:var(--red)}
.big.ok{background:var(--ok-bg);border-color:var(--ok);color:var(--ok)}
.link{background:none;border:0;padding:6px 4px;color:var(--accent)}
kbd{font:12px/1 ui-monospace,Consolas,monospace;border:1px solid currentColor;border-radius:4px;padding:2px 5px;margin-left:8px;opacity:.6;vertical-align:2px}
.chips{display:flex;flex-wrap:wrap;gap:8px}
.chip{padding:8px 14px;border-radius:999px;border:1px solid var(--line);background:var(--card);font-size:15px}
.chip[aria-pressed=true]{background:var(--accent-bg);border-color:var(--accent);color:var(--accent);font-weight:600}
.chip .n{color:var(--muted);margin-left:4px;font-weight:400}
.opts{display:flex;gap:22px;margin-top:22px}
.opts label{display:flex;align-items:center;gap:6px;cursor:pointer}
.hint{font-size:14px;color:var(--muted);margin:8px 0 0}
.tools{margin-top:28px;display:flex;gap:16px;justify-content:center;font-size:14px}
.bar{display:flex;justify-content:space-between;align-items:center}
.progress{height:4px;background:var(--line);border-radius:2px;margin:6px 0 16px;overflow:hidden}
.progress div{height:100%;background:var(--accent)}
.card{background:var(--card);border:1px solid var(--line);border-radius:16px;padding:22px 24px;min-height:220px}
.card.is-red{border-left:5px solid var(--red)}
.card.clickable{cursor:pointer}
.meta{display:flex;flex-wrap:wrap;align-items:center;gap:8px;font-size:14px;margin-bottom:12px}
.id{font-weight:700}
.obj{font:13px/1 ui-monospace,Consolas,monospace;background:var(--accent-bg);color:var(--accent);padding:4px 7px;border-radius:6px}
.q{font-size:20px;font-weight:600;line-height:1.6}
.qbody{margin-top:10px}
.answer{border-top:1px dashed var(--line);margin-top:18px;padding-top:14px}
.answer::before{content:"答案";display:block;font-size:13px;color:var(--muted);margin-bottom:4px}
.card p{margin:8px 0}
.card ul,.card ol{margin:8px 0;padding-left:1.4em}
code{font:.9em ui-monospace,Consolas,monospace;background:var(--code);padding:1px 5px;border-radius:4px}
.src{color:var(--muted);font-size:14px}
.tbl{overflow-x:auto;margin:10px 0}
table{border-collapse:collapse;font-size:15px;min-width:100%}
th,td{border:1px solid var(--line);padding:7px 10px;text-align:left;vertical-align:top}
th{background:var(--blank)}
tbody td:first-child{font-weight:600;white-space:nowrap}
td.blank{color:transparent;background:repeating-linear-gradient(45deg,var(--blank),var(--blank) 6px,transparent 6px,transparent 12px)}
.actions{display:grid;grid-template-columns:1fr 1fr;gap:12px}
.nav{display:flex;justify-content:space-between;align-items:center;margin-top:14px;font-size:14px}
.keys{font-size:13px}
.done{text-align:center;padding-top:40px}
.score{font-size:24px;font-weight:600}
.ok-t{color:var(--ok)}.red-t{color:var(--red)}
.toast{position:fixed;left:50%;bottom:24px;transform:translateX(-50%);background:var(--text);color:var(--bg);padding:10px 16px;border-radius:10px;font-size:14px;max-width:90vw}
@media (max-width:560px){body{font-size:16px}.card{padding:18px 16px}.q{font-size:18px}.keys{display:none}}
</style>
</head>
<body>
<main class="wrap" id="view"></main>
<script>
const CARDS = __CARDS__;
const META = __META__;
const SECTION_LABEL = Object.fromEntries(META.sections.map(s => [s.key, s.label]));
const KEY = 'cofc03-flashcards';

const store = (() => {
  try { return Object.assign({marks: {}, shuffle: false}, JSON.parse(localStorage.getItem(KEY))); }
  catch (e) { return {marks: {}, shuffle: false}; }
})();
function save() { try { localStorage.setItem(KEY, JSON.stringify(store)); } catch (e) {} }
function isRed(c) { const m = store.marks[c.id]; return m ? m === 'red' : c.red; }

const view = document.getElementById('view');
let screen = 'home';
let picked = new Set();      // 'sec:S6'、'dom:4'
let redOnly = false;
let deck = [], idx = 0, flipped = false, results = {};

function selection() {
  let list = CARDS.filter(c => picked.size === 0 || picked.has('sec:' + c.section) || picked.has('dom:' + c.domain));
  if (redOnly) list = list.filter(isRed);
  return list;
}
function chip(key, label, n) {
  return `<button class="chip" data-chip="${key}" aria-pressed="${picked.has(key)}">${label}<span class="n">${n}</span></button>`;
}
function shuffled(list) {
  const a = [...list];
  for (let i = a.length - 1; i > 0; i--) { const j = Math.floor(Math.random() * (i + 1)); [a[i], a[j]] = [a[j], a[i]]; }
  return a;
}

function renderHome() {
  screen = 'home';
  const reds = CARDS.filter(isRed);
  const n = selection().length;
  view.innerHTML = `
    <h1>COF-C03 背诵卡</h1>
    <p class="muted">共 ${CARDS.length} 张 · 🔴 ${reds.length} 张 · 卡片生成于 ${META.built}</p>
    <button class="big red" id="go-red" ${reds.length ? '' : 'disabled'}>🔴 先翻没记住的（${reds.length} 张）</button>
    <h2>按章节</h2>
    <div class="chips">${META.sections.map(s => chip('sec:' + s.key, s.label, CARDS.filter(c => c.section === s.key).length)).join('')}</div>
    <h2>按 domain（卡号旁的大纲编号）</h2>
    <div class="chips">${META.domains.map(d => chip('dom:' + d.n, d.label, CARDS.filter(c => c.domain === d.n).length)).join('')}</div>
    <p class="hint">可以多选；都不选 = 全部。</p>
    <div class="opts">
      <label><input type="checkbox" id="opt-shuffle" ${store.shuffle ? 'checked' : ''}> 打乱顺序</label>
      <label><input type="checkbox" id="opt-red" ${redOnly ? 'checked' : ''}> 只翻其中的 🔴</label>
    </div>
    <button class="big primary" id="go" ${n ? '' : 'disabled'}>开始（${n} 张）</button>
    <div class="tools">
      <button class="link" id="copy-red">复制 🔴 卡号（发给 Claude）</button>
      <button class="link" id="clear">清空网页里的标记</button>
    </div>`;
}

function renderCard() {
  screen = 'card';
  const c = deck[idx];
  const red = isRed(c);
  view.innerHTML = `
    <div class="bar"><button class="link" id="home">← 返回</button><span class="muted">${idx + 1} / ${deck.length}</span></div>
    <div class="progress"><div style="width:${idx / deck.length * 100}%"></div></div>
    <article class="card ${red ? 'is-red' : ''} ${flipped ? '' : 'clickable'}" id="card">
      <div class="meta"><span class="id">${c.id}</span>${c.obj ? `<span class="obj">${c.obj}</span>` : ''}
        <span class="muted">${SECTION_LABEL[c.section] || ''}${c.sub ? ' · ' + c.sub : ''}</span>${red ? '<span>🔴</span>' : ''}</div>
      <div class="q">${c.q}</div>
      ${c.qbody && !(flipped && c.qbody.includes('class="blank"')) ? `<div class="qbody">${c.qbody}</div>` : ''}
      ${flipped ? `<div class="answer">${c.a}</div>` : ''}
    </article>
    ${flipped
      ? `<div class="actions"><button class="big ok" data-mark="ok">✔ 记住了<kbd>1</kbd></button><button class="big red" data-mark="red">🔴 没记住<kbd>2</kbd></button></div>`
      : `<button class="big primary" id="flip">看答案<kbd>空格</kbd></button>`}
    <div class="nav">
      <button class="link" id="prev" ${idx ? '' : 'disabled'}>← 上一张</button>
      <span class="muted keys">空格 看答案 · 1 记住了 · 2 没记住 · ← → 换卡 · Esc 返回</span>
      <button class="link" id="next">下一张 →</button>
    </div>`;
}

function renderDone() {
  screen = 'done';
  const ok = deck.filter(c => results[c.id] === 'ok');
  const bad = deck.filter(c => results[c.id] === 'red');
  const skip = deck.length - ok.length - bad.length;
  view.innerHTML = `
    <div class="done">
      <h1>这一组翻完了</h1>
      <p class="score"><span class="ok-t">✔ ${ok.length}</span> · <span class="red-t">🔴 ${bad.length}</span>${skip ? ` · <span class="muted">跳过 ${skip}</span>` : ''}</p>
      ${bad.length ? `<p class="muted">没记住：${bad.map(c => c.id).join('、')}</p><button class="big red" id="again">只重翻这 ${bad.length} 张</button>` : ''}
      <button class="big primary" id="home">回到开始</button>
    </div>`;
}

function start(list) {
  deck = store.shuffle ? shuffled(list) : [...list];
  idx = 0; flipped = false; results = {};
  renderCard(); window.scrollTo(0, 0);
}
function flip() { if (!flipped) { flipped = true; renderCard(); } }
function go(step) {
  idx += step;
  if (idx < 0) idx = 0;
  if (idx >= deck.length) { renderDone(); return; }
  flipped = false; renderCard(); window.scrollTo(0, 0);
}
function mark(m) {
  if (!flipped) return;
  const c = deck[idx];
  results[c.id] = m; store.marks[c.id] = m; save();
  go(1);
}
function toast(msg) {
  const t = document.createElement('div');
  t.className = 'toast'; t.textContent = msg; document.body.appendChild(t);
  setTimeout(() => t.remove(), 2500);
}
function copyRed() {
  const ids = CARDS.filter(isRed).map(c => c.id).join('、');
  if (!ids) { toast('现在没有 🔴 卡'); return; }
  const fallback = () => window.prompt('复制下面的卡号：', ids);
  if (navigator.clipboard) navigator.clipboard.writeText(ids).then(() => toast('已复制：' + ids), fallback);
  else fallback();
}

view.addEventListener('click', e => {
  const el = e.target.closest('button, #card');
  if (!el) return;
  if (el.dataset.chip) {
    const k = el.dataset.chip;
    picked.has(k) ? picked.delete(k) : picked.add(k);
    renderHome(); return;
  }
  if (el.dataset.mark) { mark(el.dataset.mark); return; }
  switch (el.id) {
    case 'go': start(selection()); break;
    case 'go-red': start(CARDS.filter(isRed)); break;
    case 'again': start(deck.filter(c => results[c.id] === 'red')); break;
    case 'home': renderHome(); window.scrollTo(0, 0); break;
    case 'card': case 'flip': flip(); break;
    case 'prev': go(-1); break;
    case 'next': go(1); break;
    case 'copy-red': copyRed(); break;
    case 'clear':
      if (confirm('清空网页里所有的 ✔ / 🔴 标记？（背诵卡.md 里写的 🔴 不受影响）')) { store.marks = {}; save(); renderHome(); }
      break;
  }
});
view.addEventListener('change', e => {
  if (e.target.id === 'opt-shuffle') { store.shuffle = e.target.checked; save(); }
  if (e.target.id === 'opt-red') { redOnly = e.target.checked; renderHome(); }
});
document.addEventListener('keydown', e => {
  if (e.ctrlKey || e.metaKey || e.altKey) return;
  if (screen === 'card') {
    if (e.key === ' ' || e.key === 'Enter') { e.preventDefault(); flip(); }
    else if (e.key === '1' || e.key === 'j') mark('ok');
    else if (e.key === '2' || e.key === 'k') mark('red');
    else if (e.key === 'ArrowRight') go(1);
    else if (e.key === 'ArrowLeft') go(-1);
    else if (e.key === 'Escape') renderHome();
  } else if (screen === 'done' && (e.key === 'Escape' || e.key === 'Enter')) {
    renderHome();
  }
});

renderHome();
</script>
</body>
</html>
"""

if __name__ == "__main__":
    main()
