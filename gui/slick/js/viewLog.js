/** @namespace $.SickGear.Root */
// the view-log page: the log pane fills the window and scrolls on its own, new log lines are pushed to it by the
// server as they are written, it follows them at the bottom until the view is scrolled up or paused.
// The bar: find marks each match and steps through them, or shows only the lines that match; a source shows the lines of
// one thread; the lines of a download show only the lines of one snatch; the jump buttons step through the errors,
// warnings and snatches shown
$(function(){
	var pane$ = $('#log-pane'), pane = pane$[0];
	if (!pane)
		return;
	var cap = 2000, lines = +pane$.data('lines') || 1000, follow = !0, fresh = 0, source = null, thread = '', related = null, jumped = {},
		find = {text: '', only: !1, hits: [], at: -1},
		offset = +pane$.data('offset'), level = pane$.data('level'), levelVar = pane$.data('level-var'),
		follow$ = $('#log-follow'), wrap$ = $('#log-wrap'), count$ = $('#log-count'), state$ = $('#log-state'),
		retry$ = $('#log-retry'), find$ = $('#log-find'), findOnly$ = $('#log-find-only'), findCount$ = $('#log-find-count'),
		findPrev$ = $('#log-find-prev'), findNext$ = $('#log-find-next'), source$ = $('#log-source'),
		related$ = $('#log-related'), relatedText$ = $('#log-related-text'),
		jumps = {error: $('#log-errors'), warning: $('#log-warnings'), snatch: $('#log-snatches')},
		words = {error: 'error', warning: 'warning', snatch: 'snatch'},
		rxSnatch = /Downloading (\S+) from /, rxShow = /^(.+?)[. _-](?:S\d{1,4}(?:E\d{1,4})?|\d{1,2}x\d{1,3}|\d{4}[. _-]\d{2}[. _-]\d{2})\b/i;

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

	// --- what is shown: a source, the lines of a download, and with "only matches" the lines found
	function timeOf(el){
		var t = el.querySelector('.log-time');
		return t ? Date.parse(t.textContent.replace(/\s+/, 'T')) : NaN;
	}

	function plain(text){
		return ' ' + text.toLowerCase().replace(/[^a-z0-9]+/g, ' ') + ' ';
	}

	// the episodes a line names, as S29E05, s29e5 or 29x5, each as season x episode
	function episodesIn(text){
		var found = [], rx = / s(\d{1,4})e(\d{1,4}) | (\d{1,4})x(\d{1,4}) /g, m;
		text = text.replace(/ /g, '  ');
		while ((m = rx.exec(text)))
			found.push((+(m[1] || m[3])) + 'x' + (+(m[2] || m[4])));
		return found;
	}

	// the lines of a download, from the log of .200 and of live: in its thread, the lines of the same search run before
	// the snatch that name the release, its episode, or its show with no other episode (a backlog thread is one show
	// and names it on every line); the snatch; the lines just after it in its thread, as the client reply and the IMDb
	// look up, up to the next line of a provider; and any later line of another thread that names the release, as the
	// processing of its file
	function relatedSet(snatch){
		var all = Array.prototype.slice.call(entries()), at = all.indexOf(snatch), set = new Set([snatch]),
			release = plain(related.release), show = related.show, ep = related.ep.trim(), last = timeOf(snatch),
			el, i, t, text, eps;
		for (i = at - 1; 0 <= i && 1500 > set.size; i--){
			el = all[i];
			if (related.thread !== el.getAttribute('data-thread'))
				continue;
			t = timeOf(el);
			// a gap of minutes is the run before
			if (120000 < last - t)
				break;
			last = t;
			text = plain(el.textContent);
			// the start of the search run, as "Beginning backlog search for: [South Park]", is the first line
			if (/ beginning (?:backlog|recent|manual|proper) search /.test(text)){
				set.add(el);
				break;
			}
			if (-1 !== text.indexOf(release)){
				set.add(el);
				continue;
			}
			eps = episodesIn(text);
			if (eps.length ? eps.every(function(x){return x === ep;}) : (show && -1 !== text.indexOf(show)))
				set.add(el);
		}
		for (var after = 0, i = at + 1, last = timeOf(snatch); all.length > i; i++){
			el = all[i];
			if (related.thread !== el.getAttribute('data-thread')){
				if (-1 !== plain(el.textContent).indexOf(release))
					set.add(el);
				continue;
			}
			t = timeOf(el);
			if (12 > after && !el.querySelector('.log-source') && 120000 > t - last){
				last = t;
				set.add(el);
				after++;
			} else {
				after = 12;
				if (-1 !== plain(el.textContent).indexOf(release))
					set.add(el);
			}
		}
		return set;
	}

	function isRelated(el){
		return related.set.has(el);
	}

	function filter(nodes){
		var text = find.only && find.text.toLowerCase();
		Array.prototype.forEach.call(nodes, function(el){
			var hide = (thread && thread !== el.getAttribute('data-thread'))
				|| (related && !isRelated(el))
				|| (text && -1 === el.textContent.toLowerCase().indexOf(text));
			el.classList.toggle('log-hide', !!hide);
		});
		// the restart dividers stand between lines that a filter may hide, so they go too
		pane$.toggleClass('log-filtered', !!(thread || related || text));
	}

	function showCount(){
		var all = entries().length, n = shown().length;
		count$.text(all === n ? plural(all, 'line') : n + ' of ' + plural(all, 'line'));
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

	// all that is shown is worked out again, after a find, source or download change, or a refill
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

	// --- the lines of a download: a snatch row gets a button that shows only the lines of its search and snatch
	function addRelatedButtons(nodes){
		Array.prototype.forEach.call(nodes, function(el){
			if (!el.classList.contains('log-snatch') || el.querySelector('.log-related-btn'))
				return;
			// the label is drawn by the style sheet, so it is not in the text of the line, to find or copy
			var btn = document.createElement('button');
			btn.type = 'button';
			btn.className = 'log-related-btn';
			btn.setAttribute('aria-label', 'Lines of this download');
			btn.title = 'show only the lines of the search and snatch of this release';
			el.appendChild(btn);
		});
	}

	function setRelated(el){
		if (!el){
			related = null;
			related$.prop('hidden', !0);
		} else {
			var release = (el.textContent.match(rxSnatch) || [])[1];
			if (!release)
				return;
			var show = (release.match(rxShow) || [])[1], sxe = release.match(/S(\d{1,4})E(\d{1,4})/i);
			// the episode as the search lines name it, e.g. 2x5
			related = {release: release, thread: el.getAttribute('data-thread'), show: show ? plain(show) : '',
				ep: sxe ? (+sxe[1]) + 'x' + (+sxe[2]) : ''};
			related.set = relatedSet(el);
			relatedText$.text(release);
			related$.prop('hidden', !1);
		}
		jumped = {};
		setFollow(!related);
		refresh();
		if (el && related)
			reveal(el);
	}

	// --- new lines and the cap
	function trim(){
		var extra = entries().length - cap;
		if (0 >= extra)
			return;
		var before = pane.scrollHeight;
		while (0 < extra && pane.firstChild){
			if (pane.firstChild.classList && pane.firstChild.classList.contains('log-entry'))
				extra--;
			pane.removeChild(pane.firstChild);
		}
		if (!follow)
			pane.scrollTop -= before - pane.scrollHeight;
	}

	var sourcesTimer;
	function add(data){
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
		if (follow)
			toBottom();
		showState();
	}

	function connect(){
		if (source)
			source.close();
		retry$.prop('hidden', !0);
		state$.text('connecting');
		source = new EventSource($.SickGear.Root + '/events/view-log-stream?min_level=' + level + '&offset=' + offset);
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

	$.each(jumps, function(kind, btn$){
		btn$.on('click', function(){
			jump(kind, this);
		});
	});

	follow$.on('click', function(){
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

	pane$.on('click', '.log-related-btn', function(){
		setRelated(this.closest('.log-entry'));
	});
	$('#log-related-clear').on('click', function(){
		setRelated(null);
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
		var bottom = atBottom();
		if (bottom && !follow)
			setFollow(!0);
		else if (!bottom && follow)
			setFollow(!1);
	});

	// the pane keeps at least the lines loaded, and room for new ones
	cap = Math.max(cap, lines * 2);

	// another level or count of lines fills the pane again from the server and starts a new stream, no page load
	$('#minLevel, #log-lines').on('change', function(){
		level = $('#minLevel').val();
		lines = +$('#log-lines').val() || lines;
		cap = Math.max(2000, lines * 2);
		if (source){
			source.close();
			source = null;
		}
		state$.text('loading');
		$.getJSON($.SickGear.Root + '/events/view-log-lines', {min_level: level, max_lines: lines})
			.done(function(data){
				pane.innerHTML = data.html;
				offset = data.offset;
				jumped = {};
				related = null;
				related$.prop('hidden', !0);
				addRelatedButtons(entries());
				fit();
				showSources();
				setFollow(!0);
				refresh();
				history.replaceState(null, '', '?' + levelVar + '=' + level + (1000 === lines ? '' : '&max_lines=' + lines));
				connect();
			});
	});

	$(window).on('resize load', function(){
		fit();
		if (follow)
			toBottom();
	});
	addRelatedButtons(entries());
	fit();
	showSources();
	refresh();
	toBottom();
	connect();
});
