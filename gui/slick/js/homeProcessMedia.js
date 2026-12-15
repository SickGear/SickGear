/** the process media page: the move and trash choice shows only with the move method */
$('#process_method').change(function(){
	$('#move-and-trash').css({'display':('move' == $(this).val() ? 'block' : 'none')})
});
