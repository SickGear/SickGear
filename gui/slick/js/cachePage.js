/** the cache page: its table sort, filter and stripes, provider buttons, tips, keys, and the copy of a whole link */
$(document).ready(function()
{
	if (!$('#cacheTable').length) return; // an empty cache has no table, so nothing to sort or filter
	var table$ = $('#cacheTable'), provs$ = $('.cache-provider'), said$ = $('.cache-said'), narrow = [],
		sgRoot = $.SickGear.Root, loaded = {}, open = {}, allOpen = !1, total = null, totalAll = null, query = '', next = {}, timer, heads = [],
		// the tabs, each a part of the cache; the rows of the first view, each names the tabs it is in, in data-cat
		tabs$ = $('.cache-tab'), tab = tabs$.first().attr('data-tab'), rows = table$.children('tbody').children('tr').get(),
		// a show or a provider tab lists the releases of a pick, of all the cache holds
		whole = function () { return 'show' === tab || 'prov' === tab; },
		// a line is open when the expand all choice is, unless pressed the other way on its own
		isOpen = function (key) { return allOpen !== !!open[key]; },
		// the releases a search would not pick are left out unless shown, or unless a tab or filter has rejects alone;
		// the choice is kept in this browser
		showIgnored = (function () {
			try {
				return !!localStorage.getItem('sg-cache-show-ignored');
			} catch (e) { return !1; }
		})(),
		// the sort of a tab, New today the newest first, the others the 1st pick of each episode first; a sort by a heading
		// is kept in this browser for its tab
		tabDefault = function () { return [['r' === tab ? 5 : 3, 0]]; },
		tabSort = function () {
			try {
				var saved = localStorage.getItem('sg-cache-sort-' + tab);
				return saved && /^\[(\[\d+,[01]\],?)+\]$/.test(saved) ? JSON.parse(saved) : tabDefault();
			} catch (e) { return tabDefault(); }
		},
		keepSort = function () {
			try {
				var list = JSON.stringify(table$[0].config.sortList);
				list === JSON.stringify(tabDefault()) ? localStorage.removeItem('sg-cache-sort-' + tab)
					: localStorage.setItem('sg-cache-sort-' + tab, list);
			} catch (e) {}
		},
		// a tab, or a filter, with rejects alone shows them with their reasons, not an empty table; autoTab is of the first
		// view of the tab, autoFetch the filter whose fetch found no candidate
		autoRejects = !1, autoTab = !1, autoFetch = '',
		// a note that every candidate in the table shares, said once over it, see filterEnd
		sharedNote = '',
		showRej = function () { return showIgnored || autoRejects; },
		// a count of all the releases, or of the candidates while the page hides rejects; that count comes once the
		// page asks for it, see fetchCounts, until then all
		nOf = function (el$) { return +el$.attr(showRej() || !el$[0].hasAttribute('data-pass') ? 'data-all' : 'data-pass') || 0; },
		// the rejects a tab hides, null until counted
		hiddenOf = function (el$) { return el$[0].hasAttribute('data-pass') ? +el$.attr('data-all') - +el$.attr('data-pass') : null; },
		tabTotal = function () { return nOf(tabs$.filter('[aria-selected="true"]').find('.cache-n')); },
		esc = function (text) {
			return String(null == text ? '' : text).replace(/[&<>"']/g, function (c) { return '&#' + c.charCodeAt(0) + ';'; });
		},
		// a fetched row as the page makes one
		rowHtml = function (r) {
			var when = esc([r.prov_name, r.source].filter(Boolean).join('::') + (r.prov_off ? ' (off)' : '') + ' @ ' + r.when),
				show = esc(r.show_name || 'removed show ' + r.indexer + ':' + r.indexerid);
			return '<tr class="cache-fetched' + (r.ignored ? ' cache-ignored' : '') + '" data-key="' + esc(r.group_key) + '" data-q="' + esc(r.quality) + '"' + (r.cands || r.cands_if ? ' data-cands="' + esc(r.cands) + '" data-cands-if="' + esc(r.cands_if || 0) + '" data-first="' + esc(r.first) + '"' + (r.first_short ? ' data-first-short="' + esc(r.first_short) + '"' : '') : '') + '><td class="col-cache" data-text="' + esc(r.provider) + '">' + (r.prov_image
					? '<img src="' + sgRoot + '/images/providers/' + esc(r.prov_image) + '" class="addQTip" alt="' + esc(r.prov_name) + '" data-hint="' + when + '" width="16" height="16">'
					: '<span class="addQTip" data-hint="' + when + '">' + esc(r.prov_name) + '</span>') + '</td>'
				+ '<td class="col-show col-wide">' + (r.show_name ? '<a tabindex="-1" href="' + sgRoot + '/home/view-show?tvid_prodid=' + esc(r.indexer + ':' + r.indexerid) + '#season-' + esc(r.season) + '" data-hint="' + show + '">' + show + '</a>' : '<span class="grey-text">' + show + '</span>') + '</td>'
				+ '<td class="col-cache col-sn col-wide" data-text="' + esc(r.sxe_sort) + '">' + esc(r.sxe) + '</td>'
				+ '<td class="col-name-cache" data-text="' + esc(r.name) + '"' + (r.place ? ' data-pick="' + esc(r.place) + '"' : '') + '><button type="button" class="cache-name addQTip" tabindex="-1" data-id="' + esc(r.id) + '" data-tip="' + esc(r.link_tip) + '" data-when="' + when + '" aria-label="copy the link of ' + esc(r.name) + '">'
				+ esc(r.name).split('.').join('.<wbr>') + '</button>' + (r.source ? ' <span class="cache-source grey-text">via ' + esc(r.source) + '</span>' : '')
				+ (r.snatched ? ' <a class="cache-snatched-note" href="' + sgRoot + '/history/" tabindex="-1">' + esc(r.snatched) + (r.pick ? ', now ' + esc(r.pick) + ' pick' : '') + '</a>' : '')
				+ (r.ignored || r.if_wanted ? ' <a class="' + (r.ignored ? 'cache-ignored-note' : 'cache-wanted-note') + '" href="' + esc(r.ignored_link) + '" target="_blank" rel="noopener noreferrer" tabindex="-1">'
					+ (r.ignored ? 'rejected: ' + esc(r.ignored) : esc(r.if_wanted)) + '</a>' : '')
				+ (r.pick && !r.snatched ? ' <span class="cache-pick" data-hint="the order a search takes the releases of this episode in, once the 1st is set failed the 2nd comes next' + (r.if_wanted ? ', once the ' + (/^paused/.test(r.if_wanted) ? 'show is unpaused' : 'episode is wanted') : '') + '">' + (r.if_wanted ? 'would be ' : '') + esc(r.pick) + ' pick</span>' : '')
				+ '<span class="cache-show-under grey-text">' + show + '</span></td>'
				+ '<td class="col-cache col-tvinfo col-xwide"><i class="icon16 ' + esc(r.slug) + '"></i> ' + esc(r.indexerid) + '</td>'
				+ '<td class="col-cache col-age" data-text="' + esc(r.age_secs) + '" data-hint="' + esc(r.when) + '">' + esc(r.age_text) + '</td>'
				+ '<td class="col-cache"><span class="quality ' + esc(r.quality_css) + '">' + esc(r.quality_ui) + '</span></td>'
				+ '<td class="col-cache col-group col-wide" data-hint="' + esc(r.release_group) + '">' + esc(r.release_group) + '</td>'
				+ '<td class="col-cache col-xwide">' + esc(r.version) + '</td>'
				+ '<td class="col-cache col-size col-wide" data-text="' + esc(r.size) + '">' + esc(r.size_text) + '</td></tr>';
		},
		count = function () {
			return Object.keys(loaded).length;
		},
		plural = function (n, word) {
			return n.toLocaleString() + ' ' + word + (1 === n ? '' : 's');
		},
		age = function (row) { return +row.cells[5].getAttribute('data-text'); },
		// a text filter of words, each must be in the cell, one that starts with ! must not; a ! alone is no word; as
		// filter_words of Cache in webserve.py takes them, so the table and the rows fetched agree
		wordsMatch = function (text, f) {
			text = String(text).toLowerCase();
			return !$.grep(f.toLowerCase().split(/\s+/), function (w) {
				var not = '!' === w.charAt(0);
				w = not ? w.slice(1) : w;
				return !!w && not === -1 < text.indexOf(w);
			}).length;
		},
		// the place a search takes a release in, 0 for none; a line sorts by the 1st place of its releases
		place = function (row) { return +row.cells[3].getAttribute('data-pick') || 0; },
		firstPlace = function (rows) {
			var p = Math.min.apply(null, $.map(rows, function (r) { return place(r) || Infinity; }));
			return isFinite(p) ? p : 0;
		},
		// the sort value of a row in a column: a place, a release with none after those with one by its name in any
		// direction; a number of data-text, else the text
		sortVal = function (row, col) {
			var cell = row.cells[col], text = cell.getAttribute('data-text');
			text = null === text ? cell.textContent.trim() : text;
			if (3 === col) return place(row) ? [0, place(row)] : [1, text.toLowerCase()];
			return [0, /^-?\d+(\.\d+)?$/.test(text) ? +text : text.toLowerCase()];
		},
		byList = function (a, b) {
			var list = (table$[0].config || {}).sortList || tabSort();
			for (var i = 0, n; i < list.length; i++) {
				var va = sortVal(a, list[i][0]), vb = sortVal(b, list[i][0]),
					desc = list[i][1] && !(3 === list[i][0] && va[0] && vb[0]);
				n = va[0] - vb[0] || (va[1] < vb[1] ? -1 : va[1] > vb[1] ? 1 : 0) * (desc ? -1 : 1);
				if (n) return n;
			}
			return 0;
		},
		// the sorter keeps the rows of a line under it as they were, so each line orders its rows, and a show line its
		// episodes, by the sort of the table
		orderChildren = function () {
			var tbody = table$.children('tbody')[0], blocks = [], cur;
			$(tbody).children('tr').each(function () {
				this.classList.contains('tablesorter-childRow') ? cur.push(this) : blocks.push(cur = [this]);
			});
			$.each(blocks, function (i, block) {
				var head = block.shift(), units = [];
				// a unit is an episode line with its rows, or a row alone
				$.each(block, function () {
					this.classList.contains('cache-sub') ? units[units.length - 1].push(this) : units.push([this]);
				});
				units.sort(function (a, b) { return byList(a[0], b[0]); });
				tbody.appendChild(head);
				$.each(units, function (j, unit) {
					var line = unit.shift();
					tbody.appendChild(line);
					$.each(unit.sort(byList), function () { tbody.appendChild(this); });
				});
			});
			shut();
		},
		// one line for each episode, or season pack, of a show, its releases are rows under it shown once it is
		// pressed; an episode with one release is that row alone. New today has one line for each show over its
		// episodes, a show of one episode is that episode alone. A line sorts by the cells of its newest release, and
		// in the release column by the 1st place of its releases
		grouped = function () {
			var tbody = table$.children('tbody')[0], by = {}, keys = [], shows = {}, order = [];
			$(tbody).children('tr.cache-grp').remove();
			$(tbody).children('tr').each(function () {
				var key = this.getAttribute('data-key');
				(by[key] || (keys.push(key), by[key] = [])).push(this);
			});
			$.each(keys, function (i, key) {
				by[key].sort(function (a, b) { return age(a) - age(b); });
				// in new today the tv source and id of the show of an episode, so a show line goes over its episodes; in other
				// tabs the episode itself
				var show = 'r' === tab ? key.split(':', 2).join(':') : key;
				(shows[show] || (order.push(show), shows[show] = [])).push(key);
			});
			$.each(order, function (i, show) {
				var eps = shows[show].sort(function (a, b) { return age(by[a][0]) - age(by[b][0]); }), deep = 1 < eps.length;
				deep && tbody.appendChild(groupLine(show, by[eps[0]][0], !0, firstPlace([].concat.apply([], $.map(eps, function (k) { return [by[k]]; })))));
				$.each(eps, function (j, key) {
					var rows = by[key], many = 1 < rows.length;
					many && $(tbody.appendChild(groupLine(key, rows[0], !1, firstPlace(rows)))).toggleClass('tablesorter-childRow cache-in-show', deep);
					$.each(rows, function () {
						this.classList.toggle('tablesorter-childRow', many || deep);
						this.classList.toggle('cache-sub', many && deep);
						// the show line over it names the show
						this.classList.toggle('cache-in-show', deep);
						tbody.appendChild(this);
					});
				});
			});
			shut();
			$(tbody).children('tr.cache-grp').each(function () { sum(this); });
		},
		// a row shows once the lines over it are open
		shut = function () {
			var showOn = !0, epKey = null, epOn = !0;
			table$.children('tbody').children('tr').each(function () {
				var key = this.getAttribute('data-key'), off = !1;
				if (!this.classList.contains('tablesorter-childRow')) {
					showOn = !0;
					epKey = null;
				}
				if (this.classList.contains('cache-grp-show')) {
					showOn = isOpen(key);
				} else if (this.classList.contains('cache-grp')) {
					off = !showOn;
					epKey = key;
					epOn = isOpen(key);
				} else {
					off = !showOn || key === epKey && !epOn;
				}
				this.classList.toggle('cache-shut', off);
			});
		},
		groupLine = function (key, newest, show, first) {
			var line = newest.cloneNode(true), sxe = newest.cells[2].textContent;
			line.className = 'cache-grp' + (show ? ' cache-grp-show' : '');
			line.setAttribute('data-key', key);
			$(line).find('[tabindex]').attr('tabindex', '-1');
			$.each(line.cells, function () {
				this.hasAttribute('data-text') || this.setAttribute('data-text', this.textContent.trim());
			});
			$.each(show ? [0, 2, 7, 8, 9] : [0, 7, 8, 9], function (i, n) {
				line.cells[n].textContent = '';
				line.cells[n].removeAttribute('data-hint');
			});
			first ? line.cells[3].setAttribute('data-pick', first) : line.cells[3].removeAttribute('data-pick');
			$(line.cells[3]).empty().append(
				$('<button type="button" class="cache-grp-btn" tabindex="-1">').attr('aria-expanded', String(isOpen(key))),
				$('<span class="cache-show-under grey-text">').text($(newest).find('.cache-show-under').text()
					+ (show ? '' : ' ' + (/x/.test(sxe) ? sxe : 'season ' + sxe + ' pack'))));
			return line;
		},
		// the text of a line, of its releases that match the filters; a show line, of the releases of its episodes
		sum = function (line) {
			var show = line.classList.contains('cache-grp-show'), key = line.getAttribute('data-key'), all = [],
				eps = {}, shown = {}, provs = {}, rows, lo, hi, top, text,
				// an unknown quality, 1 << 15 in common.py, is the least, not the best
				q = function (row) { return +row.getAttribute('data-q') % 32768; },
				part = function (some, every, word) {
					return (some < every ? some.toLocaleString() + ' of ' : '') + plural(every, word);
				};
			for (var row = line.nextElementSibling; row && row.classList.contains('tablesorter-childRow'); row = row.nextElementSibling) {
				if (show ? !row.classList.contains('cache-grp') : key === row.getAttribute('data-key')) all.push(row);
				else if (!show) break;
			}
			rows = $(all).not('.filtered').get();
			line.classList.toggle('filtered', !rows.length);
			if (!rows.length) return;
			$.each(all, function () { eps[this.getAttribute('data-key')] = 1; });
			$.each(rows, function () {
				shown[this.getAttribute('data-key')] = 1;
				provs[this.cells[0].getAttribute('data-text')] = 1;
				lo = lo && q(lo) <= q(this) ? lo : this;
				hi = hi && q(hi) >= q(this) ? hi : this;
				top = top && age(top) <= age(this) ? top : this;
			});
			text = part(rows.length, all.length, 'release');
			if (show) {
				text += ' in ' + part(Object.keys(shown).length, Object.keys(eps).length, 'episode');
			} else {
				text += ', ' + plural(Object.keys(provs).length, 'provider') + ', ' + lo.cells[6].textContent.trim();
				text += hi.cells[6].textContent.trim() === lo.cells[6].textContent.trim() ? '' : ' to ' + hi.cells[6].textContent.trim();
			}
			// the age of the newest release, and the best quality alone, a range in the narrow column would take two lines,
			// so the range is in the text of the line
			line.cells[5].textContent = top.cells[5].textContent;
			line.cells[5].setAttribute('data-hint', top.cells[5].getAttribute('data-hint'));
			line.cells[6].innerHTML = hi.cells[6].innerHTML;
			// a second line under an episode line: the status that keeps the episode from a search, once for all its
			// releases that share it, and, where the line does not show each candidate of the episode, as of another tab, a
			// filter, or more to fetch, how many it shows and its 1st pick; in by show, only this episode lists all of
			// it there, in another tab show all lists it in by show
			var cands = show ? 0 : +all[0].getAttribute('data-cands') || 0, candsIf = show ? 0 : +all[0].getAttribute('data-cands-if') || 0,
				cand$ = $(rows).not('.cache-ignored'),
				// a release of an episode not wanted or a show paused, or snatched, is taken if wanted
				candIf$ = cand$.filter(function () { return !!$(this).find('.cache-wanted-note, .cache-snatched-note').length; }),
				first = all[0].getAttribute('data-first') || '', firstShort = all[0].getAttribute('data-first-short') || first,
				more = '', sub$ = $('<span class="cache-grp-sub grey-text">'), notes = {}, note;
			cand$.each(function () { notes[$(this).find('.cache-wanted-note').text() || '-'] = 1; });
			notes = Object.keys(notes);
			// a note said once over the table is not said on a line
			note = 1 === notes.length && '-' !== notes[0] && notes[0] !== sharedNote && notes[0];
			var paged = !$('.cache-more').prop('hidden') && !($.tablesorter.getFilters(table$) || []).slice(2).join('');
			$(line).find('.cache-grp-sub').remove();
			$(all).each(function () {
				this.classList.toggle('cache-note-up', !!note && note === $(this).find('.cache-wanted-note').text());
			});
			note && sub$.append($(cand$[0]).find('.cache-wanted-note').clone());
			var gap = cand$.length < cands + candsIf;
			if (gap || 'w' === tab && first) {
				more = (gap ? [
					cands ? (cand$.length - candIf$.length).toLocaleString() + ' of ' + cands.toLocaleString() + ' to snatch' : '',
					candsIf ? candIf$.length.toLocaleString() + ' of ' + candsIf.toLocaleString() + ' if wanted' : '']
					.filter(Boolean).join(', ') + ' shown' + (paged ? ', more below' : '') : '')
					+ (first ? (gap ? ', ' : '') + '1st: ' + firstShort : '');
				sub$.append((note ? ', ' : '') + esc(more.replace(/1st: .*$/, '')), first
					? $('<span>').text('1st: ' + firstShort).attr('data-hint', first) : '', gap && pick$ && pick$.find('option[value="' + key.split(':', 2).join(':') + '"]').length
					? ' <button type="button" class="cache-grp-all btn btn-xs" tabindex="-1">' + ('show' === tab ? 'only this episode' : 'show all') + '</button>' : '');
			}
			(note || more) && $(line).find('.cache-grp-btn').after(sub$);
			$(line).find('.cache-grp-btn').text(text).attr('aria-label', [$(line).find('.cache-show-under').text(), text]
				.concat(note ? [note] : [], more ? [more] : [], ['newest ' + top.cells[5].textContent]).join(', '));
		},
		stripes = function () {
			// stripes in one pass by the filter's class, the zebra widget tests each row for :visible, a layout of a
			// thousand rows for each one
			var i = 0;
			table$.children('tbody').children('tr').each(function () {
				if (!this.classList.contains('filtered') && !this.classList.contains('cache-shut')) {
					this.classList.toggle('even', !(i % 2));
					this.classList.toggle('odd', !!(i++ % 2));
				}
			});
		},
		// rows of the cache endpoint added to the table, those already on it skipped, none once the tab or filters changed
		fetchRows = function (params, key) {
			return $.post(sgRoot + '/cache/rows', $.extend({_xsrf: Cookies.get('_xsrf')}, params), null, 'json').then(function (data) {
				var html = key !== query ? [] : $.map(data.rows, function (r) {
					if (loaded[r.id]) return null;
					loaded[r.id] = 1;
					return rowHtml(r);
				});
				data.added = html.length;
				data.before = data.rows.length ? data.rows[data.rows.length - 1].seq : '';
				if (html.length) {
					table$.children('tbody').append(html.join(''));
					grouped();
					table$.trigger('update', [!0]);
				}
				return data;
			});
		},
		// the filters of the table fetch from the whole cache, a provider by its button
		fetchFiltered = function (filters, more) {
			var prov$ = provs$.filter(function () { return $(this).data('prov') + '=' === filters[0]; }),
				params = {prov: prov$.data('pid') || '', name: filters[3] || '', show: filters[1] || '',
					quality: filters[6] || '', group: filters[7] || ''},
				none = '' === $.map(params, function (v) { return v; }).join(''), key;
			// every wanted release is on the page, a filter is of those; a show or provider tab waits for a pick
			if ('w' === tab || none && whole()) {
				$('.cache-more').prop('hidden', !0);
				settleNone();
				return;
			}
			// new today fetches from the releases of the last day
			'r' === tab && (params.age = '86400');
			var base = JSON.stringify(params);
			if (autoFetch && base !== autoFetch && !more) {
				// the rejects of a filter of no candidate go with it
				autoFetch = '';
				autoRejects = autoTab && none;
				showRej() || dropRejects();
			}
			params.ignored = showRej() ? '1' : '';
			key = JSON.stringify(params);
			if (key === query && !more) return settleNone();
			query = key;
			if (none && !more) {
				// no filter, more fetches the releases of the tab not in the first view
				total = totalAll = null;
				autoRejects = autoTab;
				$('.cache-more').prop('hidden', count() >= tabTotal());
				return settleNone();
			}
			more || $('.cache-more').prop('hidden', !0);
			// the count line says a search is in hand, and so does the live line
			$('.cache-count').text('searching\u2026');
			said$.text('searching');
			none && (params.rest = 'r' === tab ? 'r' : '1');
			more && (params.before = next.before || '');
			fetchRows(params, key).done(function (data) {
				if (key !== query) return;
				if (!showRej() && !more && 0 === data.total && 0 < data.total_all) {
					// no candidate matches, its rejects are fetched to show them with their reasons
					autoRejects = !0;
					autoFetch = base;
					query = '';
					fetchFiltered(filters);
					return;
				}
				// with the rejects shown, a filter of rejects alone is known by its count of candidates
				showIgnored && !more && (autoRejects = 0 === data.candidates && 0 < data.total_all);
				none || more || (total = data.total, totalAll = data.total_all);
				next = data;
				$('.cache-more').prop('hidden', !data.more);
				table$.trigger('filterEnd', [table$[0].config]);
				said$.text((more ? data.added + ' more, ' : '') + $('.cache-count').text());
			}).fail(function () {
				if (key !== query) return;
				// the rows on the page stay, the same filter or more asks again
				query = '';
				$('.cache-none').prop('hidden', !0);
				$('.cache-count').text('SickGear did not answer, try again');
				said$.text($('.cache-count').text());
			});
		},
		// a filter that matches no release says so once the rows that can match are all on the page, not while a search is
		// in hand; then the count line is blank and its buttons hidden, the empty table has its own
		settleNone = function () {
			var none = '' !== ($.tablesorter.getFilters(table$) || []).join('')
				&& !table$.children('tbody').children('tr:not(.cache-grp, .filtered)').length;
			$('.cache-none').prop('hidden', !none);
			if (none) {
				$('.cache-count').text('');
				$('.cache-match .btn').prop('hidden', !0);
				said$.text($('.cache-none-text').text());
			}
		},
		// the table holds the rows of the first view in the tab alone, the rows fetched dropped
		fill = function () {
			var tbody$ = table$.children('tbody');
			tbody$.children('tr.cache-fetched, tr.cache-grp').remove();
			tbody$.children('tr').detach();
			var view$ = $(rows).filter('[data-cat~="' + tab + '"]');
			// a tab of rejects alone, so shown whatever the choice to show rejects
			autoTab = !!view$.length && !view$.not('.cache-ignored').length;
			autoRejects = autoTab;
			autoFetch = '';
			tbody$.append(view$.filter(showRej() ? '*' : ':not(.cache-ignored)'));
			grouped();
			loaded = {};
			tbody$.find('.cache-name').each(function () { loaded[this.getAttribute('data-id')] = 1; });
		},
		// the rejects fetched for a filter of no candidate dropped from the table, once the filter is another
		dropRejects = function () {
			var gone$ = table$.children('tbody').children('tr.cache-fetched.cache-ignored');
			if (!gone$.length) return;
			gone$.each(function () { delete loaded[$(this).find('.cache-name').attr('data-id')]; }).remove();
			grouped();
			table$.trigger('update', [!0]);
		},
		// every filter cleared, the table is the first view of the tab again, the rows fetched for a filter dropped so
		// the counts are true; tablesorter takes all filters empty as no change and would keep the last filter's rows
		// hidden, and with no filter before, as a tab moved to, would not end a filter to count its rows
		reset = function (quiet, then) {
			clearTimeout(timer);
			fill();
			total = totalAll = null;
			query = '';
			next = {};
			said$.text(quiet ? '' : 'filters cleared');
			table$.trigger('update', [!0, function () {
				table$.triggerHandler('filterReset');
				table$.trigger('filterEnd', [table$[0].config]);
				then && then();
			}]);
		},
		setFilters = function (filters) {
			'' === filters.join('') ? reset() : $.tablesorter.setFilters(table$, filters, !0);
		},
		copyTip = function (btn$) {
			return $('<span>').append($('<span>').text(btn$.attr('data-when')), '<br>',
				$('<span>').text('press to copy: ' + btn$.attr('data-tip')));
		},
		// the table is one stop of the tab key, the arrow keys move in it; the stop is one of the stops of a row, see below
		stop = function (el) {
			table$.find('tbody [tabindex="0"]').attr('tabindex', '-1');
			$(el).attr('tabindex', '0');
		},
		firstStop = function () {
			var cur = table$.find('tbody [tabindex="0"]');
			if (!cur.length || cur.closest('tr').is('.filtered, .cache-shut'))
				stop(table$.children('tbody').children('tr:not(.filtered)').first().find('.cache-name, .cache-grp-btn'));
		};
	table$.find('thead th').each(function () {
		// the filter row hides the same columns as the header on a narrow screen
		narrow.push((/col-x?wide/.exec(this.className) || [''])[0]);
		heads.push($(this).text().trim().toLowerCase());
	});

	fill();

	// a release sorts by the place a search takes it in as a number, one with none after those with one; the sorter
	// filters a row under a line by the value of this parser, so such a row keeps the name to filter by, and the
	// release filter matches the name of a row in data-text, as the parser is not marked parsed
	$.tablesorter.addParser({id: 'cache-pick', is: function () { return !1; }, parsed: !1, type: 'numeric',
		format: function (s, table, cell) {
			return cell.parentNode.classList.contains('tablesorter-childRow') ? s : place(cell.parentNode) || '';
		}});

	// each text filter has a clear button inside it while it has text, and Esc clears it, as the find box of view-log
	var clearIcon = '<svg viewBox="0 0 16 16" width="12" height="12" aria-hidden="true" focusable="false"><path d="M4 4l8 8M12 4l-8 8" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"/></svg>',
		clearFilter = function (input$) {
			var filters = $.tablesorter.getFilters(table$) || [];
			filters[+input$.attr('data-column')] = '';
			input$.next('.cache-filter-clear').prop('hidden', !0);
			setFilters(filters);
		},
		syncClears = function () {
			table$.find('input.tablesorter-filter:not(.disabled)').each(function () {
				$(this).next('.cache-filter-clear').prop('hidden', !this.value);
			});
		};
	table$.on('filterInit', function () {
		table$.find('input.tablesorter-filter:not(.disabled)').each(function () {
			var input$ = $(this);
			input$.wrap('<span class="cache-filter-box"></span>').after(
				$('<button type="button" class="cache-filter-clear" data-hint="clear filter (Esc)" hidden></button>')
					.attr('aria-label', 'clear ' + (input$.attr('placeholder') || 'filter')).html(clearIcon));
		});
		// the count and more of the first view, a filter row with no filter does not search
		setTimeout(function () { table$.trigger('filterEnd', [table$[0].config]); }, 0);
	}).on('input', 'input.tablesorter-filter', function () {
		$(this).next('.cache-filter-clear').prop('hidden', !this.value);
		// the last text deleted by hand is a clear
		var filters = $.tablesorter.getFilters(table$) || [];
		filters[+$(this).attr('data-column')] = this.value;
		'' === filters.join('') && reset();
	}).on('keydown', 'input.tablesorter-filter', function (e) {
		if ('Escape' === e.key && this.value) {
			e.preventDefault();
			clearFilter($(this));
		}
	}).on('click', '.cache-filter-clear', function () {
		var input$ = $(this).prev('input');
		clearFilter(input$);
		input$.trigger('focus');
	}).on('filterEnd', syncClears);

	// the table reaches to the bottom of the window and scrolls in itself, the site footer is below the fold, as the log
	// pane of view-log does
	var pane = document.getElementById('cache-pane'),
		fit = function () {
			if (!pane) return;
			var top = pane.getBoundingClientRect().top + window.pageYOffset,
				height = window.innerHeight - top - 12,
				// a short window, or one with little room left by the lines over the table, scrolls the page instead
				off = 600 > window.innerHeight || 250 > height;
			pane.classList.toggle('cache-pane-off', off);
			pane.style.height = off ? '' : height + 'px';
		};
	fit();
	// the lines over the table can change height, the list of shows once drawn, the count of a filter once shown, a tab
	$(window).on('load resize', fit);
	window.ResizeObserver && pane && $('#cache-use, .cache-tabs, .cache-top').each(function () {
		new ResizeObserver(fit).observe(this);
	});
	table$.on('tablesorter-initialized filterEnd', function () { setTimeout(fit, 0); });

	table$.on('filterEnd', function (e, config) {
		var filters = $.tablesorter.getFilters(this) || [], used = '' !== filters.join(''),
			// each filter named, a column of it can be hidden on a narrow screen
			names = $.map(filters, function (f, i) {
				return f ? (i ? heads[i] + ' ' + f : 'provider ' + (provs$.filter(function () {
					return $(this).data('prov') + '=' === f; }).attr('data-name') || f)) : null;
			});
		// one show picked in by show: its column is left out, as each row names it, and a note that all its candidates
		// share is said once over the table, not on each line
		var oneShow = 'show' === tab && /^".+"$/.test(filters[1] || ''), shared = {},
			cands$ = table$.children('tbody').children('tr:not(.cache-grp, .filtered, .cache-ignored)');
		table$.toggleClass('cache-one-show', oneShow);
		oneShow && cands$.each(function () { shared[$(this).find('.cache-wanted-note').text() || '-'] = 1; });
		shared = Object.keys(shared);
		sharedNote = oneShow && 1 < cands$.length && 1 === shared.length && '-' !== shared[0] ? shared[0] : '';
		table$.toggleClass('cache-note-shared', !!sharedNote);
		$('.cache-shared-note').prop('hidden', !sharedNote).empty()
			.append(sharedNote ? cands$.first().find('.cache-wanted-note').clone().attr('tabindex', '0') : '');
		table$.find('tbody tr.cache-grp').each(function () { sum(this); });
		// shown of those the cache holds that match, once fetched, else of those on the page; with no filter, of all;
		// the sorter counts the lines of episodes as rows
		var rows$ = table$.children('tbody').children('tr:not(.cache-grp, .filtered)'), episodes = {}, shows = {};
		rows$.each(function () {
			episodes[this.getAttribute('data-key')] = 1;
			shows[this.getAttribute('data-key').split(':', 2).join(':')] = 1;
		});
		var shown = used ? rows$.length : count(), rejShown = rows$.filter('.cache-ignored').length,
			of = used ? (null === total ? count() : Math.max(total, shown)) : tabTotal(),
			left = Math.max(0, of - shown),
			// the rejects left out, of those that match once fetched, else of the tab once counted
			hidden = showRej() ? 0 : used ? null === total ? 0 : totalAll - total
				: hiddenOf(tabs$.filter('[aria-selected="true"]').find('.cache-n')) || 0,
			// a filter of new today searches the last day alone, it says so
			scope = 'r' === tab && used ? ' of the last day' : '',
			matches = used ? ' that match ' + names.join(', ') : '';
		$('.cache-count').text(!used && whole() || used && !shown ? '' : plural(shown, autoRejects ? 'reject' : 'release') + ' in '
			+ plural(Object.keys(episodes).length, 'episode')
			// new today has a line for each show
			+ ('r' === tab ? ' of ' + plural(Object.keys(shows).length, 'show') : '') + ' shown of ' + of.toLocaleString()
			+ scope + matches + (0 < hidden ? ', ' + plural(hidden, 'reject') + ' hidden' : '')
			// with the rejects shown, how many of them are
			+ (showIgnored && !autoRejects && rejShown ? ', ' + rejShown.toLocaleString() + ' of them rejects' : '')
			// a tab or a filter with rejects alone shows them
			+ (autoRejects && shown ? ', no candidates, so the rejects are shown with their reasons' : ''));
		$('.cache-none-text').text('no release' + scope + matches.replace(' that match', ' matches'));
		$('.cache-wider').prop('hidden', 'r' !== tab || !used);
		// the endpoint sends 100 a page, page_size of Cache in webserve.py
		$('.cache-more').text(100 < left ? '100 more (' + left.toLocaleString() + ' left)' : left + ' more');
		// an empty table says so once the search is done, see settleNone
		$('.cache-none').prop('hidden', !0);
		// one clear button, that of the empty table when it shows; expand all with lines to open, the rejects toggle
		// once a show or provider is picked
		$('.cache-match .cache-reset').prop('hidden', !used || 0 === shown);
		allBtn$.prop('hidden', !table$.find('tbody tr.cache-grp').length);
		// the page shows the rejects of a tab or a filter with no candidate, the choice to show them is not asked; the
		// toggle names the rejects the count line says are hidden, once known
		var known = showRej() || (used ? null !== total : null !== hiddenOf(tabs$.filter('[aria-selected="true"]').find('.cache-n')));
		ignoredBtn$.toggleClass('cache-auto-off', autoRejects && !showIgnored)
			.text(showIgnored ? 'hide rejects' : 'show rejects' + (known ? ' (' + hidden.toLocaleString() + ')' : ''))
			.prop('hidden', autoRejects || !showIgnored && known && !hidden || !used && whole());
		// a show filter of one whole name, as a pick sets it, in another tab than by show shows as a chip that clears it;
		// a tab says it is filtered while a filter applies, each tab while a text filter goes with a tab change
		var one = 'show' !== tab && /^"(.+)"$/.exec(filters[1] || '');
		$('.cache-chips').prop('hidden', !one).find('.cache-chip-name').text(one ? one[1] : '');
		tabs$.each(function () {
			$(this).find('.cache-filtered').prop('hidden', !(filters.slice(1).join('')
				|| filters[0] && 'true' === this.getAttribute('aria-selected')));
		});
		used && !shown && $('.cache-match .btn').prop('hidden', !0);
		// a show or provider tab before a pick, a line in the pane says how to list its releases
		$('.cache-hint').text({show: 'pick a show above', prov: 'press a provider above'}[tab] || '').prop('hidden', used || !whole());
		provs$.each(function () {
			$(this).attr('aria-pressed', String(filters[0] === $(this).data('prov') + '='));
		});
		clearTimeout(timer);
		timer = setTimeout(function () { fetchFiltered(filters); }, 400);
	}).on('tablesorter-initialized sortEnd', orderChildren).on('sortEnd', keepSort).on('tablesorter-initialized sortEnd filterEnd', function () {
		stripes();
		firstStop();
	}).tablesorter({
		widgets: ['filter'],
		sortList: tabSort(),
		// the provider cell holds an image, the sorter would read its alt, the provider name, not the id in data-text that
		// the provider buttons filter by; a name of digits, as a show 12 12 12, would make the sorter read a column of
		// names as numbers, and a release under a line is filtered by that number
		headers: {0: {sorter: 'text'}, 1: {sorter: 'text'}, 3: {sorter: 'cache-pick'}, 6: {sorter: 'text'},
			7: {sorter: 'text'}, 8: {sorter: 'text'}},
		// a filter matches the rows under a line, the line shows with those that match
		widgetOptions: {filter_cellFilter: narrow, filter_childRows: !0, filter_childByColumn: !0, filter_childWithSibs: !1,
			// the words of a filter in place of the sorter's own forms; a show picked from the list is its whole name in
			// quotes, the sorter matches that; a longer word with ! can show rows a shorter one hid, so each filter
			// searches all rows, not only those shown
			filter_functions: {1: function (e, n, f) { return /^".+"$/.test(f) ? null : wordsMatch(e, f); },
				3: function (e, n, f) { return wordsMatch(e, f); }, 6: function (e, n, f) { return wordsMatch(e, f); },
				7: function (e, n, f) { return wordsMatch(e, f); }},
			filter_searchFiltered: !1}
	});

	// the releases a search would not pick shown greyed with the reason, or left out with the counts of the rest; the rows
	// of the tab and those fetched for its filters made again
	// each count is of all the releases, once counted those a search takes now and those it takes if wanted follow it,
	// a part of none left out
	var ignoredBtn$ = $('.cache-show-ignored'), candidates = function (now, ifw) {
			return [now ? now.toLocaleString() + ' to snatch' : '', ifw ? ifw.toLocaleString() + ' if wanted' : '']
				.filter(Boolean).join(', ') || 'none to snatch';
		},
		counts = function () {
			$('.cache-n[data-pass]').each(function () {
				$(this).nextAll('.cache-pass').text(', ' + candidates(+this.getAttribute('data-now'), +this.getAttribute('data-ifw')));
			});
		},
		// a count of the server, those a search takes now and those it takes if wanted, set on an element
		setCount = function (el$, n) {
			n = n || [0, 0];
			el$.attr({'data-pass': n[0] + n[1], 'data-now': n[0], 'data-ifw': n[1]});
		},
		// the candidates of each tab, provider and show, counted apart, as each release of the cache is checked;
		// the page does not wait for it, the counts are of the cache, not of a filter or the choice to show rejects
		fetchCounts = function () {
			$.post(sgRoot + '/cache/counts', {_xsrf: Cookies.get('_xsrf')}, null, 'json').done(function (data) {
				tabs$.each(function () { setCount($(this).find('.cache-n'), data.tabs[this.getAttribute('data-tab')]); });
				provs$.each(function () { setCount($(this).find('.cache-n'), data.provs[$(this).attr('data-pid')]); });
				pick$.find('option[value!=""]').each(function () {
					var n = data.shows[this.value] || [0, 0];
					this.text = this.getAttribute('data-head') + ', ' + candidates(n[0], n[1]) + this.getAttribute('data-tail');
				});
				// the list keeps the text of each option it drew, it is drawn again
				pick$.hasClass('select2-hidden-accessible') && pick$.select2('destroy').select2(pickOpts);
				counts();
				table$.trigger('filterEnd', [table$[0].config]);
			});
		};
	ignoredBtn$.on('click', function () {
		showIgnored = !showIgnored;
		try {
			localStorage.setItem('sg-cache-show-ignored', showIgnored ? '1' : '');
		} catch (e) {}
		counts();
		clearTimeout(timer);
		fill();
		total = totalAll = null;
		query = '';
		next = {};
		said$.text(showIgnored ? 'rejects shown' : 'rejects hidden');
		table$.trigger('update', [!0, function () { table$.trigger('filterEnd', [table$[0].config]); }]);
	});

	$('.cache-reset').on('click', function () {
		whole() && keep(tab, '');
		reset();
	});

	// expand or collapse all lines, the choice is kept in this browser for the next visit
	var allBtn$ = $('.cache-open-all'), setAll = function (on, keep) {
		allOpen = on;
		open = {};
		allBtn$.text(on ? 'collapse all' : 'expand all');
		table$.find('.cache-grp-btn').attr('aria-expanded', String(on));
		shut();
		stripes();
		if (!keep)
			try {
				localStorage.setItem('sg-cache-open-all', on ? '1' : '');
			} catch (e) {}
	};
	allBtn$.on('click', function () { setAll(!allOpen); });
	try {
		localStorage.getItem('sg-cache-open-all') && setAll(!0, !0);
	} catch (e) {}

	// the show or provider picked last, kept in this browser; a value to keep, or none to read it
	var keep = function (name, value) {
		try {
			if (undefined === value)
				return localStorage.getItem('sg-cache-pick-' + name) || '';
			localStorage.setItem('sg-cache-pick-' + name, value);
		} catch (e) {}
		return '';
	};
	// a tab shows its part of the cache, its filters cleared; one stop of the tab key, the arrow keys move between tabs
	// and show the one moved to
	// the text filters of a tab, of show, release, quality and group, go with it to the next tab; a provider pressed is
	// of the provider tab alone; with none of a show, the show picked last there is picked again
	var pickTab = function (tab$, carry) {
		var carried = !1 === carry ? [] : ($.tablesorter.getFilters(table$) || []).slice(), quoted;
		carried[0] = '';
		tabs$.attr({'aria-selected': 'false', tabindex: '-1'});
		tab$.attr({'aria-selected': 'true', tabindex: '0'});
		tab = tab$.attr('data-tab');
		table$.trigger('sorton', [tabSort()]);
		$('#cache-panel').attr('aria-labelledby', tab$.attr('id'));
		$('.cache-note').text(tab$.attr('data-note'));
		counts();
		$('.cache-top [data-tab]').each(function () { this.hidden = tab !== this.getAttribute('data-tab'); });
		// the show or provider picked last in this browser, picked again once the reset is done
		var last = keep(tab);
		reset(!0, function () {
			'' === carried.join('') || $.tablesorter.setFilters(table$, carried, !0);
			if ('show' === tab) {
				// a show filter of one whole name, as a pick sets it, is the pick of the list
				quoted = /^"(.+)"$/.exec(carried[1] || '');
				quoted ? pick$.val(pick$.find('option').filter(function () {
					return $('<span>').html(this.getAttribute('data-name') || '').text() === quoted[1]; }).val() || '')
					.trigger('change.select2')
				: !carried[1] && last && pick$.find('option[value="' + last + '"]').length && pick$.val(last).trigger('change');
			}
			'prov' === tab && last && provs$.filter(function () { return String($(this).data('prov')) === last; }).trigger('click');
		});
	};
	tabs$.on('click', function () {
		'true' === $(this).attr('aria-selected') || pickTab($(this));
	}).on('keydown', function (e) {
		var n = tabs$.length, i = tabs$.index(this),
			to = {ArrowRight: i + 1, ArrowLeft: i - 1 + n, Home: 0, End: n - 1}[e.key];
		if (undefined === to) return;
		e.preventDefault();
		pickTab(tabs$.eq(to % n).trigger('focus'));
	});

	// a provider button of the provider tab shows its releases alone, a second press shows all again
	provs$.on('click', function () {
		var filters = $.tablesorter.getFilters(table$) || [], want = $(this).data('prov') + '=';
		filters[0] = want === filters[0] ? '' : want;
		'prov' === tab && keep('prov', filters[0] ? String($(this).data('prov')) : '');
		setFilters(filters);
	});

	$('.cache-more').on('click', function () {
		fetchFiltered($.tablesorter.getFilters(table$) || [], !0);
	});

	// a show picked from the list over the table narrows the table to it, by the whole name, as a typed filter does
	var pick$ = $('#cache-group-pick'), pickOpts = {width: '100%', dropdownAutoWidth: !0}, pendingRelease = '';
	// a set width, the select2 box takes the width of the menu, which a browser with the customizable select makes that of
	// the chosen text
	pick$.select2(pickOpts).on('change', function () {
		var filters = $.tablesorter.getFilters(table$) || [], name = pick$.find('option:selected').attr('data-name');
		filters[1] = name ? '"' + $('<span>').html(name).text() + '"' : '';
		// the episode of only this episode or show all of a line, alone
		pendingRelease && (filters = [filters[0], filters[1], '', pendingRelease]);
		pendingRelease = '';
		'show' === tab && keep('show', pick$.val() || '');
		setFilters(filters);
	});
	// the drawn list is taller than the select it replaces, the pane is fitted again under it
	fit();
	counts();
	// asked once the page is drawn
	setTimeout(fetchCounts, 0);
	table$.on('filterEnd', function () {
		// a show filter typed or cleared, the list follows it
		var show = ($.tablesorter.getFilters(this) || [])[1] || '', opt$ = pick$.find('option:selected');
		if (opt$.val() && show !== '"' + $('<span>').html(opt$.attr('data-name')).text() + '"')
			pick$.val('').trigger('change.select2');
	});

	// the headings are one stop of the tab key, the arrow keys move between them, Enter sorts by the one in focus, as the
	// sorter does
	var heads$ = table$.find('thead tr:first-child th'), head$ = heads$.first(),
		headStop = function () {
			heads$.attr('tabindex', '-1');
			head$.attr('tabindex', '0');
		};
	headStop();
	// an update of the sorter makes each heading a stop again
	table$.on('updateComplete', headStop).on('keydown', 'thead tr:first-child th', function (e) {
		var to$ = 'ArrowRight' === e.key ? $(this).nextAll(':visible').first()
			: 'ArrowLeft' === e.key ? $(this).prevAll(':visible').first() : $();
		if (to$.length) {
			e.preventDefault();
			head$ = to$;
			headStop();
			head$.trigger('focus');
		}
	});

	$('.cache-skip').on('click', function (e) {
		e.preventDefault();
		table$.find('tbody [tabindex="0"]').trigger('focus');
	});

	// show all, or only this episode in by show, lists each release of the episode of a line: its show picked in the by
	// show tab, the release filter set to the episode as its 1st pick names it, e.g. s02e02 or 2x02, else as s02e02, the
	// other text filters cleared
	table$.on('click', '.cache-grp-all', function () {
		var line$ = $(this).closest('tr'), key = line$.attr('data-key').split(':'), show = key.slice(0, 2).join(':'),
			first = line$.nextAll('tr[data-first]').first().attr('data-first') || '',
			pad = function (n) { return (10 > +n ? '0' : '') + +n; };
		pendingRelease = ((/s\d+e\d+/i.exec(first) || /\b\d+x\d+\b/i.exec(first)
			|| ['s' + pad(key[2]) + 'e' + pad(key[3].split(',')[0])])[0]).toLowerCase();
		keep('show', show);
		'show' === tab ? pick$.val(show).trigger('change') : pickTab(tabs$.filter('[data-tab="show"]'), !1);
	});

	// the chip of a show filter clears it alone
	$('.cache-chip').on('click', function () {
		var filters = $.tablesorter.getFilters(table$) || [];
		filters[1] = '';
		setFilters(filters);
	});

	// a filter of new today searches the last day, this searches all the cache holds, the filters kept
	$('.cache-wider').on('click', function () {
		pickTab(tabs$.filter('[data-tab="show"]'));
	});

	table$.on('click', '.cache-grp-btn', function () {
		var line$ = $(this).closest('tr'), key = line$.attr('data-key'), on = !isOpen(key);
		open[key] ? delete open[key] : open[key] = 1;
		$(this).attr('aria-expanded', String(on));
		shut();
		stripes();
	});

	// a row under the pointer or the keys tints the line it is under too, to tell which episode or show it is of
	var owner = function (row$) {
		return row$.hasClass('cache-sub') ? row$.prevAll('tr.cache-grp:not(.cache-grp-show)').first()
			: row$.hasClass('cache-in-show') ? row$.prevAll('tr.cache-grp-show').first()
			: row$.hasClass('tablesorter-childRow') ? row$.prevAll('tr.cache-grp').first() : $();
	};
	$.each({mouseover: 'mouseout', focusin: 'focusout'}, function (on, off) {
		var hot = 'cache-hot-' + on;
		table$.on(on, 'tbody > tr', function () {
			table$.find('tr.' + hot).removeClass(hot);
			owner($(this)).addClass(hot);
		}).on(off, 'tbody > tr', function () {
			table$.find('tr.' + hot).removeClass(hot);
		});
	});

	// the stops of a row, left to right: its show link, the name or line button, the notes and the button of a line
	var stopsSel = '.col-show a, .cache-name, .cache-grp-btn, td.col-name-cache > a, .cache-grp-sub a, .cache-grp-all',
		stops = function (row$) {
			return row$.find(stopsSel).filter(function () {
				return !(row$.hasClass('cache-in-show') && $(this).closest('td').hasClass('col-show')) && $(this).is(':visible');
			});
		};
	table$.on('focusin', stopsSel, function () {
		stop(this);
	}).on('keydown', stopsSel, function (e) {
		var row$ = $(this).closest('tr'), show = $(this).closest('td').hasClass('col-show'), to$, all$, i;
		switch (e.key) {
			case 'ArrowDown':
				to$ = row$.nextAll('tr:not(.filtered, .cache-shut)').first();
				break;
			case 'ArrowUp': to$ = row$.prevAll('tr:not(.filtered, .cache-shut)').first(); break;
			case 'Home': to$ = row$.siblings('tr:not(.filtered, .cache-shut)').addBack().first(); break;
			case 'End': to$ = row$.siblings('tr:not(.filtered, .cache-shut)').addBack().last(); break;
			// along the row, from the show link to the name, its notes and the button of a line, and back
			case 'ArrowRight':
			case 'ArrowLeft':
				all$ = stops(row$);
				i = all$.index(this) + ('ArrowRight' === e.key ? 1 : -1);
				e.preventDefault();
				0 <= i && i < all$.length && all$.eq(i).trigger('focus');
				return;
			default: return;
		}
		e.preventDefault();
		to$ = show && !to$.hasClass('cache-in-show') && to$.find('.col-show a').length ? to$.find('.col-show a') : to$.find('.cache-name, .cache-grp-btn');
		to$.length && to$.trigger('focus');
	});

	// the part of the pane under its sticky headings, a tip of a release stays in it, not over the headings or the lines
	// over the table; the viewport of qtip adds the scroll of an element, so the box is given as an element unscrolled
	var tipBox$ = $(pane);
	tipBox$.offset = function () {
		var off = pane.classList.contains('cache-pane-off'),
			top = off ? 0 : Math.max(0, table$.children('thead')[0].getBoundingClientRect().bottom);
		return {top: top + window.pageYOffset, left: pane.getBoundingClientRect().left + window.pageXOffset};
	};
	tipBox$.outerHeight = function () {
		return (pane.classList.contains('cache-pane-off') ? window.innerHeight
			: Math.min(window.innerHeight, pane.getBoundingClientRect().bottom)) - tipBox$.offset().top + window.pageYOffset;
	};
	tipBox$.scrollTop = tipBox$.scrollLeft = function () { return 0; };

	// a tip is made when first wanted, not one for each row as the page opens; each tip of the page is a qtip from
	// data-hint, a title would show the browser tip
	$('#cache-panel').on('mouseenter focusin', '.cache-name, [data-hint]', function (e) {
		$(this).qtip({
			overwrite: !1,
			content: {text: function () { return $(this).attr('data-tip') ? copyTip($(this)) : $(this).attr('data-hint'); }},
			show: {solo:true, event:'mouseenter focusin', ready:true},
			hide: {event:'mouseleave focusout'},
			position: $(this).hasClass('cache-name')
				// under the row, or over it when there is no room under it, not on the cells it tells of
				? {viewport:tipBox$, target:$(this).closest('td'), my:'top center', at:'bottom center', adjust:{method:'shift flip'}}
				: $(this).hasClass('addQTip') ? {viewport:$(window), my:'right center', adjust:{ y: -10, x: -15 }}
				// under a cell or a button, as the tips of view-log, a tip over it would be under the pointer and shut
				: {viewport:$(window), my:'top center', at:'bottom center'},
			style: {classes:'qtip-dark qtip-rounded qtip-shadow'},
			// a tip of the same text as a show or group cell shows only while the cell cuts it short
			events: {show: function (ev, api) {
				var cell = api.target.closest('td')[0];
				cell && api.target.text() === api.target.attr('data-hint') && cell.scrollWidth <= cell.clientWidth && ev.preventDefault();
			}}
		}, e);
	}).on('mouseenter', '.select2-selection__rendered', function () {
		// the show list box titles its choice, the name it shows
		this.removeAttribute('title');
	});

	// a click on a line, not on its show link, opens or shuts it as its button does; a click on a release, not on a
	// control, moves the keys to its name without a copy; a drag that selects text is neither
	table$.on('click', 'tbody > tr', function (e) {
		var sel = window.getSelection(), btn$ = $(this).find('.cache-grp-btn');
		if ($(e.target).closest('a, button, input, select, textarea, label').length
			|| !sel.isCollapsed && sel.containsNode(this, !0))
			return;
		btn$.length ? btn$.trigger('focus').trigger('click') : $(this).find('.cache-name').trigger('focus');
	});

	table$.on('click', '.cache-name', function () {
		// the page holds no key, the whole link is fetched only to copy it
		var btn$ = $(this), done = function (failed) {
			var text = 'string' === typeof failed ? 'copy failed, ' + failed : 'copied';
			btn$.qtip('option', 'content.text', text);
			said$.text(text + ', ' + btn$.text());
			setTimeout(function () { btn$.qtip('option', 'content.text', copyTip(btn$)); }, failed ? 4000 : 1500);
		};
		$.post(sgRoot + '/cache/link', {_xsrf: Cookies.get('_xsrf'), rid: btn$.attr('data-id')}, null, 'json').done(function (data) {
			var url = data && data.url, select = function () {
				// a page not on https has no clipboard api
				var box$ = $('<textarea>').val(url).appendTo(document.body).trigger('select'),
					copied = document.execCommand('copy');
				box$.remove();
				btn$.trigger('focus');
				// a browser can refuse a copy once the fetch has taken the click away, then the link is shown to copy
				copied || window.prompt('copy the link', url);
				done(!copied && 'the browser did not allow it');
			};
			if (!url)
				return done('the release is no longer in the cache, reload the page');
			navigator.clipboard && window.isSecureContext ? navigator.clipboard.writeText(url).then(done, select) : select();
		}).fail(function () { done('SickGear did not answer, try again'); });
	});
});
