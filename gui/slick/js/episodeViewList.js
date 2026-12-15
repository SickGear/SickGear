/** the list layout of the daily schedule: its table sort, and dates as fuzzy with the options of the page json */
	$.tablesorter.addParser({
		id: 'loadingNames',
		is: function(s) {
			return false
		},
		format: function(s) {
			if(0 == s.indexOf('Loading...'))
				return s.replace('Loading...', '000')
			return (s || '')
		},
		type: 'text'
	});
	$.tablesorter.addParser({
		id: 'quality',
		is: function(s) {
			return false
		},
		format: function(s) {
			return s.replace('hd1080p', 5).replace('hd720p', 4).replace('hd', 3).replace('sd', 2).replace('any', 1).replace('best', 0).replace('custom', 7)
		},
		type: 'numeric'
	});
	$.tablesorter.addParser({
		id: 'cDate',
		is: function(s) {
			return false
		},
		format: function(s) {
			return s
		},
		type: 'numeric'
	});

	$(document).ready(function(){
		var sortList = [[$.SickGear.scheduleSortColumn, 0]];
		$('#showListTable:has(tbody tr)').tablesorter({
			widgets: ['stickyHeaders'],
			sortList: sortList,
			textExtraction: {
				0: function(node) {return $(node).find('span').text().toLowerCase() || ''},
				1: function(node) {return $(node).find('a').attr('data-name') || ''},
				4: function(node) {return $(node).find('span').attr('data-network') || ''},
				5: function(node) {return $(node).find('span').text().toLowerCase() || ''}
			},
			headers: {
				0: {sorter: 'cDate'},
				1: {sorter: 'loadingNames'},
				2: {sorter: false},
				3: {sorter: false},
				4: {sorter: 'loadingNames'},
				5: {sorter: 'quality'},
				6: {sorter: false},
				7: {sorter: false},
				8: {sorter: false}
			}
		});

		$(document).ajaxEpSearch();

		if ($.SickGear.scheduleFuzzy)
			fuzzyMoment($.SickGear.scheduleFuzzy);
	});
