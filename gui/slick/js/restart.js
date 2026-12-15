/** @namespace $.SickGear.Root */
/** @namespace $.SickGear.Host */
/** @namespace $.SickGear.Port */
/** @namespace $.SickGear.ListenPort */
/** @namespace $.SickGear.UseHttps */
/** @namespace $.SickGear.PID */
/** @namespace data.msg */

var sgRoot = $.SickGear.Root,
	browserUrl = window.location.protocol + '//' + window.location.host + sgRoot,
	browserPort = window.location.port || ('https:' == window.location.protocol ? '443' : '80'),
	// a browser at the port that SickGear listens on follows a change of its port or https in the settings, a browser
	// that came in at another port (docker port mapping, a proxy), or with no port known, goes back to its address
	baseUrl = ('' != $.SickGear.ListenPort && $.SickGear.ListenPort == browserPort)
		? 'http' + ($.SickGear.UseHttps ? 's' : '') + '://' + $.SickGear.Host + ':' + $.SickGear.Port + sgRoot
		: browserUrl,
	isAliveUrl = sgRoot + '/home/is-alive/',
	timeoutId;
$.SickGear.numRestartWaits = 0;

function is_alive() {
	timeoutId = 0;

	//noinspection JSUnusedLocalSymbols
	$.ajax({
		'url': isAliveUrl,
		'type': 'GET',
		'dataType': 'json',
		'cache': !1,
		// a question that SickGear stops while it answers gets no answer, the time limit fails it so the page goes on
		'timeout': 3000,
		'success': function(data) {
			var resp = data.msg.toString();
			if ('nope' == resp) {
				// if initialising then just wait and try again

				$('#shut_down_message').find('.spinner,.hide-yes').removeClass();
				$('#restart_message').removeClass();
				setTimeout(is_alive, 100);

			} else if (/undefined/i.test($.SickGear.PID) || $.SickGear.PID == resp) {
				// if this is before we've even shut down then just try again later

				setTimeout(is_alive, 100);

			} else {
				// if we're ready to go then redirect to new url

				$('#restart_message').find('.spinner,.hide-yes').removeClass();
				$('#refresh_message').removeClass();
				window.location = baseUrl + '/home/';
			}
		},
		'error': failedPoll
	});
}

// a poll that failed, as SickGear is down: the shut down is done, and the page waits for the start up; this is the
// poll's own error handler, a global ajaxError bound to an element is not called by jQuery 2
function failedPoll() {
	$.SickGear.numRestartWaits += 1;

	$('#shut_down_message').find('.spinner,.hide-yes').removeClass();

	var restart$ = $('#restart_message');
	restart$.removeClass();

	isAliveUrl = baseUrl + '/home/is-alive/';

	// If using https and the port or protocol changed, then wait 5 seconds before redirect because ajax calls will
	// fail with untrusted certs or when a http ajax request is made from https with a mixed content error.
	if ($.SickGear.UseHttps || 'https:' == window.location.protocol) {
		if (browserUrl != baseUrl) {

			timeoutId = 1;
			setTimeout(function() {
				$('#restart_message').find('.spinner,.hide-yes').removeClass();
				$('#refresh_message').removeClass();
			}, 3000);
			setTimeout(function() {
				window.location = baseUrl + '/home/'
			}, 5000);
		}
	}

	// if it is taking forever just give up, a failed poll comes back at once, so this goes by time, not by count
	if (180000 < Date.now() - startedAt) {

		restart$.find('.spinner,.yes,.hide-no').removeClass();
		$('#restart_fail_message').removeClass();
		return;
	}

	if (0 == timeoutId) {

		timeoutId = setTimeout(is_alive, 100);
	}
}

var startedAt = Date.now();

$(document).ready(function() {

	is_alive();

});
