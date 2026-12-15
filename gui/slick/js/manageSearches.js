var sgRoot = $.SickGear.Root;

$(function(){
	$('#recentsearch,#propersearch').click(function(){
		$(this).addClass('disabled');
	});

	// while a recent or propers search runs, ask for its state every 5 seconds, and when it ends set its Force button
	// and state text back, as the page showed them only as they were at load
	function pollSearchState(){
		if (!$('#recentsearch.disabled,#propersearch.disabled').length)
			return;
		setTimeout(function(){
			$.getJSON(sgRoot + '/manage/search-tasks/search-state')
				.done(function(data){
					$.each({'recentsearch': data.recent, 'propersearch': data.propers}, function(id, busy){
						$('#' + id).toggleClass('disabled', busy);
						$('#' + id + '-state').text(busy ? 'In Progress' : 'Not in progress');
					});
				})
				.always(pollSearchState);
		}, 5000);
	}
	pollSearchState();
	// a page shown again from the browser history keeps a button it disabled on click, so load it afresh
	$(window).on('pageshow', function(e){
		if (e.originalEvent.persisted)
			location.reload();
	});
	$('#forcebacklog,#forcefullbacklog').click(function(){
		$('#forcebacklog,#forcefullbacklog').addClass('disabled');
		$('#pausebacklog').removeClass('disabled');
	});
	$('#pausebacklog').click(function(){
		$(this).addClass('disabled');
	});
	$('.show-all-less').click(function(){
		$(this).nextAll('table').hide();
		$(this).nextAll('input.shows-more').show();
		$(this).nextAll('input.shows-less').hide();
	});
	$('.show-all-more').click(function(){
		$(this).nextAll('table').show();
		$(this).nextAll('input.shows-more').hide();
		$(this).nextAll('input.shows-less').show();
	});

	$('.shows-less').click(function(){
		var table$ = $(this).nextAll('table:first');
		table$ = table$.length ? table$ : $(this).parent().nextAll('table:first');
		table$.hide();
		$(this).hide();
		$(this).prevAll('input:first').show();
	});
	$('.shows-more').click(function(){
		var table$ = $(this).nextAll('table:first');
		table$ = table$.length ? table$ : $(this).parent().nextAll('table:first');
		table$.show();
		$(this).hide();
		$(this).nextAll('input:first').show();
	});
	$('input[id^="remove-btn-"]').click(function() {
		var param = {'to_remove': $(this).data('uid')};
		$.getJSON(sgRoot + '/manage/search-tasks/remove-from-search-queue', param)
			.done(function(){
				location.reload();
		})
	});
	$('input[id^="clear-btn-"]').click(function() {
		var param = {'search_type': $(this).data('action')};
		$.getJSON(sgRoot + '/manage/search-tasks/clear-search-queue', param)
			.done(function(){
				location.reload();
		})
	});
});
