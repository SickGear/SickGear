/** the page foot: the times of the next searches, counted down to, and the layout of those times */
var footerTimeUrl = $.SickGear.Root + '/get-footer-time';
// the next search times count down here, a page can stay open for hours
var footerSkew = 0, footerFetched = 0;

// time left in words, as MainHandler.footer_time_left words it
function footerTimeLeft(secs){
	if (0 >= secs) return 'now';
	var mins = Math.max(1, Math.floor(secs / 60)), d = Math.floor(mins / 1440), h = Math.floor(mins / 60) % 24, m = mins % 60;
	return 'in ' + (d ? d + ' d' + (h ? ' ' + h + ' h' : '') : h ? h + ' h' + (m ? ' ' + m + ' min' : '') : m + ' min');
}

function footerTick(){
	var now = Date.now() / 1000 + footerSkew, due = !1, timeleft = $('#footer-layout .icon-glyph').hasClass('timeleft');
	$('.footer [data-at]').each(function(){
		var left = +this.getAttribute('data-at') - now;
		if (0 >= left){
			due = !0;
			$(this).text('now');
		} else if (timeleft){
			$(this).text(footerTimeLeft(left));
		}
	});
	// a search that is due runs within a minute or so, its next run is then fetched
	if (due && 60000 <= Date.now() - footerFetched){
		getFooterTime({'change_layout': 0});
	}
}

function footerLayout(layout){
	var label = 'Show times as ' + ('timeleft' === layout ? 'clock time' : 'time left') + ', for every browser';
	$('#footer-layout').attr({'aria-label': label, title: label})
		.find('.icon-glyph').removeClass('time timeleft').addClass(layout);
}

function getFooterTime(params){
	params = /undefined/.test(params) && {} || params;
	footerFetched = Date.now();
	$.getJSON(footerTimeUrl, params, function(data){
		var layout, enabledPropers = !1;
		$.each(data, function(i, event){
			$.each(event, function(k, v){
				var info = k.match(/(.*)_(timeleft|time)$/);
				if (info){
					layout = info[2];
					// a search that is stopped has no next run, it is marked until a refetch finds one
					$('.footer').find('.' + info[1]).html(v).attr('data-at', event.at)
						.toggleClass('footer-warn', 'stopped' === v)
						.attr('title', 'stopped' === v ? 'Search task not running, see the log' : null);
					enabledPropers |= /propers/.test(info[1]); // enable only if key is found in response
				}
			});
		});
		layout && footerLayout(layout);
		$('#next-connect-propers').toggle(!!enabledPropers);
		footerTick();
	}).fail(function(){
		// only a press of the layout button asks for a change, a failed refresh of the times stays quiet
		if (0 !== params.change_layout){
			var note$ = $('#footer-note').text('could not change');
			setTimeout(function(){ note$.text(''); }, 4000);
		}
	});
}

$(function(){
	$('#footer-layout').on('click', function(){
		getFooterTime();
	});
	// the server clock, a browser clock that is off does not move the times
	footerSkew = +$('.footer-next').attr('data-now') - Date.now() / 1000 || 0;
	footerFetched = Date.now();
	footerTick();
	setInterval(footerTick, 30000);
});

// how long the browser took from the request to the page loaded, next to how long SickGear took to make it
$(window).on('load', function(){
	setTimeout(function(){
		var nav = window.performance && performance.getEntriesByType && performance.getEntriesByType('navigation')[0];
		if (nav && 0 < nav.loadEventStart){
			var ms = Math.round(nav.loadEventStart);
			$('#footer-shown').text(', shown in ' + (1000 > ms ? ms + ' ms' : (ms / 1000).toFixed(1) + ' s'));
		}
	}, 0);
});
