/** the cache page: its table sort, filter and stripes, provider buttons, tips, keys, and the copy of a whole link */
$(document).ready(function()
{
	var table$ = $('#cacheTable'), provs$ = $('.cache-provider'), said$ = $('.cache-said'), narrow = [],
		capped = 1 === table$.data('capped'),
		copyTip = function (btn$) {
			return $('<span>').append($('<span>').text(btn$.attr('data-when')), '<br>',
				$('<span>').text('press to copy: ' + btn$.attr('data-tip')));
		},
		// the table is one stop of the tab key, the arrow keys move in it; the stop is a release name or a show link
		stop = function (el) {
			table$.find('tbody [tabindex="0"]').attr('tabindex', '-1');
			$(el).attr('tabindex', '0');
		},
		firstStop = function () {
			var cur = table$.find('tbody [tabindex="0"]');
			if (!cur.length || cur.closest('tr').hasClass('filtered'))
				stop(table$.children('tbody').children('tr:not(.filtered)').first().find('.cache-name'));
		};
	table$.find('thead th').each(function () {
		// the filter row hides the same columns as the header on a narrow screen
		narrow.push((/col-x?wide/.exec(this.className) || [''])[0]);
	});

	table$.filter(':has(tbody tr)').on('filterEnd', function (e, config) {
		var filters = $.tablesorter.getFilters(this) || [], used = '' !== filters.join('');
		// a filter looks at the releases on the page, not all the cache keeps
		$('.cache-count').text(config.filteredRows + ' of ' + table$.data('shown') + (capped ? ' shown' : '') + ' match');
		$('.cache-match').prop('hidden', !used);
		$('.cache-none').prop('hidden', !used || 0 < config.filteredRows);
		provs$.each(function () {
			$(this).attr('aria-pressed', String(filters[0] === $(this).data('prov') + '='));
		});
	}).on('tablesorter-initialized sortEnd filterEnd', function () {
		// stripes in one pass by the filter's class, the zebra widget tests each row for :visible, a layout of a thousand
		// rows for each one
		var i = 0;
		$(this).children('tbody').children('tr').each(function () {
			if (!this.classList.contains('filtered')) {
				this.classList.toggle('even', !(i % 2));
				this.classList.toggle('odd', !!(i++ % 2));
			}
		});
		firstStop();
	}).tablesorter({
		widgets: ['filter'],
		sortList: [[6,0]],
		widgetOptions: {filter_cellFilter: narrow, filter_reset: '.cache-reset'}
	});

	// a provider of the usage line shows its releases alone, a second press shows all again
	provs$.on('click', function () {
		var filters = $.tablesorter.getFilters(table$) || [], want = $(this).data('prov') + '=';
		filters[0] = want === filters[0] ? '' : want;
		$.tablesorter.setFilters(table$, filters, !0);
	});

	$('.cache-skip').on('click', function (e) {
		e.preventDefault();
		table$.find('tbody [tabindex="0"]').trigger('focus');
	});

	table$.on('focusin', '.cache-name, .col-show a', function () {
		stop(this);
	}).on('keydown', '.cache-name, .col-show a', function (e) {
		var row$ = $(this).closest('tr'), show = $(this).is('a'), to$;
		switch (e.key) {
			case 'ArrowDown': to$ = row$.nextAll('tr:not(.filtered)').first(); break;
			case 'ArrowUp': to$ = row$.prevAll('tr:not(.filtered)').first(); break;
			case 'Home': to$ = row$.siblings('tr:not(.filtered)').addBack().first(); break;
			case 'End': to$ = row$.siblings('tr:not(.filtered)').addBack().last(); break;
			case 'ArrowRight': to$ = row$; show = true; break;
			case 'ArrowLeft': to$ = row$; show = false; break;
			default: return;
		}
		e.preventDefault();
		to$ = show && to$.find('.col-show a').length ? to$.find('.col-show a') : to$.find('.cache-name');
		to$.length && to$.trigger('focus');
	});

	// a tip is made when first wanted, not one for each row as the page opens
	table$.on('mouseenter focusin', '.addQTip', function (e) {
		$(this).qtip({
			overwrite: !1,
			content: {text: function () { return $(this).attr('data-tip') ? copyTip($(this)) : $(this).attr('title'); }},
			show: {solo:true, event:'mouseenter focusin', ready:true},
			hide: {event:'mouseleave focusout'},
			position: $(this).hasClass('cache-name')
				? {viewport:$(window), my:'top left', at:'bottom left', adjust:{x: 10}}
				: {viewport:$(window), my:'right center', adjust:{ y: -10, x: -15 }},
			style: {classes:'qtip-dark qtip-rounded qtip-shadow'}
		}, e);
	}).on('click', '.cache-name', function () {
		// the page holds no key, the whole link is fetched only to copy it
		var btn$ = $(this), done = function (failed) {
			var text = 'string' === typeof failed ? 'copy failed, ' + failed : 'copied';
			btn$.qtip('option', 'content.text', text);
			said$.text(text + ', ' + btn$.text());
			setTimeout(function () { btn$.qtip('option', 'content.text', copyTip(btn$)); }, failed ? 4000 : 1500);
		};
		$.post($.SickGear.Root + '/cache/link', {_xsrf: Cookies.get('_xsrf'), rid: btn$.attr('data-id')}, null, 'json').done(function (data) {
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
