/** the settings of a page from the json element just before this script, so the page has no inline script for them:
 * "config" becomes the global config the page scripts read, "sgConfig" becomes $.SickGear.config, "sg" adds to
 * $.SickGear, "jq" adds to $, and "globals" sets each of its names on window */
(function(){
	var el = document.currentScript.previousElementSibling, data = JSON.parse(el.textContent);
	if (data.config)
		window.config = $.extend(window.config || {}, data.config);
	if (data.sgConfig)
		$.SickGear.config = $.extend($.SickGear.config || {}, data.sgConfig);
	if (data.sg)
		$.extend($.SickGear, data.sg);
	if (data.jq)
		$.extend($, data.jq);
	$.each(data.globals || {}, function(name, value){
		window[name] = value;
	});
})();
