/** the browse shows page: show cards, their sort and tag filters, settings from the page json */
var sgRoot = $.SickGear.Root;

	var fetchShowInfo = (function(showcardEl, holderEl){
		// a one time fetch of the show info that a source does not give with its list
		if ('1' !== showcardEl.attr('data-ajax'))
			return;
		var premiereEl = holderEl.find('.premiere'),
			genreEl = holderEl.find('.genre'),
			overviewEl = holderEl.find('.overview'),
			oldestEl = $('#oldest'),
			newestEl = $('#newest');

		// Set initial text
		overviewEl.html('Fetching overview...');
		$.getJSON(sgRoot + '/add-shows/tvi-get-showinfo', {
			tvid_prodid: showcardEl.attr('data-id'),
			oldest_dt: $('#oldest').attr('data-oldest-dt'),
			newest_dt: $('#newest').attr('data-newest-dt'),
			},
			function (data) {
				if (undefined !== data.overview) {
					showcardEl.attr('data-ajax', '0'); // mark one time fetch as completed
					if (undefined !== data.oldest) {
						oldestEl.attr('data-oldest-dt', data.oldest_dt)
						oldestEl.html(data.oldest);
					} else if (undefined !== data.newest) {
						newestEl.attr('data-newest-dt', data.newest_dt)
						newestEl.html(data.newest);
					}
					var premiere = '';
					if (data.str_premiered.length) {
						showcardEl.attr('data-premiered', data.ord_premiered);
						premiere = "<span style='font-weight:bold;font-size:0.9em;color:#888'><em>First air" + (data.started_past ? 'ed' : 's') + ": " + data.str_premiered + "</em></span>";
					}
					if (data.genres) {
						genreEl.css('display', 'block');
						genreEl.find('em').html(data.genres);
					}
					overviewEl.html(data.overview);
					if (data.network.length) {
						premiere += "<span style='display:block;clear:both;font-weight:bold;font-size:0.9em;color:#888'><em>On: " + data.network + "</em></span>";
					}
					premiereEl.html(premiere);
				} else {
					overviewEl.html('Failed to fetch TVmaze overview' );
				}
			}
		)
	}),
	addQTip = (function(){
		$(this).css('cursor', 'help');
		$(this).qtip({
			show: {solo:true},
			// Change qTip to manual hide when it contains many roles to scroll
			hide: {event:(5 < $(this).closest('div.show-card').attr('data-nroles')) ? 'unfocus' : 'mouseleave'},
			events: { // Callback events
				render: function(event, api) {
					// Grab the tooltip element from the API
					var tooltip = api.elements.tooltip
					tooltip.bind('tooltipshow', function(event, api) {
						fetchShowInfo($(api.target).closest('div.show-card'), $(this).find('.qtip-content'));
					})
				}
			},
			position: {viewport:$(window), my:'left center', adjust:{y: -10,x: 2 }},
			style: {tip: {corner:true, method:'polygon'}, classes:'qtip-rounded qtip-bootstrap qtip-shadow ui-tooltip-sb'}
		});
	}),
	toggleCard = (function(cardEl, open){
		// a person page opens the detail of a card in the card, one card at a time, in place of a popup
		$('.show-card.expanded').not(cardEl).removeClass('expanded').find('.card-toggle').attr('aria-expanded', 'false')
			.find('i').removeClass('glyphicon-chevron-left').addClass('glyphicon-chevron-right');
		$('.show-card.open-left').not(cardEl).removeClass('open-left');
		// a card in the last column has no column to its right, it opens its detail over the card to its left,
		// so that no card moves
		cardEl.toggleClass('open-left', open && isLastColumn(cardEl));
		cardEl.toggleClass('expanded', open);
		cardEl.find('.card-toggle').attr('aria-expanded', open ? 'true' : 'false');
		if (open)
			fetchShowInfo(cardEl, cardEl.find('.card-detail'));
		if (open) {
			$.iso.one('layoutComplete', function(){
				var top = cardEl.offset().top, view = $(window).scrollTop();
				if (top < view || top + cardEl.outerHeight() > view + $(window).height())
					$('html, body').animate({scrollTop: top - 60}, 200);
				try {llUpdate()} catch (error) {}
			});
		}
		$.iso.isotope('layout');
		// at once for the open card, and again when isotope has moved the other cards to their new places
		setChevrons();
		setTimeout(setChevrons, 600);
	}),
	isLastColumn = (function(cardEl){
		// the place that isotope gives the card, not where a move to it has got to
		return parseFloat(cardEl[0].style.left) + 2 * cardEl.outerWidth(true) > $('#container').width();
	}),
	setChevrons = (function(){
		// a chevron points to the side the detail opens to, and back to the poster when it is open
		$('.card-toggle').each(function(){
			var cardEl = $(this).closest('div.show-card'), open = cardEl.hasClass('expanded'),
				left = open ? !cardEl.hasClass('open-left') : isLastColumn(cardEl);
			$(this).find('i').toggleClass('glyphicon-chevron-left', left).toggleClass('glyphicon-chevron-right', !left);
		});
	}),
	llUpdate = (function(){
		$.ll.handleScroll();
	});

	$('.nav').on('mouseover', function() {$('.service, .browse-image').qtip('hide')})

	savePrefs = (function(){
		var showsort = [], showfilter = [];

		$('#showsort').find('.selected').each(function(n, item){
			showsort[n] = item.value;
		});
		$('#showfilter').find('.selected').each(function(n, item){
			showfilter[n] = item.value;
		});

		$.getJSON(sgRoot + '/add-shows/browse-mru', {
			browse_type: browse_type,
			showsort: showsort.join(','), showfilter: showfilter.join(',')
		});
	});

$(function() {
	// initialise combos for dirty page refreshes
	$('#showsort').val(saved_showsort_view);

	$.iso = $('#container').isotope({
		itemSelector: '.show-card',
		sortBy: config.browseSortBy,
		sortAscending: config.browseSortDir,
		layoutMode: 'masonry',
		masonry: {
			columnWidth: 188,
			isFitWidth: !0,
			gutter: 12
		},
		getSortData: {
			premiered: '[data-premiered] parseInt',
			name: function( itemElem ) {
				var name = $( itemElem ).attr('data-name') || '';
				if (!config.sortArticle)
					name = name.replace(/^(?:(?:A(?!\s+to)n?)|The)\s(\w)/i, '$1');
				return name.toLowerCase();
			},
			returning: function( itemElem ) {
				return $( itemElem ).attr('data-returning') || '';
			},
			rating: '[data-rating] parseFloat',
			votes: '[data-votes] parseInt',
			order: '[data-order] parseInt',
		}
	});
	$('#showsort').on('change', function(){
		var elValue = this.value, sortCriteria = elValue.replace('by_', ''), el$ = $('#container'), shuffle = !1;
		// a sort the list does not offer goes by name, as the template left out its case
		if (('returning' === sortCriteria && !config.useReturning) || ('votes' === sortCriteria && !config.useVotes)
				|| ('rating_votes' === sortCriteria && !(config.useRatings && config.useVotes))
				|| ('rating' === sortCriteria && !config.useRatings))
			sortCriteria = 'not-offered';
		switch (sortCriteria) {
			case 'asc':
			case 'desc':
				sortCriteria = 'direction';
				break;
			case 'order':
			case 'premiered':
			case 'returning':
			case 'votes':
				break;
			case 'rating_votes':
				sortCriteria = ['rating', 'votes'];
			case 'rating':
				shuffle = !0;
				break;
			default:
				sortCriteria = 'name'
				break;
		}

		var option$, showSort = $('#showsort option');
		if('direction' === sortCriteria){
			option$ = showSort.filter('option[value="asc"].selected, option[value="desc"].selected');
			option$.removeClass('selected').removeAttr('selected').html(option$.text().replace(/^>\s/i, ''));

			option$ = showSort.filter($('option[value="' + elValue + '"]'));
			option$.addClass('selected').attr('selected', !0).html('>&nbsp;' + option$.text());

			savePrefs();

			el$.one('layoutComplete', llUpdate);
			el$.isotope({
				sortAscending: 'asc' === elValue,
				sortBy: showSort.filter($('option[value^="by_"][class*="selected"]')).val().replace('by_', '')
			});
		} else if(0 == elValue.indexOf('by_')){
			option$ = showSort.filter($('option[value^="by_"][class*="selected"]'));
			option$.removeClass('selected').removeAttr('selected').html(option$.text().replace(/^>\s/i, ''));

			option$ = showSort.filter($('option[value="' + elValue + '"]'));
			option$.addClass('selected').attr('selected', !0).html('>&nbsp;' + option$.text());

			savePrefs();

			if (!shuffle){
				el$.one('layoutComplete', llUpdate);
				el$.isotope({sortBy: sortCriteria});
			} else {
				// shuffle rating_votes where it can already be sorted by ratings which leaves it nothing to do.
				function t(sortCriteria, lastPhase){
					return function(){
						var el$ = $('#container');
						if (!lastPhase){
							lastPhase = !0;
							el$.isotope({sortBy: sortCriteria});
						} else {
							el$.off('layoutComplete');
							el$.isotope('layout');
							llUpdate();
						}
					}
				}
				el$.on('layoutComplete', t(sortCriteria, !1));
				el$.isotope({sortBy: 'random'});
			}
		} else {
			option$ = showSort.filter($('option[value^="*"].selected, #showsort option[value^="."].selected'));
			option$.removeClass('selected').removeAttr('selected').html(option$.text().replace(/^>\s/i, ''));

			option$ = showSort.filter($('option[value="' + elValue + '"]'));
			option$.addClass('selected').attr('selected', !0).html('>&nbsp;' + option$.text());

			if (elValue === '.notinlibrary') {
				$('.notinlibrary').removeClass('exclude-tag-lib-inlibrary exclude-tag-lib-notinlibrary');
				$('.inlibrary').addClass('exclude-tag-lib-inlibrary');
			} else if (elValue === '.inlibrary') {
				$('.notinlibrary').addClass('exclude-tag-lib-notinlibrary');
				$('.inlibrary').removeClass('exclude-tag-lib-inlibrary exclude-tag-lib-notinlibrary');
			} else if (elValue === '*') {
				$('.inlibrary, .notinlibrary').removeClass('exclude-tag-lib-inlibrary exclude-tag-lib-notinlibrary');
			}

			savePrefs();

			var showCards = $('.show-card'), filter = elValue;
			if('.hide' === filter){
				iso_show_hidden_filter = true;
				showCards.filter($('.hide')).removeClass('hide').addClass('to-hide');
				filter = '.to-hide';
				$('#tags').hide();
			} else {
				$('#tags').show();
				iso_show_hidden_filter = false;
				showCards.filter($('.to-hide')).removeClass('to-hide').addClass('hide');
			}

			var el$ = $('#container');
			el$.off('layoutComplete');
			el$.on('revealComplete', llUpdate);
			el$.on('hideComplete', llUpdate);
			el$.isotope({ filter: iso_filter_func });
		}
	});

	$('#container').on('click', '.show-toggle-hide', function(event){
		var that = $(this);
		event.preventDefault();

		$.getJSON(this.href, function(data){
			if(data.success){
				var showCards = $('.show-card'), thisCard = $(that).parents('div[class*="show-card "]'),
					numShows = showCards.length, numHidden, showSort = $('#showsort option'), filter = 'to-hide';

				if(thisCard.hasClass(filter)){
					title = 'Hide';
					thisCard.removeClass(filter);
				} else {
					filter = 'hide';
					title = 'Unhide';
					thisCard.addClass(filter);
				}
				numHidden = showCards.filter($('.' + filter)).length;
				that.attr('title', title);

				showSort.filter($('option[value=".hide"]')).text('Hidden (' + numHidden + ')');
				showSort.filter($('option[value="*"]')).text('All (' + (0 == numHidden ? '' : (numShows - numHidden) + '/') + numShows + ')');

				var el$ = $('#container')
				el$.on('layoutComplete', llUpdate);
				el$.isotope();
			}
		});
	});

	$('#showfilter').on('change', function(){
		var filterValue = this.value;
		if (-1 == filterValue.indexOf('trakt') && -1 == filterValue.indexOf('imdb') && -1 == filterValue.indexOf('mc_')
		 && -1 == filterValue.indexOf('tmdb_') && -1 == filterValue.indexOf('tvc_')
		 && -1 == filterValue.indexOf('tvdb_') && -1 == filterValue.indexOf('tvm_')
		 && -1 == filterValue.indexOf('ne_') && -1 == filterValue.indexOf('_ne')
		 && -1 == filterValue.indexOf('default')) {
			var el$ = $('#container')
			el$.on('layoutComplete', llUpdate);
			el$.isotope({ filter: filterValue });
		} else {
			if (-1 !== filterValue.indexOf('more_imdb')){
				filterValue = $('#showfilter').find('option:not([value="more_imdb"]).selected').val() + '&more=1';
			}
			else if (-1 !== filterValue.indexOf('more_ne')){
				filterValue = $('#showfilter').find('option:not([value^="more_"]).selected').val() + '?more=1';
			}
			location = sgRoot + '/add-shows/' + filterValue;
		}
	});

	if (browse_person) {
		$('.service').each(addQTip);
		$('a.browse-image').each(function(){
			// the popup text of the poster is the detail that opens in the card
			var detailEl = $(this).closest('div.show-card').find('.card-detail').html($(this).attr('title'));
			// the poster has the link to the source, not the detail
			detailEl.children('span').filter(function(){return /^Click for more/.test($(this).text())}).remove();
			// the roles, why the card is opened, come first
			detailEl.prepend(detailEl.find('.role').first().closest('p'));
			// a qtip shows the hint at once, a title of the browser shows it after a delay
			$(this).attr('title', 'Click for more at <span class="boldest">' + browse_type + '</span>').qtip({
				show: {solo:true},
				position: {viewport:$(window), my:'left center', adjust:{y: -10,x: 2 }},
				style: {tip: {corner:true, method:'polygon'}, classes:'qtip-rounded qtip-bootstrap qtip-shadow ui-tooltip-sb'}
			});
		});
		// a new width of the page can move a card into or out of the last column
		// the first stop of Tab skips the menu and the filters, to the button of the first card;
		// the menu has tabindex from 4 up, which comes before any tabindex 0, so this link has 1
		$('<a class="skip-to-cards" href="#container" tabindex="1">Skip to shows</a>').prependTo('body').on('click', function(e){
			e.preventDefault();
			$('.show-card:visible .card-toggle').first().trigger('focus');
		});
		// arrow keys move the focus to the button of the card beside, above or below
		$('#container').on('keydown', '.card-toggle', function(e){
			var step = {ArrowLeft: [-1, 0], ArrowRight: [1, 0], ArrowUp: [0, -1], ArrowDown: [0, 1]}[e.key];
			if (!step || e.altKey || e.ctrlKey || e.metaKey || e.shiftKey)
				return;
			var place = function(el){return {x: parseFloat(el.style.left), y: parseFloat(el.style.top), el: el}},
				cur = place($(this).closest('div.show-card')[0]),
				cards = $('.show-card:visible').filter(function(){return !!$(this).find('.card-toggle').length})
					.map(function(){return place(this)}).get(), best = null;
			cards.sort(function(a, b){return a.y - b.y || a.x - b.x});
			if (step[0]) {
				// left and right go through the cards in reading order
				best = cards[cards.findIndex(function(c){return c.el === cur.el}) + step[0]];
			} else {
				// up and down go to the nearest card of the same column
				cards.forEach(function(c){
					if (Math.abs(c.x - cur.x) < 100 && 0 < (c.y - cur.y) * step[1]
							&& (!best || Math.abs(c.y - cur.y) < Math.abs(best.y - cur.y)))
						best = c;
				});
			}
			if (best) {
				e.preventDefault();
				$(best.el).find('.card-toggle').trigger('focus');
			}
		});
		// a click on a card, away from its links, buttons and detail, gives its button the focus, so the arrow keys work
		var lastCardButton = null;
		$('#container').on('focusin', '.card-toggle', function(){lastCardButton = this});
		$('#container').on('click', '.show-card', function(e){
			if (!$(e.target).closest('a, button, input, select, textarea, .card-detail').length)
				$(this).find('.card-toggle')[0].focus({preventScroll: true});
		});
		// with no focus on the page, left and right pick up at the card button used last, or the first card;
		// up and down stay with the browser to scroll the page
		$(document).on('keydown', function(e){
			if (('ArrowLeft' === e.key || 'ArrowRight' === e.key) && !(e.altKey || e.ctrlKey || e.metaKey || e.shiftKey)
					&& (!document.activeElement || document.body === document.activeElement)) {
				var btn = lastCardButton && $(lastCardButton).is(':visible') ? lastCardButton
					: $('.show-card:visible .card-toggle')[0];
				if (btn) {
					e.preventDefault();
					btn.focus();
				}
			}
		});
		$.iso.on('layoutComplete', setChevrons);
		$(window).on('resize', function(){setTimeout(setChevrons, 500)});
		setChevrons();
		$('#container').on('click', '.card-toggle', function(){
			var cardEl = $(this).closest('div.show-card');
			toggleCard(cardEl, !cardEl.hasClass('expanded'));
		});
		$(document).on('keydown', function(e){
			var cardEl = $('.show-card.expanded');
			if ('Escape' === e.key && cardEl.length && !$(e.target).is('input, select, textarea')) {
				toggleCard(cardEl, !1);
				cardEl.find('.card-toggle').trigger('focus');
			}
		});
	} else {
		$('.service, a.browse-image').each(addQTip);
	}

	if (config.homeSearchFocus) {
		$('#search_show_name').focus();
	}
	llUpdate = (function(){
		try {
			$.ll.handleScroll();
		}catch (error) {}
	});
	$('#search_show_name').on('input', function() {
			let search_text = $('#search_show_name').val().trimStart();
			let reSearch = RegExp(search_text, 'i');
			$('.show-card').each(function () {
				if (!search_text) {
					$(this).removeClass('exclude-tag-text-search');
				} else {
					let s_n = $(this).attr('data-name');
					var result = reSearch.test(s_n);
					//console.log(s_n, result);
					if (result) {
						$(this).removeClass('exclude-tag-text-search');
					} else {
						$(this).addClass('exclude-tag-text-search');
					}
				}
			});

		var obj = $('#container');
		obj.one('layoutComplete', llUpdate);
		obj.isotope({
			filter: iso_filter_func
		});
	});
	$('.resetshows').click(function() {
		var input = $('#search_show_name');
		if ('' !== input.val()){
			input.val('').trigger('input').change();
			if (config.homeSearchFocus)
				input.focus();
		}
		$('.show-card').removeClass('hide-text-search');
		var obj = $('#container');
		obj.one('layoutComplete', llUpdate);
		obj.isotope({
			filter: iso_filter_func
		});
	});

	$('#person .person-bg').each(function(i, oImage){
		removeImageBackground(oImage);
		scaleImage(oImage);
	});
	init_buttons();
});

// a view saved as in library, not in library, or with hidden shows, is restored
$(document).ready(function(){
	if (!config.restoreView)
		return;
	if ('hide' === config.restoreView)
		$('.show-card').filter($('.hide')).removeClass('hide').addClass('to-hide');
	else
		$('.show-card').filter($('.to-hide')).removeClass('to-hide').addClass('hide');
	var dev = !1;
	$.iso.one('revealComplete', function(){llUpdate(); dev && console.log('revealed')});
	$.iso.one('layoutComplete', function(){llUpdate(); dev && console.log('layout')});
	$.iso.one('arrangeComplete', function(){llUpdate(); dev && console.log('arranged')});
	$.iso.one('hideComplete', function(){llUpdate(); dev && console.log('hidden')});
	$.iso.isotope({ filter: iso_filter_func });
	$.iso.isotope('layout');
});
