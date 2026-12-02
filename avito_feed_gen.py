"""Zero-dependency Avito Autoload v3 XML feed generator & validator from CSV/JSON catalog."""
from __future__ import annotations

import argparse
import csv
import json
import sys
import xml.etree.ElementTree as ET
from pathlib import Path
from urllib.parse import urlparse


def load_catalog(path: Path) -> list[dict]:
    ext = path.suffix.lower()
    if ext == '.json':
        data = json.loads(path.read_text(encoding='utf-8'))
        if not isinstance(data, list):
            raise ValueError('JSON catalog must be a list of product objects')
        return [dict(row) for row in data]
    with path.open('r', encoding='utf-8-sig', newline='') as f:
        return [dict(row) for row in csv.DictReader(f)]


def _valid_http_url(url: str) -> bool:
    p = urlparse(url.strip())
    return p.scheme in ('http', 'https') and bool(p.netloc)


def build_avito_xml(rows: list[dict], *, default_address: str = 'Москва', default_phone: str = '') -> tuple[ET.Element, dict]:
    root = ET.Element('Ads', {'formatVersion': '3', 'target': 'Avito.ru'})
    seen_ids: set[str] = set()
    stats = {'total': len(rows), 'exported': 0, 'active': 0, 'archived': 0, 'errors': []}

    for idx, row in enumerate(rows, 1):
        sku = str(row.get('id') or row.get('sku') or '').strip()
        title = str(row.get('title') or '').strip()
        category = str(row.get('category') or '').strip()
        desc = str(row.get('description') or '').strip()
        if not sku or not title or not category:
            stats['errors'].append(f'Row {idx}: missing required id/title/category')
            continue
        if sku in seen_ids:
            stats['errors'].append(f'Row {idx}: duplicate Id {sku}')
            continue
        seen_ids.add(sku)

        try:
            price = int(float(str(row.get('price', 0)).replace(' ', '').replace(',', '.')))
            stock = int(float(str(row.get('stock', 0)).replace(' ', '').replace(',', '.')))
            if price < 0 or stock < 0:
                raise ValueError('negative value')
        except ValueError:
            stats['errors'].append(f'Row {idx} ({sku}): invalid price or stock')
            continue

        ad = ET.SubElement(root, 'Ad')
        ET.SubElement(ad, 'Id').text = sku
        ET.SubElement(ad, 'AdStatus').text = 'Free' if stock > 0 else 'Archived'
        ET.SubElement(ad, 'Category').text = category
        ET.SubElement(ad, 'Title').text = title[:50]
        ET.SubElement(ad, 'Description').text = desc or f'{title}. Артикул: {sku}. В наличии: {stock} шт.'
        ET.SubElement(ad, 'Price').text = str(price)
        ET.SubElement(ad, 'Address').text = str(row.get('address') or default_address).strip()
        if row.get('condition'):
            ET.SubElement(ad, 'Condition').text = str(row['condition']).strip()
        phone = str(row.get('phone') or default_phone).strip()
        if phone:
            ET.SubElement(ad, 'ContactPhone').text = phone

        raw_imgs = row.get('images') or ''
        img_urls = raw_imgs if isinstance(raw_imgs, list) else [x.strip() for x in str(raw_imgs).split(';') if x.strip()]
        valid_imgs = [u for u in img_urls if _valid_http_url(u)]
        if valid_imgs:
            images_el = ET.SubElement(ad, 'Images')
            for u in valid_imgs[:10]:
                ET.SubElement(images_el, 'Image', {'url': u})

        stats['exported'] += 1
        stats['active' if stock > 0 else 'archived'] += 1

    ET.indent(root, space='  ')
    return root, stats


def main() -> int:
    ap = argparse.ArgumentParser(description='Generate validated Avito Autoload v3 XML feed')
    ap.add_argument('--input', required=True, type=Path, help='Input CSV or JSON catalog path')
    ap.add_argument('--output', required=True, type=Path, help='Output XML file path')
    ap.add_argument('--address', default='Москва', help='Default listing address')
    args = ap.parse_args()

    rows = load_catalog(args.input)
    root, stats = build_avito_xml(rows, default_address=args.address)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    ET.ElementTree(root).write(args.output, encoding='utf-8', xml_declaration=True)
    print(json.dumps(stats, ensure_ascii=False, indent=2))
    return 0


if __name__ == '__main__':
    sys.exit(main())
