# Darak Agent

Darak Agent connects this Home Assistant device to Darak for secure remote
management and supported services. It opens no ports on the LAN. Removing the
add-on removes Darak's access to this device.

To enroll, paste the bundle exactly into the add-on's `enrollment_bundle`
configuration field and start the add-on. The add-on clears the bundle after
use.

For troubleshooting, check the add-on logs for `enrollment_bundle_ignored`,
`Could not clear enrollment option`, or `Invalid agent configuration`.

## The Darak page

Administrators of this Home find **Darak** in the Home Assistant sidebar. The
page is in Arabic or English, whichever you use in Home Assistant. You can take
it out of the sidebar like any other page; the add-on won't put it back.

There you choose what happens when Darak's staff want to enter:

- **Let them in and tell me:** the visit starts, and you get a notification.
- **Ask me first:** each request waits ten minutes for your answer.
- **Don't let them in:** no visits, and a visit in progress ends. This also
  refuses changes to your configuration, restarts and control of devices.
  Backups, updates and the services you use from Darak keep working.

A visit ends by itself at its time limit, and you can end it earlier on the
page. Home Assistant tells you, also on phones with its app, when a visit starts
and ends. The page lists the last ten visits and says until when your
subscription runs.

Darak's own accounts can't let Darak in. If Darak made your account for you,
you can refuse or end a visit with it. To let Darak in or change the choice, use
an administrator account that you made yourself.

The same choice is in the add-on's configuration as `support_sessions`:
`allow`, `ask` or `block`.
