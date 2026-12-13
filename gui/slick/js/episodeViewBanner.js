/** the banner and poster layouts of the daily schedule: episode summaries, and dates as fuzzy with the options of
 * the page json */
	$(document).ready(function(){
		$(document).ajaxEpSearch();
		$('.ep_summary').hide();
		$('.ep_summaryTrigger').click(function() {
			$(this).next('.ep_summary').slideToggle('normal', function() {
				$(this).prev('.ep_summaryTrigger').attr('src', function(i, src) {
					return $(this).next('.ep_summary').is(':visible') ? src.replace('plus','minus') : src.replace('minus','plus')
				});
			});
		});

		if ($.SickGear.scheduleFuzzy)
			fuzzyMoment($.SickGear.scheduleFuzzy);
	});
