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
	// a restart from the menu does not load this page again, it reconnects and catches up by itself
	$.SickGear.restartKeepsPage = !0;
	var cap = 3000, follow = !0, fresh = 0, source = null, thread = '', jumped = {},
		streamBroke = !1, liveAtBreak = !1, brokeAt = 0,
		find = {text: '', only: !1, hits: [], at: -1},
		offset = +pane$.data('offset'), level = pane$.data('level'), levelVar = pane$.data('level-var'),
		follow$ = $('#log-follow'), wrap$ = $('#log-wrap'), count$ = $('#log-count'), state$ = $('#log-state'),
		fresh$ = $('#log-fresh'),
		retry$ = $('#log-retry'), find$ = $('#log-find'), findOnly$ = $('#log-find-only'), findCount$ = $('#log-find-count'),
		findPrev$ = $('#log-find-prev'), findNext$ = $('#log-find-next'), source$ = $('#log-source'),
		related$ = $('#log-related'), relatedText$ = $('#log-related-text'),
		event$ = $('#log-event'), window$ = $('#log-window'), sgRoot = $.SickGear.Root,
		jumps = {error: $('#log-errors'), warning: $('#log-warnings'), snatch: $('#log-snatches'), anchor: $('#log-anchors')},
		words = {error: 'error', warning: 'warning', snatch: 'snatch', anchor: 'event'},
		rxSnatch = /Downloading (\S+) from /;

	// the pane reaches to the bottom of the window, the site footer under it is below the fold; the log is what this page
	// is for, so it gets the room
	function fit(){
		var top = pane.getBoundingClientRect().top + window.pageYOffset,
			height = Math.max(200, window.innerHeight - top - 12),
			// the view stays where it is, a pane made taller for a moment does not move it
			keep = pane.scrollTop;
		pane.style.height = height + 'px';
		// a pane made shorter stays at its foot when it follows
		if (follow)
			toBottom();
		else
			pane.scrollTop = keep;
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
		// a line taller than the pane shows its start at the top, else it is centred
		pane.scrollTop += b.top - p.top - Math.max(8, (pane.clientHeight - b.height) / 2);
		if (across){
			var right = p.left + pane.clientWidth;
			if (b.right > right - 16)
				pane.scrollLeft += b.right - right + 48;
			else if (b.left < p.left + 16)
				pane.scrollLeft += b.left - p.left - 48;
		}
		else if (b.left < p.left || b.left > p.left + pane.clientWidth)
			pane.scrollLeft = 0;
	}

	function plural(n, word){
		return n + ' ' + word + (1 === n ? '' : ('h' === word.slice(-1) ? 'es' : 's'));
	}

	// the live region says only a change of state, live, paused or a failure; the count of new lines and a load are
	// beside it, not read out each time; with event flows picked, new lines are watched for new events
	function showState(){
		if (source && !failedWhat){
			// one short word, so a change of state does not crowd the count beside it; the tip says what live shows
			var word = follow ? (flow.on ? 'watching' : 'live') : 'paused';
			if (state$.text() !== word)
				state$.text(word);
			setTip(state$[0], follow ? (flow.on ? 'new lines of the events picked show as they come'
				: 'new lines show as they come') : 'new lines wait, Follow or End goes back to them');
			state$.toggleClass('log-is-live', follow).removeClass('log-is-failed');
			fresh$.text(!follow && fresh && entries().length ? fresh + ' new' : '');
		} else if (!failedWhat)
			fresh$.text('');
		// another word can wrap the bar to more rows, the pane takes what is left
		fit();
	}

	// a request that failed: the state says so and Retry asks again; the next answer of that kind clears it. While the
	// stream is down, as SickGear restarts, a failed load is expected, the state says reconnecting and the page asks again
	var failedWhat = '', retryFn = null;
	function failed(what, again){
		failedWhat = what;
		retryFn = again;
		fresh$.text('');
		showFailed();
		retrySoon();
	}

	function showFailed(){
		if (streamBroke){
			state$.text('reconnecting').removeClass('log-is-live log-is-failed');
			retry$.prop('hidden', !0);
			return;
		}
		state$.text('couldn\'t load ' + failedWhat).removeClass('log-is-live').addClass('log-is-failed');
		retry$.prop('hidden', !1);
	}

	// a failure, as while SickGear restarts or updates, is asked again by the page every 2 s for a minute, then 30 s
	// apart, until what failed loads and the stream of new lines is open; one timer serves every failure, so a second
	// failure does not put the next try off
	var retryTimer = null, retryFrom = 0;
	function retrySoon(){
		if (retryTimer)
			return;
		retryFrom = retryFrom || Date.now();
		retryTimer = setTimeout(function(){
			retryTimer = null;
			if (failedWhat)
				retryNow();
			if (!source)
				connect();
		}, 60000 > Date.now() - retryFrom ? 2000 : 30000);
	}

	function recovered(){
		if (!source || failedWhat)
			return;
		clearTimeout(retryTimer);
		retryTimer = null;
		retryFrom = 0;
	}

	function loaded(what){
		if (failedWhat !== what)
			return;
		failedWhat = '';
		retryFn = null;
		retry$.prop('hidden', !0);
		recovered();
		showState();
	}

	function setFollow(on){
		follow = on;
		// the word is the action, so a pressed state as well would be read as the opposite
		follow$.text(on ? 'Pause' : 'Follow');
		if (on){
			fresh = 0;
			toBottom();
		}
		showState();
	}

	// --- what is shown: a source, and with "only lines found" the lines with the find text
	// the message of a line and any traceback under it, after the time, the level and the thread name
	function message(el){
		var thr = el.querySelector('.log-thread'), all = el.textContent;
		return thr ? all.slice(all.indexOf(thr.textContent) + thr.textContent.length) : all;
	}

	function inMessage(el, tn){
		var thr = el.querySelector('.log-thread');
		return !thr || !(thr.contains(tn) || (tn.compareDocumentPosition(thr) & Node.DOCUMENT_POSITION_FOLLOWING));
	}

	function filter(nodes){
		var text = find.only && find.text.toLowerCase();
		Array.prototype.forEach.call(nodes, function(el){
			var hide = (thread && thread !== el.getAttribute('data-thread'))
				|| (text && -1 === message(el).toLowerCase().indexOf(text));
			el.classList.toggle('log-hide', !!hide);
		});
		// the restart dividers stand between lines that a filter may hide, so they go too
		pane$.toggleClass('log-filtered', !!(thread || text));
	}

	function isNarrow(){
		return 600 >= window.innerWidth;
	}

	// the view in the address of the page, so a link opens the same view: the level, the text to find, the events picked
	function syncUrl(){
		var q = '?' + levelVar + '=' + level;
		if (find.text)
			q += '&find=' + encodeURIComponent(find.text);
		// the events as they read, k:snatch,e:-123, a colon and a comma are fine in a query
		if (flow.picked.length)
			q += '&events=' + encodeURIComponent(flow.picked.join(',')).replace(/%3A/gi, ':').replace(/%2C/gi, ',');
		history.replaceState(null, '', q);
	}

	// the steps of [ and ] and the buttons beside the pane: event to event, or with events picked flow to flow, a
	// download and its processing are one flow
	function navTips(){
		var what = flow.on ? 'group' : 'event';
		setTip(document.getElementById('log-nav-prev'), 'previous ' + what + ' ([)');
		setTip(document.getElementById('log-nav-next'), 'next ' + what + ' (])');
		$('#log-nav-prev').attr('aria-label', 'Previous ' + what);
		$('#log-nav-next').attr('aria-label', 'Next ' + what);
	}

	// the short name of a pick in the events box: a kind by its name, a download or processing by its release, keeping
	// its start and end, a notification by its notifier and the show it is about
	function pickLabel(id, text, ev){
		if ('k' === id[0])
			return (kindNames[id.slice(2)] || text).replace(/^\w/, function(c){
				return c.toUpperCase();
			});
		text = text.replace(/\.\.\.$/, '');
		if (ev && 'notify' === ev.kind){
			var notifier = (ev.text.match(/^([^:]+):/) || [])[1] || '', path = (ev.text.match(/"([^"]+)"/) || [])[1] || '',
				show = path.split(/[\\/]/).filter(Boolean).pop();
			if (notifier && show)
				return notifier + ': ' + show;
		}
		text = text.replace(/^(yesterday|today)?\s*\d{1,2}:\d{2}\s+/, '').replace(/ from [^(]+(\s*\(\d+ times\))?$/, '$1');
		return 46 < text.length ? text.slice(0, 26) + '\u2026' + text.slice(-18) : text;
	}

	// a day as people say it, today and yesterday by name, another day by its date
	function dayName(day){
		var today = flow.cover && flow.cover.today || new Date().toISOString().slice(0, 10),
			yesterday = new Date(Date.parse(today) - 864e5).toISOString().slice(0, 10);
		return today === day ? 'today' : (yesterday === day ? 'yesterday' : day);
	}

	// the time span of the lines, as "yesterday 10:40 to today 09:53", with no day when all are of today
	function span(first, last){
		var d0 = first.slice(0, 10), d1 = last.slice(0, 10), onlyToday = d0 === d1 && 'today' === dayName(d0);
		return (onlyToday ? '' : dayName(d0) + ' ') + first.slice(11, 16) + ' to '
			+ (onlyToday || d0 === d1 ? '' : dayName(d1) + ' ') + last.slice(11, 16);
	}

	// the time span of the lines loaded, as "06:29 to 10:34", or "these lines"
	function loadedSpan(){
		var els = entries(), first = els.length && els[0].querySelector('.log-time'),
			last = els.length && els[els.length - 1].querySelector('.log-time');
		return first && last ? span(first.textContent.replace(/\s+/, ' '), last.textContent.replace(/\s+/, ' ')) : 'these lines';
	}

	function showCount(){
		var els = entries(), all = els.length, n = shown().length,
			first = all && els[0].querySelector('.log-time'), last = all && els[all - 1].querySelector('.log-time');
		count$.text((all === n ? plural(all, 'line') : n + ' of ' + plural(all, 'line'))
			+ (first && last ? ', ' + span(first.textContent.replace(/\s+/, ' '), last.textContent.replace(/\s+/, ' ')) : '')
			+ (view.slow ? ', at most ' + cap.toLocaleString() + ' for speed' : ''));
		// a filter that leaves no line says why in the pane, not an empty slab
		var why = all && !n ? (find.only && find.text ? 'No line from ' + loadedSpan() + ' has "' + find.text + '".'
			+ ' Untick only lines found, or scroll up for older lines.' : 'No line of ' + (thread || 'this source') + ' in these lines.')
			// events picked whose lines are all of a lower level than the one shown
			: (!all && flow.on && !view.busy ? 'The lines of the events picked are of a level lower than the one shown, '
				+ $('#minLevel option:selected').text() + '. All levels shows them.' : '');
		pane$.toggleClass('log-none', !!why).attr('data-none', why);
	}

	function showJumps(){
		$.each(jumps, function(kind, btn$){
			var n = shown('.log-' + kind).length;
			// the button says its count, its spoken name what it does too; the picked events say how many flows they are
			// in, of all the lines of the flows, as [ and ] step from flow to flow
			var text = 'anchor' === kind && flow.on && flow.totals
				? plural(flow.totals.events, 'event') + ' in ' + plural(flow.totals.flows, 'group') : plural(n, words[kind]);
			btn$.text(text).prop('hidden', !n)
				.attr('aria-label', 'Go to the next ' + words[kind] + ', ' + text);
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
				if (inMessage(el, node))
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

	// --- find over the whole log: the server gives the offsets of the entries of yesterday and today with the text, so a
	// step past the lines loaded goes on to the next match there
	var wide = {text: '', offsets: [], total: 0, asked: 0, pending: !1};
	function findWide(){
		var text = find.text, asked = ++wide.asked;
		find.round = !1;
		wide.text = '';
		wide.offsets = [];
		wide.total = 0;
		wide.pending = !flow.on && 2 <= text.length;
		if (!wide.pending)
			return showFind();
		showFind();
		$.getJSON(sgRoot + '/events/view-log-find', {q: text, min_level: level}).done(function(data){
			if (asked !== wide.asked || data.stale)
				return;
			wide.pending = !1;
			wide.text = text;
			wide.offsets = data.offsets;
			wide.total = data.total;
			showFind();
		});
	}

	function wideAt(){
		var cur = find.hits[find.at];
		if (!cur || wide.text !== find.text || !wide.offsets.length)
			return -1;
		var entry = cur.closest('.log-entry[data-offset]'), i = entry ? wide.offsets.indexOf(+entry.getAttribute('data-offset')) : -1;
		return 0 > i ? -1 : wide.total - wide.offsets.length + i + 1;
	}

	function wideMore(){
		return wide.text === find.text && wide.total > find.hits.length;
	}

	function showFind(){
		var n = find.hits.length, more = wideMore(), inLog = isNarrow() ? ')' : ' in log)', at = wideAt(), text;
		// find marks the lines loaded; with more in the whole log, a current match says where it is in all of them; a
		// word in no line says so; a step that went round says it; a narrow window leaves out "in log", the tip says it
		if (!find.text)
			text = '';
		else if (more && 0 <= at)
			text = at.toLocaleString() + ' of ' + wide.total.toLocaleString() + (isNarrow() ? '' : ' in log');
		else if (n)
			text = (0 <= find.at ? (find.at + 1) + ' of ' + n : plural(n, 'match'))
				+ (more ? ' (' + wide.total.toLocaleString() + inLog : '');
		else if (more)
			text = '0 here (' + wide.total.toLocaleString() + inLog;
		else if (wide.pending && 2 <= find.text.length)
			text = '0 here (\u2026' + inLog;
		else
			text = isNarrow() ? 'none' : 'not in log';
		findCount$.text((find.round && text ? '\u21bb ' : '') + text)
			.attr('title', find.text ? (more ? 'in the lines loaded, ' + loadedSpan() + ', and ' + wide.total.toLocaleString()
				+ ' in the log of yesterday and today, a step past the lines loaded goes to the next of them'
				: (n ? null : 'in the lines loaded, ' + loadedSpan() + ', and none in the log of yesterday and today')) : null)
			.toggleClass('log-find-none', !!find.text && !n && !more);
		findPrev$.add(findNext$).prop('disabled', !n && !more);
		// only lines found needs a text to find, and one that is in the log
		findOnly$.prop('disabled', !find.text || (!n && !more && !wide.pending));
	}

	// a step past the first or last match loaded: the next match of the whole log that is not in the pane
	function wideTarget(by){
		var first = +offsetOf(firstEntry()), last = +offsetOf(lastEntry()), offs = wide.offsets, i;
		if (0 < by){
			for (i = 0; i < offs.length; i++)
				if (offs[i] > last)
					return offs[i];
		} else
			for (i = offs.length - 1; 0 <= i; i--)
				if (offs[i] < first)
					return offs[i];
		return null;
	}

	function stepWide(by){
		find.round = !1;
		// the next match of the log past the lines loaded, else round to the other end of the log, as the steps in the
		// lines loaded go round
		var off = wideTarget(by), offs = wide.offsets;
		if (null === off && offs.length){
			var end = 0 < by ? offs[0] : offs[offs.length - 1];
			if (0 < by ? end < +offsetOf(firstEntry()) : end > +offsetOf(lastEntry())){
				off = end;
				// round from the newest match of the log to the oldest, or back, the count says so
				find.round = !0;
			}
		}
		if (null === off && !find.hits.length)
			off = wideTarget(-by);
		if (null === off)
			return !1;
		function show(){
			var hit = pane.querySelector('.log-entry[data-offset="' + off + '"] mark.log-hit');
			pane.querySelectorAll('mark.log-hit-now').forEach(function(m){
				m.classList.remove('log-hit-now');
			});
			find.at = hit ? find.hits.indexOf(hit) : -1;
			if (hit){
				hit.classList.add('log-hit-now');
				reveal(hit, !0);
			}
			showFind();
		}
		jumpTo({start: off}, function(){
			show();
			// the lines before the match load too, so what led to it is above it
			if (!view.atStart)
				older(show);
		});
		return !0;
	}

	function nearestHit(){
		var foot = pane.getBoundingClientRect().bottom, at = 0;
		for (var i = 0; i < find.hits.length; i++){
			if (find.hits[i].getBoundingClientRect().top > foot)
				break;
			at = i;
		}
		return at;
	}

	function step(by){
		var n = find.hits.length;
		if ((!n || (0 <= find.at && (0 < by ? n - 1 === find.at : 0 === find.at))) && wideMore()
			&& stepWide(n ? by : -1))
			return;
		if (!n)
			return;
		var cur = find.hits[find.at];
		if (cur)
			cur.classList.remove('log-hit-now');
		// the first step goes to the match nearest where the reader is, the last at or above the foot of the view, not
		// the oldest of the lines loaded; the steps go on from there
		find.round = 0 <= find.at && (0 < by ? find.hits.length - 1 === find.at : 0 === find.at);
		find.at = 0 > find.at ? nearestHit() : (find.at + by + find.hits.length) % find.hits.length;
		cur = find.hits[find.at];
		cur.classList.add('log-hit-now');
		setFollow(!1);
		reveal(cur, !0);
		showFind();
	}

	// all that is shown is worked out again, after a find or source change, or a refill
	// the divider before the first line of today after lines of yesterday, their offsets are below 0; the view stays on
	// the same lines when it goes in above them
	function markDay(){
		var old = pane.querySelector('.log-day'), prev = null, at = null;
		Array.prototype.some.call(pane.querySelectorAll('.log-entry[data-offset]'), function(el){
			var off = +el.getAttribute('data-offset');
			if (0 <= off && prev && 0 > +prev.getAttribute('data-offset'))
				at = el;
			prev = el;
			return 0 <= off;
		});
		if (old && old.nextElementSibling === at)
			return;
		var top = pane.getBoundingClientRect().top, height = pane.scrollHeight;
		if (old)
			old.parentNode.removeChild(old);
		if (at){
			var above = at.getBoundingClientRect().top < top;
			at.insertAdjacentHTML('beforebegin', '<span class="log-run log-day"><span>Start of today\'s log</span></span>');
			if (above && !follow)
				pane.scrollTop += pane.scrollHeight - height;
		}
	}

	function refresh(keepView){
		markDay();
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
			btn.title = "show only this release's search, snatch and processing";
			el.appendChild(btn);
		});
	}

	// --- event flows: the server keeps an index of the events of yesterday's and today's log and the lines of the flow
	// of each; the menu picks any number of kinds of event and single events, the pane shows the lines of their flows,
	// and a kind picked takes in a new event as it is logged
	var flow = {on: !1, picked: [], gen: null, sig: '', events: {}, cover: null, timer: null, asked: 0},
		kindNames = {snatch: 'downloads', process: 'post-processing', notify: 'notifications', fail: 'failures',
			'snatch-fail': 'failed downloads', 'process-fail': 'failed post-processing', 'notify-fail': 'notifier problems'},
		groupNames = {snatch: 'Downloads', process: 'Post-processing', notify: 'Notifications'},
		slowMs = 500;
	try {
		// a window an earlier page kept in this browser is of no use now
		localStorage.removeItem('sg-log-window');
	} catch (e) {}

	function size(n){
		return 1048576 > n ? Math.max(1, Math.round(n / 1024)) + ' KB' : (n / 1048576).toFixed(1) + ' MB';
	}

	// what the index of the server covers, under the bar
	function showCover(){
		var c = flow.cover;
		if (!c)
			return;
		var text = (c.yesterday ? 'Events of yesterday and today, ' + size(c.yesterday + c.size)
			: 'Events of today, ' + size(c.size) + (c.skipped ? ', yesterday left out as it took too long to read' : ''))
			+ ', indexed in ' + (c.build_ms / 1000).toFixed(1) + ' s';
		// the same text is not set again, a screen reader would read it again
		if (window$.text() !== text)
			window$.text(text);
		// the line can wrap to more rows, the pane takes what is left
		fit();
		if (follow)
			toBottom();
	}

	// the time of an event in the menu, with its day when it is not today
	function when(ev){
		var day = ev.time.slice(0, 10);
		return ('today' === dayName(day) ? '' : dayName(day) + ' ') + ev.time.slice(11, 16);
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
			// all failures is left out when it is the same as one kind of failure
			if (n && !('fail' === key && [data.counts['snatch-fail'], data.counts['process-fail'],
				data.counts['notify-fail']].indexOf(n) !== -1))
				kinds.append($('<option>').val('k:' + key).text('All ' + name + ' ('
					+ ('notify-fail' === key ? plural(n, 'time') : n) + ')'));
		});
		data.events.forEach(function(ev){
			// a problem of a notifier, as a missing key that repeats, is apart from a failed download or processing
			var g = 'notify-fail' === ev.key ? 'Notifier problems' : (ev.fail ? 'Failures' : groupNames[ev.kind]);
			flow.events[ev.id] = ev;
			(groups[g] = groups[g] || $('<optgroup>')).append($('<option>').val('e:' + ev.id).text(when(ev)
				+ '  ' + ev.text + (1 < ev.times ? '  (' + ev.times + ' times)' : '')));
		});
		event$.empty();
		if (kinds.children().length)
			event$.append(kinds);
		else
			event$.append($('<option disabled>').val('-').text('No events in the log of yesterday or today'));
		['Downloads', 'Post-processing', 'Notifications', 'Failures', 'Notifier problems'].forEach(function(g){
			if (groups[g])
				event$.append(groups[g].attr('label', g + ' (' + groups[g].children().length + ')'));
		});
		// a pick of an event that is no longer in the log goes
		flow.picked = flow.picked.filter(function(v){
			return !!event$[0].querySelector('option[value="' + v + '"]');
		});
		// with nothing picked, the box says what there is to pick
		// a notifier problem counts once however often it is logged, failures are of downloads and processing
		var have = [], problems = data.events.filter(function(ev){
			return 'notify-fail' === ev.key;
		}).length;
		[['snatch', 'download'], ['process', 'post-processing'], ['notify', 'notification']].forEach(function(k){
			if (data.counts[k[0]])
				have.push('post-processing' === k[1] ? data.counts[k[0]] + ' ' + k[1] : plural(data.counts[k[0]], k[1]));
		});
		if (data.counts['snatch-fail'] + data.counts['process-fail'])
			have.push(plural(data.counts['snatch-fail'] + data.counts['process-fail'], 'failure'));
		if (problems)
			have.push(plural(problems, 'notifier problem'));
		// the box says the counts of the first three kinds and how many more, the tip of the box has them all
		if (event$.data('select2'))
			event$.data('select2').selection.placeholder = {id: '', text: have.length
				? have.slice(0, 3).join(', ') + (3 < have.length ? ' +' + (have.length - 3) : '') : 'Pick events to show'};
		event$.next('.select2').find('.select2-selection').attr('title', have.length ? 'pick from ' + have.join(', ')
			: 'pick events to show');
		event$.val(flow.picked).trigger('change.select2');
		return !0;
	}

	// the events of the log file for the menu, and the lines of the flows picked when they changed
	function loadEvents(force){
		var asked = ++flow.asked;
		$.getJSON(sgRoot + '/events/view-log-events', {gen: force ? '' : flow.gen})
			.fail(function(){
				if (asked === flow.asked)
					failed('the events', function(){
						loadEvents(!0);
					});
			})
			.done(function(data){
				loaded('the events');
				if (asked !== flow.asked)
					return;
				flow.cover = data.cover;
				if (data.same){
					showCover();
					if (flow.on)
						loadFlow(!0);
					else
						markEvents();
					return;
				}
				flow.gen = data.gen;
				fillMenu(data);
				// the events picked in the address of the page, once the menu has them
				if (flow.initial){
					var want = flow.initial.filter(function(v){
						return !!event$[0].querySelector('option[value="' + v + '"]');
					});
					flow.initial = null;
					if (want.length){
						event$.val(want).trigger('change.select2');
						pick(want);
					} else
						related$.prop('hidden', !0);
				}
				showCover();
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
		var ids = [], kinds = [];
		flow.picked.forEach(function(v){
			('k' === v[0] ? kinds : ids).push(v.slice(2));
		});
		$.getJSON(sgRoot + '/events/view-log-flow', {ids: ids.join(','), kinds: kinds.join(','), min_level: level,
			sig: keep ? flow.sig : '', most: Math.min(cap, 2000)})
			.fail(function(){
				failed('the event lines', function(){
					loadFlow(!1);
				});
			})
			.done(function(data){
				loaded('the event lines');
				if (!flow.on || (keep && !view.live))
					return;
				flow.cover = data.cover;
				if (data.same)
					return showCover();
				flow.sig = data.sig;
				flow.totals = {events: data.events, flows: data.flows};
				var top = pane.scrollTop, bottom = follow;
				pane.innerHTML = data.html;
				view.atStart = !!data.at_start;
				view.live = !0;
				edge();
				addRelatedButtons(entries());
				var n = entries().length;
				relatedText$.text(describe() + ', ' + $('#minLevel option:selected').text().toLowerCase());
				relatedText$.attr('title', relatedText$.text()
					+ (data.total > n ? ', ' + data.total.toLocaleString() + ' lines at all levels' : ''));
				$('#log-related-older').prop('hidden', !(data.total > data.shown));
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
					// at the foot, as a link to a picked view opens, the new lines of the events come in
					if (view.live && atBottom())
						setFollow(!0);
				}
				// a pick whose lines are all below the level shown has a button to the lines of every level
				$('#log-related-lower').prop('hidden', !!entries().length || +level <= +$('#minLevel option').last().val());
			});
	}

	// pick kinds and events, or none for the live log again
	function pick(values){
		flow.picked = values || [];
		jumped = {};
		syncUrl();
		// the picks wrap the menu to more rows
		fit();
		if (!flow.picked.length){
			if (flow.on){
				flow.on = !1;
				flow.totals = null;
				navTips();
				pane$.removeClass('log-flow');
				related$.prop('hidden', !0);
				fit();
				reload();
			}
			return;
		}
		flow.on = !0;
		navTips();
		// a row of a flow already shows the lines of its download, it has no button for them
		pane$.addClass('log-flow');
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
	var view = {atStart: !!pane$.data('at-start'), live: !0, busy: !1, step: 500, slow: !1, day: pane$.data('day')},
		lastTop = 0;

	// the lines from the server are of another log than the pane, after midnight; the newest lines again
	function otherDay(data){
		if (data.day && view.day && data.day !== view.day && !flow.on){
			reload();
			return !0;
		}
		return !1;
	}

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
		// the event flows picked start where they start, not at the start of a log, they get no note
		var note = pane.querySelector('.log-edge'), atStart = view.atStart && !flow.on;
		if (atStart && !note){
			var height = pane.scrollHeight;
			// the first line the server has, of yesterday's zip or of today's file, older days are in other zips
			var t = pane.querySelector('.log-entry .log-time'), day = t ? dayName(t.textContent.slice(0, 10)) : 'today';
			pane.insertAdjacentHTML('afterbegin', '<span class="log-edge">'
				+ (/^\d/.test(day) ? 'Start of the log of ' + day : 'Start of ' + day + '\'s log') + '</span>');
			pane.scrollTop += pane.scrollHeight - height;
		} else if (!atStart && note)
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
			return $.getJSON(sgRoot + '/events/view-log-flow', $.extend({ids: ids.join(','), kinds: kinds.join(','),
				min_level: level, most: view.step}, params));
		}
		return $.getJSON(sgRoot + '/events/view-log-page', $.extend({min_level: level, count: view.step}, params));
	}

	// new lines in the pane get what the others have: buttons, the source and find, the counts and marks
	function settle(nodes){
		markDay();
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
		fresh$.text('loading');
		var began = performance.now();
		fetchPage({before: offsetOf(first)}).fail(function(){
			failed('older lines', older);
		}).done(function(){
			loaded('older lines');
		}).always(function(){
			view.busy = !1;
			showState();
		}).done(function(data){
			if (otherDay(data))
				return;
			// the time to show the lines, not to fetch them, a server that builds its index is not slow to show
			began = performance.now();
			var nodes = nodesOf(data.html), height = pane.scrollHeight;
			pane.insertBefore(fragmentOf(nodes), pane.firstChild);
			pane.scrollTop += pane.scrollHeight - height;
			lastTop = pane.scrollTop;
			view.atStart = !!data.at_start;
			if (view.marking)
				markOlder(first, nodes.length);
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
		fresh$.text('loading');
		var began = performance.now();
		fetchPage({after: offsetOf(last)}).fail(function(){
			failed('newer lines', newer);
		}).done(function(){
			loaded('newer lines');
		}).always(function(){
			view.busy = !1;
			showState();
		}).done(function(data){
			if (otherDay(data))
				return;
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
		fresh$.text('loading');
		var began = performance.now();
		fetchPage(params).fail(function(){
			failed('the lines', function(){
				jumpTo(params, then);
			});
		}).done(function(){
			loaded('the lines');
		}).always(function(){
			view.busy = !1;
			showState();
		}).done(function(data){
			if (otherDay(data))
				return;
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
		var all, at = pane.lastElementChild, added = [], gone = 0;
		if (null != data.from){
			// a restart came, the lines from before it come again with its divider and the band of the shutdown
			var cut = null;
			Array.prototype.some.call(entries(), function(x){
				return null != offsetOf(x) && +offsetOf(x) >= data.from && (cut = x);
			});
			for (var next; cut; cut = next){
				next = cut.nextElementSibling;
				if (cut.classList.contains('log-entry') && !cut.classList.contains('log-hide'))
					gone++;
				pane.removeChild(cut);
			}
			at = pane.lastElementChild;
		}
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
			fresh += Math.max(0, added.filter(function(x){return !x.classList.contains('log-hide');}).length - gone);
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
		follow$.prop('disabled', !1);
		source = new EventSource(sgRoot + '/events/view-log-stream?min_level=' + level + '&offset=' + offset);
		// the stream is ready at its first event, not at its open, as while SickGear starts or updates, an empty stream
		// opens that only asks the browser to try again in a second
		source.addEventListener('ready', function(){
			recovered();
			// open again after a break, as a restart, the events and the flows picked are read again, and a page that was
			// live goes live again, unless the reader paused or scrolled since; the stream marks the restart itself
			var again = streamBroke && liveAtBreak && view.live && !flow.on && userAt < brokeAt;
			if (streamBroke){
				loadEvents(!0);
				// an update offer the page was drawn with is asked again of the SickGear that is up now
				refreshUpdateOffers();
			}
			streamBroke = liveAtBreak = !1;
			if (again && !follow){
				setFollow(!0);
				toBottom();
			}
			showState();
		});
		source.onmessage = function(e){
			offset = +e.lastEventId || offset;
			add(JSON.parse(e.data));
		};
		source.onerror = function(){
			if (!streamBroke){
				// the state when the stream broke, as the pane can shift off its foot while the state word changes
				liveAtBreak = follow && view.live && !flow.on;
				brokeAt = Date.now();
			}
			streamBroke = !0;
			if (EventSource.CLOSED === source.readyState){
				// refused, as while SickGear restarts or with 5 log pages open, the page tries again by itself
				source = null;
				state$.text('updates off').removeClass('log-is-live');
				setTip(state$[0], 'new lines stopped, as at a restart or with 5 log pages open, the page tries again');
				follow$.prop('disabled', !0);
				retry$.prop('hidden', !1);
				retrySoon();
			} else {
				// the browser tries the stream again each second while SickGear starts, a failed load waits on it quietly
				state$.text('reconnecting').removeClass('log-is-live log-is-failed');
				retry$.prop('hidden', !0);
			}
		};
	}

	// --- the jump buttons: the next error, warning or snatch below the one jumped to last, centred and marked a moment
	function jump(kind, btn, by){
		var all = shown('.log-' + kind);
		if (!all.length)
			return;
		var at = Array.prototype.indexOf.call(all, jumped[kind]),
			i = 0 > at ? (0 < by ? 0 : all.length - 1) : (at + by + all.length) % all.length, el = all[i];
		jumped[kind] = el;
		setFollow(!1);
		userAt = 0;
		reveal(el);
		el.classList.remove('log-flash');
		void el.offsetWidth;
		el.classList.add('log-flash');
		setTip(btn, (i + 1) + ' of ' + all.length + ' in the lines loaded, Shift and click for the one before');
	}

	// --- the buttons over the pane: its first and last line, and the start of the event before or after the top of the
	// view; with events picked, the first line of the flow of each, else the line of each event the server index has
	function eventStarts(){
		return shown(flow.on ? '.log-flow-start' : '.log-event-line');
	}

	// the event before or after the line at the top of the view, put at the top
	function eventFrom(by){
		// the line at the top of the view is the one there now, at the top or below the padding of the pane at its start
		var all = eventStarts(), top = pane.getBoundingClientRect().top, found = null,
			pad = parseFloat(getComputedStyle(pane).paddingTop) || 0;
		for (var i = 0; i < all.length; i++){
			var y = all[i].getBoundingClientRect().top - top;
			if (0 < by && pad + 6 < y){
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
		userAt = 0;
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
			// the first line of yesterday's log, its offsets are below 0, or of today's
			jumpTo({start: flow.cover && flow.cover.yesterday ? -flow.cover.yesterday : 0});
	});
	pane$.on('keyup', function(e){
		if ('End' === e.key && view.live && atBottom())
			setFollow(!0);
	}).on('keydown', function(e){
		if (e.ctrlKey && !e.altKey && !e.shiftKey && ('ArrowUp' === e.key || 'ArrowDown' === e.key)){
			e.preventDefault();
			('ArrowUp' === e.key ? navTop$ : navBottom$).trigger('click');
		}
	});

	// the join of older lines that a click loaded and the lines before them, with how many came, at the top of the view
	function markOlder(first, n){
		var old = pane.querySelector('.log-older');
		if (old)
			old.parentNode.removeChild(old);
		if (!first || !first.parentNode)
			return;
		var words = n ? plural(n, 'older line') + ' above' : 'no older lines at this level';
		first.insertAdjacentHTML('beforebegin', '<span class="log-run log-older"><span>' + words + '</span></span>');
		var mark = pane.querySelector('.log-older');
		pane.scrollTop += mark.getBoundingClientRect().top - pane.getBoundingClientRect().top - pane.clientHeight / 3;
	}

	$('#log-related-older').on('click', function(){
		var btn$ = $(this);
		view.marking = !0;
		older(function(){
			view.marking = !1;
			btn$.prop('hidden', !!view.atStart);
			// at the start of the log the button goes, the start of the log shows at the top
			if (view.atStart && !pane.querySelector('.log-older'))
				pane.scrollTop = 0;
		});
	});

	$('#log-related-lower').on('click', function(){
		$('#minLevel').val($('#minLevel option').last().val()).trigger('change');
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
			// the text in the line, a processing shown by its nzb name has the file name in its line
			var text = (ev.match || ev.text).replace(/\.\.\.$/, '').split(/https?:/)[0];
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

	// --- tips: the titles of the controls of this view as qtips, each made when the pointer is first over it, so a
	// button added later, as on a snatch row, has one too; under the bar, left of the buttons over the pane
	// the tip shows on keyboard focus too, not only under the mouse
	$(document).on('mouseenter focusin', '#log-bar [title], #log-related [title], #log-nav [title], #log-pane .log-related-btn[title],'
		+ ' .h2footer a[title]', function(e){
		var el$ = $(this);
		if (el$.data('qtip'))
			return;
		// the tips of find and the events menu are over them and under the mouse only, so typing or a list open does not
		// hide the count, the state or the list
		var side = !!this.closest('#log-nav'), over = el$.hasClass('log-bar-events') || 'log-find' === this.id;
		if (over && 'focusin' === e.type)
			return;
		el$.qtip({
			content: {attr: 'title'},
			show: {event: over ? 'mouseenter' : 'mouseenter focusin', solo: !0, ready: !0},
			hide: {event: 'mouseleave focusout'},
			position: {viewport: $(window), my: side ? 'right center' : (over ? 'bottom center' : 'top center'),
				at: side ? 'left center' : (over ? 'top center' : 'bottom center')},
			style: {classes: 'qtip-dark qtip-rounded qtip-shadow'}
		});
	});

	// a tip that changes, in its qtip once it has one, else in the title it is made from
	function setTip(el, text){
		var api = $(el).data('qtip');
		if (api){
			api.set('content.text', text);
			// qtip keeps the title it was made from here and puts it back when it goes, it is the tip of now too
			el.setAttribute('oldtitle', text);
		}
		else
			el.title = text;
	}

	$.each(jumps, function(kind, btn$){
		btn$.on('click', function(e){
			jump(kind, this, e.shiftKey ? -1 : 1);
		});
	});

	follow$.on('click', function(){
		if (!follow && !view.live)
			return goLive();
		userAt = 0;
		// a press while the stream is down is the reader's choice, the page keeps it when the stream opens again
		liveAtBreak = !1;
		setFollow(!follow);
	});

	// find as it is typed; Enter and Shift+Enter step, Esc clears
	var findTimer;
	// the clear button inside the find box, shown when it has text
	var findClear$ = $('#log-find-clear');
	function clearFind(){
		find$.val('');
		find.text = '';
		findClear$.prop('hidden', !0);
		refresh();
		findWide();
		syncUrl();
	}
	findClear$.on('click', function(){
		clearFind();
		find$.trigger('focus');
	});

	find$.on('input', function(){
		findClear$.prop('hidden', !find$.val());
		clearTimeout(findTimer);
		findTimer = setTimeout(function(){
			find.text = find$.val().trim();
			refresh();
			findWide();
			syncUrl();
		}, 200);
	}).on('keydown', function(e){
		if ('Enter' === e.key){
			e.preventDefault();
			clearTimeout(findTimer);
			if (find.text !== find$.val().trim()){
				find.text = find$.val().trim();
				refresh(!0);
				findWide();
				syncUrl();
			}
			step(e.shiftKey ? -1 : 1);
		} else if ('Escape' === e.key && find$.val()){
			e.preventDefault();
			clearFind();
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
	event$.select2({placeholder: 'Pick events to show', width: '100%', closeOnSelect: !1,
		dropdownCssClass: 'log-event-results', templateSelection: function(item, el){
			var text = item.text || '', id = item.id || '', ev = flow.events[id.slice(2)];
			if (el && el.attr)
				el.attr('title', text);
			return pickLabel(id, text, ev);
		}}).on('select2:opening', function(){
		// a tip open on the page goes, the list of the menu is under the pointer now
		$('.qtip').qtip('hide');
	}).on('select2:selecting', function(e){
		// Tab leaves the menu, it does not pick the item under the highlight, as select2 does
		if (tabbing){
			e.preventDefault();
			event$.select2('close');
		}
	}).on('change select2:close', function(e){
		nameEvents();
		if ('change' === e.type)
			pick(event$.val() || []);
	});

	// a Tab is being pressed, for the events menu to not pick on it
	var tabbing = !1;
	document.addEventListener('keydown', function(e){
		if ('Tab' === e.key){
			tabbing = !0;
			setTimeout(function(){
				tabbing = !1;
			}, 0);
		}
	}, !0);

	// the field select2 makes for the events menu is read out by the name of the menu, not as a search
	function nameEvents(){
		event$.next('.select2').find('.select2-search__field').attr('aria-label', 'Events to show');
	}
	nameEvents();

	// keys of the page, when the focus is not in a field: / to find, [ and ] for the event before and after
	$(document).on('keydown', function(e){
		var t = e.target;
		if (e.ctrlKey || e.metaKey || e.altKey || (t && (/^(INPUT|TEXTAREA|SELECT)$/.test(t.tagName) || t.isContentEditable)))
			return;
		if ('/' === e.key){
			e.preventDefault();
			find$.trigger('focus').trigger('select');
		} else if ('[' === e.key || ']' === e.key){
			e.preventDefault();
			stepEvent('[' === e.key ? -1 : 1);
		}
	});

	// Esc closes the events menu wherever the focus is
	$(document).on('keydown', function(e){
		if ('Escape' === e.key && event$.data('select2') && event$.select2('isOpen'))
			event$.select2('close');
	});

	// wrap long lines or scroll them sideways, kept for the next visit of this browser
	function setWrap(on, keep){
		pane$.toggleClass('wrap', on);
		wrap$.text(on ? 'Unwrap' : 'Wrap');
		if (!keep)
			try {
				localStorage.setItem('sg-log-wrap', on ? '1' : '');
			} catch (e) {}
		if (follow)
			toBottom();
	}
	wrap$.on('click', function(){
		setWrap(!pane$.hasClass('wrap'));
	});
	// a narrow window wraps unless this browser chose before, so its lines are read without a scroll sideways
	var narrow = 600 >= window.innerWidth, wrapChoice = null;
	try {
		wrapChoice = localStorage.getItem('sg-log-wrap');
	} catch (e) {}
	if (wrapChoice || (null === wrapChoice && narrow))
		setWrap(!0, !0);
	// the class the page set before the lines were drawn, the pane has its own now
	document.documentElement.classList.remove('log-wrap-first');

	// More shows the rest of the bar on a narrow window
	$('#log-keys-hint').on('click', function(){
		if (!$('#log-bar').hasClass('log-more-open'))
			$('#log-more').trigger('click');
		var keys = document.querySelector('#log-bar .log-keys');
		keys.classList.remove('log-flash');
		void keys.offsetWidth;
		keys.classList.add('log-flash');
		keys.focus();
	});

	$('#log-more').on('click', function(){
		var open = !$('#log-bar').hasClass('log-more-open');
		$('#log-bar').toggleClass('log-more-open', open);
		$(this).attr('aria-expanded', open ? 'true' : 'false').text(open ? 'Less' : 'More');
		fit();
	});

	// Retry asks again for what failed, or opens the stream of new lines again
	function retryNow(){
		var again = retryFn || connect;
		failedWhat = '';
		retryFn = null;
		retry$.prop('hidden', !0);
		showState();
		again();
	}
	retry$.on('click', retryNow);

	pane$.on('scroll', function(){
		showNavSoon();
		var bottom = atBottom(), up = pane.scrollTop < lastTop, down = pane.scrollTop > lastTop,
			reader = 1500 >= Date.now() - userAt;
		lastTop = pane.scrollTop;
		// the reader who scrolls to the foot goes back to live; a Pause, a fit of the pane or a jump that ends at the foot
		// stays where it is
		if (bottom && !follow && view.live && reader && down)
			setFollow(!0);
		else if (!bottom && follow)
			setFollow(!1);
		// scrolled by the reader within a screen of the top going up, the lines before load; of the bottom going down,
		// the lines after; a step of find or a jump does not load more
		if (!reader)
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


	// the newest lines of the level and count fill the pane again from the server and start a new stream, no page load
	function reload(){
		if (source){
			source.close();
			source = null;
		}
		state$.text('loading');
		$.getJSON(sgRoot + '/events/view-log-lines', {min_level: level})
			.fail(function(){
				failed('the log', reload);
			})
			.done(function(data){
				loaded('the log');
				pane.innerHTML = data.html;
				offset = data.offset;
				view.day = data.day;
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
				syncUrl();
				connect();
			});
	}

	$('#minLevel').on('change', function(){
		level = $('#minLevel').val();
		if (flow.on){
			flow.sig = '';
			loadFlow(!1);
			syncUrl();
		} else
			reload();
	});

	// what is over the pane can change its height at any time, as the chips of the events menu or the banner of a flow
	// do; the pane fits again then, so its foot stays at the foot of the window
	if (window.ResizeObserver){
		var refit = new ResizeObserver(function(){
			fit();
			if (follow)
				toBottom();
		});
		['log-bar', 'log-related', 'log-window'].forEach(function(id){
			var el = document.getElementById(id);
			if (el)
				refit.observe(el);
		});
	}

	$(window).on('resize load', function(){
		fit();
		if (follow)
			toBottom();
	});
	// the view in the address of the page: the level, the text to find and the events picked, for a link to it
	var asked = new URLSearchParams(location.search);
	if (asked.get('find')){
		find$.val(asked.get('find'));
		find.text = asked.get('find').trim();
		findClear$.prop('hidden', !1);
	}
	if (asked.get('events'))
		flow.initial = asked.get('events').split(',');

	addRelatedButtons(entries());
	edge();
	fit();
	showSources();
	refresh();
	findWide();
	loadEvents(!0);
	// a page with no live updates still finds new events
	setInterval(function(){
		if (!source)
			loadEvents();
	}, 15000);
	toBottom();
	connect();
});
