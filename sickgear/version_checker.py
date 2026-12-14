#
# This file is part of SickGear.
#
# SickGear is free software: you can redistribute it and/or modify
# it under the terms of the GNU General Public License as published by
# the Free Software Foundation, either version 3 of the License, or
# (at your option) any later version.
#
# SickGear is distributed in the hope that it will be useful,
# but WITHOUT ANY WARRANTY; without even the implied warranty of
# MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.  See the
# GNU General Public License for more details.
#
# You should have received a copy of the GNU General Public License
# along with SickGear.  If not, see <http://www.gnu.org/licenses/>.

import io
import os
import platform
import re
import shutil
import stat
import sys
import tarfile
import time
import traceback

# noinspection PyUnresolvedReferences
from six.moves import urllib
from six import string_types

import sickgear
from . import gh_api as github
from exceptions_helper import ex
from . import logger, notifiers, ui
from .scheduler import (Scheduler, Job)
from .piper import check_pip_outdated
from sg_helpers import cmdline_runner, get_url, tar_check_sanity

# noinspection PyUnreachableCode
if False:
    from typing import AnyStr, Optional, Tuple


def log_output(output):
    # type: (Optional[AnyStr]) -> AnyStr
    """
    the output of a command as one log line, a list of all remote branches had a log line for each branch, which hid the
    lines before a restart on the log page, the log page shows the joined lines as lines again

    :param output: output of a command
    :return: the output lines joined by logger.JOINED_LINES
    """
    return logger.JOINED_LINES.join(_l.rstrip() for _l in (output or '').splitlines() if _l.strip())


def remote_web_url(remote_url):
    # type: (Optional[AnyStr]) -> AnyStr
    """
    :param remote_url: url of a git remote, e.g. git@gitlab.com:SickGear/SickGear.git
    :return: web page of the repo, a GitLab page ends with /- for the commit and compare pages that follow
    """
    found = re.search(r'^(?:\w+://)?(?:[^@/]+@)?([\w.-]+\.\w+)(?::\d+)?[:/](\S+?)(?:\.git)?/?$',
                      (remote_url or '').strip())
    if not found:
        return 'https://github.com/SickGear/SickGear'
    # shortcut: /- for gitlab hosts only, other self hosted sites take their GitHub style path
    return f'https://{found.group(1)}/{found.group(2)}' + ('', '/-')['gitlab' in found.group(1)]


class PackagesUpdater(Job):

    def __init__(self):
        super(PackagesUpdater, self).__init__(self.job_run, kwargs={})

        self.install_type = 'Python package updates'

    def job_run(self, force=False):
        if not sickgear.EXT_UPDATES \
                and self.check_for_new_version(force) \
                and sickgear.UPDATE_PACKAGES_AUTO:
            msg = f'Automatic {self.install_type} enabled, restarting to update...'
            logger.log(msg)
            ui.notifications.message(msg)
            time.sleep(3)
            sickgear.restart(soft=False)

    def check_for_new_version(self, force=False):
        """
        Checks for available Python package installs/updates
        :param force: ignore the UPDATE_PACKAGES_NOTIFY setting
        :type force: bool
        :returns: True when package install/updates are available
        :rtype: bool
        """
        response = Scheduler.blocking_jobs()
        if response:
            logger.log(f'Update skipped because {response}', logger.DEBUG)
            return False

        if force and not sickgear.UPDATE_PACKAGES_MENU:
            logger.log(f'Checking not enabled from menu action for {self.install_type}')
            return False

        if not sickgear.UPDATE_PACKAGES_NOTIFY and not sickgear.UPDATE_PACKAGES_AUTO and not force:
            logger.log(f'Checking not enabled for {self.install_type}')
            return False

        logger.log(f'Checking for {self.install_type}{("", " (from menu)")[force]}')
        sickgear.UPDATES_TODO = check_pip_outdated(force)
        if not sickgear.UPDATES_TODO:
            msg = f'No {self.install_type} needed'
            logger.log(msg)

            if force:
                ui.notifications.message(msg)
            return False

        logger.log(f'Update(s) for {self.install_type} found {list(sickgear.UPDATES_TODO)}')

        # save updates_todo to config to be loaded after restart
        sickgear.save_config()

        if not sickgear.UPDATE_PACKAGES_AUTO:
            msg = '%s available &mdash; <a href="%s">Update Now</a>' % (
                    self.install_type, '%s/home/restart/?update_pkg=1&pid=%s' % (sickgear.WEB_ROOT, sickgear.PID))
            if None is sickgear.NEWEST_VERSION_STRING:
                sickgear.NEWEST_VERSION_STRING = ''
            if msg not in sickgear.NEWEST_VERSION_STRING:
                if sickgear.NEWEST_VERSION_STRING:
                    sickgear.NEWEST_VERSION_STRING += '<br>Also, '
                sickgear.NEWEST_VERSION_STRING += msg

        return True


class SoftwareUpdater(Job):
    """
    Version check class meant to run as a thread object with the sg scheduler.
    """

    def __init__(self):
        super(SoftwareUpdater, self).__init__(self.job_run, kwargs={})

        self._min_python = (100, 0)  # set default to absurdly high to prevent update
        self.install_type = self.find_install_type()

        if 'git' == self.install_type:
            self.updater = GitUpdateManager()
        elif 'source' == self.install_type:
            self.updater = SourceUpdateManager()
        else:
            self.updater = None

    @property
    def is_updatable(self):
        # type: (...) -> bool
        """
        test if the used Python version is greater or equal the required version and therefore, is update capable
        """
        self.get_python_requirement()
        return sys.version_info[:3] >= self.required_python

    @property
    def required_python(self):
        # type: (...) -> Tuple[int, int]
        """
        the required Python version that is update capable

        value is cached after first calling get_python_requirement()
        """
        return self._min_python

    def get_python_requirement(self):
        """
        get the required Python version from remote source
        """
        branch = self.get_branch()
        branch = ('dev', branch)[branch in ('main', 'dev')]
        data = get_url(rf'https://github.com/SickGear/SickGear/raw/{branch}/sickgear/py_requirement.data',
                       failure_monitor=False)
        try:
            self._min_python = (100, 0)  # set default to absurdly high to prevent update
            if isinstance(data, string_types):
                self._min_python = tuple(int(_v) for _v in data.splitlines()[0].split('.'))
        except (BaseException, Exception):
            pass

    def job_run(self, force=False):
        # set current branch version
        sickgear.BRANCH = self.get_branch()

        if not sickgear.EXT_UPDATES \
                and self.check_for_new_version(force) \
                and sickgear.UPDATE_AUTO \
                and sickgear.update_software_scheduler.action.update():
            msg = 'Automatic software updates enabled, restarting with updated...'
            logger.log(msg)
            ui.notifications.message(msg)
            time.sleep(3)
            sickgear.restart(soft=False)

    @staticmethod
    def find_install_type():
        """
        Determines how this copy of sg was installed.

        returns: type of installation. Possible values are:
            'git': running from source using git
            'source': running from source without git
        """
        return ('source', 'git')[os.path.isdir(os.path.join(sickgear.PROG_DIR, '.git'))]

    def check_for_new_version(self, force=False):
        """
        Checks for a new software release
        :param force: ignore the UPDATE_NOTIFY setting
        :type force: bool
        :returns: True when a new software version is available
        :rtype: bool
        """

        if not sickgear.UPDATE_NOTIFY and not sickgear.UPDATE_AUTO and not force:
            logger.log('Checking not enabled for software updates')
            return False

        if not self.is_updatable:
            self._log_cannot_update()
            return False

        # a check from the menu is at Info, a scheduled check has its result line
        (logger.debug, logger.log)[bool(force)](
            f'Checking for "{self.install_type}" software update{("", " (from menu)")[force]}')
        if not self.updater.need_update():
            sickgear.NEWEST_VERSION_STRING = None
            msg = f'No "{self.install_type}" software update needed'
            logger.log(msg)

            if force:
                ui.notifications.message(msg)
            return False

        if not sickgear.UPDATE_AUTO:
            self.updater.set_newest_text()

        return True

    def _log_cannot_update(self):
        if self._min_python >= (100, 0):
            logger.warning('Cannot update SickGear because minimum required Python version is not available')
        else:
            logger.error('Currently used Python version %s does not meet the minimum required %s' %
                         ('.'.join(['%s' % _v for _v in sys.version_info[:3]]),
                          '.'.join(['%s' % _v for _v in self.required_python])))

    def update(self):
        # update branch with current config branch value
        self.updater.branch = sickgear.BRANCH

        response = Scheduler.blocking_jobs()
        if response:
            logger.log(f'Update skipped because {response}', logger.DEBUG)
            return False

        if not self.is_updatable:
            self._log_cannot_update()
            return False

        # check for updates
        if self.updater.need_update():
            return self.updater.update()

    def fetch(self, pull_request):
        return self.updater.fetch(pull_request)

    def list_remote_branches(self):
        return self.updater.list_remote_branches()

    def move_to_git_remote(self, branch):
        return 'git' == self.install_type and self.updater.move_to_git_remote(branch)

    def list_remote_pulls(self):
        return self.updater.list_remote_pulls()

    def get_branch(self):
        return self.updater.branch


class UpdateManager(object):
    @staticmethod
    def get_github_repo_user():
        return 'SickGear'

    @staticmethod
    def get_github_repo():
        return 'SickGear'

    @staticmethod
    def get_update_url():
        return f'{sickgear.WEB_ROOT}/home/update/?pid={sickgear.PID}'

    @staticmethod
    def hand_over_snatch_cache():
        # the files are now of the version to run next; when it has no snatch.db, its provider_cache gets the kept
        # releases while this code still runs, and snatch.db keeps them for a return
        if not os.path.isfile(os.path.join(sickgear.PROG_DIR, 'sickgear', 'databases', 'snatch_db.py')):
            try:
                from .tvcache import export_provider_cache
                export_provider_cache()
            except (BaseException, Exception) as e:
                logger.error(f'Could not copy the snatch cache for the next version: {ex(e)}')


class GitUpdateManager(UpdateManager):
    def __init__(self):
        self.unsafe = False
        self._git_path = self._find_working_git()
        self.github_repo_user = self.get_github_repo_user()
        self.github_repo = self.get_github_repo()

        self.branch = self._find_installed_branch()
        if '' == self.branch:
            self.branch = sickgear.BRANCH
        if self.branch and self.branch != sickgear.BRANCH:
            sickgear.BRANCH = self.branch

        self._cur_commit_hash = None
        self._newest_commit_hash = None
        self._old_commit_hash = None
        self._old_branch = None
        self._num_commits_behind = 0
        self._num_commits_ahead = 0
        self._rewritten = False  # True when a force push rebuilt the remote branch with the local code in it
        self._remote_moved = False  # True when a branch checkout moved the upstream to the git remote setting
        self._cur_pr_number = self.get_cur_pr_number()

    def _find_working_git(self):

        logger.debug('Checking if git commands are available')

        main_git = (sickgear.GIT_PATH, 'git')[not sickgear.GIT_PATH]

        _, _, exit_status = self._git_version(main_git)

        if 0 == exit_status:
            logger.debug(f'Using: {main_git}')
            return main_git

        logger.debug(f'Git not found: {main_git}')

        # trying alternatives

        alt_git_paths = []

        # osx users who start sg from launchd have a broken path, so try a possible location
        if 'darwin' == platform.system().lower():
            alt_git_paths.append('/usr/local/git/bin/git')

        if 'windows' == platform.system().lower():
            if main_git != main_git.lower():
                alt_git_paths.append(main_git.lower())
            if sickgear.GIT_PATH:
                logger.debug(f'git.exe is missing, remove `git_path` from config.ini: {main_git}')
                if re.search(r' \(x86\)', main_git):
                    alt_git_paths.append(re.sub(r' \(x86\)', '', main_git))
                else:
                    alt_git_paths.append(re.sub('Program Files', 'Program Files (x86)', main_git))
                logger.debug(f'Until `git_path` is removed by a config.ini edit, trying: {alt_git_paths[-1]}')

        if alt_git_paths:
            logger.debug('Trying known alternative git locations')

            for cur_git_path in alt_git_paths:
                _, _, exit_status = self._git_version(cur_git_path)

                if 0 == exit_status:
                    logger.debug(f'Using: {cur_git_path}')
                    return cur_git_path
                logger.debug(f'Not using: {cur_git_path}')

        # Still haven't found a working git
        error_message = 'Unable to find your git executable - Shutdown SickGear and EITHER set git_path' \
                        ' in your config.ini OR delete your .git folder and run from source to enable updates.'
        sickgear.NEWEST_VERSION_STRING = error_message

    def _git_version(self, git_path):

        return self._run_git(['version'], git_path)

    def _run_git(self, arg_list, git_path=None, repeat=False, fail_ok=False):

        output = err = None
        exit_status = 1

        if None is git_path:
            git_path = self._git_path

        if not git_path:
            logger.error('No git specified, cannot use git commands')
            return output, err, exit_status

        cmd = ' '.join([git_path] + arg_list)

        try:
            logger.debug(f'Executing {cmd} with your shell in {sickgear.PROG_DIR}')
            output, err, exit_status = cmdline_runner([git_path] + arg_list, env={'LANG': 'en_US.UTF-8'})
            logger.debug(f'git output: {log_output(output)}')

        except OSError:
            logger.log(f'Failed command: {cmd}')

        except (BaseException, Exception) as e:
            logger.log(f'Failed command: {cmd}, {ex(e)}')

        if 0 == exit_status:
            logger.debug(f'Successful return: {cmd}')
            exit_status = 0
            self.unsafe = False

        elif 1 == exit_status:
            # a caller that expects a fail, and says why, has it logged only as debug
            (logger.error, logger.debug)[fail_ok](f'Failed: {cmd} returned: {output}')

        elif 128 == exit_status or 'fatal:' in output or err:
            if 'unsafe repository' not in output and 'fatal:' in output:
                try:
                    outp, err, exit_status = cmdline_runner([git_path] + ['rev-parse', 'HEAD'],
                                                            env={'LANG': 'en_US.UTF-8'})
                    if 'unsafe repository' in outp:
                        self.unsafe = True
                except (BaseException, Exception):
                    pass
            if 'unsafe repository' in output:
                self.unsafe = True
            if self.unsafe and not repeat:
                try:
                    outp, err, exit_status = cmdline_runner(
                        [git_path] + ['config', '--global', '--add',  'safe.directory',
                                      sickgear.PROG_DIR.replace('\\', '/')], env={'LANG': 'en_US.UTF-8'})
                    if 0 == exit_status:
                        return self._run_git(arg_list, git_path, repeat=True)
                except (BaseException, Exception):
                    pass
            exit_status = 128
            msg = f'Fatal: {cmd} returned: {output}'
            if 'develop' in output.lower() or 'main' in output.lower():
                logger.error(msg)
            else:
                logger.debug(msg)

        else:
            logger.error(f'Treat as error for now, command: {cmd} returned: {output}')

        return output, err, exit_status

    def _find_installed_version(self):
        """
        Attempts to find the currently installed version of SickGear.
        Uses git show to get commit version.
        Returns: True for success or False for failure
        """

        output, _, exit_status = self._run_git(['rev-parse', 'HEAD'])

        if 0 == exit_status and output:
            cur_commit_hash = output.strip()
            if not re.match(r'^[a-z0-9]+$', cur_commit_hash):
                logger.error("Output doesn't look like a hash, not using it")
                return False
            self._cur_commit_hash = cur_commit_hash
            sickgear.CUR_COMMIT_HASH = str(cur_commit_hash)
            return True
        return False

    def _find_installed_branch(self):
        output, _, exit_status = self._run_git(['symbolic-ref', '-q', 'HEAD'])
        if 0 == exit_status and output:
            branch = output.strip().replace('refs/heads/', '', 1)
            if branch:
                return branch

        return ''

    def _upstream_remote(self):
        """
        :return: the remote of the upstream branch of the checked out branch, when it is not the git remote setting
        """
        output, _, exit_status = self._run_git(
            ['config', '--get', f'branch.{self._find_installed_branch()}.remote'], fail_ok=True)
        remote = 0 == exit_status and (output or '').strip()
        if remote and remote not in ('.', sickgear.GIT_REMOTE):
            return remote

    def _stash_local_edits(self, why):
        # type: (AnyStr) -> bool
        """
        local edits of tracked files go on the git stash, before a change of the code would throw them away

        :param why: the change, for the stash message and the log
        :return: True when there is no local edit, or the edits are on the stash
        """
        # a merge an earlier update left part done has no edit of its own, it is ended, the edits before it stay
        _, _, exit_status = self._run_git(['rev-parse', '-q', '--verify', 'MERGE_HEAD'], fail_ok=True)
        if 0 == exit_status:
            self._run_git(['merge', '--abort'], fail_ok=True)
        edits, _, exit_status = self._run_git(['status', '--porcelain', '--untracked-files=no'], fail_ok=True)
        if 0 != exit_status:
            return False
        if not (edits or '').strip():
            return True
        # a stash needs a name, an install may have none set
        _, _, exit_status = self._run_git(['-c', 'user.name=SickGear', '-c', 'user.email=sickgear@localhost',
                                           'stash', 'push', '-m', f'SickGear local edits before {why}'])
        if 0 == exit_status:
            logger.log(f'Local edits are saved on the git stash before {why}, "git stash list" shows them')
            return True
        logger.error(f'Local edits could not be saved on the git stash, no {why}')
        return False

    def _from_earlier_remote(self):
        # type: (...) -> bool
        """
        a feature, hotfix or release branch rebuilt by a force push, as a fold, a reword or a reorder of its commits:
        each local commit, other than a merge an earlier update made, was in the remote branch at a tip it had before

        :return: True when the local branch has no commit of its own, so a reset to the remote branch loses nothing
        """
        # the tips the remote branch had, before and after each fetch, from the log file of its local copy, as the
        # tip at a clone is only in the first fetch line; newest first, few enough for a command line
        ref, _, exit_status = self._run_git(['rev-parse', '--symbolic-full-name', '@{upstream}'], fail_ok=True)
        if 0 != exit_status or not ref:
            return False
        path, _, exit_status = self._run_git(['rev-parse', '--git-path', f'logs/{ref.strip()}'], fail_ok=True)
        if 0 != exit_status or not path:
            return False
        path = path.strip()
        if not os.path.isabs(path):
            path = os.path.join(sickgear.PROG_DIR, path)
        try:
            with io.open(path, encoding='utf-8', errors='replace') as fh:
                lines = fh.read().splitlines()
        except (BaseException, Exception):
            return False
        earlier = list(dict.fromkeys(
            cur_hash for cur_line in reversed(lines) for cur_hash in cur_line.split()[:2]
            if re.match('^[0-9a-f]{40,64}$', cur_hash) and set(cur_hash) != {'0'}))[:200]
        if not earlier:
            return False
        own, _, exit_status = self._run_git(['rev-list', '--no-merges', 'HEAD', '--not', '@{upstream}'] + earlier,
                                            fail_ok=True)
        return 0 == exit_status and not (own or '').strip()

    def _check_github_for_update(self):
        """
        Uses git commands to check if there is a newer version that the provided
        commit hash. If there is a newer version it sets _num_commits_behind.
        """

        self._num_commits_behind = 0
        self._num_commits_ahead = 0
        self._rewritten = False

        # get all new info from the git remote
        _, _, exit_status = self._run_git(['fetch', f'{sickgear.GIT_REMOTE}'])

        if 0 != exit_status:
            logger.error(f"Unable to contact git remote {sickgear.GIT_REMOTE}, can't check for update")
            return

        # a branch that tracks another remote is checked against that remote, so fetch it too
        upstream_remote = self._upstream_remote()
        if upstream_remote:
            _, _, exit_status = self._run_git(['fetch', upstream_remote])
            if 0 != exit_status:
                logger.error(f"Unable to contact git remote {upstream_remote}, can't check for update")
                return

        if not self._cur_pr_number:

            # get the latest commit_hash from remote
            output, _, exit_status = self._run_git(['rev-parse', '--verify', '--quiet', '@{upstream}'], fail_ok=True)

            if 0 == exit_status and output:
                cur_commit_hash = output.strip()

                if not re.match('^[a-z0-9]+$', cur_commit_hash):
                    logger.debug("Output doesn't look like a hash, not using it")
                    return

                self._newest_commit_hash = cur_commit_hash
                self._old_commit_hash = cur_commit_hash
                self._old_branch = self._find_installed_branch()
            elif 1 == exit_status:
                # a local branch, one with no upstream, has nothing to update from
                logger.warning('The checked out branch has no upstream branch, cannot check for update')
                return
            else:
                logger.debug("git didn't return newest commit hash")
                return

            # get number of commits behind and ahead (option --count not supported git < 1.7.2)
            output, _, exit_status = self._run_git(['rev-list', '--left-right', '@{upstream}...HEAD'])

            if 0 == exit_status and output:

                try:
                    self._num_commits_behind = int(output.count('<'))
                    self._num_commits_ahead = int(output.count('>'))

                except (BaseException, Exception):
                    logger.debug("git didn't return numbers for behind and ahead, not using it")
                    return

            if self._num_commits_ahead and self._num_commits_behind:
                # a force push rebuilt the remote branch, the local commits are not ahead when the code of the local
                # branch is one the remote branch has, e.g. the same trees with other parents
                trees, _, _ = self._run_git(['log', '--format=%T', 'HEAD..@{upstream}'], fail_ok=True)
                tree, _, _ = self._run_git(['rev-parse', 'HEAD^{tree}'], fail_ok=True)
                if tree and tree.strip() in (trees or '').split():
                    logger.log('The remote branch was rewritten and has the local code, an update resets to it')
                    self._rewritten = True
                    self._num_commits_ahead = 0
                elif self._from_earlier_remote():
                    logger.log('The remote branch was rewritten, the local commits are from it before, an update'
                               ' resets to it')
                    self._rewritten = True
                    self._num_commits_ahead = 0

            if self._remote_moved and self._num_commits_ahead:
                # the commits ahead are from the old remote, a pull would merge them into the branch of the new one
                own, _, _ = self._run_git(['rev-list', '--no-merges', 'HEAD', '--not', '--remotes'], fail_ok=True)
                if (own or '').strip():
                    logger.warning('The branch has commits of its own that no remote has, no reset to the new remote')
                else:
                    logger.log('The branch follows a new git remote, an update resets to it')
                    self._rewritten = True
                    self._num_commits_ahead = 0

            logger.debug(f'cur_commit = {self._cur_commit_hash}'
                         f', newest_commit = {self._newest_commit_hash}'
                         f', num_commits_behind = {self._num_commits_behind}'
                         f', num_commits_ahead = {self._num_commits_ahead}')
        else:
            # we need to treat pull requests specially as it doesn't seem possible to set their "@{upstream}" tag
            output, _, _ = self._run_git(['ls-remote', f'{sickgear.GIT_REMOTE}',
                                          f'refs/pull/{self._cur_pr_number}/head'])
            self._newest_commit_hash = re.findall('(.*)\t', output)[0]
            self._old_commit_hash = None
            self._old_branch = None

    def set_newest_text(self):
        # if we're up-to-date then don't set this
        newest_text = None
        url = remote_web_url(self._run_git(['remote', 'get-url', f'{sickgear.GIT_REMOTE}'], fail_ok=True)[0])

        if self._num_commits_ahead:
            newest_text = f'Local branch is ahead of {self.branch}. Automatic update not possible.'
            logger.error(newest_text)

        elif 0 < self._num_commits_behind:

            if self._newest_commit_hash:
                url += f'/compare/{self._cur_commit_hash}...{self._newest_commit_hash}'
            else:
                url += '/commits/'

            newest_text = 'There is a <a href="%s" onclick="window.open(this.href); return !1;">newer' \
                          ' version available</a> (you\'re %s commit%s behind) &mdash; <a href="%s">Update Now</a>' % \
                          (url, self._num_commits_behind,
                           ('', 's')[1 < self._num_commits_behind], self.get_update_url())

        elif self._cur_pr_number and (self._cur_commit_hash != self._newest_commit_hash):
            url += f'/commit/{self._newest_commit_hash}'

            newest_text = 'There is a <a href="%s" onclick="window.open(this.href); return !1;">newer' \
                          ' version available</a> &mdash; <a href="%s">Update Now</a>' % (url, self.get_update_url())

        sickgear.NEWEST_VERSION_STRING = newest_text

    def need_update(self):

        installed_branch = self._find_installed_branch()
        if self.branch != installed_branch:
            logger.debug(f'Branch checkout: {installed_branch}->{self.branch}')
            return True

        self._find_installed_version()
        if not self._cur_commit_hash:
            return True

        self._old_branch = None
        self._old_commit_hash = None
        try:
            self._check_github_for_update()
        except (BaseException, Exception) as e:
            logger.error(f"Unable to contact git remote {sickgear.GIT_REMOTE}, can't check for update: {e!r}")
            return False

        if 0 < self._num_commits_behind or self._rewritten:
            return True

        if self._cur_pr_number and self._cur_commit_hash != self._newest_commit_hash:
            return True

        return False

    @staticmethod
    def _is_python_supported():
        """
        check for required python version on current install
        """
        try:
            with open(os.path.join(sickgear.PROG_DIR, 'sickgear', 'py_requirement.data'), 'rt') as f:
                data = f.read()
        except (BaseException, Exception):
            return False
        if isinstance(data, string_types):
            try:
                min_python = tuple(int(_v) for _v in data.splitlines()[0].split('.'))
            except (BaseException, Exception):
                min_python = (100, 0)  # set default to absurdly high to prevent update
            return min_python <= sys.version_info[:3]
        return False

    def revert_update(self):
        if self._old_commit_hash:
            if self._old_branch:
                cur_branch = self._find_installed_branch()
                if cur_branch and self._old_branch != cur_branch:
                    # in case of a branch switch first switch back to old branch
                    _, _, exit_status = self._run_git(['checkout', '-f', '-B', f'{self._old_branch}',
                                                       f'{sickgear.GIT_REMOTE}/{self._old_branch}'])
                    if 0 != exit_status:
                        return exit_status
            _, _, exit_status = self._run_git(['reset', '--hard', f'{self._old_commit_hash}'])
            if 0 == exit_status:
                self.branch = self._old_branch
                sickgear.BRANCH = self.branch
                self._cur_commit_hash = self._old_commit_hash
                self._old_commit_hash = None
                self._old_branch = None
            return exit_status
        return 1

    def update(self):
        """
        Calls git pull origin <branch> in order to update SickGear. Returns a bool depending
        on the call's success.
        """

        self._old_branch = self._find_installed_branch()
        self._old_commit_hash = self._cur_commit_hash

        if self.branch == self._find_installed_branch():
            if self._rewritten:
                # a pull would merge the old and the rebuilt commits, the local code is in the remote branch; a local
                # edit of a file the update changes stops the reset, it goes on the stash and the reset is tried again
                _, _, exit_status = self._run_git(['reset', '--keep', '@{upstream}'], fail_ok=True)
                if 0 != exit_status and self._stash_local_edits('an update'):
                    _, _, exit_status = self._run_git(['reset', '--keep', '@{upstream}'])
            elif not self._cur_pr_number:
                # pull from the remote the update check used
                _, _, exit_status = self._run_git(['pull', '-f', '--no-rebase',
                                                   f'{self._upstream_remote() or sickgear.GIT_REMOTE}',
                                                   f'{self.branch}'])
            else:
                _, _, exit_status = self._run_git(['pull', '-f', '--no-rebase', f'{sickgear.GIT_REMOTE}',
                                                   f'pull/{self._cur_pr_number}/head:{self.branch}'])

        else:
            self._run_git(['fetch', f'{sickgear.GIT_REMOTE}'])
            # a forced checkout throws local edits away, they go on the stash first
            exit_status = 1
            if self._stash_local_edits(f'a change to branch {self.branch}'):
                _, _, exit_status = self._run_git(['checkout', '-f', '-B', f'{self.branch}',
                                                   f'{sickgear.GIT_REMOTE}/{self.branch}'])

        try:
            if 0 == exit_status:
                # recheck that the checked out version supports this python version and revert if not
                if self._old_commit_hash and not self._is_python_supported():
                    if 0 != self.revert_update():
                        logger.error('Failed to revert update')
                    self._find_installed_version()
                    return False

                self._find_installed_version()
                self.hand_over_snatch_cache()

                # Notify update successful
                notifiers.notify_git_update(sickgear.CUR_COMMIT_HASH if sickgear.CUR_COMMIT_HASH else '')
                return True

            return False
        finally:
            self._old_branch = None
            self._old_commit_hash = None
            self._remote_moved = False

    def move_to_git_remote(self, branch):
        # type: (AnyStr) -> bool
        """
        a checkout of the branch in use, after a change of the git remote setting, takes the branch of the new remote:
        the upstream moves there and the update resets to it, in place of a pull from the old remote

        :param branch: the branch to check out
        :return: True when the upstream moved
        """
        if branch != self._find_installed_branch() or not self._upstream_remote():
            return False
        _, _, exit_status = self._run_git(['fetch', f'{sickgear.GIT_REMOTE}'], fail_ok=True)
        if 0 == exit_status:
            _, _, exit_status = self._run_git(
                ['rev-parse', '--verify', '--quiet', f'refs/remotes/{sickgear.GIT_REMOTE}/{branch}'], fail_ok=True)
        if 0 == exit_status:
            _, _, exit_status = self._run_git(['branch', f'--set-upstream-to={sickgear.GIT_REMOTE}/{branch}'])
        if 0 != exit_status:
            return False
        logger.log(f'The branch {branch} now follows the git remote {sickgear.GIT_REMOTE}')
        self._remote_moved = True
        return True

    def list_remote_branches(self):
        output, _, exit_status = self._run_git(['ls-remote', '--heads', f'{sickgear.GIT_REMOTE}'])
        if 0 == exit_status and output:
            return re.findall(r'\S+\Wrefs/heads/(.*)', output)
        return []

    def list_remote_pulls(self):
        gh = github.GitHub(self.github_repo_user, self.github_repo, self.branch)
        return gh.pull_requests()

    def fetch(self, pull_request):
        _, _, exit_status = self._run_git(['fetch', '-f', f'{sickgear.GIT_REMOTE}', f'{pull_request}'])
        return 0 == exit_status

    def get_cur_pr_number(self):
        try:
            pull_number = int(self.branch.split('/')[1])
        except (BaseException, Exception):
            pull_number = None

        return pull_number


class SourceUpdateManager(UpdateManager):
    def __init__(self):
        self.github_repo_user = self.get_github_repo_user()
        self.github_repo = self.get_github_repo()

        self.branch = sickgear.BRANCH
        if '' == sickgear.BRANCH:
            self.branch = self._find_installed_branch()

        self._cur_commit_hash = sickgear.CUR_COMMIT_HASH
        self._newest_commit_hash = None
        self._num_commits_behind = 0

    @staticmethod
    def _find_installed_branch():
        if '' == sickgear.CUR_COMMIT_BRANCH:
            return 'main'
        return sickgear.CUR_COMMIT_BRANCH

    def need_update(self):
        # need this to run first to set self._newest_commit_hash
        try:
            self._check_github_for_update()
        except (BaseException, Exception) as e:
            logger.error(f'Unable to contact github, can"t check for update: {e!r}')
            return False

        installed_branch = self._find_installed_branch()
        if self.branch != installed_branch:
            logger.debug(f'Branch checkout: {installed_branch}->{self.branch}')
            return True

        if not self._cur_commit_hash or 0 < self._num_commits_behind:
            return True

        return False

    def _check_github_for_update(self):
        """
        Uses pygithub to ask GitHub if there is a newer version that the provided
        commit hash. If there is a newer version it sets SickGear's version text.

        commit_hash: hash that we're checking against
        """

        self._num_commits_behind = 0
        self._newest_commit_hash = None

        gh = github.GitHub(self.github_repo_user, self.github_repo, self.branch)

        # try to get the newest commit hash and commits behind directly by comparing branch and current commit
        if self._cur_commit_hash:
            branch_compared = gh.compare(base=self.branch, head=self._cur_commit_hash)

            if 'base_commit' in branch_compared:
                self._newest_commit_hash = branch_compared['base_commit']['sha']

            if 'behind_by' in branch_compared:
                self._num_commits_behind = int(branch_compared['behind_by'])

        # fall back and iterate over last 100 (items per page in gh_api) commits
        if not self._newest_commit_hash:

            for curCommit in gh.commits():
                if not self._newest_commit_hash:
                    self._newest_commit_hash = curCommit['sha']
                    if not self._cur_commit_hash:
                        break

                if curCommit['sha'] == self._cur_commit_hash:
                    break

                # when _cur_commit_hash doesn't match anything _num_commits_behind == 100
                self._num_commits_behind += 1

        logger.debug(f'cur_commit = {self._cur_commit_hash}'
                     f', newest_commit = {self._newest_commit_hash}'
                     f', num_commits_behind = {self._num_commits_behind}')

    def set_newest_text(self):

        # if we're up-to-date then don't set this
        newest_text = None

        if not self._cur_commit_hash:
            logger.debug("Unknown current version number, don't know if we should update or not")

            newest_text = 'Unknown current version number: If you\'ve never used the SickGear upgrade system' \
                          ' before then current version is not set. &mdash; <a href="%s">Update Now</a>' \
                          % self.get_update_url()

        elif 0 < self._num_commits_behind:
            url = f'https://github.com/{self.github_repo_user}/{self.github_repo}'
            if self._newest_commit_hash:
                url += f'/compare/{self._cur_commit_hash}...{self._newest_commit_hash}'
            else:
                url += '/commits/'

            newest_text = 'There is a <a href="%s" onclick="window.open(this.href); return false;">newer' \
                          ' version available</a> (you\'re %s commit%s behind) &mdash; <a href="%s">Update Now</a>' \
                          % (url, self._num_commits_behind,
                             ('', 's')[1 < self._num_commits_behind], self.get_update_url())

        sickgear.NEWEST_VERSION_STRING = newest_text

    def update(self):
        """
        Downloads the latest source tarball from GitHub and installs it over the existing version.
        """

        tar_download_url = 'https://github.com/%s/%s/tarball/%s' \
                           % (self.github_repo_user, self.github_repo, self.branch)

        try:
            # prepare the update dir
            sg_update_dir = os.path.join(sickgear.PROG_DIR, 'sg-update')

            if os.path.isdir(sg_update_dir):
                logger.log(f'Clearing out update folder {sg_update_dir} before extracting')
                shutil.rmtree(sg_update_dir)

            logger.log(f'Creating update folder {sg_update_dir} before extracting')
            os.makedirs(sg_update_dir)

            # retrieve file
            logger.log(f'Downloading update from {tar_download_url!r}')
            tar_download_path = os.path.join(sg_update_dir, 'sg-update.tar')
            urllib.request.urlretrieve(tar_download_url, tar_download_path)

            if not os.path.isfile(tar_download_path):
                logger.error(f'Unable to retrieve new version from {tar_download_url}, can\'t update')
                return False

            if not tarfile.is_tarfile(tar_download_path):
                logger.error(f'Retrieved version from {tar_download_url} is corrupt, can\'t update')
                return False

            # extract to sg-update dir
            logger.log(f'Extracting file {tar_download_path}')
            with tarfile.open(tar_download_path) as tar:
                tar_check_sanity(tar, sg_update_dir)
                tar.extractall(sg_update_dir)

            # delete .tar.gz
            logger.log(f'Deleting file {tar_download_path}')
            os.remove(tar_download_path)

            # find update dir name
            update_dir_contents = [x for x in os.listdir(sg_update_dir) if
                                   os.path.isdir(os.path.join(sg_update_dir, x))]
            if 1 != len(update_dir_contents):
                logger.error(f'Invalid update data, update failed: {update_dir_contents}')
                return False
            content_dir = os.path.join(sg_update_dir, update_dir_contents[0])

            # walk temp folder and move files to main folder
            logger.log(f'Moving files from {content_dir} to {sickgear.PROG_DIR}')
            for dirname, dirnames, filenames in os.walk(content_dir):
                dirname = dirname[len(content_dir) + 1:]
                for curfile in filenames:
                    old_path = os.path.join(content_dir, dirname, curfile)
                    new_path = os.path.join(sickgear.PROG_DIR, dirname, curfile)

                    # Avoid DLL access problem on WIN32/64
                    # These files needing to be updated manually
                    # or find a way to kill the access from memory
                    if curfile in ('unrar.dll', 'unrar64.dll'):
                        try:
                            os.chmod(new_path, stat.S_IWRITE)
                            os.remove(new_path)
                            os.renames(old_path, new_path)
                        except (BaseException, Exception) as e:
                            logger.debug(f'Unable to update {new_path}: {ex(e)}')
                            os.remove(old_path)  # Trash the updated file without moving in new path
                        continue

                    if os.path.isfile(new_path):
                        os.remove(new_path)
                    os.renames(old_path, new_path)

            sickgear.CUR_COMMIT_HASH = self._newest_commit_hash
            sickgear.CUR_COMMIT_BRANCH = self.branch

        except (BaseException, Exception) as e:
            logger.error(f'Error while trying to update: {ex(e)}')
            logger.debug(f'Traceback: {traceback.format_exc()}')
            return False

        self.hand_over_snatch_cache()

        # Notify update successful
        notifiers.notify_git_update(sickgear.NEWEST_VERSION_STRING)

        return True

    def list_remote_branches(self):
        gh = github.GitHub(self.github_repo_user, self.github_repo, self.branch)
        return [x['name'] for x in gh.branches() if x and 'name' in x]

    @staticmethod
    def list_remote_pulls():
        # we don't care about testers that don't use git
        return []
