/** the widgets of a page, started at the place of this script as the inline scripts it replaces were: each input with
 * data-file-browser gets a folder browser with that title (and data-file-browser-key), then the element of this
 * script's data-tabs becomes tabs, with the options of data-tabs-options; an element not yet on the page is started
 * once the page is ready */
(function(){
	var me = document.currentScript, tabs = me.getAttribute('data-tabs'),
		tabsOptions = JSON.parse(me.getAttribute('data-tabs-options') || '{}'),
		start = function(){
			jQuery('[data-file-browser]').not('[data-file-browser-on]').each(function(){
				var options = {title: this.getAttribute('data-file-browser')}, key = this.getAttribute('data-file-browser-key');
				if (key)
					options.key = key;
				jQuery(this).attr('data-file-browser-on', '1').fileBrowser(options);
			});
			if (tabs && jQuery(tabs).length && !jQuery(tabs).data('ui-tabs'))
				jQuery(tabs).tabs(tabsOptions);
		};
	start();
	jQuery(start);
})();
