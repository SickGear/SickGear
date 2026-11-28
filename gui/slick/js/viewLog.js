/** @namespace $.SickGear.Root */
// the view-log page: the log pane fills the window and scrolls on its own, new log lines are pushed to it by the
// server as they are written, it follows them at the bottom until the view is scrolled up or paused; the bar finds
// text, shows one source, and jumps to the errors and warnings in the pane
$(function(){
	var pane$ = $('#log-pane'), pane = pane$[0];
	if (!pane)
		return;
	var cap = 2000, follow = !0, fresh = 0, source = null, find = '', thread = '', jumped = {},
		offset = +pane$.data('offset'), level = pane$.data('level'), levelVar = pane$.data('level-var'),
		follow$ = $('#log-follow'), count$ = $('#log-count'), state$ = $('#log-state'), retry$ = $('#log-retry'),
		find$ = $('#log-find'), source$ = $('#log-source'), errors$ = $('#log-errors'), warnings$ = $('#log-warnings');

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

	function atBottom(){
		return 30 > pane.scrollHeight - pane.scrollTop - pane.clientHeight;
	}

	function toBottom(){
		pane.scrollTop = pane.scrollHeight;
	}

	function plural(n, word){
		return n + ' ' + word + (1 === n ? '' : 's');
	}

	// the lines shown, of all lines when a find or a source hides some
	function showCount(){
		var all = entries().length, shown = pane.querySelectorAll('.log-entry:not(.log-hide)').length;
		count$.text(all === shown ? plural(all, 'line') : shown + ' of ' + plural(all, 'line'));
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

	// an entry is shown when it has the text to find and is of the source picked
	function filter(nodes){
		var text = find.toLowerCase();
		Array.prototype.forEach.call(nodes, function(el){
			var hide = (thread && thread !== el.getAttribute('data-thread'))
				|| (text && -1 === el.textContent.toLowerCase().indexOf(text));
			el.classList.toggle('log-hide', !!hide);
		});
		pane$.toggleClass('log-filtered', !!(find || thread));
	}

	// the jump buttons count the errors and warnings that are shown
	function showLevels(){
		$.each({error: errors$, warning: warnings$}, function(lvl, btn$){
			var n = pane.querySelectorAll('.log-' + lvl + ':not(.log-hide)').length;
			btn$.text(plural(n, lvl)).prop('hidden', !n);
		});
	}

	// the sources in the pane, the busiest first, the one picked kept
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
		source$.empty().append($('<option value="">').text('All sources'));
		names.forEach(function(t){
			source$.append($('<option>').val(t).text(t + (count[t] ? ' (' + count[t] + ')' : '')));
		});
		source$.val(thread);
	}

	function refresh(){
		filter(entries());
		showCount();
		showLevels();
	}

	// the oldest lines go when there are more than the cap, a paused view stays on the lines it shows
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

	function add(data){
		var all, at = pane.lastElementChild;
		if (data.last && (all = entries()).length)
			all[all.length - 1].outerHTML = data.last;
		if (data.html){
			pane.insertAdjacentHTML('beforeend', data.html);
			var added = [], el = at ? at.nextElementSibling : pane.firstElementChild;
			for (; el; el = el.nextElementSibling)
				added.push(el);
			filter(added);
			if (!follow)
				fresh += added.filter(function(x){return !x.classList.contains('log-hide');}).length;
		}
		trim();
		showCount();
		showLevels();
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

	// the next error or warning below the one jumped to last, or from the top, centred and marked for a moment
	function jump(lvl){
		var all = pane.querySelectorAll('.log-' + lvl + ':not(.log-hide)');
		if (!all.length)
			return;
		var i = (Array.prototype.indexOf.call(all, jumped[lvl]) + 1) % all.length, el = all[i];
		jumped[lvl] = el;
		setFollow(!1);
		el.scrollIntoView({block: 'center'});
		el.classList.remove('log-flash');
		void el.offsetWidth;
		el.classList.add('log-flash');
		$(this).attr('title', (i + 1) + ' of ' + all.length + ', click for the next');
	}

	follow$.on('click', function(){
		setFollow(!follow);
	});

	errors$.on('click', function(){
		jump.call(this, 'error');
	});

	warnings$.on('click', function(){
		jump.call(this, 'warning');
	});

	// find text as it is typed, Esc clears it; the view stays on the newest line found
	var findTimer;
	find$.on('input', function(){
		clearTimeout(findTimer);
		findTimer = setTimeout(function(){
			find = find$.val().trim();
			refresh();
			if (follow)
				toBottom();
		}, 150);
	}).on('keydown', function(e){
		if ('Escape' === e.key && find$.val()){
			find$.val('').trigger('input');
			e.preventDefault();
		}
	});

	source$.on('change', function(){
		thread = source$.val();
		refresh();
		if (follow)
			toBottom();
	});

	// wrap long lines or scroll them sideways, kept for the next visit of this browser
	var wrap$ = $('#log-wrap');
	function setWrap(on){
		pane$.toggleClass('wrap', on);
		wrap$.attr('aria-pressed', on ? 'true' : 'false').toggleClass('active', on);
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

	// another level fills the pane again from the server and starts a new stream, no page load
	$('#minLevel').on('change', function(){
		level = $(this).val();
		if (source){
			source.close();
			source = null;
		}
		state$.text('loading');
		$.getJSON($.SickGear.Root + '/events/view-log-lines', {min_level: level})
			.done(function(data){
				pane.innerHTML = data.html;
				offset = data.offset;
				jumped = {};
				fit();
				showSources();
				refresh();
				setFollow(!0);
				history.replaceState(null, '', '?' + levelVar + '=' + level);
				connect();
			});
	});

	// the source menu lists the sources of new lines too, when it is opened
	source$.on('focus mousedown', function(){
		if (source$.find('option').length - 1 !== new Set(Array.prototype.map.call(entries(), function(el){
			return el.getAttribute('data-thread');
		}).filter(Boolean)).size)
			showSources();
	});

	$(window).on('resize load', function(){
		fit();
		if (follow)
			toBottom();
	});
	fit();
	showSources();
	refresh();
	toBottom();
	connect();
});
