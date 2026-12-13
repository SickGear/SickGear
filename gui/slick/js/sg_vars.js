/** the values of the page that other scripts read, from the sg-vars meta of the page head, so the page has no inline
 * script for them */
var top_image_html;
(function(){
	var vars = document.querySelector('meta[name="sg-vars"]').dataset;
	top_image_html = '<img src="' + vars.root + '/images/top.gif" width="31" height="11" alt="Jump to top">';
	$.SickGear = {Root: vars.root, PID: vars.pid, anonURL: vars.anon, themeSpinner: vars.spinner};
})();
