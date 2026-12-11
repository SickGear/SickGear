import shutil
import subprocess
import sys
import tempfile
import unittest
from os.path import abspath, dirname, join
from unittest import mock

sys.path.insert(1, abspath(join(dirname(__file__), '..')))
sys.path.insert(1, abspath(join(dirname(__file__), '..', 'lib')))

import sg_helpers
import sickgear
from sickgear import logger
from sickgear.version_checker import GitUpdateManager, log_output, remote_web_url


class LogOutputTests(unittest.TestCase):
    """ the output of a git command is one line in the log file, the log page splits it into its lines again """

    def test_one_line(self):
        self.assertEqual('7d0d5a0', log_output('7d0d5a0\n'))

    def test_lines_joined(self):
        self.assertEqual(f'a\tx{logger.JOINED_LINES}b', log_output('a\tx\n\nb\n'))
        self.assertEqual(' \\n ', logger.JOINED_LINES)

    def test_all_output_kept(self):
        heads = ''.join(f'{_n:040x}\trefs/heads/feature/Branch{_n}\n' for _n in range(32))
        result = log_output(heads)
        self.assertNotIn('\n', result)
        self.assertEqual(heads.splitlines(), result.split(logger.JOINED_LINES))

    def test_no_output(self):
        self.assertEqual('', log_output(None))
        self.assertEqual('', log_output(''))


class RemoteWebUrlTests(unittest.TestCase):
    """ the newer version link goes to the site of the git remote in use, a GitLab path has the /- part """

    def test_gitlab_ssh(self):
        self.assertEqual('https://gitlab.com/SickGear/SickGear/-',
                         remote_web_url('git@gitlab.com:SickGear/SickGear.git'))

    def test_github_https(self):
        self.assertEqual('https://github.com/SickGear/SickGear',
                         remote_web_url('https://github.com/SickGear/SickGear.git\n'))

    def test_ssh_url_with_user_and_port(self):
        self.assertEqual('https://gitlab.com/a/b/-', remote_web_url('ssh://git@gitlab.com:22/a/b.git'))

    def test_unknown_gives_github(self):
        for cur_url in (None, '', 'D:/local/repo'):
            self.assertEqual('https://github.com/SickGear/SickGear', remote_web_url(cur_url))


class RewrittenBranchTests(unittest.TestCase):
    """ a force push that rebuilt the remote branch with the same code leaves the local branch ahead and behind, the
    update resets to the remote branch when the local code is in it, a local change still stops the update """

    def git(self, cwd, *args):
        return subprocess.run(['git', '-c', 'user.name=t', '-c', 'user.email=t@t'] + list(args), cwd=cwd, check=True,
                              capture_output=True, text=True).stdout.strip()

    def setUp(self):
        self.tmp = tempfile.mkdtemp()
        self.remote, self.local = join(self.tmp, 'remote'), join(self.tmp, 'local')
        self.git(self.tmp, 'init', '-q', '-b', 'dev', self.remote)
        for cur_n in ('1', '2'):
            with open(join(self.remote, 'f.txt'), 'w') as fh:
                fh.write(cur_n)
            self.git(self.remote, 'add', 'f.txt')
            self.git(self.remote, 'commit', '-q', '-m', cur_n)
        self.git(self.tmp, 'clone', '-q', '-b', 'dev', self.remote, self.local)
        # rebuild the last remote commit with the same tree and another parent line, as a force push does
        first = self.git(self.remote, 'rev-list', '--max-parents=0', 'HEAD')
        twin = self.git(self.remote, 'commit-tree', f'{first}^{{tree}}', '-m', '1 again')
        self.git(self.remote, 'reset', '-q', '--hard',
                 self.git(self.remote, 'commit-tree', 'HEAD^{tree}', '-p', twin, '-m', '2 again'))
        self.patches = [mock.patch.object(sg_helpers, 'PROG_DIR', self.local),
                        mock.patch.multiple(sickgear, PROG_DIR=self.local, GIT_REMOTE='origin')]
        [cur_p.start() for cur_p in self.patches]
        self.gum = object.__new__(GitUpdateManager)
        self.gum.__dict__.update(unsafe=False, _git_path='git', branch='dev', _cur_pr_number=None, _rewritten=False,
                                 _remote_moved=False,
                                 _cur_commit_hash=self.git(self.local, 'rev-parse', 'HEAD'), _newest_commit_hash=None,
                                 _old_commit_hash=None, _old_branch=None, _num_commits_behind=0, _num_commits_ahead=0)

    def tearDown(self):
        [cur_p.stop() for cur_p in self.patches]
        shutil.rmtree(self.tmp, ignore_errors=True)

    def test_same_code_updates(self):
        self.gum._check_github_for_update()
        self.assertEqual((2, 0), (self.gum._num_commits_behind, self.gum._num_commits_ahead))
        with mock.patch('sickgear.version_checker.notifiers'), \
                mock.patch.object(GitUpdateManager, '_is_python_supported', return_value=True):
            self.assertTrue(self.gum.update())
        self.assertEqual(self.git(self.remote, 'rev-parse', 'HEAD'), self.git(self.local, 'rev-parse', 'HEAD'))

    def update_resets(self):
        self.gum._check_github_for_update()
        self.assertEqual(0, self.gum._num_commits_ahead)
        with mock.patch('sickgear.version_checker.notifiers'), \
                mock.patch.object(GitUpdateManager, '_is_python_supported', return_value=True):
            self.assertTrue(self.gum.update())
        self.assertEqual(self.git(self.remote, 'rev-parse', 'HEAD'), self.git(self.local, 'rev-parse', 'HEAD'))
        self.assertEqual('', self.git(self.local, 'status', '--porcelain', '--untracked-files=no'))

    def refold(self, text):
        # the remote branch rebuilt with other code in its last commit, as a fold or a reword with a change
        with open(join(self.remote, 'g.txt'), 'w') as fh:
            fh.write(text)
        self.git(self.remote, 'add', 'g.txt')
        self.git(self.remote, 'commit', '-q', '--amend', '-m', 'folded ' + text)

    def test_folded_code_updates(self):
        self.refold('a')
        self.update_resets()

    def test_folded_again_after_a_merge_updates(self):
        # an update that merged a rebuilt branch, as before this check, then the branch rebuilt again
        self.refold('a')
        self.git(self.local, 'pull', '-q', '--no-rebase', '--no-edit', '--allow-unrelated-histories', '-X', 'theirs',
                 'origin', 'dev')
        self.refold('b')
        self.update_resets()

    def update(self):
        with mock.patch('sickgear.version_checker.notifiers'), \
                mock.patch.object(GitUpdateManager, '_is_python_supported', return_value=True):
            return self.gum.update()

    def read(self, name):
        with open(join(self.local, name)) as fh:
            return fh.read()

    def test_edit_of_changed_file_goes_on_stash(self):
        # the rebuilt branch changes the file edited here, the edit is saved on the stash, the update goes on
        with open(join(self.remote, 'f.txt'), 'w') as fh:
            fh.write('remote')
        self.git(self.remote, 'commit', '-q', '-am', 'rebuilt')
        self.git(self.remote, 'reset', '-q', '--soft', 'HEAD~2')
        self.git(self.remote, 'commit', '-q', '-m', 'folded')
        with open(join(self.local, 'f.txt'), 'w') as fh:
            fh.write('local')
        self.gum._check_github_for_update()
        self.assertTrue(self.gum._rewritten)
        self.assertTrue(self.update())
        self.assertEqual(self.git(self.remote, 'rev-parse', 'HEAD'), self.git(self.local, 'rev-parse', 'HEAD'))
        self.assertEqual('remote', self.read('f.txt'))
        self.assertIn('SickGear local edits before an update', self.git(self.local, 'stash', 'list'))
        self.assertEqual('local', self.git(self.local, 'show', 'stash@{0}:f.txt'))

    def test_edit_of_unchanged_file_stays(self):
        # the rebuilt branch does not change the file edited here, the edit stays where it is, nothing on the stash
        self.refold('a')
        with open(join(self.local, 'f.txt'), 'w') as fh:
            fh.write('local')
        self.gum._check_github_for_update()
        self.assertTrue(self.update())
        self.assertEqual('local', self.read('f.txt'))
        self.assertEqual('', self.git(self.local, 'stash', 'list'))

    def test_edit_goes_on_stash_before_branch_change(self):
        self.git(self.remote, 'branch', 'other')
        with open(join(self.local, 'f.txt'), 'w') as fh:
            fh.write('local')
        self.gum.branch = 'other'
        self.assertTrue(self.update())
        self.assertEqual('other', self.git(self.local, 'rev-parse', '--abbrev-ref', 'HEAD'))
        self.assertEqual('local', self.git(self.local, 'show', 'stash@{0}:f.txt'))

    def test_local_change_stops_update(self):
        with open(join(self.local, 'f.txt'), 'w') as fh:
            fh.write('local')
        self.git(self.local, 'commit', '-q', '-am', 'local')
        self.gum._check_github_for_update()
        self.assertEqual(3, self.gum._num_commits_ahead)

    def test_local_change_on_folded_branch_stops_update(self):
        self.refold('a')
        with open(join(self.local, 'f.txt'), 'w') as fh:
            fh.write('local')
        self.git(self.local, 'commit', '-q', '-am', 'local')
        self.gum._check_github_for_update()
        self.assertFalse(self.gum._rewritten)
        self.assertEqual(3, self.gum._num_commits_ahead)


class UpstreamRemoteTests(unittest.TestCase):
    """ a branch that tracks a remote other than the git remote setting is checked and updated from its own remote """

    git = RewrittenBranchTests.git
    tearDown = RewrittenBranchTests.tearDown
    update = RewrittenBranchTests.update

    def setUp(self):
        self.tmp = tempfile.mkdtemp()
        self.remote, self.local, other = join(self.tmp, 'remote'), join(self.tmp, 'local'), join(self.tmp, 'other')
        for cur_repo in (self.remote, other):
            self.git(self.tmp, 'init', '-q', '-b', 'dev', cur_repo)
            self.git(cur_repo, 'commit', '-q', '--allow-empty', '-m', '1')
        self.git(self.tmp, 'clone', '-q', '-b', 'dev', self.remote, self.local)
        # the git remote setting names a remote that does not have the branch the local one tracks
        self.git(self.local, 'remote', 'add', 'other', other)
        self.git(self.remote, 'branch', '-q', '-m', 'test/run')
        self.git(self.local, 'fetch', '-q', 'origin')
        self.git(self.local, 'branch', '-q', '-m', 'test/run')
        self.git(self.local, 'branch', '-q', '-u', 'origin/test/run')
        # a push to the branch remote that the git remote setting does not fetch
        self.git(self.remote, 'commit', '-q', '--allow-empty', '-m', '2')
        self.patches = [mock.patch.object(sg_helpers, 'PROG_DIR', self.local),
                        mock.patch.multiple(sickgear, PROG_DIR=self.local, GIT_REMOTE='other')]
        [cur_p.start() for cur_p in self.patches]
        self.gum = object.__new__(GitUpdateManager)
        self.gum.__dict__.update(unsafe=False, _git_path='git', branch='test/run', _cur_pr_number=None,
                                 _rewritten=False, _remote_moved=False,
                                 _cur_commit_hash=self.git(self.local, 'rev-parse', 'HEAD'),
                                 _newest_commit_hash=None, _old_commit_hash=None, _old_branch=None,
                                 _num_commits_behind=0, _num_commits_ahead=0)

    def test_update_from_upstream_remote(self):
        self.gum._check_github_for_update()
        self.assertEqual((1, 0), (self.gum._num_commits_behind, self.gum._num_commits_ahead))
        self.assertFalse(self.gum._rewritten)
        self.assertTrue(self.update())
        self.assertEqual(self.git(self.remote, 'rev-parse', 'HEAD'), self.git(self.local, 'rev-parse', 'HEAD'))


class RemoteChangeTests(unittest.TestCase):
    """ after a change of the git remote setting, a checkout of the branch in use resets to the branch of the new remote,
    the old remote has a commit the new one does not have, and the new one a commit the old one does not have """

    git = RewrittenBranchTests.git
    tearDown = RewrittenBranchTests.tearDown
    update = RewrittenBranchTests.update

    def add(self, repo, name, text):
        with open(join(repo, name), 'w') as fh:
            fh.write(text)
        self.git(repo, 'add', name)
        self.git(repo, 'commit', '-q', '-m', text)

    def setUp(self):
        self.tmp = tempfile.mkdtemp()
        old, self.new, self.local = join(self.tmp, 'old'), join(self.tmp, 'new'), join(self.tmp, 'local')
        work = join(self.tmp, 'work')
        self.git(self.tmp, 'init', '-q', '-b', 'test/run', old)
        self.git(old, 'commit', '-q', '--allow-empty', '-m', '1')
        self.git(self.tmp, 'clone', '-q', '--bare', old, self.new)
        self.add(old, 'o.txt', 'old only')
        self.git(self.tmp, 'clone', '-q', '-b', 'test/run', old, self.local)
        self.git(self.tmp, 'clone', '-q', '-b', 'test/run', self.new, work)
        self.add(work, 'n.txt', 'new only')
        self.git(work, 'push', '-q', 'origin', 'test/run')
        self.git(self.local, 'remote', 'add', 'new', self.new)
        self.patches = [mock.patch.object(sg_helpers, 'PROG_DIR', self.local),
                        mock.patch.multiple(sickgear, PROG_DIR=self.local, GIT_REMOTE='new')]
        [cur_p.start() for cur_p in self.patches]
        self.gum = object.__new__(GitUpdateManager)
        self.gum.__dict__.update(unsafe=False, _git_path='git', branch='test/run', _cur_pr_number=None,
                                 _rewritten=False, _remote_moved=False,
                                 _cur_commit_hash=self.git(self.local, 'rev-parse', 'HEAD'), _newest_commit_hash=None,
                                 _old_commit_hash=None, _old_branch=None, _num_commits_behind=0, _num_commits_ahead=0)

    def test_checkout_resets_to_new_remote(self):
        self.assertTrue(self.gum.move_to_git_remote('test/run'))
        self.assertEqual('new/test/run', self.git(self.local, 'rev-parse', '--abbrev-ref', '@{upstream}'))
        self.assertTrue(self.gum.need_update())
        self.assertTrue(self.gum._rewritten)
        self.assertTrue(self.update())
        self.assertEqual(self.git(self.new, 'rev-parse', 'test/run'), self.git(self.local, 'rev-parse', 'HEAD'))
        self.assertFalse(self.gum._remote_moved)

    def test_own_commit_stops_reset(self):
        self.add(self.local, 'f.txt', 'local')
        self.assertTrue(self.gum.move_to_git_remote('test/run'))
        self.gum._check_github_for_update()
        self.assertFalse(self.gum._rewritten)
        self.assertEqual(2, self.gum._num_commits_ahead)

    def test_other_branch_or_same_remote_no_move(self):
        self.assertFalse(self.gum.move_to_git_remote('dev'))
        with mock.patch.object(sickgear, 'GIT_REMOTE', 'origin'):
            self.assertFalse(self.gum.move_to_git_remote('test/run'))
        self.assertEqual('origin/test/run', self.git(self.local, 'rev-parse', '--abbrev-ref', '@{upstream}'))


if '__main__' == __name__:
    unittest.main()
