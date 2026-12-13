/** the table of the bulk change page: its sort of show names, the size column label, and the sorter, filter and text
 * of each column from $.SickGear.bulkColumns of the page json */
$.tablesorter.addParser({
	id: 'showNames',
	is: function(s) { return !1; },
	format: function(s) {
		// the article is after the 0_ or 1_ that sorts shows with no folder last
		s = s || '';
		return config.sortArticle ? s : s.replace(/^(\d_)?(?:(?:A(?!\s+to)n?)|The)\s(\w)/i, '$1$2');
	},
	type: 'text'
});

$(function()
{
	// the Size column is named by the menu choice, not by the text of all its options
	var setAriaLabel = $.tablesorter.setColumnAriaLabel;
	$.tablesorter.setColumnAriaLabel = function(config, header){
		setAriaLabel.apply(this, arguments);
		if (header.hasClass('sort-size'))
			header.attr('aria-label', header.attr('aria-label').replace(/^[^:]*/, header.find('option:selected').text()));
	};

	var headers = {}, textExtraction = {
		1: function(node) {return ((!!$(node).find('i.img-warning-16').length ? '1_' : '0_') + $(node).text().toLowerCase())},
		// no size, i.e. no media files, a failed folder read or no folder, is empty, the sort keeps it at the bottom
		2: function(node) {var size = parseInt($(node).closest('[data-tvid_prodid]').attr('data-size'), 10); return 0 < size && size < $.SickGear.high ? size : ''},
		// by the share of episodes downloaded, then by the total of episodes, a show with no data is empty, the sort keeps it at the bottom
		3: function(node) {var n = $(node), got = +n.attr('data-downloaded'), all = +n.attr('data-total'); return all ? Math.round(got / all * 1e6) * 1e5 + all : ''}
	};
	if ($.SickGear.bulkTvinfo)
		textExtraction[4] = function(node) {return $(node).find('i').attr('data-tvid')};
	$.each($.SickGear.bulkColumns || [], function(i, spec){
		headers[spec.col] = {sorter: spec.sorter, filter: spec.filter};
		if (spec.action) {
			headers[spec.col].sortInitialOrder = 'desc';
			// an action box sorts ticked first, then one that can be ticked, then a dash or a box of an action in progress
			textExtraction[spec.col] = function(node) {var c = $(node).find('input'); return !c.length || c.prop('disabled') ? 0 : (c.prop('checked') ? 2 : 1)};
		} else if (spec.yesNo) {
			textExtraction[spec.col] = function(node) {return $(node).find('.yes-no').attr('title')};
		}
	});

	$('#bulk-change-table:has(tbody tr)').tablesorter({
		widgets: ['zebra','stickyHeaders', 'filter'],
		// a yes or no filter offers All, Yes and No
		widgetOptions: {filter_placeholder: {select: 'All'}},
		sortList: [[1,0]],
		headers: headers,
		textExtraction: textExtraction
	});

});
