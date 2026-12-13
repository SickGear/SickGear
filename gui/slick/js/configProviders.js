/** @namespace $.SickGear.Root */
/** @namespace $.SickGear.anonURL */
$(document).ready(function(){

	$.sgd = !1;

	$.fn.showHideProviders = function(){
		$('.providerDiv').each(function(){
			const providerName = $(this).attr('id');
			const selectedProvider = $('#editAProvider').find(':selected').val();

			if (selectedProvider + 'Div' === providerName){
				$(this).show();
			} else {
				$(this).hide();
			}
		});
	};

	/**
	 * Gets categories for the provided newznab provider.
     * no return data. Function updateNewznabCaps() is run at callback
	 * @param {String} isNative
	 * @param {Array} selectedProvider
	 * @return
	 */
	$.fn.getCategories = function(isNative, selectedProvider){

		const name = selectedProvider[0],
			url = selectedProvider[1],
			key = selectedProvider[2];

		if (!name || !url || !key)
			return;

		const params = {url: url, name: name, key: key};

		$.getJSON($.SickGear.Root + '/config/providers/get-newznab-categories', params,
			function(data){
				updateNewznabCaps(data, selectedProvider);
			});
	};

	$.fn.addProvider = function(id, name, url, key, cat, isNative, showProvider){

		url = $.trim(url);
		if (!url)
			return;

		if (!/^https?:\/\//i.test(url))
			url = 'http://' + url;

		url += /[^/]$/.test(url) && '/' || '';

		newznabProviders[id] = [isNative, [name, url, key, cat]];

		if (!isNative){
			$('#editANewznabProvider').append(new Option(name, id, !1, !0));
			$(this).populateNewznabSection();
		}

		if (0 === $('#provider_order_list > #' + id).length && !1 !== showProvider){
			var toAdd = '<li class="ui-state-default" id="' + id + '"> '
				+ '<input type="checkbox" id="enable_' + id + '" class="provider_enabler" CHECKED> '
				+ '<a href="' + $.SickGear.anonURL + url + '" class="imgLink" target="_new">'
				+ '<img src="' + $.SickGear.Root + '/images/providers/newznab.png" alt="' + name + '" width="16" height="16"></a> '
				+ name + '</li>', prov$ = $('#provider_order_list');

			prov$.append(toAdd);
			prov$.sortable('refresh');
		}

		$(this).makeNewznabProviderString();
	};

	$.fn.addTorrentRssProvider = function(id, name, url, cookies){

		torrentRssProviders[id] = [name, url, cookies];

		$('#editATorrentRssProvider').append(new Option(name, id, !1, !0));
		$(this).populateTorrentRssSection();

		if (0 === $('#provider_order_list > #' + id).length){
			var toAdd = '<li class="ui-state-default" id="' + id + '"> '
				+ '<input type="checkbox" id="enable_' + id + '" class="provider_enabler" CHECKED> '
				+ '<a href="' + $.SickGear.anonURL + url + '" class="imgLink" target="_new">'
				+ '<img src="' + $.SickGear.Root + '/images/providers/torrentrss.png" alt="' + name + '" width="16" height="16"></a> '
				+ name + '</li>', prov$ = $('#provider_order_list');

			prov$.append(toAdd);
			prov$.sortable('refresh');
		}

		$(this).makeTorrentRssProviderString();
	};

	$.fn.updateProvider = function(id, url, key, cat){

		newznabProviders[id][1][1] = url;
		newznabProviders[id][1][2] = key;
		newznabProviders[id][1][3] = cat;

		$(this).populateNewznabSection();

		$(this).makeNewznabProviderString();
	};

	$.fn.deleteProvider = function(id){

		$('#editANewznabProvider option').filter(function(){return id === this.value;}).remove();
		delete newznabProviders[id];
		$(this).populateNewznabSection();
		$('li').remove('#' + id);
		$(this).makeNewznabProviderString();
	};

	$.fn.updateTorrentRssProvider = function(id, url, cookies){
		torrentRssProviders[id][1] = url;
		torrentRssProviders[id][2] = cookies;
		$(this).populateTorrentRssSection();
		$(this).makeTorrentRssProviderString();
	};

	$.fn.deleteTorrentRssProvider = function(id){
		$('#editATorrentRssProvider option').filter(function(){return id === this.value;}).remove();
		delete torrentRssProviders[id];
		$(this).populateTorrentRssSection();
		$('li').remove('#' + id);
		$(this).makeTorrentRssProviderString();
	};

	$.fn.populateNewznabSection = function(){

		var data, isNative, rrcat, selectedProvider = $('#editANewznabProvider').find(':selected').val(),
			nnName$ = $('#newznab_name'), nnCat$ = $('#newznab_cat'), nn$ = $('#newznab_cat, #newznab_cap');

		if ('addNewznab' === selectedProvider){
			data = ['','',''];
			isNative = 0;
			$('#newznab_add_div').show();
			$('#newznab_update_div').hide();
			nn$.find('option').each(function(){
				$(this).remove();
			});
			nn$.attr('disabled', 'disabled');
		} else {
			data = newznabProviders[selectedProvider][1];
			isNative = newznabProviders[selectedProvider][0];
			$('#newznab_add_div').hide();
			$('#newznab_update_div').show();
			nn$.removeAttr('disabled');
		}

		nnName$.val(data[0]);
		$('#newznab_url').val(data[1]);
		$('#newznab_key').val(data[2]);

		//Check if not already array
		rrcat = ('string' === typeof data[3]) ? data[3].split(',') : data[3];

		// Update the category select box (on the right)
		var newCatOptions = [];
		if (rrcat){
			rrcat.forEach(function(cat){
				newCatOptions.push({text : cat, value : cat});
			});
			nnCat$.replaceOptions(newCatOptions);
		}

		if ('addNewznab' === selectedProvider) {

			$('#newznab_url, #newznab_name').removeAttr('disabled');

		} else {

			nnName$.attr('disabled', 'disabled');

			if (isNative){
				$('#newznab_url, #newznab_delete').attr('disabled', 'disabled');
			} else {
				$('#newznab_url, #newznab_delete').removeAttr('disabled');

				//Get Categories Capabilities
				if (data[0] && data[1] && data[2] && !ifExists($.fn.newznabProvidersCapabilities, data[0])){
					$(this).getCategories(isNative, data);
				} else {
					updateNewznabCaps(null, data);
				}
			}
		}
	};

	var ifExists = function(loopThroughArray, searchFor){
		var found = !1;

		loopThroughArray.forEach(function(rootObject){
			if (rootObject.name === searchFor){
				found = !0;
			}
		});
		return found;
	};

	/**
	 * Updates the Global array $.fn.newznabProvidersCapabilities with a combination of newznab prov name
	 * and category capabilities. Return
	 * @param {Array} newzNabCaps, is the returned object with newzNabprod Name and Capabilities.
	 * @param {Array} selectedProvider
	 * @return no return data. The multiselect input $("#newznab_cap") is updated, as a result.
	 */
	/** @namespace newzNabCaps.tv_categories */
	var updateNewznabCaps = function(newzNabCaps, selectedProvider){

		if (newzNabCaps && !ifExists($.fn.newznabProvidersCapabilities, selectedProvider[0])){

			$.fn.newznabProvidersCapabilities.push({
				'name' : selectedProvider[0],
				'enabled' : newzNabCaps.state,
				'categories' : newzNabCaps.tv_categories
					.sort(function(a, b){return a.name > b.name})})
		}

		$.sgd && console.log(selectedProvider);
		//Loop through the array and if currently selected newznab provider name matches one in the array, use it to
		//update the capabilities select box (on the left).
		if (selectedProvider[0]){
			var elShow, newCapOptions = [], catName = '', hasCats = !1, enabled = !1;
			if ($.fn.newznabProvidersCapabilities.length){
				$.fn.newznabProvidersCapabilities.forEach(function(newzNabCap){
					if (newzNabCap.name && newzNabCap.name === selectedProvider[0]) {
						$.sgd && console.log('newzNabCap...');
						$.sgd && console.log(newzNabCap);
						enabled = newzNabCap.enabled;

						if (newzNabCap.categories instanceof Array) {
							newzNabCap.categories.forEach(function(category_set){
								if (category_set.id && category_set.name){
									catName = category_set.name.replace(/Docu([^\w]|$)(.*?)/i, 'Documentary$1');
									newCapOptions.push({
										value: category_set.id,
										text: catName + ' (' + category_set.id + ')'
									});
								}
							});
							$('#newznab_cap').replaceOptions(newCapOptions);
							hasCats = !!newCapOptions.length
						}
						return !1;
					}
				});

				$('#nn-cats, #nn-nocats, #nn-enable-for-cats, #nn-loadcats').removeClass('show').addClass('hide');
				if (!enabled) {
					elShow =  '#nn-enable-for-cats'
				} else if (hasCats){
					elShow = '#nn-cats';
				 } else {
					elShow = '#nn-nocats';
				}
				$.sgd && console.log('for ' + selectedProvider[0] + ' unhide("' + elShow + '")');
				$(elShow).removeClass('hide').addClass('show');

			} else {

				$.sgd && console.log('no caps - yet');
				$('#nn-cats, #nn-nocats').removeClass('show').addClass('hide');
				$('#nn-loadcats').removeClass('hide').addClass('show');
			}
		}
	};

	$.fn.makeNewznabProviderString = function(){

		var provStrings = [];

		for (var id in newznabProviders){
			provStrings.push(newznabProviders[id][1].join('|'));
		}

		$('#newznab_string').val(provStrings.join('!!!'))
	};

	$.fn.populateTorrentRssSection = function(){

		var data, selectedProvider = $('#editATorrentRssProvider').find(':selected').val(),
			torRSSadd$ = $('#torrentrss_add_div'), torRSSupd$ = $('#torrentrss_update_div'),
			torRSSname$ = $('#torrentrss_name');

		if ('addTorrentRss' === selectedProvider) {
			data = ['', '', ''];
			torRSSadd$.show();
			torRSSupd$.hide();
		} else {
			data = torrentRssProviders[selectedProvider];
			torRSSadd$.hide();
			torRSSupd$.show();
		}

		torRSSname$.val(data[0]);
		$('#torrentrss_url').val(data[1]);
		$('#torrentrss_cookies').val(data[2]);

		if ('addTorrentRss' === selectedProvider) {
			$('#torrentrss_name, #torrentrss_url, #torrentrss_cookies').removeAttr('disabled');
		} else {
			torRSSname$.attr('disabled', 'disabled');
			$('#torrentrss_url, #torrentrss_cookies, #torrentrss_delete').removeAttr('disabled');
		}
	};

	$.fn.makeTorrentRssProviderString = function(){

		var provStrings = [];
		for (var id in torrentRssProviders){
			provStrings.push(torrentRssProviders[id].join('|'));
		}
		$('#torrentrss_string').val(provStrings.join('!!!'))
	};


	$.fn.refreshProviderList = function(){
		var idArr = $('#provider_order_list').sortable('toArray');
		var finalArr = [];
		$.each(idArr, function(key, val){
			var checked = + $('#enable_' + val).prop('checked') ? '1' : '0';
			finalArr.push(val + ':' + checked);
		});

		$('#provider_order').val(finalArr.join(' '));
	};

	var newznabProviders = [];
	var torrentRssProviders = [];

	$(this).on('change', '.newznab_key', function(){

		var provider_id = $(this).attr('id');
		provider_id = provider_id.substring(0, provider_id.length-'_hash'.length);

		var url = $('#' + provider_id + '_url').val();
		var cat = $('#' + provider_id + '_cat').val();
		var key = $(this).val();

		$(this).updateProvider(provider_id, url, key, cat);

	});

	$('#newznab_key, #newznab_url').change(function(){

		var selectedProvider = $('#editANewznabProvider').find(':selected').val();

		if ('addNewznab' === selectedProvider)
			return;

		var url = $('#newznab_url').val(),
			key = $('#newznab_key').val(),
			cat = $('#newznab_cat').find('option').map(function(i, opt){
				return $(opt).text();
			}).toArray().join(',');

		$(this).updateProvider(selectedProvider, url, key, cat);

	});

	$('#torrentrss_url, #torrentrss_cookies').change(function(){

		var selectedProvider = $('#editATorrentRssProvider').find(':selected').val();

		if ('addTorrentRss' === selectedProvider)
		  return;

		var url = $('#torrentrss_url').val(),
			cookies = $('#torrentrss_cookies').val();

		$(this).updateTorrentRssProvider(selectedProvider, url, cookies);
	});


	$('#editAProvider').change(function(){
		$(this).showHideProviders();
	});

	$('#editANewznabProvider').change(function(){
		$(this).populateNewznabSection();
	});

	$('#editATorrentRssProvider').change(function(){
		$(this).populateTorrentRssSection();
	});

	$(this).on('click', '.provider_enabler', function(){
		$(this).refreshProviderList();
	});

	// the NZBHydra indexer names to tick, an unticked name and any typed name not listed fill the field of names not
	// to search, a blank field searches all, so an indexer that Hydra adds later is searched once it is known;
	// an indexer that is also an enabled provider here is searched here only, ticking it at Hydra turns that off;
	// an indexer with no known host waits until it is known
	// an indexer with no release date from a recent search yet has its first one to come, that one reads one page
	function hydraIndexersList(list$, input$, names, local, unknown, unread){
		const skipped = $.map(input$.val().split(','), function(name){return $.trim(name) || null;});
		list$.empty().data('local', local || {});
		$.each(names, function(i, name){
			const match = (local || {})[name], label$ = $('<label style="margin-right:12px">').append(
				$('<input type="checkbox">').val(name).attr('data-local', match ? match[0] : null)
					.prop('checked', !match && -1 === $.inArray(name, skipped)),
				document.createTextNode(' ' + name));
			match && label$.append($('<span class="grey-text">').text(' (searched at ' + match[1] + ')'));
			!match && -1 !== $.inArray(name, unknown || [])
				&& label$.append($('<span class="grey-text">').text(' (host not known yet, waits)'));
			!match && -1 === $.inArray(name, unknown || []) && -1 !== $.inArray(name, unread || [])
				&& label$.append($('<span class="grey-text">').text(' (first recent search to come)'));
			list$.append(label$);
		});
		if (!names.length)
			list$.append($('<p>').text('NZBHydra named no indexers, it lists those it has searched'));
	}
	// names come from SickGear when it knows them, else and on Fetch from Hydra
	function hydraIndexersFetch(id, force){
		const btn$ = $('.hydra-indexers-fetch[data-provider="' + id + '"]'), input$ = $('#' + id + '_hydra_indexers'),
			list$ = $('#' + id + '_hydra_indexers_list');
		btn$.prop('disabled', !0);
		list$.empty().append($('<p>').append(
			$('<img width="16" height="16" style="margin-right:6px">').attr('src',
				$.SickGear.Root + '/images/loading16' + $.SickGear.themeSpinner + '.gif'),
			document.createTextNode('Fetching indexers ...')));
		$.getJSON($.SickGear.Root + '/config/providers/get-hydra-indexers', {provider_id: id, force: force ? 1 : 0},
			function(data){
				if (data.success){
					list$.data('any', data.any || {});
					hydraIndexersList(list$, input$, data.indexers, data.local, data.unknown, data.unread);
				} else
					list$.empty().append($('<p>').text(data.error));
			}).always(function(){
				btn$.prop('disabled', !1);
			});
	}

	// the field of names not to search from the ticks, an indexer searched at a provider here is not in the field
	function hydraIndexersField(list$){
		const input$ = $('#' + list$.attr('id').replace(/_list$/, '')),
			own$ = list$.find('input').filter(function(){return !$(this).attr('data-local');}),
			unticked = own$.not(':checked').map(function(){return this.value;}).get(),
			typed = $.map(input$.val().split(','), function(name){
				name = $.trim(name);
				return name && -1 === $.inArray(name, list$.find('input').map(function(){return this.value;}).get())
					? name : null;});
		if (own$.length && unticked.length === own$.length)
			return false;
		input$.val(unticked.concat(typed).join(','));
		return !0;
	}
	$(this).on('click', '.hydra-indexers-fetch', function(){
		hydraIndexersFetch($(this).data('provider'), !0);
	});

	$('.hydra-indexers-list').each(function(){
		const list$ = $(this), id = list$.attr('id').replace(/_hydra_indexers_list$/, ''), names = list$.data('indexers');
		if ($.isArray(names))
			hydraIndexersList(list$, $('#' + id + '_hydra_indexers'), names, list$.data('local'), list$.data('unknown'),
				list$.data('unread'));
		else
			hydraIndexersFetch(id, !1);
	});

	$(this).on('change', '.hydra-indexers-list input', function(){
		const box$ = $(this), list$ = box$.closest('.hydra-indexers-list'), localId = box$.attr('data-local');
		if (localId && box$.prop('checked')){
			// search this indexer at Hydra, so the provider here is turned off
			$('#enable_' + localId).prop('checked', !1);
			$(this).refreshProviderList();
			box$.removeAttr('data-local').parent().find('span.grey-text').remove();
		}
		if (!hydraIndexersField(list$))
			// with none ticked no indexer is searched, so the last one stays ticked
			box$.prop('checked', !0);
	});

	$(this).on('change', '.provider_enabler', function(){
		// a provider here turned on takes over its indexer from Hydra, also one that was off as the page opened
		if (!$(this).prop('checked'))
			return;
		const localId = $(this).attr('id').replace(/^enable_/, '');
		$('.hydra-indexers-list').each(function(){
			const list$ = $(this);
			$.each(list$.data('any') || {}, function(name, match){
				if (localId === match[0]){
					const box$ = list$.find('input').filter(function(){return name === this.value;});
					box$.prop('checked', !1).attr('data-local', localId);
					box$.parent().find('span.grey-text').length
						|| box$.parent().append($('<span class="grey-text">').text(' (searched at ' + match[1] + ')'));
					hydraIndexersField(list$);
				}
			});
		});
	});

	$(this).on('click', '#newznab_cat_update', function(){

		var nnCat$ = $('#newznab_cat');
		//Maybe check if there is anything selected?
		nnCat$.find('option').each(function(){
			$(this).remove();
		});

		var newOptions = [];

		// When the update botton is clicked, loop through the capabilities list
		// and copy the selected category id's to the category list on the right.
		$('#newznab_cap').find(':selected').each(function(){
			var selected_cat = $(this).val();
			newOptions.push({text: selected_cat, value: selected_cat})
		});

		nnCat$.replaceOptions(newOptions);

		var selectedProvider = $('#editANewznabProvider').find(':selected').val();
		if ('addNewznab' === selectedProvider)
			return;

		var url = $('#newznab_url').val();
		var key = $('#newznab_key').val();

		var cat = nnCat$.find('option').map(function(i, opt){
		  return $(opt).text();
		}).toArray().join(',');

		nnCat$.find('option:not([value])').remove();

		$(this).updateProvider(selectedProvider, url, key, cat);
	});


	$('#newznab_add').click(function(){

		var name = $.trim($('#newznab_name').val());
		var url = $.trim($('#newznab_url').val());
		var key = $.trim($('#newznab_key').val());

		var cat = $.trim($('#newznab_cat').find('option').map(function(i, opt){
			  return $(opt).text();}).toArray().join(','));

		if (!name || !url || !key)
			return;

		// send to the form with ajax, get a return value
		$.getJSON($.SickGear.Root + '/config/providers/can-add-newznab-provider', {name: name, url: url},
			function(data){
				if (data.error !== undefined){
					alert(data.error);
					return;
				}
				$(this).addProvider(data.success, name, url, key, cat, 0);
			});
	});

	$('.newznab_delete').click(function(){

		var selectedProvider = $('#editANewznabProvider').find(':selected').val();
		$(this).deleteProvider(selectedProvider);
	});

	$('#torrentrss_add').click(function(){

		var name = $('#torrentrss_name').val();
		var url = $('#torrentrss_url').val();
		var cookies = $('#torrentrss_cookies').val();
		var params = { name: name, url: url, cookies: cookies};

		// send to the form with ajax, get a return value
		$.getJSON($.SickGear.Root + '/config/providers/can-add-torrent-rss-provider', params,
			function(data){
				if (data.error !== undefined){
					alert(data.error);
					return;
				}
				$(this).addTorrentRssProvider(data.success, name, url, cookies);
			});
	});

	$('.torrentrss_delete').on('click', function(){
		var selectedProvider = $('#editATorrentRssProvider').find(':selected').val();
		$(this).deleteTorrentRssProvider(selectedProvider);
	});


	$(this).on('change', '[class="providerDiv_tip"] input', function(){
		$('div .providerDiv ' + '[name=' + $(this).attr('name') + ']').replaceWith($(this).clone());
		$('div .providerDiv ' + '[newznab_name=' + $(this).attr('id') + ']').replaceWith($(this).clone());
	});

	$(this).on('change', '[class="providerDiv_tip"] select', function(){

	$(this).find('option').each(function(){
		if ($(this).is(':selected')){
			$(this).prop('defaultSelected', !0)
		} else {
			$(this).prop('defaultSelected', !1);
		}
	});

	$('div .providerDiv ' + '[name=' + $(this).attr('name') + ']').empty().replaceWith($(this).clone())});

	$(this).on('change', '.enabler', function(){
		if ($(this).is(':checked')){
			$('.content_' + $(this).attr('id')).each(function(){
				$(this).show()
			})
		} else {
			$('.content_' + $(this).attr('id')).each(function(){
				$(this).hide()
			})
		}
	});

	$('.enabler').each(function(){
		if (!$(this).is(':checked')){
			$('.content_' + $(this).attr('id')).hide();
		} else {
			$('.content_' + $(this).attr('id')).show();
		}
	});

	$.fn.makeTorrentOptionString = function(provider_id){

		var seed_ratio = $('.providerDiv_tip #' + provider_id + '_seed_ratio').prop('value');
		var seed_time = $('.providerDiv_tip #' + provider_id + '_seed_time').prop('value');
		var process_met = $('.providerDiv_tip #' + provider_id + '_process_method').prop('value');
		var option_string = $('.providerDiv_tip #' + provider_id + '_option_string');

		option_string.val([seed_ratio, seed_time, process_met].join('|'))
	};

	$(this).on('change', '.seed_option', function(){

		var provider_id = $(this).attr('id').split('_')[0];

		$(this).makeTorrentOptionString(provider_id);
	});


	$.fn.replaceOptions = function(options){

		var self, $option;

		this.empty();
		self = this;

		$.each(options, function(index, option){
			$option = $('<option></option>')
			.val(option.value)
			.text(option.text);
			self.append($option);
		});
	};

	//
	// initialization stuff
	//
	$.fn.newznabProvidersCapabilities = [];

	$(this).showHideProviders();

	var providers$ = $('#provider_order_list');

	providers$.sortable({
		placeholder: 'ui-state-highlight',
		update: function(event, ui){
			$(this).refreshProviderList();
		}
	});

	providers$.disableSelection();

});
