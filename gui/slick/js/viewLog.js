/** @namespace $.SickGear.Root */
// the view-log page: the log pane fills the window and scrolls on its own, new log lines are pushed to it by the
// server as they are written, it follows them at the bottom until the view is scrolled up or paused
$(function(){
	var pane$ = $('#log-pane'), pane = pane$[0];
	if (!pane)
		return;
	var cap = 2000, follow = !0, fresh = 0, source = null,
		offset = +pane$.data('offset'), level = pane$.data('level'), levelVar = pane$.data('level-var'),
		follow$ = $('#log-follow'), count$ = $('#log-count'), state$ = $('#log-state'), retry$ = $('#log-retry');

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

	function showCount(){
		var n = entries().length;
		count$.text(n + ' line' + (1 === n ? '' : 's'));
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
		var all;
		if (data.last && (all = entries()).length)
			all[all.length - 1].innerHTML = data.last;
		if (data.html){
			pane.insertAdjacentHTML('beforeend', data.html);
			if (!follow)
				fresh += (data.html.match(/class="log-entry"/g) || []).length;
		}
		trim();
		showCount();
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

	follow$.on('click', function(){
		setFollow(!follow);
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
				fit();
				showCount();
				setFollow(!0);
				history.replaceState(null, '', '?' + levelVar + '=' + level);
				connect();
			});
	});

	$(window).on('resize load', function(){
		fit();
		if (follow)
			toBottom();
	});
	fit();
	showCount();
	toBottom();
	connect();
});
