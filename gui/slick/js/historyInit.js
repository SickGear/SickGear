/** the dates of the history page shown as fuzzy, with the options from $.SickGear.historyFuzzy of the page json */
$(document).ready(function() {
	if ($.SickGear.historyFuzzy)
		fuzzyMoment($.SickGear.historyFuzzy);
});
