/** @namespace $.SickGear.Root */
/** @namespace content.path */
/** @namespace content.hSize */
/** @namespace content.nFiles */
/** @namespace content.hLargest */
/** @namespace content.hSmallest */
/** @namespace content.hAverageSize */

var sgRoot = $.SickGear.Root;

function updateMenus(){
	const items = ['home', 'manage', 'config', 'tools'];
	for (let i = 0; i < items.length; i++) {
		updateMenu(items[i]);
	}
}

function updateMenu(menuHeader) {
	const dev = !1,
		window$ = $(window),
		menu$ = $(`#NAV${menuHeader}`).find('.dropdown-menu'),
		menu = menu$[0],
		ms = menu.style,
		visibleHeight = window$.height() - 50,
		scrollbarWidth = window.innerWidth - window$.width();
		
	const originalStyles = {position: ms.position, opacity: ms.opacity, visibility: ms.visibility, display: ms.display};
	// make menu element non visible but allow it into the page flow
	menu$.css({'position': 'absolute', 'opacity': '0', 'visibility': 'hidden'});
	menu$.css({'display': 'block'}); 	
	const menuRect = menu.getBoundingClientRect();  // position and dimensions
	menu$.css(originalStyles);

	dev && console.log('menu=', menu, 'winh=', visibleHeight, 'barw=', scrollbarWidth, 'menuw', parseInt(ms.minWidth, 10));
	dev && console.log('menuRect', menuRect);

	// store menu width once* on DOM load
	if (/undefined/.test(menu$.data('initial-width'))) {
		menu$.attr('data-initial-width', menuRect.width);
		menu$.attr('data-initial-height', menuRect.height);
	}

	let width = parseInt(menu$.data('initial-width'), 10),
		height = parseInt(menu$.data('initial-height'), 10);
	dev && console.log("menuRect.height > visibleHeight = ", menuRect.height > visibleHeight, "height > visibleHeight", height > visibleHeight);
	if (visibleHeight > 0 && (menuRect.height > visibleHeight || height > visibleHeight)) {
		width = width + scrollbarWidth;
	}
	menu$.css({
		'min-width': `${width}px`,
		'max-height': `${visibleHeight}px`,
		'overflow-y': 'auto'
	});
}

// the theme menu item goes from light to dark, to NoGlare, the dark style sheet with an overlay after it,
// and back to light
function setStyle(){
	let style$ = $('link[rel*="stylesheet"][href*="/css/light.css"], link[rel*="stylesheet"][href*="/css/dark.css"]').first(),
		overlay$ = $('#noglare-css'), toTheme;

	if (/\/light\.css/.test(style$.attr('href'))){
		toTheme = 'dark';
		style$.attr('href', style$.attr('href').replace('/light.css', '/dark.css'));
	} else if (!overlay$.length){
		toTheme = 'dark-noglare';
		$('<link rel="stylesheet" id="noglare-css">')
			.attr('href', style$.attr('href').replace('/dark.css', '/noglare.css')).insertAfter(style$);
	} else {
		toTheme = 'light';
		overlay$.remove();
		style$.attr('href', style$.attr('href').replace('/dark.css', '/light.css'));
	}
	$.get(sgRoot + '/add-shows/toggle-theme', {'theme': toTheme});
	// the item names the theme in use, in its tip too, and the theme the next click moves to
	let names = {'light': 'Light', 'dark': 'Dark', 'dark-noglare': 'NoGlare'},
		next = {'light': 'dark', 'dark': 'dark-noglare', 'dark-noglare': 'light'};
	$('#theme').attr('title', 'Theme in use: ' + names[toTheme]);
	$('.theme-name-now').text(names[toTheme]);
	$('.theme-name-next').text(names[next[toTheme]]);
	return !1;
}

$(function(){
	// handle menus heights on init and when window is resized
	$(window).on('resize', updateMenus).resize(); // also executes func immediately on load

	// handle menus heights on init and when window is resized
	let activemenu$ = $('.dropdown.active .dropdown-menu li');
	// the page is marked by its path, the query of a history layout is not a page of its own, so History is marked and
	// not the layout icon beside it; a show page is marked by its query, the show
	let tailloc = location.pathname.replace(/.*\/([^\/]+)\/?$/, '/$1');
	if (-1 !== tailloc.indexOf('view-show')){
		tailloc = location.href.replace(/.*\/([^\/]+)\/?$/, '$1');
	}
	// the add shows page and its find page mark the find row, it has no href, and every add shows link holds /add-shows
	if (/\/add-shows(\/find)?\/?$/.test(location.pathname))
		$('#add-show-name').addClass('active');
	else if (!activemenu$.find('a[href$="' + tailloc + '/"]').addClass('active').length)
		activemenu$.find('a[href*="' + tailloc + '"]').addClass('active');

	// use library to enable dropdown menus on the jquery selected elements
	$('.dropdown-toggle').dropdownHover();

	// add event to change theme on click of the selected element
	$('#theme').click(function(){return setStyle();});

	(/undefined/i.test(document.createElement('input').placeholder)) && $('body').addClass('no-placeholders');

	$('.bubblelist').on('click', '.list .item a', function(){
		var bubbleAfter$ = $('#bubble-after'),
			lastBubble$ = $('.bubble.last'), toBubble = $(this).attr('href').replace('#', ''),
			doLast = (lastBubble$.length && toBubble === lastBubble$.find('div[name*="section"]').attr('name'));

		doLast && lastBubble$.removeClass('last');
		(bubbleAfter$.length && bubbleAfter$ || $(this).closest('.component-group')).after(
			$('[name=' + $(this).attr('href').replace('#','') + ']').closest('.component-group')
		);
		doLast && $('.bubble').last().addClass('last');
		return !1;
	});

	var search = function(){
		var link$ = $('#add-show-name'), text = encodeURIComponent(link$.find('input').val()),
			param = '?show_to_add=|||' + text + '&use_show_name=True';
		window.location.href = link$.attr('data-href') + (!text.length ? '' : param);
	}, removeHref = function(){$('#add-show-name').removeAttr('href');};
	$('#add-show-name')
		.on('click', function(){ search(); })
		.hover(function() {$(this).attr('href', $(this).attr('data-href'));}, removeHref);
	$('#add-show-name input')
		.hover(removeHref)
		.on('click', function(e){ e.stopPropagation(); })
		.on('focus', function(){$.SickGear.PauseCarousel = !0;})
		.on('blur', function(){delete $.SickGear.PauseCarousel;})
		.keydown(function(e){
			if (13 === e.keyCode) {
				e.stopPropagation();
				e.preventDefault();
				search();
				return !1;
			}
		});

	$('#NAVhome').find('.dropdown-menu li a#add-view')
		.on('click', function(e){
			e.stopPropagation();
			e.preventDefault();
			var that = $(this), view=['add-tab1', 'add-tab2', 'add-tab3'], i, is, to;
			for(i = 0; i < view.length; i++){
				if (view[i] === that.attr('data-view')){
					is = view[i];
					to = view[((i + 1) === view.length) ? 0 : i + 1];
					break;
				}
			}
			that.attr('data-view', to);
			that.closest('.dropdown-menu')
				.find('.' + is).fadeOut('fast', 'linear', function(){
					that.closest('.dropdown-menu')
						.find('.' + to).fadeIn('fast', 'linear', function(){
							return !1;
					});
				});
		})

	$('[data-size] .ui-size, #data-size').each(function(){
		$(this).qtip({
			content:{
				text: function(event, api){
					// deferred object ensuring the request is only made once
					var tvidProdid = $('#tvid-prodid').val(), tipText = '';
					if (/undefined/i.test(tvidProdid)){
						tvidProdid = $(event.currentTarget).closest('[data-tvid_prodid]').attr('data-tvid_prodid');
					}
					$.getJSON(sgRoot + '/home/media_stats', {tvid_prodid: tvidProdid})
						.then(function(content){
							// on success...
							if (/undefined/.test(content[tvidProdid].message)){
								tipText = (1 === content[tvidProdid].nFiles
									? '<span class="grey-text">One media file,</span> ' + content[tvidProdid].hAverageSize
									: '' + content[tvidProdid].nFiles + ' <span class="grey-text">media files,</span>'
										+ ((content[tvidProdid].hLargest === content[tvidProdid].hSmallest)
											? (content[tvidProdid].hAverageSize + ' <span class="grey-text">each</span>')
											: ('<br><span class="grey-text">largest</span> ' + content[tvidProdid].hLargest + ' <span class="grey-text">(<span class="tip">></span>)</span>'
												+ '<br><span class="grey-text">smallest</span> ' + content[tvidProdid].hSmallest + ' <span class="grey-text">(<span class="tip"><</span>)</span>'
												+ '<br><span class="grey-text">average size</span> ' + content[tvidProdid].hAverageSize + ' <span class="grey-text">(<span class="tip-average"><i>x</i></span>)</span>')));
							} else {
								tipText = '<span class="grey-text">' + content[tvidProdid].message + '</span>';
							}
							api.set('content.text',
								tipText + '<div style="width:100%; border-top:1px dotted; margin-top:3px"></div>'
										+ '<div style="margin-top:3px">' + '<span class="grey-text">location size</span> ' + content[tvidProdid].hSize + ' <span class="grey-text">(<span class="tip">&Sigma;</span>)</span>' + '</div>'
										+ content[tvidProdid].path);
						}, function(xhr, status, error){
								// on fail...
								api.set('content.text', status + ': ' + error);
						});
					return 'Loading...'; // set initial text
				}
			},
			show: {solo: true},
			position: {viewport: $(window), my: 'left center', adjust: {y: -10, x: 0}},
			style: {classes: 'qtip-dark qtip-rounded qtip-shadow'}
		});
	});

});

// the blocked provider notice, turn the fallback on for a provider that uses it by default
$(document).on('click', '#provider-tunnel-notice .tunnel-notice-use', function() {
	const btn$ = $(this).prop('disabled', true), name = btn$.data('name');
	$.post(sgRoot + '/config/search/tunnel-use', {_xsrf: Cookies.get('_xsrf'), pid: btn$.data('pid')}, null, 'json')
		.done(function(data) {
			btn$.replaceWith($('<span>').text(data.used
				? name + ' uses the tunnel now, Blocked provider fallback is on'
				: name + ' can not use the tunnel from here, see Blocked provider fallback'));
		})
		.fail(function() {
			btn$.prop('disabled', false);
		});
});

// the close of the tunnel notice, and a link marked ext-open that opens in a new window, without inline script
$(document).on('click', '#provider-tunnel-notice .tunnel-notice-close', function() {
	$(this).closest('.alert').remove();
	fetch($(this).data('close-url'));
});

$(document).on('click', 'a.ext-open', function() {
	// a link turned off has its address kept in data-href, it opens nothing
	this.getAttribute('href') && window.open(this.href, '_blank', 'noopener,noreferrer');
	return !1;
});

$(document).on('change', 'select.go-select', function() {
	location = this.options[this.selectedIndex].value;
});
