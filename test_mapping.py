import unittest
from unittest.mock import patch

from fastapi.testclient import TestClient

from main import app


class MappingTest(unittest.TestCase):
    def setUp(self):
        self.client = TestClient(app)
        database = patch('main.connect_db')
        collection = database.start().return_value
        self.addCleanup(database.stop)
        self.licenses = [
            {'licenseId': 'MIT', 'synonyms': ['MIT License', 'MIT License or MIT']},
            {'licenseId': 'Apache-2.0', 'synonyms': ['Apache 2.0']},
            {'licenseId': 'GPL-2.0-only', 'synonyms': ['GNU General Public License, version 2']},
        ]

        def find_one(query, projection):
            value = query['$or'][0]['licenseId']
            for item in self.licenses:
                if value == item['licenseId'] or value in item['synonyms']:
                    return {'licenseId': item['licenseId']}

        def find(query, projection):
            names = query['$or'][0]['licenseId']['$in']
            self.assertEqual(query['$or'][1]['synonyms']['$in'], names)
            return [dict(item) for item in self.licenses
                    if item['licenseId'] in names or set(names).intersection(item['synonyms'])]

        collection.find_one.side_effect = find_one
        collection.find.side_effect = find

    def resolve(self, text):
        response = self.client.post('/map', params={'q': text})
        self.assertEqual(response.status_code, 200)
        return response.json()

    def test_single_license_and_exact_alias_keep_their_shape(self):
        for text in ('MIT', 'MIT License', 'MIT License or MIT'):
            self.assertEqual(self.resolve(text), {'licenseId': 'MIT'})

    def test_preserves_order_and_explicit_operators(self):
        result = self.resolve('MIT License OR Apache 2.0 AND GNU General Public License, version 2')
        self.assertEqual(result, {
            'licenses': [{'licenseId': 'MIT'}, {'licenseId': 'Apache-2.0'},
                         {'licenseId': 'GPL-2.0-only'}],
            'operators': ['OR', 'AND'],
        })

    def test_lists_do_not_imply_a_logical_operator(self):
        for separator in (',', ';', '|'):
            self.assertEqual(self.resolve('Apache-2.0' + separator + ' MIT'), {
                'licenses': [{'licenseId': 'Apache-2.0'}, {'licenseId': 'MIT'}],
                'operators': [separator],
            })

    def test_repeated_licenses_keep_their_positions(self):
        result = self.resolve('MIT or Apache-2.0 or MIT License')
        self.assertEqual([item['licenseId'] for item in result['licenses']],
                         ['MIT', 'Apache-2.0', 'MIT'])
        self.assertEqual(result['operators'], ['OR', 'OR'])

    def test_never_returns_a_partial_match(self):
        for text in ('MIT OR unknown', 'MIT;;Apache-2.0', 'MIT OR ', 'unknown'):
            self.assertIsNone(self.resolve(text))


if __name__ == '__main__':
    unittest.main()
