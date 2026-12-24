"""把学习用的 md（如 S_2_串成一条线.md）做成手机看的 PDF（105×190 mm）。

用法（在项目根目录）：
    python -X utf8 -I tools/build_md_pdf.py S_2_串成一条线.md
    python -X utf8 -I tools/build_md_pdf.py COF-C03_考试大纲_cheat-sheet.md --print
      → 打印版：A4 纵向，表格保持表格（不拆成卡片），## 不强制换页，生成「同名_打印.pdf」

- 表格：4 列以上、第一格表头为空的对比表、或 3 列里有 2 列是长文字 → 改成卡片（手机上好读）；其他保持表格。
- [文字](链接) → 只留文字；<details> 自测答案 → 新起一页的「自测答案」。
- 标题：# / ## / ###；## 新起一页，### 不换页（PDF 目录里也有）。
- 代码块换成窄屏排版：
  - S2 根 1 的三层图（含「【Cloud services】大脑」）→ 固定的 LAYERS_HTML
  - 其他「【层名】说明 → 计费」的分层图 → layers_html（│ 行是连线，│ 后面以 → 开头的接到上一层）
  - 每行都以 ①② 开头 → steps_html（「← 2.1」变成行尾的小标签）
  - 每行都是「Label: a → b」→ flow_html（标签加粗）
  - 根 3 的树（Organization 开头）或含 ├ └ 的 → tree_html（按缩进排，← 注释挪到下一行）
  - 其他代码块按原样（自动换行）
- 用 Edge headless 打印，生成同名 .pdf。
"""
import html
import os
import re
import subprocess
import sys
import tempfile
import unicodedata

EDGE = r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"

CSS = """
@page { size: 105mm 190mm; margin: 7mm 6mm 8mm 6mm; }
* { box-sizing: border-box; }
body { font-family: "Microsoft YaHei", "Yu Gothic", sans-serif; font-size: 9.6pt; line-height: 1.6; color: #222; margin: 0; }
h1 { font-size: 13pt; color: #1a4d8f; margin: 0 0 6px; line-height: 1.35; }
h2 { font-size: 11.5pt; color: #fff; background: #1a4d8f; padding: 4px 7px; border-radius: 4px; margin: 0 0 8px; page-break-before: always; line-height: 1.35; }
h2.first { page-break-before: auto; break-before: auto; }
h2 { break-after: avoid; page-break-after: avoid; }
.layers, .steps { break-inside: avoid; page-break-inside: avoid; }
h3 { font-size: 10.4pt; color: #1a4d8f; border-bottom: 1.5px solid #1a4d8f; padding-bottom: 2px; margin: 12px 0 6px; line-height: 1.35; break-after: avoid; page-break-after: avoid; }
p { margin: 5px 0; }
strong { color: #b3261e; }
code { font-family: Consolas, "Microsoft YaHei", monospace; font-size: 8.6pt; background: #eef2f7; padding: 0 2px; border-radius: 2px; word-break: break-all; }
ul, ol { margin: 4px 0 4px 0; padding-left: 16px; }
li { margin: 3px 0; }
li > ul, li > ol { margin-top: 2px; }
blockquote { margin: 6px 0; padding: 4px 7px; background: #f3f6fa; border-left: 3px solid #1a4d8f; font-size: 8.6pt; color: #444; }
hr { display: none; }
table { border-collapse: collapse; width: 100%; margin: 6px 0; font-size: 8.4pt; line-height: 1.45; page-break-inside: auto; }
th, td { border: 1px solid #c8d2de; padding: 3px 4px; vertical-align: top; text-align: left; word-break: normal; overflow-wrap: break-word; }
th { background: #e3ebf5; }
tr { page-break-inside: avoid; }
.card { border: 1px solid #c8d2de; border-radius: 5px; margin: 6px 0; padding: 5px 7px; page-break-inside: avoid; background: #fafcff; }
.card .t { font-weight: bold; color: #1a4d8f; margin-bottom: 2px; }
.card .r { margin: 2px 0; }
.card .k { color: #666; }
.pre { font-family: Consolas, "Microsoft YaHei", monospace; font-size: 8.4pt; white-space: pre-wrap; background: #f3f6fa; padding: 6px; border-radius: 4px; line-height: 1.5; }
.layers { margin: 6px 0; }
.layer { border: 1.5px solid #1a4d8f; border-radius: 5px; padding: 5px 7px; background: #f3f7fc; }
.layer .n { font-weight: bold; color: #1a4d8f; }
.layer .bill { display: block; color: #7a4b00; font-size: 8.6pt; }
.link { text-align: center; color: #1a4d8f; font-size: 8.6pt; margin: 2px 0; }
.tree { white-space: normal; }
.tree div { margin: 1px 0; }
.lead { break-after: avoid; page-break-after: avoid; }
.tree .note { color: #7a4b00; font-size: 8.6pt; }
.layer .d { display: block; }
.steps { margin: 6px 0; }
.step { border-left: 3px solid #1a4d8f; background: #f3f7fc; padding: 3px 6px; margin: 3px 0; border-radius: 0 4px 4px 0; page-break-inside: avoid; }
.step .tag { display: inline-block; font-size: 7.6pt; line-height: 1.4; color: #fff; background: #6b819c; border-radius: 3px; padding: 0 4px; margin-left: 4px; white-space: nowrap; }
"""

PRINT = False

CSS_PRINT = """
@page { size: A4; margin: 12mm 12mm 13mm 12mm; }
body { font-size: 9pt; line-height: 1.5; }
h1 { font-size: 14pt; }
h2 { font-size: 11pt; page-break-before: auto; break-before: auto; margin: 14px 0 6px; padding: 3px 7px; }
h3 { font-size: 10pt; margin: 9px 0 4px; }
p { margin: 3px 0; }
li { margin: 1px 0; }
table { font-size: 8.4pt; line-height: 1.4; margin: 4px 0; }
th, td { padding: 2px 5px; }
thead { display: table-header-group; }
table.tag-last td:last-child { white-space: nowrap; }
code { font-size: 8.2pt; }
.pre { font-size: 8.2pt; }
* { -webkit-print-color-adjust: exact; print-color-adjust: exact; }
"""

LAYERS_HTML = """<div class="layers">
<div class="layer"><span class="n">Cloud services（大脑）</span>：认证、访问控制、元数据、查询优化<span class="bill">→ 只收超过当天仓库用量 10% 的部分</span></div>
<div class="link">│</div>
<div class="layer"><span class="n">Compute（仓库）</span>：仓库 A ｜ 仓库 B ｜ 仓库 C，各算各的<span class="bill">→ 按秒计费，每次启动最少 60 秒</span></div>
<div class="link">│ 所有仓库读的是同一份数据</div>
<div class="layer"><span class="n">Database storage（存储）</span>：微分区，列式、压缩、只换不改<span class="bill">→ 按每天平均占用量，每月按 TB 计费</span></div>
</div>"""


def tree_html(lines):
    """根 3 那棵树：把「← 注释」挪到下一行，按层级缩进。"""
    out = ['<div class="pre tree">']
    for ln in lines:
        indent = len(ln) - len(ln.lstrip(' '))
        text = ln.strip()
        note = ''
        if '←' in text:
            text, note = [x.strip() for x in text.split('←', 1)]
        pad = f'padding-left:{indent * 4}px'
        out.append(f'<div style="{pad}">{inline(text)}</div>')
        if note:
            out.append(f'<div class="note" style="padding-left:{indent * 4 + 14}px">← {inline(note)}</div>')
    out.append('</div>')
    return '\n'.join(out)


def layers_html(lines):
    """「【层名】说明 → 计费」的分层图（S2 以外的）：层名一行、说明一行、计费一行。"""
    items = []  # ['layer', name, desc, [bills]] / ['link', text]
    for ln in lines:
        m = re.match(r'\s*【(.+?)】(.*)$', ln)
        if m:
            name, rest = m.group(1), m.group(2).strip()
            desc, bills = rest, []
            if '→' in rest:
                desc, bill = [x.strip() for x in rest.split('→', 1)]
                bills = [bill]
            if items and items[-1][0] == 'layer':
                items.append(['link', ''])
            items.append(['layer', name, desc, bills])
        elif '│' in ln:
            text = ln.replace('│', '').strip()
            if text.startswith('→') and items and items[-1][0] == 'layer':
                items[-1][3].append(text[1:].strip())
                items.append(['link', ''])
            else:
                items.append(['link', text])
    out = ['<div class="layers">']
    for it in items:
        if it[0] == 'layer':
            bills = ''.join(f'<span class="bill">→ {inline(b)}</span>' for b in it[3])
            out.append(f'<div class="layer"><span class="n">{inline(it[1])}</span>'
                       f'<span class="d">{inline(it[2])}</span>{bills}</div>')
        else:
            out.append(f'<div class="link">│ {inline(it[1])}</div>' if it[1] else '<div class="link">│</div>')
    out.append('</div>')
    return '\n'.join(out)


CIRCLED = '①②③④⑤⑥⑦⑧⑨⑩'


def steps_html(lines):
    """每行以 ①② 开头的流程图：行尾「← 2.1」变成小标签，中间对齐用的空格合并。"""
    out = ['<div class="steps">']
    for ln in lines:
        s = ln.strip()
        if not s:
            continue
        tag = ''
        if '←' in s:
            s, tag = [x.strip() for x in s.split('←', 1)]
        s = re.sub(r'\s{2,}', ' ', s)
        tag_html = f'<span class="tag">{inline(tag)}</span>' if tag else ''
        out.append(f'<div class="step">{inline(s)}{tag_html}</div>')
    out.append('</div>')
    return '\n'.join(out)


FLOW_RE = re.compile(r'^([A-Za-z][\w ]*):\s+(\S.*→.*)$')


def flow_html(lines):
    """「Loading:   a →(PUT)→ b」这样的流程行：标签加粗，后面正常折行。"""
    out = ['<div class="steps">']
    for ln in lines:
        m = FLOW_RE.match(ln.strip())
        if m:
            out.append(f'<div class="step"><strong>{inline(m.group(1))}</strong>：{inline(m.group(2))}</div>')
    out.append('</div>')
    return '\n'.join(out)


def inline(t):
    codes = []

    def keep(m):
        codes.append(html.escape(m.group(1), quote=False))
        return f'\x00{len(codes) - 1}\x00'

    t = re.sub(r'`([^`]+)`', keep, t)
    t = re.sub(r'\\([\\`*_{}\[\]()#+\-.!<>|])', r'\1', t)  # md 的反斜杠转义，如 \<table\>
    t = html.escape(t, quote=False)
    t = re.sub(r'\[([^\]]+)\]\([^)]+\)', r'\1', t)
    t = re.sub(r'\*\*(.+?)\*\*', r'<strong>\1</strong>', t)
    t = re.sub(r'\x00(\d+)\x00', lambda m: f'<code>{codes[int(m.group(1))]}</code>', t)
    return t


def split_row(line):
    cells = line.strip().strip('|').split('|')
    return [c.strip() for c in cells]


def vwidth(s):
    """显示宽度：中日文字算 2，其他算 1（去掉 ** 和 `）。"""
    s = re.sub(r'\*\*|`', '', s)
    return sum(2 if unicodedata.east_asian_width(ch) in 'WF' else 1 for ch in s)


def table_html(rows):
    head = split_row(rows[0])
    body = [split_row(r) for r in rows[2:]]

    def avg(k):
        cells = [r[k] for r in body if k < len(r)]
        return sum(vwidth(c) for c in cells) / len(cells) if cells else 0

    long_cols = sum(1 for k in range(len(head)) if avg(k) >= 16)
    # 4 列以上、第一格表头为空的对比表、或 3 列里有 2 列以上是长文字（第一列又不是很短的编号）→ 卡片
    as_cards = (not PRINT) and (len(head) >= 4 or (len(head) >= 3 and (head[0] == '' or (long_cols >= 2 and avg(0) >= 6))))
    if not as_cards:
        cls = ' class="tag-last"' if head[-1] == '错过' else ''
        out = [f'<table{cls}><thead><tr>' + ''.join(f'<th>{inline(h)}</th>' for h in head) + '</tr></thead><tbody>']
        for r in body:
            out.append('<tr>' + ''.join(f'<td>{inline(c)}</td>' for c in r) + '</tr>')
        out.append('</tbody></table>')
        return '\n'.join(out)
    out = []
    for r in body:
        out.append('<div class="card">')
        out.append(f'<div class="t">{inline(r[0])}</div>')
        for h, c in zip(head[1:], r[1:]):
            out.append(f'<div class="r"><span class="k">{inline(h)}：</span>{inline(c)}</div>')
        out.append('</div>')
    return '\n'.join(out)


LIST_RE = re.compile(r'^(\s*)(-|\d+\.)\s+(.*)$')


def list_html(items):
    """items: [(indent, marker, text)] → 嵌套的 ul/ol。"""
    out = []
    stack = []  # (indent, tag)

    def open_list(indent, marker):
        tag = 'ol' if marker[0].isdigit() else 'ul'
        start = ''
        if tag == 'ol' and marker != '1.':
            start = f' start="{marker[:-1]}"'
        out.append(f'<{tag}{start}>')
        stack.append((indent, tag))

    for indent, marker, text in items:
        if not stack:
            open_list(indent, marker)
        elif indent > stack[-1][0]:
            out[-1] = out[-1].removesuffix('</li>')
            open_list(indent, marker)
        else:
            while stack and indent < stack[-1][0]:
                _, tag = stack.pop()
                out.append(f'</{tag}></li>')
        out.append(f'<li>{inline(text)}</li>')
    while stack:
        _, tag = stack.pop()
        out.append(f'</{tag}>')
        if stack:
            out.append('</li>')
    return '\n'.join(out)


def convert(md):
    lines = md.splitlines()
    out = []
    i = 0
    first_h2 = True
    while i < len(lines):
        ln = lines[i]
        s = ln.strip()
        if not s or s == '---':
            i += 1
            continue
        if s.startswith('```'):
            j = i + 1
            block = []
            while j < len(lines) and not lines[j].strip().startswith('```'):
                block.append(lines[j])
                j += 1
            joined = '\n'.join(block)
            nonempty = [b.strip() for b in block if b.strip()]
            if '【Cloud services】大脑' in joined:
                out.append(LAYERS_HTML)
            elif nonempty and nonempty[0].startswith('【'):
                out.append(layers_html(block))
            elif nonempty and all(b[0] in CIRCLED for b in nonempty):
                out.append(steps_html(block))
            elif nonempty and all(FLOW_RE.match(b) for b in nonempty):
                out.append(flow_html(block))
            elif joined.lstrip().startswith('Organization') or '├' in joined or '└' in joined:
                out.append(tree_html(block))
            else:
                out.append(f'<div class="pre">{html.escape(joined)}</div>')
            i = j + 1
            continue
        if s.startswith('<details'):
            out.append('<h2>自测答案</h2>')
            i += 1
            continue
        if s.startswith('</details'):
            i += 1
            continue
        if s.startswith('# '):
            out.append(f'<h1>{inline(s[2:])}</h1>')
            i += 1
            continue
        if s.startswith('### '):
            out.append(f'<h3>{inline(s[4:])}</h3>')
            i += 1
            continue
        if s.startswith('## '):
            cls = ' class="first"' if first_h2 else ''
            first_h2 = False
            out.append(f'<h2{cls}>{inline(s[3:])}</h2>')
            i += 1
            continue
        if s.startswith('>'):
            block = []
            while i < len(lines) and lines[i].strip().startswith('>'):
                block.append(inline(lines[i].strip()[1:].strip()))
                i += 1
            out.append('<blockquote>' + '<br>'.join(block) + '</blockquote>')
            continue
        if s.startswith('|'):
            block = []
            while i < len(lines) and lines[i].strip().startswith('|'):
                block.append(lines[i])
                i += 1
            out.append(table_html(block))
            continue
        if LIST_RE.match(ln):
            items = []
            while i < len(lines) and LIST_RE.match(lines[i]):
                m = LIST_RE.match(lines[i])
                items.append((len(m.group(1)), m.group(2), m.group(3)))
                i += 1
            out.append(list_html(items))
            continue
        block = []
        while i < len(lines) and lines[i].strip() and not re.match(r'^(\s*[-|>#]|\s*\d+\.\s|```|<)', lines[i]):
            block.append(inline(lines[i].strip()))
            i += 1
        if block:
            one = block[0].rstrip() if len(block) == 1 else ''
            lead = one.startswith('<strong>') and (
                one.endswith(('：</strong>', '</strong>：', '：'))
                or re.fullmatch(r'<strong>[^<]*</strong>(（[^）]*）)?', one) is not None)  # 整行粗体的小标题
            cls = ' class="lead"' if lead else ''
            out.append(f'<p{cls}>' + '<br>'.join(block) + '</p>')
        else:
            out.append(f'<p>{inline(s)}</p>')
            i += 1
    return '\n'.join(out)


def heading_titles(md):
    """md 里的 # / ## / ### 标题（去掉 md 标记），代码块里的不算。"""
    titles, in_code = [], False
    for ln in md.splitlines():
        s = ln.strip()
        if s.startswith('```'):
            in_code = not in_code
            continue
        if in_code:
            continue
        if s.startswith('<details'):
            titles.append((2, '自测答案'))  # convert() 把 <details> 变成这个 h2
            continue
        m = re.match(r'^(#{1,3}) (.*)$', s)
        if m:
            plain = re.sub(r'<[^>]+>', '', inline(m.group(2)))
            titles.append((len(m.group(1)), html.unescape(plain)))
    return titles


def fix_outline(pdf_path, md):
    """Edge 生成的目录会把折行的标题粘在一起、丢空格、偶尔重复，按 md 的标题重写一遍。"""
    try:
        import fitz  # PyMuPDF
    except ImportError:
        print('（没有 PyMuPDF，目录保持 Edge 生成的样子）')
        return
    doc = fitz.open(pdf_path)
    toc = doc.get_toc(simple=False)
    titles = heading_titles(md)
    if len(toc) != len(titles) or any(t[0] != lv for t, (lv, _) in zip(toc, titles)):
        print(f'（目录条数对不上：PDF {len(toc)} 条 / md {len(titles)} 条，目录不改）')
        doc.close()
        return
    for entry, (_, title) in zip(toc, titles):
        entry[1] = title
    doc.set_toc(toc)
    tmp = pdf_path + '.tmp'
    doc.save(tmp, garbage=1, deflate=True)
    doc.close()
    os.replace(tmp, pdf_path)


def main():
    global PRINT
    args = [a for a in sys.argv[1:] if a != '--print']
    PRINT = '--print' in sys.argv[1:]
    src = os.path.abspath(args[0])
    md = open(src, encoding='utf-8').read()
    title = md.splitlines()[0].lstrip('# ').strip()
    body = convert(md)
    doc = f'<!DOCTYPE html><html lang="zh-CN"><head><meta charset="utf-8"><title>{html.escape(title)}</title><style>{CSS}{CSS_PRINT if PRINT else ''}</style></head><body>{body}</body></html>'
    tmpdir = tempfile.mkdtemp(prefix='mdpdf_')
    html_path = os.path.join(tmpdir, 'doc.html')
    open(html_path, 'w', encoding='utf-8').write(doc)
    pdf_path = os.path.splitext(src)[0] + ('_打印.pdf' if PRINT else '.pdf')
    subprocess.run([EDGE, '--headless', '--disable-gpu', '--no-pdf-header-footer',
                    '--generate-pdf-document-outline',
                    f'--print-to-pdf={pdf_path}', 'file:///' + html_path.replace('\\', '/')],
                   check=True, capture_output=True, timeout=120)
    fix_outline(pdf_path, md)
    print(pdf_path)
    print(html_path)


if __name__ == '__main__':
    main()
