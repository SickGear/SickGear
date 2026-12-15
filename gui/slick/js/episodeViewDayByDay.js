/** the day by day layout of the daily schedule: cards by day, their sort and card layout */
var sgRoot = $.SickGear.Root;

	$(document).ready(function(){
		$('#Carousel div[title], #Carousel span[title]').tooltip({placement: 'top', html: !0});

		$.sgDayContainer = [];
		$.each($('[id^=day]'), function(){$.sgDayContainer.push($('#' + $(this).attr('id')))});

		jQuery.each($.sgDayContainer, function(j) {
			this.isotope({
				itemSelector: '.daybyday-show',
				sortBy: '$sort',
				layoutMode: 'vertical',
				transitionDuration: 0,
				getSortData: {
					network: function(itemElem) {
						return $(itemElem).attr('data-network') || '';
					},
					showname: function(itemElem) {
						return $(itemElem).attr('data-name') || '';
					},
					season: function(itemElem) {
						var season = $(itemElem).attr('data-season') || '0';
						return season.length && parseInt(season, 10);
					},
					episode: function(itemElem) {
						var episode = $(itemElem).attr('data-episode') || '0';
						return episode.length && parseInt(episode, 10);
					},
					time: function(itemElem) {
						var time = $(itemElem).attr('data-time') || '0';
						return time.length && parseInt(time, 10);
					}
				}
			});
		});

		imagesLoaded('.daybyday-show', function() {
			jQuery.each($.sgDayContainer, function(j) {
				this.isotope('layout');
			});
		});

		$.sgUiSortBy = (function(sortBy) {
			var sortCriteria;
			switch (sortBy) {
				case 'network':
					sortCriteria = ['network', 'time', 'showname', 'season', 'episode'];
					break;
				case 'show':
					sortCriteria = ['showname', 'time', 'season', 'episode'];
					break;
				case 'time':
				default:
					sortCriteria = ['time', 'showname', 'season', 'episode'];
					break;
			}
			jQuery.each($.sgDayContainer, function(j) {
				this.isotope({
					sortBy: sortCriteria,
					sortAscending: 'asc' == $('#sort-dir').attr('data-sort-dir')
				});
			});
		});

		$('#sort').on('change', function() {
			$.sgUiSortBy(this.value);
			$.get(this.options[this.selectedIndex].getAttribute('data-sort'));
		});

		$('#sort-dir').on('click', function() {
			var sortdir = $(this).attr('data-sort-dir'),
				newdir = ('asc' == sortdir ? 'desc' : 'asc');
			$(this).attr('data-sort-dir', newdir);
			$(this).attr('title', 'Click to sort ' + sortdir + 'ending');
			$(this).removeClass(sortdir).addClass(newdir);
			$.sgUiSortBy($('#sort').val());
		});

		$('.carousel').on('slide.bs.carousel', function () {
			imagesLoaded('.daybyday-show', function() {
				jQuery.each($.sgDayContainer, function(j) {
					$(this).isotope('layout');
				});
			});
		});

		$('#card-layout').on('click', function(e) {
			var states$ = $('#episode-view.daybyday'), isPortrait = states$.hasClass('portrait'),
				state = isPortrait ? ['landscape', 'portrait'] : ['portrait', 'landscape'],
				img = isPortrait ? ['poster', 'banner'] : ['banner', 'poster'],
				old = img[0] + '_thumb', repl = img[1] + '_thumb',
				cachedImg = sgRoot + '/images/' + repl + '.jpg',
				tid, interval = 250, timeout = (5 * 1000)/interval;

			states$.addClass(state[0]).removeClass(state[1]);

			tid = setInterval(function() {
				if (0 < $('.poster').find('img[src*="' + old + '"]').length) {
					timeout--;
				} else {
					timeout = 0;
				}
				if (0 == timeout) {
					clearInterval(tid);
					$.each($('.poster').find('img[src*="' + cachedImg + '"]'), function() {
						$(this).attr('src', $(this).attr('data-src-new')).removeAttr('data-src-new');
					});
					$.sgUiSortBy($('#sort').val());
					$.get(sgRoot + '/set_cards_daily_schedule');
				}
			}, interval);

			$.each($('.poster').find('img[src*="' + old + '"]'), function() {
				$(this).attr('data-src-new', $(this).attr('src').replace(old, repl));
				$(this).attr('src', cachedImg);
			});

			return !1;
		});

	});
