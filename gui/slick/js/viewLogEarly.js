/** run before the log is drawn, so nothing moves when the page script runs: the note of events picked in the address
 * has its row from the first paint, and the lines wrap as this browser chose, or wrapped on a narrow window */
if (/[?&]events=/.test(location.search))
	document.getElementById('log-related').hidden = !1;
(function(){
	var choice = null;
	try {
		choice = localStorage.getItem('sg-log-wrap');
	} catch (e) {}
	if (choice || (null === choice && 600 >= window.innerWidth))
		document.documentElement.classList.add('log-wrap-first');
})();
