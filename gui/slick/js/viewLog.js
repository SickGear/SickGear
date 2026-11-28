/** @namespace $.SickGear.Root */
// the view-log page: the log pane fills the window and scrolls on its own, new log lines are pushed to it by the
// server as they are written, it follows them at the bottom until the view is scrolled up or paused.
// The bar: find marks each match and steps through them, or shows only the lines that match; a source shows the lines of
// one thread; the events menu shows only the lines of the flows of the kinds and events picked, from an index the
// server keeps of the whole log file; the jump buttons step through the errors, warnings, snatches and events shown.
// Scrolled to its top, the pane loads the lines before; it holds a set number of lines and lets go of the lines at the
// other end, so the page uses no more however far back it goes
$(function(){
	var pane$ = $('#log-pane'), pane = pane$[0];
	if (!pane)
		return;
	var cap = 2000, lines = +pane$.data('lines') || 1000, follow = !0, fresh = 0, source = null, thread = '', jumped = {},
		find = {text: '', only: !1, hits: [], at: -1},
		offset = +pane$.data('offset'), level = pane$.data('level'), levelVar = pane$.data('level-var'),
		follow$ = $('#log-follow'), wrap$ = $('#log-wrap'), count$ = $('#log-count'), state$ = $('#log-state'),
		retry$ = $('#log-retry'), find$ = $('#log-find'), findOnly$ = $('#log-find-only'), findCount$ = $('#log-find-count'),
		findPrev$ = $('#log-find-prev'), findNext$ = $('#log-find-next'), source$ = $('#log-source'),
		related$ = $('#log-related'), relatedText$ = $('#log-related-text'), relatedKind$ = $('#log-related-kind'),
		event$ = $('#log-event'), window$ = $('#log-window'), root = $.SickGear.Root,
		jumps = {error: $('#log-errors'), warning: $('#log-warnings'), snatch: $('#log-snatches'), anchor: $('#log-anchors')},
		words = {error: 'error', warning: 'warning', snatch: 'snatch', anchor: 'event'},
		rxSnatch = /Downloading (\S+) from /;

	// the pane takes the height the window has left, so the page itself does not scroll; the height of the page content
	// is not held to the window, so the pane grows in a taller window too, and a second pass takes the reflow of a
	// narrower or wider window
	function fit(){
		for (var n = 0; 2 > n; n++){
			var spare = window.innerHeight - document.documentElement.getBoundingClientRect().height;
			pane.style.height = Math.max(200, pane.getBoundingClientRect().height + spare) + 'px';
		}
	}

	function entries(){
		return pane.querySelectorAll('.log-entry');
	}

	function shown(sel){
		return pane.querySelectorAll((sel || '.log-entry') + ':not(.log-hide)');
	}

	function atBottom(){
		return 30 > pane.scrollHeight - pane.scrollTop - pane.clientHeight;
	}

	function toBottom(){
		pane.scrollTop = pane.scrollHeight;
	}

	// an element centred in the pane, and a find match also across, by scrolling the pane alone, not the page
	function reveal(el, across){
		var p = pane.getBoundingClientRect(), b = el.getBoundingClientRect();
		pane.scrollTop += b.top - p.top - (pane.clientHeight - b.height) / 2;
		if (across)
			pane.scrollLeft += b.left - p.left - (pane.clientWidth - b.width) / 2;
		else if (b.left < p.left || b.left > p.left + pane.clientWidth)
			pane.scrollLeft = 0;
	}

	function plural(n, word){
		return n + ' ' + word + (1 === n ? '' : ('h' === word.slice(-1) ? 'es' : 's'));
	}

	function showState(){
		if (source)
			state$.text(follow ? 'live' : (fresh ? fresh + ' new' : 'paused'));
		// another word can wrap the bar to more rows, the pane takes what is left
		fit();
	}

	function setFollow(on){
		follow = on;
		follow$.text(on ? 'Pause' : 'Follow').attr('aria-pressed', on ? 'true' : 'false');
		if (on){
			fresh = 0;
			toBottom();
		}
		showState();
	}

	// --- what is shown: a source, and with "only matches" the lines found
	function filter(nodes){
		var text = find.only && find.text.toLowerCase();
		Array.prototype.forEach.call(nodes, function(el){
			var hide = (thread && thread !== el.getAttribute('data-thread'))
				|| (text && -1 === el.textContent.toLowerCase().indexOf(text));
			el.classList.toggle('log-hide', !!hide);
		});
		// the restart dividers stand between lines that a filter may hide, so they go too
		pane$.toggleClass('log-filtered', !!(thread || text));
	}

	function showCount(){
		var els = entries(), all = els.length, n = shown().length,
			first = all && els[0].querySelector('.log-time'), last = all && els[all - 1].querySelector('.log-time');
		count$.text((all === n ? plural(all, 'line') : n + ' of ' + plural(all, 'line'))
			+ (first && last ? ', ' + first.textContent.slice(11, 16) + ' to ' + last.textContent.slice(11, 16) : '')
			+ (view.slow ? ', at most ' + cap.toLocaleString() + ' for speed' : ''));
	}

	function showJumps(){
		$.each(jumps, function(kind, btn$){
			var n = shown('.log-' + kind).length;
			btn$.text(plural(n, words[kind])).prop('hidden', !n);
		});
	}

	// --- find: each match marked, the current one stronger, the count, and the steps
	function unmark(root){
		Array.prototype.forEach.call(root.querySelectorAll('mark.log-hit'), function(m){
			var parent = m.parentNode;
			parent.replaceChild(document.createTextNode(m.textContent), m);
			parent.normalize();
		});
	}

	function mark(nodes){
		if (!find.text)
			return;
		var needle = find.text.toLowerCase(), size = needle.length;
		Array.prototype.forEach.call(nodes, function(el){
			var walker = document.createTreeWalker(el, NodeFilter.SHOW_TEXT), texts = [], node;
			while ((node = walker.nextNode()))
				texts.push(node);
			texts.forEach(function(tn){
				var value = tn.nodeValue, lower = value.toLowerCase(), i = lower.indexOf(needle);
				if (-1 === i)
					return;
				var frag = document.createDocumentFragment(), from = 0;
				for (; -1 !== i; i = lower.indexOf(needle, from)){
					frag.appendChild(document.createTextNode(value.slice(from, i)));
					var hit = document.createElement('mark');
					hit.className = 'log-hit';
					hit.textContent = value.slice(i, i + size);
					frag.appendChild(hit);
					from = i + size;
				}
				frag.appendChild(document.createTextNode(value.slice(from)));
				tn.parentNode.replaceChild(frag, tn);
			});
		});
	}

	function collectHits(){
		find.hits = Array.prototype.filter.call(pane.querySelectorAll('mark.log-hit'), function(m){
			return !m.closest('.log-hide');
		});
	}

	function showFind(){
		var n = find.hits.length;
		findCount$.text(!find.text ? '' : (n ? (0 <= find.at ? (find.at + 1) + ' of ' + n : plural(n, 'match')) : 'no match'))
			.toggleClass('log-find-none', !!find.text && !n);
		findPrev$.add(findNext$).prop('disabled', !n);
	}

	function step(by){
		if (!find.hits.length)
			return;
		var cur = find.hits[find.at];
		if (cur)
			cur.classList.remove('log-hit-now');
		find.at = 0 > find.at ? (0 < by ? 0 : find.hits.length - 1)
			: (find.at + by + find.hits.length) % find.hits.length;
		cur = find.hits[find.at];
		cur.classList.add('log-hit-now');
		setFollow(!1);
		reveal(cur, !0);
		showFind();
	}

	// all that is shown is worked out again, after a find or source change, or a refill
	function refresh(keepView){
		unmark(pane);
		filter(entries());
		mark(shown());
		collectHits();
		find.at = -1;
		showFind();
		showCount();
		showJumps();
		if (follow)
			toBottom();
		else if (!keepView && find.hits.length)
			step(1);
		showNavSoon();
	}

	// --- sources: the threads in the pane, the busiest first, the one picked kept
	var sourcesShown = '';
	function showSources(){
		var count = {};
		Array.prototype.forEach.call(entries(), function(el){
			var t = el.getAttribute('data-thread');
			if (t)
				count[t] = (count[t] || 0) + 1;
		});
		var names = Object.keys(count).sort(function(a, b){return count[b] - count[a] || a.localeCompare(b);});
		if (thread && -1 === names.indexOf(thread))
			names.push(thread);
		var key = names.join('|');
		if (key === sourcesShown)
			return;
		sourcesShown = key;
		source$.empty().append($('<option value="">').text('All sources'));
		names.forEach(function(t){
			source$.append($('<option>').val(t).text(t + (count[t] ? ' (' + count[t] + ')' : '')));
		});
		source$.val(thread);
	}

	// --- the lines of a download: a snatch row gets a button that adds its event to the events picked
	function addRelatedButtons(nodes){
		Array.prototype.forEach.call(nodes, function(el){
			if (!el.classList.contains('log-snatch') || el.querySelector('.log-related-btn'))
				return;
			// the label is drawn by the style sheet, so it is not in the text of the line, to find or copy
			var btn = document.createElement('button');
			btn.type = 'button';
			btn.className = 'log-related-btn';
			btn.setAttribute('aria-label', 'Lines of this download');
			btn.title = 'show only the lines of the search, snatch and processing of this release';
			el.appendChild(btn);
		});
	}

	// --- event flows: the server keeps an index of the events of the whole log file and the lines of the flow of each;
	// the menu picks any number of kinds of event and single events, the pane shows the lines of their flows, and a
	// kind picked takes in a new event as it is logged. The time from a request to its lines drawn is measured; a page
	// that shows them too slowly asks for a smaller window, the part at the end of the file the index covers, and says
	// how much of the file that is
	var flow = {on: !1, picked: [], gen: null, sig: '', events: {}, share: 0, fast: 0, ms: 0, slow: 0, window: null,
			page: Math.random().toString(36).slice(2), timer: null, asked: 0},
		kindNames = {snatch: 'downloads', process: 'processings', notify: 'notifications', fail: 'failures',
			'snatch-fail': 'failed downloads', 'process-fail': 'failed processings', 'notify-fail': 'failed notifications'},
		groupNames = {snatch: 'Downloads', process: 'Media processing', notify: 'Notifications'},
		slowMs = 500, fastMs = 150, minWindow = 1048576;
	try {
		flow.share = Math.max(0, Math.min(1, +localStorage.getItem('sg-log-window') || 0));
	} catch (e) {}

	function saveShare(){
		try {
			localStorage.setItem('sg-log-window', flow.share ? String(flow.share) : '');
		} catch (e) {}
	}

	function size(n){
		return 1048576 > n ? Math.max(1, Math.round(n / 1024)) + ' KB' : (n / 1048576).toFixed(1) + ' MB';
	}

	function showWindow(){
		var w = flow.window;
		if (!w)
			return;
		window$.text((w.whole ? 'Events of the whole log, ' + size(w.size)
			: 'Events from ' + (w.first || '').slice(11, 16) + ' to now, ' + size(w.bytes) + ' of ' + size(w.size)
				+ (flow.slow ? ', window reduced, showing took ' + flow.slow + ' ms' : ''))
			+ (flow.ms ? ', shown in ' + flow.ms + ' ms' : ''));
		// the line can wrap to more rows, the pane takes what is left
		fit();
		if (follow)
			toBottom();
	}

	// too slow halves the window, down to the least the server gives; fast five times in a row doubles it, up to the
	// whole file
	function adapt(){
		var before = flow.share, w = flow.window;
		flow.slowRuns = slowMs < flow.ms ? (flow.slowRuns || 0) + 1 : 0;
		if (slowMs < flow.ms){
			flow.fast = 0;
			// two slow in a row, one slow frame is not a slow machine
			if (2 <= flow.slowRuns && w && (w.whole || minWindow < w.bytes)){
				flow.slowRuns = 0;
				flow.share = (flow.share || 1) / 2;
				flow.slow = flow.ms;
			}
		} else if (fastMs > flow.ms && flow.share && 5 <= ++flow.fast){
			flow.fast = 0;
			flow.share = 1 <= flow.share * 2 ? 0 : flow.share * 2;
			if (!flow.share)
				flow.slow = 0;
		}
		showWindow();
		if (before !== flow.share){
			saveShare();
			loadEvents(!0);
		}
	}

	// the time from a request to its lines drawn, a frame after they are in the page
	function measure(began){
		requestAnimationFrame(function(){
			setTimeout(function(){
				flow.ms = Math.round(performance.now() - began);
				adapt();
			}, 0);
		});
	}

	function fillMenu(data){
		if (event$.data('select2') && event$.select2('isOpen')){
			// a menu that is open is not filled again under the mouse, the next check fills it
			flow.gen = null;
			return !1;
		}
		var kinds = $('<optgroup>').attr('label', 'Kinds of event'), groups = {}, fails = 0;
		flow.events = {};
		$.each(data.counts, function(key, n){
			if (/-fail$/.test(key))
				fails += n;
		});
		$.each(kindNames, function(key, name){
			var n = 'fail' === key ? fails : data.counts[key];
			if (n)
				kinds.append($('<option>').val('k:' + key).text('All ' + name + ' (' + n + ')'));
		});
		data.events.forEach(function(ev){
			var g = ev.fail ? 'Failures' : groupNames[ev.kind];
			flow.events[ev.id] = ev;
			(groups[g] = groups[g] || $('<optgroup>')).append($('<option>').val('e:' + ev.id).text(ev.time.slice(11, 16)
				+ '  ' + ev.text + (1 < ev.times ? '  (' + ev.times + ' times)' : '')
				+ (ev.cut ? '  (starts before the window)' : '')));
		});
		event$.empty();
		if (kinds.children().length)
			event$.append(kinds);
		else
			event$.append($('<option disabled>').val('-').text(
				data.window && !data.window.whole ? 'No events since ' + (data.window.first || '').slice(11, 16)
					: 'No events in the log'));

		['Downloads', 'Media processing', 'Notifications', 'Failures'].forEach(function(g){
			if (groups[g])
				event$.append(groups[g].attr('label', g + ' (' + groups[g].children().length + ')'));
		});
		// a pick that is no longer in the window goes
		flow.picked = flow.picked.filter(function(v){
			return !!event$[0].querySelector('option[value="' + v + '"]');
		});
		event$.val(flow.picked).trigger('change.select2');
		return !0;
	}

	// the events of the log file for the menu, and the lines of the flows picked when they changed
	function loadEvents(force){
		var began = performance.now(), asked = ++flow.asked;
		// the window reaches back to the first line shown, the events of what is looked at are always in the menu
		$.getJSON(root + '/events/view-log-events', {page: flow.page, share: flow.share, gen: force ? '' : flow.gen,
			view: flow.on ? '' : offsetOf(firstEntry()) || ''})
			.done(function(data){
				// the time to show the lines, not to fetch them, a server that builds its index is not slow to show
				began = performance.now();
				if (asked !== flow.asked)
					return;
				flow.window = data.window;
				if (data.same){
					showWindow();
					if (flow.on)
						loadFlow(!0);
					else
						markEvents();
					return;
				}
				flow.gen = data.gen;
				if (fillMenu(data))
					measure(began);
				showWindow();
				markEvents();
				if (flow.on)
					loadFlow(!force);
			});
	}

	function describe(){
		var kinds = [], n = 0;
		flow.picked.forEach(function(v){
			if ('k' === v[0])
				kinds.push('all ' + kindNames[v.slice(2)]);
			else
				n++;
		});
		if (n)
			kinds.push(plural(n, 'event'));
		return kinds.join(', ');
	}

	// the lines of the flows picked; keep is a check for new lines that leaves the view where it is
	function loadFlow(keep){
		if (keep && !view.live)
			return;
		var ids = [], kinds = [], began = performance.now();
		flow.picked.forEach(function(v){
			('k' === v[0] ? kinds : ids).push(v.slice(2));
		});
		$.getJSON(root + '/events/view-log-flow', {page: flow.page, share: flow.share, ids: ids.join(','),
			kinds: kinds.join(','), min_level: level, sig: keep ? flow.sig : '', most: Math.min(cap, 2000)})
			.done(function(data){
				// the time to show the lines, not to fetch them, a server that builds its index is not slow to show
				began = performance.now();
				if (!flow.on || (keep && !view.live))
					return;
				flow.window = data.window;
				if (data.same)
					return showWindow();
				flow.sig = data.sig;
				var top = pane.scrollTop, bottom = follow;
				pane.innerHTML = data.html;
				view.atStart = !!data.at_start;
				view.live = !0;
				edge();
				addRelatedButtons(entries());
				relatedKind$.text('the flows of');
				relatedText$.text(describe() + (data.total > data.shown
					? ', ' + data.total.toLocaleString() + ' lines, scroll up for older' : ''));
				related$.prop('hidden', !1);
				fit();
				showSources();
				refresh(!0);
				if (keep && bottom)
					toBottom();
				else if (keep)
					pane.scrollTop = top;
				else {
					var anchors = shown('.log-anchor');
					if (anchors.length)
						reveal(anchors[anchors.length - 1]);
					else
						toBottom();
				}
				measure(began);
			});
	}

	// pick kinds and events, or none for the live log again
	function pick(values){
		flow.picked = values || [];
		jumped = {};
		// the picks wrap the menu to more rows
		fit();
		if (!flow.picked.length){
			if (flow.on){
				flow.on = !1;
				related$.prop('hidden', !0);
				fit();
				reload();
			}
			return;
		}
		flow.on = !0;
		flow.sig = '';
		setFollow(!1);
		loadFlow(!1);
	}

	// new lines in the log: the menu and the flows picked are checked a moment later
	function soon(){
		clearTimeout(flow.timer);
		flow.timer = setTimeout(function(){
			loadEvents();
		}, 1500);
	}

	// --- new lines and the cap
	function trim(){
		var extra = entries().length - cap;
		if (0 < extra)
			drop(!0, extra);
	}

	// --- back and forward in time: each line has its offset in the log file, the server reads the lines before the
	// first or after the last from there; the lines at the other end go, the pane keeps at most cap lines. Away from the
	// newest line the view is not live, new lines wait on the server until it is back
	var view = {atStart: !!pane$.data('at-start'), live: !0, busy: !1, step: 500, slow: !1}, lastTop = 0;

	// lines let go of at the top or the bottom of the pane, the view stays on the same lines
	function drop(fromTop, extra){
		var height = pane.scrollHeight;
		while (0 < extra){
			var el = fromTop ? pane.firstChild : pane.lastChild;
			if (!el)
				break;
			if (el.classList && el.classList.contains('log-entry'))
				extra--;
			pane.removeChild(el);
		}
		if (fromTop){
			pane.scrollTop -= height - pane.scrollHeight;
			view.atStart = !1;
		}
		lastTop = pane.scrollTop;
	}

	// the note at the top of the pane when its first line is the first of the log file
	function edge(){
		var note = pane.querySelector('.log-edge');
		if (view.atStart && !note){
			var height = pane.scrollHeight;
			pane.insertAdjacentHTML('afterbegin', '<span class="log-edge">Start of today\'s log</span>');
			pane.scrollTop += pane.scrollHeight - height;
		} else if (!view.atStart && note)
			note.parentNode.removeChild(note);
	}

	function nodesOf(html){
		var box = document.createElement('div');
		box.innerHTML = html;
		return Array.prototype.slice.call(box.childNodes);
	}

	function fragmentOf(nodes){
		var frag = document.createDocumentFragment();
		nodes.forEach(function(n){
			frag.appendChild(n);
		});
		return frag;
	}

	function offsetOf(el){
		return el && el.getAttribute('data-offset');
	}

	function firstEntry(){
		return pane.querySelector('.log-entry[data-offset]');
	}

	function lastEntry(){
		var all = pane.querySelectorAll('.log-entry[data-offset]');
		return all[all.length - 1];
	}

	// the lines before or after an offset, of the flows picked or of the log
	function fetchPage(params){
		if (flow.on){
			var ids = [], kinds = [];
			flow.picked.forEach(function(v){
				('k' === v[0] ? kinds : ids).push(v.slice(2));
			});
			return $.getJSON(root + '/events/view-log-flow', $.extend({page: flow.page, share: flow.share,
				ids: ids.join(','), kinds: kinds.join(','), min_level: level, most: view.step}, params));
		}
		return $.getJSON(root + '/events/view-log-page', $.extend({min_level: level, count: view.step}, params));
	}

	// new lines in the pane get what the others have: buttons, the source and find, the counts and marks
	function settle(nodes){
		var els = nodes.filter(function(n){
			return 1 === n.nodeType && n.classList.contains('log-entry');
		});
		addRelatedButtons(els);
		filter(els);
		mark(els.filter(function(x){return !x.classList.contains('log-hide');}));
		if (find.text){
			var now = find.hits[find.at];
			collectHits();
			find.at = now ? find.hits.indexOf(now) : -1;
			showFind();
		}
		showCount();
		showJumps();
		markEvents();
		showNavSoon();
		clearTimeout(sourcesTimer);
		sourcesTimer = setTimeout(showSources, 2000);
	}

	// a slow machine holds fewer lines and loads fewer at a time
	function measurePage(began){
		requestAnimationFrame(function(){
			setTimeout(function(){
				// two slow in a row, one slow frame is not a slow machine
				view.slowRuns = slowMs < performance.now() - began ? (view.slowRuns || 0) + 1 : 0;
				if (2 <= view.slowRuns && 1000 < cap){
					view.slowRuns = 0;
					cap = Math.max(1000, Math.round(cap * 0.75));
					view.step = Math.max(200, Math.round(view.step / 2));
					view.slow = !0;
					showCount();
				}
			}, 0);
		});
	}

	function goneLive(){
		view.live = !1;
		setFollow(!1);
	}

	// the newest line is in the pane again, new lines come on from there
	function backLive(data){
		view.live = !0;
		if (!flow.on && null != data.offset){
			offset = data.offset;
			connect();
		}
	}

	function older(then){
		var first = firstEntry();
		if (view.busy || view.atStart || !first)
			return;
		view.busy = !0;
		state$.text('loading');
		var began = performance.now();
		fetchPage({before: offsetOf(first)}).always(function(){
			view.busy = !1;
			showState();
		}).done(function(data){
			// the time to show the lines, not to fetch them, a server that builds its index is not slow to show
			began = performance.now();
			var nodes = nodesOf(data.html), height = pane.scrollHeight;
			pane.insertBefore(fragmentOf(nodes), pane.firstChild);
			pane.scrollTop += pane.scrollHeight - height;
			lastTop = pane.scrollTop;
			view.atStart = !!data.at_start;
			var extra = entries().length - cap;
			if (0 < extra){
				drop(!1, extra);
				goneLive();
			}
			edge();
			settle(nodes);
			measurePage(began);
			// the menu takes in the events of the lines now shown
			soon();
			if (then)
				then();
		});
	}

	function newer(then){
		var last = lastEntry();
		if (view.busy || view.live || !last)
			return;
		view.busy = !0;
		state$.text('loading');
		var began = performance.now();
		fetchPage({after: offsetOf(last)}).always(function(){
			view.busy = !1;
			showState();
		}).done(function(data){
			// the time to show the lines, not to fetch them, a server that builds its index is not slow to show
			began = performance.now();
			var nodes = nodesOf(data.html);
			pane.appendChild(fragmentOf(nodes));
			var extra = entries().length - cap;
			if (0 < extra)
				drop(!0, extra);
			edge();
			if (data.at_end)
				backLive(data);
			settle(nodes);
			measurePage(began);
			soon();
			if (then)
				then();
		});
	}

	// the pane filled from an offset, as the start of an event that is not in it, or the first line of the log
	function jumpTo(params, then){
		if (view.busy)
			return;
		view.busy = !0;
		state$.text('loading');
		var began = performance.now();
		fetchPage(params).always(function(){
			view.busy = !1;
			showState();
		}).done(function(data){
			// the time to show the lines, not to fetch them, a server that builds its index is not slow to show
			began = performance.now();
			setFollow(!1);
			pane.innerHTML = data.html;
			view.atStart = !!data.at_start;
			if (data.at_end)
				backLive(data);
			else
				view.live = !1;
			edge();
			lastTop = pane.scrollTop = 0;
			settle(Array.prototype.slice.call(pane.childNodes));
			measurePage(began);
			// the menu takes in the events of the lines now shown
			soon();
			if (then)
				then();
		});
	}

	// the newest lines again, live
	function goLive(){
		if (flow.on){
			flow.sig = '';
			view.live = !0;
			setFollow(!0);
			loadFlow(!1);
		} else
			reload();
	}

	// the id of the event of the index before or after an offset, for a step to an event that is not in the pane
	function eventId(by, from){
		var found = null;
		$.each(flow.events, function(id){
			id = +id;
			if (0 > by ? id < from && (null === found || id > found) : id > from && (null === found || id < found))
				found = id;
		});
		return found;
	}

	var sourcesTimer;
	function add(data){
		if (flow.on || !view.live)
			// the pane shows the flows picked, they are checked for new lines; or it is back in time
			return soon();
		var all, at = pane.lastElementChild, added = [];
		if (data.last && (all = entries()).length){
			var last = all[all.length - 1];
			last.insertAdjacentHTML('afterend', data.last);
			added.push(last.nextElementSibling);
			pane.removeChild(last);
		}
		if (data.html){
			pane.insertAdjacentHTML('beforeend', data.html);
			for (var el = at && at.parentNode ? at.nextElementSibling : pane.firstElementChild; el; el = el.nextElementSibling)
				if (-1 === added.indexOf(el))
					added.push(el);
		}
		addRelatedButtons(added);
		filter(added);
		mark(added.filter(function(x){return !x.classList.contains('log-hide');}));
		if (find.text){
			var now = find.hits[find.at];
			collectHits();
			find.at = now ? find.hits.indexOf(now) : -1;
			showFind();
		}
		if (!follow)
			fresh += added.filter(function(x){return !x.classList.contains('log-hide');}).length;
		trim();
		showCount();
		showJumps();
		clearTimeout(sourcesTimer);
		sourcesTimer = setTimeout(showSources, 2000);
		soon();
		if (follow)
			toBottom();
		showState();
	}

	function connect(){
		if (source)
			source.close();
		retry$.prop('hidden', !0);
		state$.text('connecting');
		source = new EventSource(root + '/events/view-log-stream?min_level=' + level + '&offset=' + offset);
		source.onopen = showState;
		source.onmessage = function(e){
			offset = +e.lastEventId || offset;
			add(JSON.parse(e.data));
		};
		source.onerror = function(){
			if (EventSource.CLOSED === source.readyState){
				// refused, at most 5 log pages get new lines at once
				source = null;
				state$.text('live updates off, 5 log pages open');
				retry$.prop('hidden', !1);
			} else
				state$.text('reconnecting');
		};
	}

	// --- the jump buttons: the next error, warning or snatch below the one jumped to last, centred and marked a moment
	function jump(kind, btn){
		var all = shown('.log-' + kind);
		if (!all.length)
			return;
		var i = (Array.prototype.indexOf.call(all, jumped[kind]) + 1) % all.length, el = all[i];
		jumped[kind] = el;
		setFollow(!1);
		reveal(el);
		el.classList.remove('log-flash');
		void el.offsetWidth;
		el.classList.add('log-flash');
		btn.title = (i + 1) + ' of ' + all.length + ', click for the next';
	}

	// --- the buttons over the pane: its first and last line, and the start of the event before or after the top of the
	// view; with events picked, the first line of the flow of each, else the line of each event the server index has
	function eventStarts(){
		return shown(flow.on ? '.log-flow-start' : '.log-event-line');
	}

	// the event before or after the line at the top of the view, put at the top
	function eventFrom(by){
		var all = eventStarts(), top = pane.getBoundingClientRect().top, found = null;
		for (var i = 0; i < all.length; i++){
			var y = all[i].getBoundingClientRect().top - top;
			if (0 < by && 6 < y){
				found = all[i];
				break;
			}
			if (0 > by && -6 > y)
				found = all[i];
		}
		return found;
	}

	function stepEvent(by, tries){
		var el = eventFrom(by);
		if (!el){
			tries = (tries || 0) + 1;
			if (20 < tries)
				return;
			var id = !flow.on && eventId(by, +offsetOf(0 > by ? firstEntry() : lastEntry()));
			if (0 > by && !view.atStart){
				// the index knows where the event before is, the pane is filled from there; else the lines before load
				if (null != id && false !== id)
					jumpTo({start: id}, function(){
						flash(firstEntry());
					});
				else
					older(function(){
						stepEvent(by, tries);
					});
			} else if (0 < by && !view.live){
				if (null != id && false !== id)
					jumpTo({start: id}, function(){
						flash(firstEntry());
					});
				else
					newer(function(){
						stepEvent(by, tries);
					});
			}
			return;
		}
		setFollow(!1);
		pane.scrollTop += el.getBoundingClientRect().top - pane.getBoundingClientRect().top;
		flash(el);
		showNav();
	}

	function flash(el){
		if (!el)
			return;
		el.classList.remove('log-flash');
		void el.offsetWidth;
		el.classList.add('log-flash');
	}

	var navTop$ = $('#log-nav-top'), navPrev$ = $('#log-nav-prev'), navNext$ = $('#log-nav-next'),
		navBottom$ = $('#log-nav-bottom'), navFrame = 0;
	function showNav(){
		navFrame = 0;
		navTop$.prop('disabled', 0 >= pane.scrollTop && view.atStart);
		navBottom$.prop('disabled', atBottom() && follow && view.live);
		navPrev$.prop('disabled', !eventFrom(-1) && view.atStart);
		navNext$.prop('disabled', !eventFrom(1) && view.live);
	}

	function showNavSoon(){
		if (!navFrame)
			navFrame = requestAnimationFrame(showNav);
	}

	navTop$.on('click', function(){
		setFollow(!1);
		if (view.atStart){
			pane.scrollTop = 0;
			showNav();
		} else if (flow.on)
			older(function(){
				navTop$.trigger('click');
			});
		else
			jumpTo({start: 0});
	});
	navBottom$.on('click', function(){
		if (!view.live)
			return goLive();
		setFollow(!0);
		showNav();
	});
	navPrev$.on('click', function(){
		stepEvent(-1);
	});
	navNext$.on('click', function(){
		stepEvent(1);
	});

	// the lines of the live log that are events of the index, found by their time and text
	function markEvents(){
		if (flow.on)
			return;
		var at = {}, always = [];
		$.each(flow.events, function(id, ev){
			// a link in a line is masked in the pane, the text before it is enough
			var text = ev.text.replace(/\.\.\.$/, '').split(/https?:/)[0];
			// the same failure again is one item of the menu, each of its lines is an event
			if (1 < ev.times)
				always.push(text);
			else
				(at[ev.time] = at[ev.time] || []).push(text);
		});
		Array.prototype.forEach.call(entries(), function(el){
			var t = el.querySelector('.log-time'), texts = (t && at[t.textContent.replace(/\s+/, ' ')] || []).concat(always),
				text = el.textContent.split('\n')[0];
			el.classList.toggle('log-event-line', texts.some(function(x){
				return -1 !== text.indexOf(x);
			}));
		});
		showNav();
	}

	$.each(jumps, function(kind, btn$){
		btn$.on('click', function(){
			jump(kind, this);
		});
	});

	follow$.on('click', function(){
		if (!follow && !view.live)
			return goLive();
		setFollow(!follow);
	});

	// find as it is typed; Enter and Shift+Enter step, Esc clears
	var findTimer;
	find$.on('input', function(){
		clearTimeout(findTimer);
		findTimer = setTimeout(function(){
			find.text = find$.val().trim();
			refresh();
		}, 200);
	}).on('keydown', function(e){
		if ('Enter' === e.key){
			e.preventDefault();
			clearTimeout(findTimer);
			if (find.text !== find$.val().trim()){
				find.text = find$.val().trim();
				refresh(!0);
			}
			step(e.shiftKey ? -1 : 1);
		} else if ('Escape' === e.key && find$.val()){
			e.preventDefault();
			find$.val('');
			find.text = '';
			refresh();
		}
	});
	findNext$.on('click', function(){
		step(1);
	});
	findPrev$.on('click', function(){
		step(-1);
	});
	findOnly$.on('change', function(){
		find.only = this.checked;
		refresh();
	});

	source$.on('change', function(){
		thread = source$.val();
		jumped = {};
		refresh();
	});

	// a snatch row adds its event, found in the menu by its time and release
	pane$.on('click', '.log-related-btn', function(){
		var el = this.closest('.log-entry'), release = (el.textContent.match(rxSnatch) || [])[1],
			time = ((el.querySelector('.log-time') || {}).textContent || '').replace(/\s+/, ' '), hit;
		$.each(flow.events, function(id, ev){
			if ('snatch' === ev.key && release === ev.name && time === ev.time)
				hit = 'e:' + id;
		});
		if (!hit)
			return;
		var values = flow.picked.concat(-1 === flow.picked.indexOf(hit) ? [hit] : []);
		event$.val(values).trigger('change.select2');
		pick(values);
	});
	$('#log-related-clear').on('click', function(){
		event$.val([]).trigger('change.select2');
		pick([]);
	});
	event$.select2({placeholder: 'Event flows, pick kinds and events', width: '100%', closeOnSelect: !1,
		dropdownCssClass: 'log-event-results'}).on('change', function(){
		pick(event$.val() || []);
	});

	// wrap long lines or scroll them sideways, kept for the next visit of this browser
	function setWrap(on){
		pane$.toggleClass('wrap', on);
		wrap$.text(on ? 'Unwrap' : 'Wrap').attr('aria-pressed', on ? 'true' : 'false');
		try {
			localStorage.setItem('sg-log-wrap', on ? '1' : '');
		} catch (e) {}
		if (follow)
			toBottom();
	}
	wrap$.on('click', function(){
		setWrap(!pane$.hasClass('wrap'));
	});
	try {
		if (localStorage.getItem('sg-log-wrap'))
			setWrap(!0);
	} catch (e) {}

	retry$.on('click', connect);

	pane$.on('scroll', function(){
		showNavSoon();
		var bottom = atBottom(), up = pane.scrollTop < lastTop, down = pane.scrollTop > lastTop;
		lastTop = pane.scrollTop;
		if (bottom && !follow && view.live)
			setFollow(!0);
		else if (!bottom && follow)
			setFollow(!1);
		// scrolled by the reader within a screen of the top going up, the lines before load; of the bottom going down,
		// the lines after; a step of find or a jump does not load more
		if (1500 < Date.now() - userAt)
			return;
		if (up && pane.scrollTop < pane.clientHeight)
			older();
		else if (down && !view.live && pane.scrollHeight - pane.scrollTop - pane.clientHeight < pane.clientHeight)
			newer();
	});
	var userAt = 0;
	pane$.on('wheel touchmove keydown mousedown', function(){
		userAt = Date.now();
	}).on('mousemove', function(e){
		// a drag of the scroll bar
		if (e.buttons)
			userAt = Date.now();
	});

	// the pane holds the lines loaded, and room for older ones
	cap = Math.max(3000, lines);

	// the newest lines of the level and count fill the pane again from the server and start a new stream, no page load
	function reload(){
		if (source){
			source.close();
			source = null;
		}
		state$.text('loading');
		$.getJSON(root + '/events/view-log-lines', {min_level: level, max_lines: lines})
			.done(function(data){
				pane.innerHTML = data.html;
				offset = data.offset;
				view.atStart = !!data.at_start;
				view.live = !0;
				edge();
				jumped = {};
				addRelatedButtons(entries());
				fit();
				showSources();
				setFollow(!0);
				refresh();
				markEvents();
				history.replaceState(null, '', '?' + levelVar + '=' + level + (1000 === lines ? '' : '&max_lines=' + lines));
				connect();
			});
	}

	$('#minLevel, #log-lines').on('change', function(){
		level = $('#minLevel').val();
		lines = +$('#log-lines').val() || lines;
		cap = Math.max(3000, lines);
		if (flow.on){
			flow.sig = '';
			loadFlow(!1);
			history.replaceState(null, '', '?' + levelVar + '=' + level + (1000 === lines ? '' : '&max_lines=' + lines));
		} else
			reload();
	});

	$(window).on('resize load', function(){
		fit();
		if (follow)
			toBottom();
	});
	addRelatedButtons(entries());
	edge();
	fit();
	showSources();
	refresh();
	loadEvents(!0);
	// a page with no live updates still finds new events
	setInterval(function(){
		if (!source)
			loadEvents();
	}, 15000);
	toBottom();
	connect();
});
