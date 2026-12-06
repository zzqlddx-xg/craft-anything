"""One-off probe: which public CDN URL forms answer for this note image?"""
import urllib.error
import urllib.request

BASE = ('https://sns-web-i10.rednotecdn.com/202612062202/'
        '5c38adc3d08242f7515fa3ad1e8e957d/notes_pre_post/'
        '1040g3k0328eb6hjcmg505qjkdh5ku5014vmjcs0')
TOKEN = BASE.rsplit('/', 1)[-1]
UAS = {
    'mac-chrome': ('Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 '
                   '(KHTML, like Gecko) Chrome/122.0.0.0 Safari/537.36'),
    'iphone': ('Mozilla/5.0 (iPhone; CPU iPhone OS 17_0 like Mac OS X) AppleWebKit/605.1.15 '
               '(KHTML, like Gecko) Version/17.0 Mobile/15E148 Safari/604.1'),
    'none': '',
}
REFERERS = ['https://www.xiaohongshu.com/', 'https://www.rednote.com/', '']
URLS = [
    BASE,
    BASE + '!nd_dft_wlteh_webp_3',
    BASE + '?imageView2/2/w/2560/format/png',
    BASE + '!nd_dft_wlteh_webp_3?imageView2/2/w/2560/format/png',
    f'https://ci.xiaohongshu.com/{TOKEN}',
    f'https://sns-img-bd.xhscdn.com/{TOKEN}',
    f'https://sns-img-qc.xhscdn.com/{TOKEN}',
    f'https://sns-webpic-qc.xhscdn.com/{TOKEN}?imageView2/2/w/2560/format/png',
]


def probe(url, ua, referer):
    headers = {'Accept': 'image/avif,image/webp,image/png,*/*;q=0.8'}
    if ua:
        headers['User-Agent'] = ua
    if referer:
        headers['Referer'] = referer
    req = urllib.request.Request(url, headers=headers)
    try:
        with urllib.request.urlopen(req, timeout=30) as response:
            data = response.read(1024 * 1024)
            return f'{response.status} {response.headers.get("Content-Type")} {len(data)}B'
    except urllib.error.HTTPError as exc:
        return f'HTTP {exc.code}'
    except Exception as exc:
        return f'{type(exc).__name__}: {exc}'


for url in URLS:
    label = url.replace(BASE, '<BASE>')
    for ua_name, ua in UAS.items():
        for referer in REFERERS:
            print(f'{label} | ua={ua_name} | ref={referer or "-"} -> '
                  f'{probe(url, ua, referer)}', flush=True)
