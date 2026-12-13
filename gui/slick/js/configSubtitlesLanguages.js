/** the subtitle languages field of the subtitles page, its lists from $.SickGear of the page json */
$(document).ready(function() {
	var flag = function(item){
		return '<img src="' + $.SickGear.Root + '/images/flags/svg/lang/' + item['id'] + '.svg">';
	};
	$('#subtitles_languages').tokenInput(
		$.SickGear.subtitleLanguages || [],
		{
			method: 'POST',
			hintText: 'Write to search a language and select it',
			preventDuplicates: true,
			prePopulate: $.SickGear.subtitleLanguagesChosen || [],
			resultsFormatter: function(item){ return '<li>' + flag(item) + ' ' + item[this.propertyToSearch] + '</li>' },
			tokenFormatter: function(item) { return '<li>' + flag(item) + ' <p>' + item[this.propertyToSearch] + '</p></li>' },
			flag: 'flag'
		}
	);
	// a hint in the field to type in, else it reads as an empty strip
	$('#token-input-subtitles_languages').attr('placeholder', 'type to add a language');
});
