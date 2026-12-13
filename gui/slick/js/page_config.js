/** the settings of a page from the json element just before this script: "config" becomes the global config the page
 * scripts read, and "sgConfig" becomes $.SickGear.config, so the page has no inline script for them */
(function(){
	var el = document.currentScript.previousElementSibling, data = JSON.parse(el.textContent);
	if (data.config)
		window.config = $.extend(window.config || {}, data.config);
	if (data.sgConfig)
		$.SickGear.config = $.extend($.SickGear.config || {}, data.sgConfig);
})();
