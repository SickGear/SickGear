import ast
import os
import shutil
import tempfile
import textwrap
import unittest


def load_restore():
    # the restore of the start script, read from its source, as the script is not a module to import
    path = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'sickgear.py')
    with open(path, encoding='utf-8') as fh:
        src = fh.read()
    fn = next(cur_node for cur_node in ast.walk(ast.parse(src))
              if isinstance(cur_node, ast.FunctionDef) and 'restore' == cur_node.name)
    ns = {'os': os, 'shutil': shutil}
    exec(textwrap.dedent(ast.get_source_segment(src, fn)).replace('@staticmethod\n', ''), ns)
    return ns['restore']


class RestoreTest(unittest.TestCase):

    def setUp(self):
        self.data_dir = tempfile.mkdtemp()
        self.restore_dir = os.path.join(self.data_dir, 'restore')
        os.mkdir(self.restore_dir)

    def tearDown(self):
        shutil.rmtree(self.data_dir, ignore_errors=True)

    def write(self, name, text, folder=None):
        with open(os.path.join(folder or self.data_dir, name), 'w') as fh:
            fh.write(text)

    def read(self, name):
        with open(os.path.join(self.data_dir, name)) as fh:
            return fh.read()

    def test_bak_of_an_earlier_restore_and_a_new_file(self):
        self.write('snatch.db', 'in use')
        self.write('snatch.db.bak', 'earlier restore')
        self.write('snatch.db', 'restored', self.restore_dir)
        self.write('new.db', 'new', self.restore_dir)
        self.assertTrue(load_restore()(self.restore_dir, self.data_dir))
        self.assertEqual(('restored', 'in use', 'new'),
                         (self.read('snatch.db'), self.read('snatch.db.bak'), self.read('new.db')))
        self.assertFalse(os.path.exists(self.restore_dir))
        self.assertFalse(os.path.exists(os.path.join(self.data_dir, 'new.db.bak')))


if '__main__' == __name__:
    unittest.main()
