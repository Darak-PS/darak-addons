# Darak Agent

Darak Agent connects this Home Assistant device to Darak for secure remote
management and supported services. It opens no ports on the LAN. Removing the
add-on removes Darak's access to this device.

## Install and connect

You need an administrator account on this Home that you made yourself, and a
Link Code from Darak. Home Assistant may call add-ons "apps".

1. In Home Assistant open **Settings**, then **Add-ons**, then the add-on store.
2. Open the menu (⋮), choose **Repositories**, add
   `https://github.com/Darak-PS/darak-addons` and close the window.
3. Find **Darak Agent** in the store and choose **Install**.
4. Turn on **Auto update**, then choose **Start**.
5. Open **Darak** in the sidebar. If it is not there yet, reload the page.
6. Type the Link Code and choose **Link**.

A Link Code has 12 digits. It works once, for 24 hours. The page then says
"Linked. Connecting to Darak…" and reloads by itself. Until your Home is linked,
the add-on only shows that page.

If the code was already used or has expired, ask Darak for a new one. Do not
send your code to anyone: whoever types it connects their device as your Home.

Darak staff can also connect a Home with a bundle: paste it exactly into the
add-on's `enrollment_bundle` configuration field and start the add-on. The
add-on clears the bundle after use.

For troubleshooting, check the add-on logs for `link_failed`,
`enrollment_bundle_ignored`, `first_join_failed`, `first_join_gave_up`,
`first_join_found_running`, `connecting_page_failed`, `Could not clear enrollment option`, or `Invalid agent configuration`.

## التثبيت والربط

تحتاج إلى حساب مسؤول في هذا المنزل أنشأته بنفسك، وإلى رمز ربط من دارَك. قد
يسمّي Home Assistant الإضافات «تطبيقات».

1. في Home Assistant افتح **الإعدادات**، ثم **الإضافات**، ثم متجر الإضافات.
2. افتح القائمة (⋮)، واختر **المستودعات**، وأضف
   `https://github.com/Darak-PS/darak-addons` ثم أغلق النافذة.
3. ابحث عن **Darak Agent** في المتجر واختر **تثبيت**.
4. فعّل **التحديث التلقائي**، ثم اختر **تشغيل**.
5. افتح **Darak** من الشريط الجانبي. إذا لم تجده بعد، أعد تحميل الصفحة.
6. اكتب رمز الربط واختر **ربط**.

يتكوّن رمز الربط من 12 رقماً، ويعمل مرة واحدة خلال 24 ساعة. إذا سبق استخدامه
أو انتهت صلاحيته، اطلب رمزاً جديداً من دارَك. لا ترسل رمزك لأحد: من يكتبه يربط
جهازه على أنه منزلك.

## The Darak page

Administrators of this Home find **Darak** in Home Assistant's sidebar. It shows
Darak's visits, lets you answer them and choose whether Darak may enter, and says
when your subscription ends. Tapping a notification from Darak opens it.

## Suggested automations

Darak suggests automations based on how your Home is used. Nothing changes until
you choose **Add**, on the Darak page or in the notification on an
administrator's phone. **Dismiss** moves an idea to the dismissed list on the
page, where you can still add it. You can turn suggestions off on the page.

If Darak made your account for you, you can add, dismiss and remove suggestions
with it, but turning them off needs an administrator account that you made
yourself.

## Visits by Darak

You choose in the add-on's configuration, under `support_sessions`, what happens
when Darak's staff want to enter:

- `allow`: the visit starts, and you get a notification.
- `ask`: each request waits ten minutes for your answer.
- `block`: no visits, and a visit in progress ends. This also refuses changes to
  your configuration, restarts and control of devices. Backups, updates and the
  services you use from Darak keep working.

You answer in the notification itself, on a phone with the Home Assistant app:
**Allow** or **Decline** a request, or **End visit** while one is going on. Only
phones of this Home's administrators get these buttons. Other phones, and the
notifications in Home Assistant, get the message without them. If you use `ask`,
sign in to the app on at least one phone as an administrator.

A visit ends by itself at its time limit. Home Assistant tells you when a visit
starts and ends.

Darak's own accounts can't let Darak in. If Darak made your account for you,
you can decline or end a visit with it. To let Darak in, use an administrator
account that you made yourself.

## Your subscription

Darak reminds you 30 days and 7 days before your subscription ends, and on the
day itself.
