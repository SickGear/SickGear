/** the daily schedule: a reload every 30 minutes, and the carousel by arrow keys */
window.setInterval(function() { location.reload(); }, 30 * 60000); // Refresh every xx minutes

$('#Carousel').carousel({interval: 0});

$(document).bind('keyup', function(e) {
	return (/undefined/i.test($.SickGear.PauseCarousel) &&
		(!('ctrlKey' in e && !!e.ctrlKey) && !('shiftKey' in e && !!e.shiftKey) && !(('altKey' in e && !!e.altKey) || ('metaKey' in e && !!e.metaKey))) && (
		(!(e.hasOwnProperty('ctrlKey') && e.ctrlKey) && !(e.hasOwnProperty('altKey') && e.altKey)) && (
		(39 == e.which && $('.carousel').carousel('next')) ||
		(37 == e.which && $('.carousel').carousel('prev'))) || !0));
});
