import unittest
from pathlib import Path
from avito_feed_gen import build_avito_xml, load_catalog


class TestAvitoFeedGenerator(unittest.TestCase):
    def test_sample_csv_generation_and_archived_zero_stock(self):
        rows = load_catalog(Path(__file__).with_name('sample_catalog.csv'))
        root, stats = build_avito_xml(rows)
        self.assertEqual(root.attrib['formatVersion'], '3')
        self.assertEqual(stats['exported'], 3)
        self.assertEqual(stats['active'], 2)
        self.assertEqual(stats['archived'], 1)
        self.assertEqual(stats['errors'], [])
        ads = root.findall('Ad')
        self.assertEqual(ads[0].find('AdStatus').text, 'Free')
        self.assertEqual(len(ads[0].find('Images').findall('Image')), 2)
        self.assertEqual(ads[2].find('AdStatus').text, 'Archived')

    def test_duplicate_and_invalid_rows_caught(self):
        rows = [
            {'id': 'A1', 'title': 'Item', 'category': 'Cat', 'price': '100', 'stock': '5'},
            {'id': 'A1', 'title': 'Dup', 'category': 'Cat', 'price': '200', 'stock': '1'},
            {'id': 'A2', 'title': '', 'category': 'Cat', 'price': '100', 'stock': '1'},
            {'id': 'A3', 'title': 'BadPrice', 'category': 'Cat', 'price': '-5', 'stock': '1'},
        ]
        _, stats = build_avito_xml(rows)
        self.assertEqual(stats['exported'], 1)
        self.assertEqual(len(stats['errors']), 3)


if __name__ == '__main__':
    unittest.main()
