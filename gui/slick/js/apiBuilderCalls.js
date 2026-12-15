/** the lists of the api builder, from the json element just before this script: each row is a call of apibuilder.js
 * with its arguments, made here in order, as the page made them inline; then the lists start once the page has
 * loaded, and the Reset and Go buttons work by listeners */
var hide_empty_list = true;
var disable_empty_list = true;
(function(){
	var calls = JSON.parse(document.currentScript.previousElementSibling.textContent),
		known = ['addListGroup', 'addOption', 'addList', 'addOptGroup', 'endOptGroup'];
	calls.forEach(function(call){
		if (call && -1 !== known.indexOf(call[0]))
			window[call[0]].apply(window, call.slice(1));
	});
})();
window.addEventListener('load', function(){
	var form = document.apibuilder;
	initListGroup('api', form.firstlevel, form.secondlevel, form.thirdlevel, form.forthlevel, form.fifthlevel,
		form.sixthlevel, form.seventhlevel, form.eigthlevel);
	document.getElementById('api-reset').addEventListener('click', function(){
		resetListGroup('api', 1);
	});
	document.getElementById('api-go').addEventListener('click', function(){
		goListGroup(form['apikey'].value, form['eigthlevel'].value, form['seventhlevel'].value, form['sixthlevel'].value,
			form['fifthlevel'].value, form['forthlevel'].value, form['thirdlevel'].value, form['secondlevel'].value,
			form['firstlevel'].value);
	});
});
