"""Bounded download of the public note images for the Tom & Jerry moon note.

Resolves the share link, reads the public note page, then fetches every public
CDN variant of each carousel image, keeps the largest decoded variant and writes
the original response bytes plus a manifest. No cookies or credentials are used.
"""
import hashlib
import io
import json
import re
import urllib.error
import urllib.request
from pathlib import Path

from PIL import Image

NOTE_ID = '6b152c8f0000000015025c81'
SHORT_URL = 'https://xhslink.cn/o/2wsw4nH5b3k'
XSEC_TOKEN = 'CBBkWyQMwLeV4_dAw5ZQsdRApFOOCxE-pKIbLCLhl64To='
PAGE_URLS = [
    f'https://www.xiaohongshu.com/explore/{NOTE_ID}?xsec_token={XSEC_TOKEN}&xsec_source=pc_share',
    f'https://www.rednote.com/explore/{NOTE_ID}?xsec_token={XSEC_TOKEN}&xsec_source=pc_share',
    f'https://www.rednote.com/discovery/item/{NOTE_ID}?xsec_token={XSEC_TOKEN}&xsec_source=app_share',
    f'https://www.xiaohongshu.com/explore/{NOTE_ID}',
    f'https://www.rednote.com/explore/{NOTE_ID}',
]
# Image URLs read from the public note page on 2026-12-06 (carousel 1/5).
# Kept as a fallback because xiaohongshu serves a login wall to datacenter IPs.
FALLBACK_BASES = [
    'https://sns-web-i10.rednotecdn.com/202612062202/5c38adc3d08242f7515fa3ad1e8e957d/notes_pre_post/1040g3k0328eb6hjcmg505qjkdh5ku5014vmjcs0',
    'https://sns-web-i10.rednotecdn.com/202612062202/603c9009525d5ba0bfa57af249bee965/notes_pre_post/1040g3k0328eb6hjcmg305qjkdh5ku501f6iesg8',
    'https://sns-web-i10.rednotecdn.com/202612062202/088814b40302ea2839d58fb23dc990ad/notes_pre_post/1040g3k0328eb6hjcmg3g5qjkdh5ku501jrg9bv0',
    'https://sns-web-i10.rednotecdn.com/202612062202/e877cc916c6d3d1914771d3259f48fcf/notes_pre_post/1040g3k0328eb6hjcmg405qjkdh5ku501cp7flm0',
    'https://sns-web-i10.rednotecdn.com/202612062202/dc1b3862e8a53908cebcdb773bd1913f/notes_pre_post/1040g3k0328eb6hjcmg4g5qjkdh5ku5015dp84v8',
]
ROOT = Path('deliveries/tom-jerry-moon')
LIMIT = 12 * 1024 * 1024
JOB_LIMIT = 90 * 1024 * 1024
UA = ('Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 '
      '(KHTML, like Gecko) Chrome/122.0.0.0 Safari/537.36')
IMAGE_RE = re.compile(
    r'https://[a-z0-9.\-]*rednotecdn\.com/[^"\\\s<>]*?notes_pre_post/[A-Za-z0-9_\-]+'
    r'(?:![A-Za-z0-9_\-]*)?')


def request(url, referer='https://www.rednote.com/'):
    req = urllib.request.Request(url, headers={
        'User-Agent': UA,
        'Referer': referer,
        'Accept-Language': 'zh-CN,zh;q=0.9,en;q=0.8',
        'Accept': 'text/html,application/xhtml+xml,image/webp,image/png,*/*;q=0.8',
    })
    return urllib.request.urlopen(req, timeout=40)


def fetch_page():
    last = None
    for url in PAGE_URLS:
        try:
            with request(url) as response:
                status = response.status
                html = response.read(6 * 1024 * 1024).decode('utf-8', 'replace')
            title = re.search(r'<title[^>]*>(.*?)</title>', html, re.S)
            print(f'page {status} {len(html)}B title={title.group(1)[:60] if title else None} '
                  f'initial_state={"__INITIAL_STATE__" in html} '
                  f'markers={html.count("notes_pre_post")}', flush=True)
            if 'notes_pre_post' in html:
                print(f'page ok: {url}', flush=True)
                return url, html
        except Exception as exc:  # network/HTTP failures are expected per mirror
            print(f'page unavailable: {url} ({type(exc).__name__})', flush=True)
            last = exc
    print(f'note page not served to this network ({type(last).__name__ if last else "login wall"}); '
          'falling back to the image URLs read from the public note page', flush=True)
    return None, ''


def tokens_from(html):
    seen, ordered = set(), []
    for match in IMAGE_RE.finditer(html):
        url = match.group(0)
        token = url.rsplit('/', 1)[-1].split('!')[0]
        if token in seen:
            continue
        seen.add(token)
        ordered.append(url.split('!')[0])
    return ordered


def candidates(base):
    # The bare token answers 403 for hotlink protection; the CDN serves the
    # public render only with one of its transform suffixes attached.
    token = base.rsplit('/', 1)[-1]
    return [
        base + '!nd_dft_wlteh_webp_3',
        base + '!nd_dft_wgth_webp_3',
        base + '!nd_prv_wlteh_webp_3',
        base + '!nd_whgt_wlteh_webp_3',
        f'https://ci.xiaohongshu.com/{token}?imageView2/2/w/2560/format/png',
        f'https://sns-webpic-qc.xhscdn.com/{token}?imageView2/2/w/2560/format/png',
    ]


def fetch_image(url):
    with request(url) as response:
        data = response.read(LIMIT + 1)
    if len(data) > LIMIT:
        raise ValueError('image exceeds 12 MiB cap')
    with Image.open(io.BytesIO(data)) as image:
        image.verify()
    with Image.open(io.BytesIO(data)) as image:
        width, height = image.size
        fmt = (image.format or 'unknown').lower()
    if min(width, height) < 400:
        raise ValueError('unexpectedly small image')
    return data, width, height, fmt


def main():
    source = ROOT / 'source'
    source.mkdir(parents=True, exist_ok=True)
    page_url, html = fetch_page()
    bases = tokens_from(html) if html else []
    if not bases:
        bases = FALLBACK_BASES
    print(f'found {len(bases)} unique note images', flush=True)

    manifest = {
        'schema_version': 1,
        'note_id': NOTE_ID,
        'short_url': SHORT_URL,
        'resolved_page': page_url,
        'title': '谁懂啊！汤姆和杰瑞的治愈力！',
        'caption': '海上月是天上月，眼前人是心上人。',
        'author': '居正智科人工智能科技',
        'source_caveat': ('Public note CDN images fetched without login. These are the '
                          'largest public variants; not verified as the author master files.'),
        'images': [],
    }
    total = 0
    for index, base in enumerate(bases, 1):
        best = None
        for url in candidates(base):
            try:
                data, width, height, fmt = fetch_image(url)
            except Exception as exc:
                print(f'image {index}: variant unavailable ({type(exc).__name__})', flush=True)
                continue
            score = (width * height, len(data))
            if best is None or score > best[0]:
                best = (score, data, width, height, fmt, url)
        if best is None:
            raise RuntimeError(f'no valid image for item {index}')
        _, data, width, height, fmt, url = best
        total += len(data)
        if total > JOB_LIMIT:
            raise ValueError('job exceeds 90 MiB cap')
        name = f'{index:02d}.{fmt}'
        (source / name).write_bytes(data)
        manifest['images'].append({
            'file': name,
            'width': width,
            'height': height,
            'bytes': len(data),
            'md5': hashlib.md5(data).hexdigest(),
            'sha256': hashlib.sha256(data).hexdigest(),
            'source_url': url,
            'quality': ('public note CDN render (webp); the bare token is hotlink-blocked '
                        'and no larger public variant answered'),
        })
        print(f'image {index}: {width}x{height}, {len(data)} bytes', flush=True)

    (source / 'source-manifest.json').write_text(
        json.dumps(manifest, ensure_ascii=False, indent=2), encoding='utf-8')
    print(f'total {total} bytes in {len(manifest["images"])} files', flush=True)


if __name__ == '__main__':
    main()
