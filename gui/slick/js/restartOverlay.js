/** @namespace $.SickGear.Root */
/** @namespace $.SickGear.PID */
/** @namespace $.SickGear.restartKeepsPage */

/**
 * Restart SickGear with the page in view kept under an overlay. Once SickGear is up again, the page loads again where it
 * is, with fresh data, or the overlay just goes on a page that catches up by itself (view-log). A restart that would
 * move SickGear to another address, as a change of port or https, uses the restart page.
 * @param href the address that restarts, /home/restart/?pid=, or an update that restarts after it, as /home/update/?pid=
 * @param updating the restart follows an update, of SickGear or its Python packages
 */
function restartOverlay(href, updating){
	var sgRoot = $.SickGear.Root, oldPid = String($.SickGear.PID), newPid = '', oldGui = '', newGui = '',
		began = Date.now(), timer = 0,
		dark = !!$('link[href*="/css/dark.css"]').length,
		// each step has its icons from the start, they load before the restart, as SickGear serves no image while down
		icons = '<i><img class="restart-spin" src="' + sgRoot + '/images/loading16' + (dark ? '-dark' : '') + '.gif" alt="">'
			+ '<img class="restart-done" src="' + sgRoot + '/images/yes16.png" alt="done"></i>',
		overlay$ = $('<div id="restart-overlay" role="dialog" aria-modal="true" aria-labelledby="restart-overlay-title">'
			+ '<div class="modal-dialog green"><div class="modal-content" tabindex="-1">'
			+ '<div class="modal-header"><h4 class="modal-title" id="restart-overlay-title">'
			+ (updating ? 'Updating' : 'Restarting') + ' SickGear</h4></div>'
			+ '<div class="modal-body" aria-live="polite">'
			+ '<div class="restart-step" data-step="down"><span class="grey-text">Waiting for SickGear to</span> shut down '
			+ icons + '</div>'
			+ '<div class="restart-step" data-step="up" hidden><span class="grey-text">Waiting for SickGear to</span> start up '
			+ icons + '</div>'
			+ '<div class="restart-step" data-step="phase" hidden>SickGear start phase:</div>'
			+ '<div class="restart-phase-steps"></div>'
			+ '<div class="restart-note" hidden></div>'
			+ '</div>'
			+ '<div class="modal-footer" hidden>'
			+ '<button type="button" class="btn restart-reload">Reload</button>'
			+ '<button type="button" class="btn restart-close">Close</button>'
			+ '</div></div></div></div>');

	function step(name, state){
		return overlay$.find('[data-step="' + name + '"]').prop('hidden', !1)
			.toggleClass('is-done', 'done' === state).toggleClass('is-busy', 'done' !== state);
	}

	function close(){
		clearTimeout(timer);
		overlay$.remove();
		$(document).off('keydown.restart');
	}

	// a stop on the way: say why, and let the reader close the overlay, or load the page again
	function stop(note, reload){
		clearTimeout(timer);
		overlay$.find('.restart-step').removeClass('is-busy');
		overlay$.find('.restart-note').text(note).prop('hidden', !1);
		overlay$.find('.restart-reload').prop('hidden', !reload);
		overlay$.find('.modal-footer').prop('hidden', !1).find('button:visible').first().focus();
	}

	function finish(){
		step('phase', 'done');
		overlay$.find('.restart-phase-steps .is-busy').removeClass('is-busy').addClass('is-done');
		// a page that stays loads again all the same when the files of the pages changed, its scripts are then old
		if (!$.SickGear.restartKeepsPage || !oldGui || oldGui !== newGui)
			return location.reload();
		// the page stays, its links to restart and shut down take the pid of the SickGear that is up now
		$.SickGear.PID = newPid;
		$('a[href*="/home/restart/?"], a[href*="/home/shutdown/?"]').attr('href', function(i, value){
			return value.replace(/([?&]pid=)\d+/, '$1' + newPid);
		});
		refreshUpdateOffers();
		close();
	}

	function later(fn){
		if (180000 < Date.now() - began)
			return stop('The restart timed out, perhaps something prevented SickGear from starting ?', !0);
		timer = setTimeout(fn, 500);
	}

	// the steps of the start as the loading page shows them, from {msg, progress} items of the loading web server: the
	// last step has the spinner, a step before it a tick, and a step with progress its count in place of an icon
	function showPhaseSteps(steps){
		var shown = $.grep($.isArray(steps) ? steps : [], function(item){
			return item && item.msg && 'Process-id' !== item.msg;
		}), list$ = overlay$.find('.restart-phase-steps').empty();
		$.each(shown, function(i, item){
			var counted = -1 !== item.progress && '' !== String(item.progress);
			$('<div class="restart-step">').toggleClass('is-busy', !counted && i === shown.length - 1)
				.toggleClass('is-done', !counted && i < shown.length - 1)
				.append($('<span class="grey-text">').text(item.msg + ': '),
					$('<span class="restart-count">').text(counted ? String(item.progress) : ''), ' ', icons)
				.appendTo(list$);
		});
	}

	// the main web server is up when the loading message is gone, the loading web server answers it while SickGear starts
	function phase(){
		$.ajax({url: sgRoot + '/get_message', dataType: 'json', timeout: 5000, cache: !1})
			.done(function(data){
				step('phase');
				showPhaseSteps(data && data.message);
				later(phase);
			})
			.fail(function(xhr){
				if (404 === xhr.status)
					return settled();
				later(phase);
			});
	}

	// an update of the Python packages starts SickGear once more after it installs them, so after an update the pid
	// must stay the same a moment before the page goes on; a new one is waited on as the first was
	function settled(){
		if (!updating)
			return finish();
		timer = setTimeout(function(){
			isAlive()
				.done(function(up){
					if (up.pid === newPid)
						return finish();
					if (/^\d+$/.test(up.pid)){
						newPid = up.pid;
						newGui = up.gui;
					}
					later(phase);
				})
				.fail(function(){
					later(phase);
				});
		}, 4000);
	}

	// the pid of the SickGear that is up, nope while it starts, and the stamp of the files of its pages
	function isAlive(){
		return $.ajax({url: sgRoot + '/home/is-alive/', dataType: 'json', cache: !1, timeout: 3000}).then(function(data){
			return {pid: String(data && data.msg), gui: String(data && data.gui || '')};
		});
	}

	// the pid of SickGear, a new one once it has started again
	function alive(){
		isAlive()
			.done(function(up){
				var pid = up.pid;
				if (/^\d+$/.test(pid) && pid !== oldPid){
					newPid = pid;
					newGui = up.gui;
					step('down', 'done');
					step('up', 'done');
					return phase();
				}
				if (pid !== oldPid){
					// starting, not yet up
					step('down', 'done');
					step('up');
				}
				later(alive);
			})
			.fail(function(){
				step('down', 'done');
				step('up');
				later(alive);
			});
	}

	function restart(url){
		$.getJSON(url + '&overlay=1')
			.done(function(data){
				var what = data && data.restart;
				if ('overlay' === what){
					step('down');
					return later(alive);
				}
				if ('refused' === what)
					return stop('SickGear did not restart, ' + String(data.reason || '').toLowerCase()
						+ ', please try later');
				// a restart to another address, or an answer this page does not know, goes by the restart page
				close();
				location.href = url;
			})
			.fail(function(){
				close();
				location.href = url;
			});
	}

	overlay$.find('.restart-close').on('click', close);
	overlay$.find('.restart-reload').on('click', function(){
		location.reload();
	});

	$('body').append(overlay$);
	// the title bar moves the box, as with every dialog of the site
	overlay$.find('.modal-dialog').draggable({handle: '.modal-header'}).find('.modal-header').css('cursor', 'move');
	overlay$.find('.modal-content').focus();

	// the icons are loaded before the restart; the pid is asked as the page can be from before a restart done elsewhere,
	// and the restart asks for the pid of the SickGear that is up
	var loads = overlay$.find('img').map(function(){
		var img = this, wait = $.Deferred();
		if (img.complete)
			wait.resolve();
		else
			$(img).one('load error', wait.resolve);
		return wait;
	}).get();
	$.when.apply($, loads).always(function(){
		isAlive()
			.done(function(up){
				if (/^\d+$/.test(up.pid)){
					oldPid = up.pid;
					oldGui = up.gui;
					href = href.replace(/([?&]pid=)\d+/, '$1' + up.pid);
				}
			})
			.always(function(){
				restart(href);
			});
	});

	// the confirm dialog gives the focus back to the menu as it closes, the overlay takes it after
	$('.confirmation-modal').one('hidden.bs.modal', function(){
		if (document.contains(overlay$[0]))
			overlay$.find('.modal-footer[hidden]').length ? overlay$.find('.modal-content').focus()
				: overlay$.find('button:visible').first().focus();
	});
	// the page underneath is out of reach, Tab stays in the overlay
	$(document).on('keydown.restart', function(e){
		if (9 === e.which && !$.contains(overlay$[0], e.target)){
			e.preventDefault();
			overlay$.find('.modal-content').focus();
		}
	});
	overlay$.on('keydown', function(e){
		if (9 !== e.which)
			return;
		var tabbable$ = overlay$.find('button:visible');
		if (!tabbable$.length){
			e.preventDefault();
			return;
		}
		var first = tabbable$[0], last = tabbable$[tabbable$.length - 1],
			inFooter = $.contains(overlay$.find('.modal-footer')[0], document.activeElement);
		if (e.shiftKey && (document.activeElement === first || !inFooter)){
			e.preventDefault();
			last.focus();
		} else if (!e.shiftKey && document.activeElement === last){
			e.preventDefault();
			first.focus();
		}
	});
}

// a page that stays has the update offers it was drawn with, they are asked of the SickGear that is up now, so an
// update made is offered no more; only an offer is changed, other notices of the page keep their state. The restart
// overlay asks at the end of a restart, a page that stays open through a restart made elsewhere, as view-log, asks too
function refreshUpdateOffers(){
	var isOffer = function(){
			return !!$(this).find('a[href*="update_pkg="], a[href*="/home/update/?"]').length;
		},
		old$ = $('.topbar-notification').filter(isOffer);
	if (!old$.length)
		return;
	$.get(location.href).done(function(html){
		var fresh$ = $(new DOMParser().parseFromString(html, 'text/html')).find('.topbar-notification').filter(isOffer);
		old$.first().before(fresh$);
		old$.remove();
	});
}

// an Update Now link, of SickGear or of its Python packages, updates and restarts under the overlay as well
$(document).on('click', 'a[href*="/home/update/?"], a[href*="/home/restart/?"][href*="update_pkg="]', function(e){
	e.preventDefault();
	restartOverlay($(this).attr('href'), !0);
});
