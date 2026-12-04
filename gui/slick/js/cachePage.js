/** the cache page: its table sort, filter and stripes, provider buttons, tips, and the copy of a whole link */
$(document).ready(function()
{
	var table$ = $('#cacheTable'), provs$ = $('.cache-provider'), narrow = [],
		copyTip = function (tip) { return $('<span>').text('press to copy: ' + tip); };
	table$.find('thead th').each(function () {
		// the filter row hides the same columns as the header on a narrow screen
		narrow.push((/col-x?wide/.exec(this.className) || [''])[0]);
	});

	table$.filter(':has(tbody tr)').on('filterEnd', function (e, config) {
		var filters = $.tablesorter.getFilters(this) || [], used = '' !== filters.join('');
		$('.cache-count').text(used ? config.filteredRows + ' of ' + table$.data('total') + ' match' : table$.data('total'));
		$('.cache-match').prop('hidden', !used);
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
	}).tablesorter({
		widgets: ['filter'],
		sortList: [[7,0]],
		widgetOptions: {filter_cellFilter: narrow, filter_reset: '.cache-reset'}
	});

	// a provider of the usage line shows its releases alone, a second press shows all again
	provs$.on('click', function () {
		var filters = $.tablesorter.getFilters(table$) || [], want = $(this).data('prov') + '=';
		filters[0] = want === filters[0] ? '' : want;
		$.tablesorter.setFilters(table$, filters, !0);
	});

	// a tip is made when first wanted, not one for each row as the page opens
	table$.on('mouseenter focusin', '.addQTip', function (e) {
		$(this).qtip({
			overwrite: !1,
			content: {text: function () { return $(this).attr('data-tip') ? copyTip($(this).attr('data-tip')) : $(this).attr('title'); }},
			show: {solo:true, event:'mouseenter focusin', ready:true},
			hide: {event:'mouseleave focusout'},
			position: {viewport:$(window), my:'right center', adjust:{ y: -10, x: -15 }},
			style: {classes:'qtip-dark qtip-rounded qtip-shadow'}
		}, e);
	}).on('click', '.cache-url', function () {
		// the page holds no key, the whole link is fetched only to copy it
		var btn$ = $(this), done = function (failed) {
			btn$.qtip('option', 'content.text', true === failed ? 'copy failed' : 'copied');
			setTimeout(function () { btn$.qtip('option', 'content.text', copyTip(btn$.attr('data-tip'))); }, 1500);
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
				done(!copied);
			};
			if (!url)
				return done(true);
			navigator.clipboard && window.isSecureContext ? navigator.clipboard.writeText(url).then(done, select) : select();
		}).fail(function () { done(true); });
	});
});
