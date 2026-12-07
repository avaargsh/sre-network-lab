"""Small, escaped Markdown subset used by this course's authored cells."""
import html
import re


def inline(text):
    escaped = html.escape(text, quote=True)
    chunks = re.split(r'(`[^`\n]+`)', escaped)
    for i, chunk in enumerate(chunks):
        if i % 2:
            chunks[i] = '<code>' + chunk[1:-1] + '</code>'
        else:
            chunks[i] = re.sub(r'\*\*(.+?)\*\*', r'<strong>\1</strong>', chunk)
    return ''.join(chunks)


def code_block(code, language="python"):
    language = html.escape(language)
    return (f'<div class="code-cell"><div class="code-bar"><span>{language}</span>'
            '<button type="button" data-copy>复制代码</button></div>'
            f'<pre tabindex="0"><code>{html.escape(code)}</code></pre></div>')


def markdown(source):
    """Supports paragraphs, headings, quotes, lists, fenced code and tables."""
    lines = source.splitlines()
    out = []
    i = 0
    while i < len(lines):
        line = lines[i].strip()
        if not line:
            i += 1
            continue
        if line.startswith('```'):
            lang = line[3:].strip() or "text"
            i += 1
            block = []
            while i < len(lines) and not lines[i].strip().startswith('```'):
                block.append(lines[i])
                i += 1
            if i == len(lines):
                raise ValueError("Unclosed code fence")
            out.append(code_block('\n'.join(block), lang))
            i += 1
            continue
        heading = re.match(r'^(#{1,6})\s+(.*)$', line)
        if heading:
            level = max(2, min(4, len(heading[1])))
            out.append(f'<h{level}>{inline(heading[2])}</h{level}>')
            i += 1
            continue
        if line.startswith('|') and i+1 < len(lines) and re.match(r'^\s*\|[\s:|-]+\|\s*$',lines[i+1]):
            def row(s, tag):
                cells = s.strip().strip('|').split('|')
                return '<tr>' + ''.join(f'<{tag}>{inline(c.strip())}</{tag}>' for c in cells) + '</tr>'
            out.append('<div class="table-wrap"><table><thead>'+row(line,"th")+'</thead><tbody>')
            i += 2
            while i < len(lines) and lines[i].strip().startswith('|'):
                out.append(row(lines[i],"td"))
                i += 1
            out.append('</tbody></table></div>')
            continue
        if re.match(r'^(?:[-*]|\d+\.)\s+', line):
            ordered = bool(re.match(r'^\d+\.', line))
            tag = "ol" if ordered else "ul"
            pattern = r'^\d+\.\s+(.*)$' if ordered else r'^[-*]\s+(.*)$'
            out.append(f'<{tag}>')
            while i < len(lines) and (match := re.match(pattern, lines[i].strip())):
                out.append('<li>'+inline(match[1])+'</li>')
                i += 1
            out.append(f'</{tag}>')
            continue
        if line.startswith('>'):
            quotes = []
            while i < len(lines) and lines[i].strip().startswith('>'):
                quotes.append(lines[i].strip()[1:].strip())
                i += 1
            out.append('<blockquote>'+inline(' '.join(quotes))+'</blockquote>')
            continue
        if line == '---':
            out.append('<hr>')
            i += 1
            continue
        paragraph = [line]
        i += 1
        while i < len(lines) and lines[i].strip() and not re.match(r'^(?:[#>|]|\x60\x60\x60|[-*]\s|\d+\.\s)',lines[i].strip()):
            paragraph.append(lines[i].strip())
            i += 1
        out.append('<p>'+inline(' '.join(paragraph))+'</p>')
    return '\n'.join(out)
