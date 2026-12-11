"""把学习用的 md（如 S_2_串成一条线.md）做成手机看的 PDF（105×190 mm）。

用法（在项目根目录）：
    python -X utf8 -I tools/build_md_pdf.py S_2_串成一条线.md

- 表格：4 列以上，或第一格表头为空的对比表 → 改成卡片（手机上好读）；其他保持表格。
- [文字](链接) → 只留文字；<details> 自测答案 → 新起一页的「自测答案」。
- 代码块：根 1 的三层图、根 3 的树，换成窄屏排版；其他代码块按原样（自动换行）。
- 用 Edge headless 打印，生成同名 .pdf。
"""
import html
import os
import re
import subprocess
import sys
import tempfile

EDGE = r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"

CSS = """
@page { size: 105mm 190mm; margin: 7mm 6mm 8mm 6mm; }
* { box-sizing: border-box; }
body { font-family: "Microsoft YaHei", "Yu Gothic", sans-serif; font-size: 9.6pt; line-height: 1.6; color: #222; margin: 0; }
h1 { font-size: 13pt; color: #1a4d8f; margin: 0 0 6px; line-height: 1.35; }
h2 { font-size: 11.5pt; color: #fff; background: #1a4d8f; padding: 4px 7px; border-radius: 4px; margin: 0 0 8px; page-break-before: always; line-height: 1.35; }
h2.first { page-break-before: avoid; }
p { margin: 5px 0; }
strong { color: #b3261e; }
code { font-family: Consolas, "Microsoft YaHei", monospace; font-size: 8.6pt; background: #eef2f7; padding: 0 2px; border-radius: 2px; word-break: break-all; }
ul, ol { margin: 4px 0 4px 0; padding-left: 16px; }
li { margin: 3px 0; }
li > ul, li > ol { margin-top: 2px; }
blockquote { margin: 6px 0; padding: 4px 7px; background: #f3f6fa; border-left: 3px solid #1a4d8f; font-size: 8.6pt; color: #444; }
hr { display: none; }
table { border-collapse: collapse; width: 100%; margin: 6px 0; font-size: 8.4pt; line-height: 1.45; page-break-inside: auto; }
th, td { border: 1px solid #c8d2de; padding: 3px 4px; vertical-align: top; text-align: left; word-break: break-word; }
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


def inline(t):
    t = html.escape(t, quote=False)
    codes = []

    def keep(m):
        codes.append(m.group(1))
        return f'\x00{len(codes) - 1}\x00'

    t = re.sub(r'`([^`]+)`', keep, t)
    t = re.sub(r'\[([^\]]+)\]\([^)]+\)', r'\1', t)
    t = re.sub(r'\*\*(.+?)\*\*', r'<strong>\1</strong>', t)
    t = re.sub(r'\x00(\d+)\x00', lambda m: f'<code>{codes[int(m.group(1))]}</code>', t)
    return t


def split_row(line):
    cells = line.strip().strip('|').split('|')
    return [c.strip() for c in cells]


def table_html(rows):
    head = split_row(rows[0])
    body = [split_row(r) for r in rows[2:]]
    as_cards = len(head) >= 4 or (len(head) >= 3 and head[0] == '')
    if not as_cards:
        out = ['<table><thead><tr>' + ''.join(f'<th>{inline(h)}</th>' for h in head) + '</tr></thead><tbody>']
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
            if '【Cloud services】' in joined:
                out.append(LAYERS_HTML)
            elif joined.lstrip().startswith('Organization'):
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
            lead = len(block) == 1 and block[0].startswith('<strong>') and block[0].rstrip().endswith(('：</strong>', '</strong>：', '：'))
            cls = ' class="lead"' if lead else ''
            out.append(f'<p{cls}>' + '<br>'.join(block) + '</p>')
        else:
            out.append(f'<p>{inline(s)}</p>')
            i += 1
    return '\n'.join(out)


def main():
    src = os.path.abspath(sys.argv[1])
    md = open(src, encoding='utf-8').read()
    title = md.splitlines()[0].lstrip('# ').strip()
    body = convert(md)
    doc = f'<!DOCTYPE html><html lang="zh-CN"><head><meta charset="utf-8"><title>{html.escape(title)}</title><style>{CSS}</style></head><body>{body}</body></html>'
    tmpdir = tempfile.mkdtemp(prefix='mdpdf_')
    html_path = os.path.join(tmpdir, 'doc.html')
    open(html_path, 'w', encoding='utf-8').write(doc)
    pdf_path = os.path.splitext(src)[0] + '.pdf'
    subprocess.run([EDGE, '--headless', '--disable-gpu', '--no-pdf-header-footer',
                    '--generate-pdf-document-outline',
                    f'--print-to-pdf={pdf_path}', 'file:///' + html_path.replace('\\', '/')],
                   check=True, capture_output=True, timeout=120)
    print(pdf_path)
    print(html_path)


if __name__ == '__main__':
    main()
