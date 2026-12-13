/** reload the page every data-minutes of this script */
(function(){
	var minutes = parseInt(document.currentScript.getAttribute('data-minutes'), 10) || 10;
	window.setInterval(function() { location.reload(); }, minutes * 60000);
})();
