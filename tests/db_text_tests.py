import unittest

import test_lib as test  # must be before import sickgear

from sickgear import db


class DbTextTest(unittest.TestCase):
    """a name read from disk that is not UTF-8 is made text sqlite takes"""

    def test_latin1_name(self):
        # a Latin-1 ü read from a Linux file name with the default surrogateescape
        name = b'F\xfcr Elise.mkv'.decode('utf-8', 'surrogateescape')
        self.assertEqual('\udcfc', name[1])
        self.assertEqual('Für Elise.mkv', db.db_text(name))

    def test_utf8_bytes_escaped(self):
        name = 'Für Elise.mkv'.encode('utf-8').decode('ascii', 'surrogateescape')
        self.assertEqual('Für Elise.mkv', db.db_text(name))

    def test_lone_surrogate(self):
        self.assertEqual('a?b', db.db_text('a\ud800b'))

    def test_others_unchanged(self):
        for cur_value in ('Für Elise', 3, None, b'x', 1.5):
            self.assertEqual(cur_value, db.db_text(cur_value))

    def test_args(self):
        name = b'F\xfcr'.decode('utf-8', 'surrogateescape')
        self.assertEqual(['Für', 1], db.db_args([name, 1]))
        self.assertEqual(('Für', 1), db.db_args((name, 1)))
        self.assertEqual({'n': 'Für'}, db.db_args({'n': name}))
        self.assertIsNone(db.db_args(None))


class DbQueryTest(test.SickbeardTestDBCase):
    """a query with such a name runs, alone and in a batch, where it raised UnicodeEncodeError"""

    def test_select_and_mass_action(self):
        name = b'Show.S01E09.F\xfcr.mkv'.decode('utf-8', 'surrogateescape')
        with db.DBConnection() as sg_db:
            self.assertEqual([], sg_db.select('SELECT * FROM history WHERE resource LIKE ?', [name]))
            sg_db.mass_action([['SELECT * FROM history WHERE resource LIKE ?', [name]],
                               ('SELECT * FROM history WHERE resource LIKE ?', (name,))])


if '__main__' == __name__:
    unittest.main()
