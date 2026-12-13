/** the custom newznab and torrent rss providers of the providers page, from $.SickGear.providersInit of the page json */
$(document).ready(function(){
	var init = $.SickGear.providersInit || {}, self = this;
	$.each(init.newznab || [], function(i, args){
		$(self).addProvider.apply($(self), args);
	});
	$.each(init.torrentRss || [], function(i, args){
		$(self).addTorrentRssProvider.apply($(self), args);
	});
});
