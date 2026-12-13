/** the settings of a page from the json element just before this script, so the page has no inline script for them:
 * "sgInit" starts $.SickGear on a page without the shared page top, "config" becomes the global config the page
 * scripts read, "sgConfig" becomes $.SickGear.config, "sg" adds to $.SickGear, and "jq" and "globals" set names on $
 * and window, only the names listed here, so a data block cannot set any other */
(function(){
	var el = document.currentScript.previousElementSibling, data = JSON.parse(el.textContent),
		jqNames = ['sgSid', 'sgHashDir', 'sgRenameSuggest'],
		globalNames = ['showSceneMaps', 'saved_showsort_view', 'browse_cat', 'all_tag_classes',
			'persistent_tag_button_states', 'ep_base_link', 'sg_root', 'browse_type', 'browse_person'];
	if (data.sgInit)
		$.SickGear = $.extend($.SickGear || {}, data.sgInit);
	if (data.config)
		window.config = $.extend(window.config || {}, data.config);
	if (data.sgConfig)
		$.SickGear.config = $.extend($.SickGear.config || {}, data.sgConfig);
	if (data.sg)
		$.extend($.SickGear, data.sg);
	$.each(data.jq || {}, function(name, value){
		if (-1 !== $.inArray(name, jqNames))
			$[name] = value;
	});
	$.each(data.globals || {}, function(name, value){
		if (-1 !== $.inArray(name, globalNames))
			window[name] = value;
	});
})();
