#!/usr/bin/env python3
"""Dựng web 2 (tomigifthn.github.io) từ web 1 (tomigift.com).
Chạy:  python3 _dong-bo/dong-bo.py <thư mục web 1>
Mọi nội dung lấy theo web 1; chỉ khác tên miền, số điện thoại/Zalo và thẻ canonical (trỏ về web 1).
KHÔNG sửa tay index.html, 404.html, mau/, cam-nang/, assets/, data/ của web 2: lần đồng bộ sau sẽ ghi đè. Sửa ở web 1.
Thư mục _dong-bo không được GitHub Pages xuất bản."""
import hashlib, json, os, re, shutil, sys

W1 = os.path.abspath(sys.argv[1])
W2 = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
STATE = os.path.join(W2, '_dong-bo', 'tep-da-chep.json')
SITE1, SITE2 = 'https://tomigift.com', 'https://tomigifthn.github.io'
PHONES = [('0938455222', '0901093999'), ('0938 455 222', '0901 093 999'),
          ('+84938455222', '+84901093999'), ('+84 938 455 222', '+84 901 093 999')]
LEFT = re.compile(r'938[ .\-]?455[ .\-]?222')
TEXT = ('.html', '.js', '.css', '.json', '.svg', '.txt', '.xml')
# Riêng của web 1, không mang sang: CNAME, _tools, tt (ảnh TikTok), tệp xác minh Google/TikTok, robots, sitemap,
# hai trang pháp lý và icon dùng cho app TOMI Sale.
DIRS = ['mau', 'cam-nang', 'assets', 'data']
PAGES = ['index.html', '404.html']
SKIP = {'assets/icon-tomi-sale-1024.png'}


def read(p):
    with open(p, encoding='utf-8') as f:
        return f.read()


def write(p, s):
    os.makedirs(os.path.dirname(p), exist_ok=True)
    with open(p, 'w', encoding='utf-8') as f:
        f.write(s)


def convert(s, name):
    for a, b in PHONES:
        s = s.replace(a, b)
    s = s.replace(SITE1, SITE2)
    # Canonical giữ về web 1 để Google không coi hai web là nội dung trùng lặp
    s = s.replace('<link rel="canonical" href="' + SITE2, '<link rel="canonical" href="' + SITE1)
    if name == 'index.html':
        s = re.sub(r'"@type":"LocalBusiness","name":"TOMI GIFT","image":"[^"]*","logo":"[^"]*"',
                   '"@type":"Organization","name":"TOMI GIFT"', s)
    if LEFT.search(s):
        sys.exit('Còn sót số điện thoại web 1 trong ' + name)
    return s


def listing(root):
    out = [p for p in PAGES if os.path.exists(os.path.join(root, p))]
    for d in DIRS:
        for base, _, files in os.walk(os.path.join(root, d)):
            out += [os.path.relpath(os.path.join(base, f), root) for f in files]
    return sorted(set(out) - SKIP)


def main():
    src = listing(W1)
    pages = [f for f in src if re.match(r'mau/\d{4}[^/]*/index\.html$', f)]
    if 'index.html' not in src or 'id="pdata"' not in read(os.path.join(W1, 'index.html')) or len(pages) < 100:
        sys.exit('Web 1 thiếu trang (chỉ thấy %d trang mẫu), dừng để không làm hỏng web 2.' % len(pages))
    text = {f: convert(read(os.path.join(W1, f)), f) for f in src if f.endswith(TEXT)}
    old = json.loads(read(STATE)) if os.path.exists(STATE) else {}
    new = {}
    for f in src:
        dst = os.path.join(W2, f)
        if f in text:
            write(dst, text[f])
            continue
        with open(os.path.join(W1, f), 'rb') as fh:
            new[f] = hashlib.sha256(fh.read()).hexdigest()
        if old.get(f) != new[f] or not os.path.exists(dst):
            os.makedirs(os.path.dirname(dst), exist_ok=True)
            shutil.copyfile(os.path.join(W1, f), dst)
    for f in set(listing(W2)) - set(src):
        os.remove(os.path.join(W2, f))
    write(STATE, json.dumps(new, indent=0, sort_keys=True) + '\n')
    m = re.search(r'<loc>%s/</loc><lastmod>([\d-]+)' % re.escape(SITE1), re.sub(r'>\s+<', '><', read(os.path.join(W1, 'sitemap.xml'))))
    write(os.path.join(W2, 'sitemap.xml'),
          '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9"><url><loc>%s/</loc>%s</url></urlset>\n'
          % (SITE2, '<lastmod>%s</lastmod>' % m.group(1) if m else ''))
    print('Xong: %d tệp, %d trang mẫu' % (len(src), len(pages)))


if __name__ == '__main__':
    main()
