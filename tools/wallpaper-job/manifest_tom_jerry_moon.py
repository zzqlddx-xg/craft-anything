"""Build the delivery manifests and the 10-image contact sheet."""
import hashlib
import json
from pathlib import Path

import cv2
import numpy as np

ROOT = Path('deliveries/tom-jerry-moon')
NATIVE = ROOT / 'native'
FINAL = ROOT / 'images-4k'

MAP = {
    '01': ('02', '窗前眺望海上月（同款构图）'),
    '02': ('01', '晨光厨房里打招呼'),
    '03': ('03', '海边骑行去旅行'),
    '04': ('04', '客厅灯下玩积木'),
    '05': ('05', '山顶云海牵手'),
    '06': ('02', '月下小舟提灯'),
    '07': ('02', '星空草地野餐'),
    '08': ('02', '屋顶天台看月亮'),
    '09': ('04', '雨夜窗边共披毯'),
    '10': ('05', '海边灯塔提灯'),
}
NAMES = {
    '01': '窗前望月', '02': '厨房晨光', '03': '海边骑行', '04': '客厅积木', '05': '山顶牵手',
    '06': '月下小舟', '07': '星空野餐', '08': '屋顶看月', '09': '雨夜窗边', '10': '灯塔守夜',
}


def md5(path):
    digest = hashlib.md5()
    with open(path, 'rb') as handle:
        for chunk in iter(lambda: handle.read(1 << 20), b''):
            digest.update(chunk)
    return digest.hexdigest()


def main():
    records = []
    for key in sorted(MAP):
        final = FINAL / f'{key}.jpg'
        native = NATIVE / f'{key}.png'
        if not final.exists():
            continue
        image = cv2.imread(str(final))
        with open(final, 'rb') as handle:
            handle.seek(0, 2)
            size = handle.tell()
        records.append({
            'file': f'{key}-{NAMES[key]}.jpg',
            'local_path': str(final),
            'reference': f'source/{MAP[key][0]}.webp',
            'scene': MAP[key][1],
            'width': int(image.shape[1]),
            'height': int(image.shape[0]),
            'bytes': size,
            'md5': md5(final),
            'native': f'{cv2.imread(str(native)).shape[1]}x{cv2.imread(str(native)).shape[0]}',
            'upscale': 'EDSR x4 tiled super-resolution, resampled to 2160 px wide, 4:4:4 JPEG q95',
        })
    (ROOT / 'output-manifest.json').write_text(json.dumps({
        'schema_version': 1,
        'note_id': '6b152c8f0000000015025c81',
        'count': len(records),
        'images': records,
    }, ensure_ascii=False, indent=2), encoding='utf-8')
    print(f'{len(records)} outputs recorded')

    tiles = []
    for record in records:
        img = cv2.imread(record['local_path'])
        tiles.append(cv2.resize(img, (360, 777), interpolation=cv2.INTER_AREA))
    if tiles:
        while len(tiles) % 5:
            tiles.append(np.full((777, 360, 3), 255, np.uint8))
        rows = [np.hstack(tiles[i:i + 5]) for i in range(0, len(tiles), 5)]
        sheet = np.vstack(rows)
        cv2.imwrite(str(ROOT / '00-复刻总预览.jpg'), sheet,
                    [cv2.IMWRITE_JPEG_QUALITY, 92])
        print(sheet.shape)


if __name__ == '__main__':
    main()
