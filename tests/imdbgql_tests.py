import sys
import unittest
from os.path import abspath, dirname, join
from unittest import mock

sys.path.insert(1, abspath(join(dirname(__file__), '..')))
sys.path.insert(1, abspath(join(dirname(__file__), '..', 'lib')))

import imdbgql.imdbgql as gql


def _name(groups):
    # an IMDb person as the GraphQL API gives it, with tv credits in groups as Actor or Director
    return {'data': {'name': {'id': 'nm0000001', 'nameText': {'text': 'A Person'}, 'tv': {'edges': [
        {'node': {'grouping': {'text': group}, 'credits': {
            'edges': [{'node': {'episodeCredits': {'total': 1}, 'title': {'id': 'tt0000001'}}}],
            'pageInfo': {'hasNextPage': True, 'endCursor': 'next'}}}} for group in groups]}}}}


class FilmographyTests(unittest.TestCase):

    def test_no_actor_credits(self):
        # a person with tv credits of no acting group, as only Director, has no page info to read
        for method, fetch in (('get_full_filmography', '_get_person_filmography'),
                              ('get_person_episodes', '_get_person_episodes')):
            with mock.patch.object(gql, fetch, return_value=_name(['Director'])):
                _, result, after = getattr(gql.IMDb(), method)('nm0000001')
            self.assertEqual(([], None), (result, after), method)

    def test_actor_credits(self):
        with mock.patch.object(gql, '_get_person_filmography', return_value=_name(['Director', 'Actor'])):
            _, result, after = gql.IMDb().get_full_filmography('nm0000001')
        self.assertEqual((1, 'next'), (len(result), after))

    def test_no_page_info(self):
        self.assertIsNone(gql.IMDb._get_after_cursor({}))
        self.assertIsNone(gql.IMDb._get_after_cursor(None))


if '__main__' == __name__:
    unittest.main()
