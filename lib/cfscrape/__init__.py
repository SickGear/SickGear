from requests.exceptions import RequestException
from requests.models import Response
from requests.sessions import Session
from requests.structures import CaseInsensitiveDict

from html import unescape
import logging
import random
import re
import time

from _23 import b64encodestring, urlparse

logger = logging.getLogger('cfscrape')
logger.addHandler(logging.NullHandler())

DEFAULT_USER_AGENTS = [
    'Mozilla/5.0 (Windows NT 6.1) AppleWebKit/537.36 (KHTML, like Gecko)'
    ' Chrome/41.0.2228.0 Safari/537.36',
    'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_10_5) AppleWebKit/537.36 (KHTML, like Gecko)'
    ' Chrome/50.0.2661.102 Safari/537.36',
    'Mozilla/5.0 (Windows NT 6.1; WOW64) AppleWebKit/537.36 (KHTML, like Gecko)'
    ' Chrome/52.0.2743.116 Safari/537.36',
    'Mozilla/5.0 (Windows NT 6.1; WOW64; rv:46.0)'
    ' Gecko/20100101 Firefox/46.0',
    'Mozilla/5.0 (X11; Ubuntu; Linux x86_64; rv:41.0)'
    ' Gecko/20100101 Firefox/41.0'
]


# FlareSolverr browser user agent per host it solved, for all sessions of the run
SOLVER_UA = {}
# a host that challenges that user agent twice in a row from here (it does not match our TLS) gets our own again,
# once is not enough, a pass can just expire
NO_SOLVER_UA, SOLVER_UA_CHALLENGED = set(), set()

# Chromium renders a plain text document, such as a JSON API response, inside this viewer markup
CHROMIUM_TEXT_DOC = re.compile(r'(?is)^\s*<html><head>(?:<meta[^>]*>)*</head><body><pre[^>]*>(.*)</pre>'
                               r'(?:<div class="json-formatter-container"></div>)?</body></html>\s*$')


class CloudflareError(RequestException):
    pass


class FlareSolverrError(ValueError):
    """ FlareSolverr is not running or failed, the message says what failed, so a log line needs no traceback """
    pass


class CloudflareScraper(Session):
    def __init__(self, **kwargs):
        delay = kwargs.pop('delay', None)
        super(CloudflareScraper, self).__init__(**kwargs)

        if 'niquests' in self.headers['User-Agent']:
            # Set a random User-Agent if no custom User-Agent has been set
            self.headers['User-Agent'] = random.choice(DEFAULT_USER_AGENTS)
        self.cf_ua = self.headers['User-Agent']

        self.default_delay = 8
        self.delay = self.default_delay if None is delay else delay
        self.start_time = None

        self.trust_env = False

    def request(self, method, url, *args, **kwargs):
        url_solver = kwargs.pop('url_solver', None)

        host = urlparse(url).hostname
        solver_ua = host not in NO_SOLVER_UA and SOLVER_UA.get(host)
        if solver_ua:
            # Cloudflare accepts its cf_clearance cookie only with the user agent of the browser that got it
            kwargs['headers'] = CaseInsensitiveDict(kwargs.get('headers') or {})
            kwargs['headers']['User-Agent'] = solver_ua

        if not kwargs.pop('proxy_browser', None):
            resp = super(CloudflareScraper, self).request(method, url, *args, **kwargs)
        else:
            resp = self.get_content(method, url, url_solver, proxy_browser=True, **kwargs)

        if (isinstance(resp, type(Response()))
                and resp.status_code in (503, 429, 403,
                                         202)  # AWS Cloudfront waf challenge
        ):
            self.start_time = time.time()
            if (re.search('(?i)cloudflare', resp.headers.get('Server', ''))
                    and b'_cf_chl_' in resp.content
                    or (b'jschl_vc' in resp.content and b'jschl_answer' in resp.content)):
                if solver_ua:
                    if host in SOLVER_UA_CHALLENGED:
                        NO_SOLVER_UA.add(host)
                    SOLVER_UA_CHALLENGED.add(host)
                resp = self.solve_cf_challenge(resp, url_solver, **kwargs)
            elif b'AwsWafIntegration' in resp.content:
                resp = self.solve_cf_challenge(resp, url_solver, **kwargs)
            elif b'ddgu' in resp.content:
                resp = self.solve_ddg_challenge(resp, **kwargs)
        elif solver_ua:
            SOLVER_UA_CHALLENGED.discard(host)

        return resp

    def wait(self):
        delay = self.delay - (time.time() - self.start_time)
        time.sleep((0, delay)[0 < delay])  # required delay before solving the challenge

    def solve_ddg_challenge(self, resp, **original_kwargs):
        parsed_url = urlparse(resp.url)
        try:
            submit_url = parsed_url.scheme + ':' + re.findall('"frm"[^>]+?action="([^"]+)"', resp.text)[0]
            kwargs = {k: v for k, v in original_kwargs.items() if k not in ['hooks']}
            kwargs.setdefault('headers', {})
            kwargs.setdefault('data', dict(
                h=b64encodestring('%s://%s' % (parsed_url.scheme, parsed_url.hostname)),
                u=b64encodestring(parsed_url.path), p=b64encodestring(parsed_url.port or '')
            ))
            self.wait()
            resp = self.request('POST', submit_url, **kwargs)
        except (BaseException, Exception):
            pass
        return resp

    def test_flaresolverr(self, url_solver):
        # test if FlareSolverr software is running
        fs_ver = why = None
        try:
            response_test = super(CloudflareScraper, self).request('GET', url_solver)
            why = 'HTTP %s' % response_test.status_code
            if 200 == response_test.status_code and response_test.ok:
                json_data = response_test.json()
                if any([json_data.get('version')]):
                    fs_ver = json_data.get('version')
                else:
                    why = 'no version in reply'
        except (RequestException, ValueError, AttributeError) as e:
            why = type(e).__name__  # no detail, it holds object addresses that defeat the same-line log check
        if None is fs_ver:
            raise FlareSolverrError('FlareSolverr software not found at %s (is it running?), %s' % (url_solver, why))
        return fs_ver

    def get_content(self, method, url, url_solver, proxy_browser=False, **kwargs):

        url_solver = url_solver and re.sub(r'(/|v1)*$', '', url_solver) or 'http://localhost:8191'
        if not self.test_flaresolverr(url_solver):
            raise FlareSolverrError('No FlareSolverr software running %sat %s' % (
                ('to solve Cloudflare challenge ', '')[proxy_browser], url_solver))
        # FlareSolverr's browser refuses (and fails the whole request on) a cookie for any domain other than the
        # page it is on, so only send cookies for the requested host; e.g. a solved page can leave the jar holding
        # cookies of a domain the site redirected to
        host = urlparse(url).hostname or ''
        params = dict(
            cmd='request.%s' % method.lower(), url=url, maxTimeout=120000,
            cookies=[{'name': cur_ckee.name, 'value': cur_ckee.value,
                      'domain': cur_ckee.domain, 'path': cur_ckee.path} for cur_ckee in self.cookies
                     if host.endswith((cur_ckee.domain or '').lstrip('.'))])
        response = self._flaresolverr_post(url_solver, params, proxy_browser)
        if None is not response and params['cookies'] and not response.ok \
                and 'invalid cookie domain' in str(self._fs_json(response).get('message')):
            # the site moved the browser to another host before cookies were set (e.g. an ad redirect), retry once
            logger.warning('FlareSolverr cookie domain mismatch fetching %s, retrying without cookies' % url)
            params['cookies'] = []
            response = self._flaresolverr_post(url_solver, params, proxy_browser)
        if None is not response:
            result = self._fs_json(response)
            if response.ok:
                if 'ok' == result.get('status'):
                    solution = result.get('solution', {})
                    if solution.get('userAgent'):
                        for cur_host in {host, urlparse(solution.get('url') or '').hostname} - {None, ''}:
                            SOLVER_UA[cur_host] = solution['userAgent']
                    self.cookies.clear()
                    for cur_ckee in solution.get('cookies', []):
                        if cur_ckee.get('value') and cur_ckee.get('name') not in ('', None, '_gid', '_ga', '_gat'):
                            self.cookies.set(
                                cur_ckee['name'], cur_ckee['value'],
                                rest={'httpOnly': cur_ckee.get('httpOnly'), 'session': cur_ckee.get('session')},
                                **dict([(k, cur_ckee.get(k)) for k in ('expires', 'domain', 'path', 'secure')]))
                else:
                    response = None
            elif 'error' == result.get('status'):
                raise FlareSolverrError('Failure with FlareSolverr: %s' % result.get(
                    'message', 'See the FlareSolver output'))

        return response

    def _flaresolverr_post(self, url_solver, params, proxy_browser):
        try:
            return super(CloudflareScraper, self).request('POST', '%s/v1' % url_solver, json=params)
        except(BaseException, Exception) as e:
            raise FlareSolverrError('FlareSolverr software unable to %s: %s' % (
                ('solve Cloudflare anti-bot IUAM challenge', 'fetch content')[proxy_browser], e)) from None

    @staticmethod
    def _fs_json(response):
        data_json = response.json()
        return ({}, data_json)[isinstance(data_json, (dict, list))]

    def solve_cf_challenge(self, resp, url_solver, **original_kwargs):
        body = resp.text
        parsed_url = urlparse(resp.url)
        domain = parsed_url.netloc

        if '/cdn-cgi/l/chk_captcha' in body or 'cf_chl_captcha' in body:
            raise CloudflareError(
                'Cloudflare captcha presented for %s, safe to ignore as this shouldn\'t happen every time, ua: %s' %
                (domain, self.cf_ua), response=resp)

        final_response = self.get_content(
                'GET', (resp.request.url, '%s://%s/' % (parsed_url.scheme, domain))['POST' == resp.request.method],
                url_solver)
        if None is final_response:
            raise ValueError('Failed to validate Cloudflare anti-bot IUAM challenge')

        return self.solution_response(final_response, resp)

    @staticmethod
    def solution_response(solver_response, challenge_response):
        """
        Return the page fetched by FlareSolverr as a response to the originally requested url

        The FlareSolverr reply is an envelope of {status, message, solution: {url, status, headers, response, ...}}.
        Returned as is, a caller receives the envelope in place of the page, so a JSON API caller iterates over
        the envelope keys, and an HTML caller parses nothing.

        :param solver_response: FlareSolverr reply
        :param challenge_response: response that presented the challenge
        :return: response with the solved page, or solver_response if it holds no solution
        """
        try:
            solution = solver_response.json().get('solution') or {}
        except (BaseException, Exception):
            return solver_response
        content = solution.get('response')
        if not isinstance(content, str):
            return solver_response

        text_doc = CHROMIUM_TEXT_DOC.match(content)
        if text_doc:
            content = unescape(text_doc.group(1))

        response = Response()
        response.status_code = int(solution.get('status') or 200)
        response.url = solution.get('url') or challenge_response.url
        response.headers = CaseInsensitiveDict(solution.get('headers') or {})
        response.encoding = 'utf-8'
        response._content = content.encode('utf-8')
        response.request = challenge_response.request
        response.reason = ('', 'OK')[200 == response.status_code]
        return response

    @classmethod
    def create_scraper(cls, sess=None, **kwargs):
        """
        Convenience function for creating a ready-to-go CloudflareScraper object.
        """
        scraper = cls(**kwargs)

        if sess:
            attrs = ['auth', 'cert', 'cookies', 'headers', 'hooks', 'params', 'proxies', 'data']
            for attr in attrs:
                val = getattr(sess, attr, None)
                if val:
                    setattr(scraper, attr, val)

        return scraper

    # Functions for integrating cloudflare-scrape with other applications and scripts

    @classmethod
    def get_tokens(cls, url, user_agent=None, **kwargs):
        scraper = cls.create_scraper()
        if user_agent:
            scraper.headers['User-Agent'] = user_agent

        try:
            resp = scraper.get(url, **kwargs)
            resp.raise_for_status()
        except (BaseException, Exception):
            logger.error('[%s] returned an error. Could not collect tokens.' % url)
            raise

        domain = urlparse(resp.url).netloc

        for d in scraper.cookies.list_domains():
            if d.startswith('.') and d in ('.' + domain):
                cookie_domain = d
                break
        else:
            raise ValueError('Unable to find Cloudflare cookies.'
                             ' Does the site actually have Cloudflare IUAM (\'I\'m Under Attack Mode\') enabled?')

        return (
            {'__cfduid': scraper.cookies.get('__cfduid', '', domain=cookie_domain),
             'cf_clearance': scraper.cookies.get('cf_clearance', '', domain=cookie_domain)},
            scraper.headers['User-Agent'])

    @classmethod
    def get_cookie_string(cls, url, user_agent=None, **kwargs):
        """
        Convenience function for building a Cookie HTTP header value.
        """
        tokens, user_agent = cls.get_tokens(url, user_agent=user_agent, **kwargs)
        return '; '.join(['='.join(pair) for pair in tokens.items()]), user_agent


create_scraper = CloudflareScraper.create_scraper
get_tokens = CloudflareScraper.get_tokens
get_cookie_string = CloudflareScraper.get_cookie_string
