from .base import CustomNotifyPlugin as CustomNotifyPlugin

def notify(on, name=None, body_format=None):
    '''Register a function as an Apprise notification plugin.

    ``on`` identifies the URL protocol that triggers the function.

        @notify(on="foobar")
        def your_declaration(body, title, notify_type, meta, *args, **kwargs):
            ...

    ``name`` optionally sets the plugin name exposed through the API.

        @notify(on="foobar", name="My Foobar Process")
        def your_action(body, title, notify_type, meta, *args, **kwargs):
            ...

    ``body_format`` declares accepted prepared formats. Without it, message
    content passes through without conversion.

        @notify(on="foobar", body_format=NotifyFormat.MARKDOWN)
        def your_action(body, title, notify_type, meta, *args, **kwargs):
            ...

    ``meta`` contains parsed URL and configuration values for the call.

        @notify(on="foobar", name="My Foobar Process")
        def your_action(body, title, notify_type, body_format, meta, attach,
                        *args, **kwargs):
            ...

    Arguments break down as follows:
      body:        The message body associated with the notification
      title:       The message title associated with the notification
      notify_type: The message type (info, success, warning, and failure)
      body_format: The resolved format delivered to your function.
      body_passthrough:
                   True if the caller left the source format
                   undeclared, so automatic format conversion was
                   skipped.
      meta:        Combines the URL arguments specified on the `on` call
                   with the ones loaded from a users configuration. This
                   is a dictionary that presents itself like this:
                    {
                      \'schema\': \'http\',
                      \'url\': \'http://hostname\',
                      \'host\': \'hostname\',

                      \'user\': \'john\',
                      \'password\': \'doe\',
                      \'port\': 80,
                      \'path\': \'/\',
                      \'fullpath\': \'/test.php\',
                      \'query\': \'test.php\',

                      \'qsd\': {\'key\': \'value\', \'key2\': \'value2\'},
                      \'verify\': True,

                      \'asset\': <AppriseAsset>,
                      \'tag\': set(),
                    }

                    Entries appear only when available. A simple
                    ``foobar://`` URL produces:
                    {
                      \'schema\': \'foobar\',
                      \'url\': \'foobar://\',
                      \'verify\': True,

                      \'asset\': <AppriseAsset>,
                      \'tag\': set(),
                    }

      attach:      An array AppriseAttachment objects (if any were provided)

      @notify body_format:
                   Declares the prepared body format(s) your wrapper
                   accepts; omitted means pass-through for every format.


    Functions that do not need every parameter may use:

        @notify(on="foobar", name="My Foobar Process")
        def your_action(body, title, *args, **kwargs)

    End the function signature with ``*args`` and ``**kwargs`` for forward
    compatibility.

    Return ``True`` for success or ``False`` for failure. A missing return
    value is treated as success.
    '''
