"""The Darak Page: what the Homeowner sees and decides, inside their own Home Assistant."""

import html
import json
import logging
import re
from datetime import datetime

from aiohttp import web

from . import consent, subscription
from .commands import CommandError
from .ha_auth import MANAGED_USERNAME, TECH_DISPLAY_NAME, TECH_USERNAME, USERNAME, managed_user_is_stored

LOGGER = logging.getLogger("darak_agent.ingress")
TRUSTED_SOURCE = "172.30.32.2"
MAX_BODY_BYTES = 4096
# The owner that provision_box.py makes on a hub that Darak prepares.
BOX_OWNER = "darak-admin"
HEADERS = {
    "Content-Security-Policy": "default-src 'none'; style-src 'unsafe-inline'; form-action 'self'; frame-ancestors 'self'; base-uri 'none'",
    "X-Frame-Options": "SAMEORIGIN",
    "Cache-Control": "no-store",
    "Referrer-Policy": "no-referrer",
    "X-Content-Type-Options": "nosniff",
}
TEXT = {
    "en": {
        "title": "Darak", "visits": "Visits by Darak",
        "about": "When something in your Home needs work, Darak's staff can enter your Home Assistant for a limited time. You choose how.",
        "choose": "When Darak wants to enter", "allow": "Let them in and tell me", "ask": "Ask me first", "block": "Don't let them in",
        "chosen": "chosen",
        "request": "Darak asks to enter", "wants": "They ask for {minutes} minutes{ssh}. Answer before {time}.",
        "approve": "Let them in", "decline": "Refuse",
        "active": "Darak is in your Home", "until": "They can stay until {time}{ssh}. Then their access ends by itself.", "end": "End the visit now",
        "with_ssh": ", with access to the hub's command line",
        "recent": "Recent visits", "none": "Nobody from Darak has visited yet.",
        "ended": "ended {time}", "still": "going on now", "pending": "waiting for your answer",
        "declined": "refused", "expired": "not answered in time", "cancelled": "called off",
        "subscription": "Your subscription", "no_end": "It has no end date.", "ends": "It ends on {day}.", "ended_on": "It ended on {day}.",
        "after": "Seven days after that, Darak's services stop, such as phone access from anywhere and backups. Your Home and its automations keep working.",
        "conflict": "This request is no longer waiting for an answer.", "error": "Something went wrong. Try again.",
        "admins": "Only an administrator of this Home can open this page.",
        "darak_account": "You are signed in with one of Darak's own accounts. Only the people of this Home can decide here.",
        "managed": "Darak made this account for you and can sign in with it. So here it can only refuse or end a visit. To let Darak in, or to change your choice, use an account that you made yourself.",
    },
    "ar": {
        "title": "دارَك", "visits": "زيارات دارَك",
        "about": "عندما يحتاج شيء في منزلك إلى صيانة، يستطيع فريق دارَك الدخول إلى Home Assistant لمدة محدودة. أنت تقرّر كيف.",
        "choose": "عندما يريد فريق دارَك الدخول", "allow": "اسمحوا لهم بالدخول وأخبروني", "ask": "اسألوني أولاً", "block": "لا تسمحوا لهم بالدخول",
        "chosen": "الاختيار الحالي",
        "request": "فريق دارَك يطلب الدخول", "wants": "يطلبون {minutes} دقيقة{ssh}. الرجاء الإجابة قبل {time}.",
        "approve": "السماح بالدخول", "decline": "رفض",
        "active": "فريق دارَك داخل منزلك الآن", "until": "يستطيعون البقاء حتى {time}{ssh}، ثم ينتهي وصولهم تلقائياً.", "end": "إنهاء الزيارة الآن",
        "with_ssh": "، مع الوصول إلى سطر أوامر الجهاز",
        "recent": "آخر الزيارات", "none": "لم يزر أحد من دارَك منزلك بعد.",
        "ended": "انتهت {time}", "still": "جارية الآن", "pending": "بانتظار إجابتك",
        "declined": "مرفوضة", "expired": "لم تتم الإجابة في الوقت المحدد", "cancelled": "أُلغيت",
        "subscription": "اشتراكك", "no_end": "ليس له تاريخ انتهاء.", "ends": "ينتهي في {day}.", "ended_on": "انتهى في {day}.",
        "after": "بعد ذلك بسبعة أيام تتوقف خدمات دارَك، مثل الوصول من الهاتف من أي مكان والنسخ الاحتياطي. يبقى منزلك وأتمتته يعملان.",
        "conflict": "لم يعد هذا الطلب بانتظار إجابة.", "error": "حدث خطأ. حاول مرة أخرى.",
        "admins": "لا يستطيع فتح هذه الصفحة إلا مسؤول في هذا المنزل.",
        "darak_account": "أنت مسجّل بأحد حسابات دارَك. القرار هنا لأهل المنزل فقط.",
        "managed": "أنشأ دارَك هذا الحساب لك ويستطيع الدخول به، لذلك يمكنك هنا رفض الزيارة أو إنهاؤها فقط. للسماح بالدخول أو لتغيير اختيارك، استخدم حساباً أنشأته بنفسك.",
    },
}
STYLE = """
:root{color-scheme:light dark;--line:light-dark(#d0d5dd,#3d4350);--accent:light-dark(#1d5fe6,#8ab4ff);--quiet:light-dark(#475467,#a9b1c0)}
body{font:16px/1.5 system-ui,sans-serif;max-width:40rem;margin:0 auto;padding:1rem;background:light-dark(#f6f7fc,#111318);color:light-dark(#0b1533,#e8eaf0);overflow-wrap:anywhere}
h1{font-size:1.5rem;margin:.5rem 0}h2{font-size:1.1rem;margin:0 0 .5rem}p{margin:.5rem 0}
section,.notice{background:light-dark(#fff,#1b1e26);border:1px solid var(--line);border-radius:.75rem;padding:1rem;margin:1rem 0}
.notice{border-color:var(--accent);font-weight:600}.quiet{color:var(--quiet)}
button{font:inherit;color:inherit;background:transparent;min-height:2.75rem;padding:.5rem 1rem;border:1px solid var(--line);border-radius:.5rem;cursor:pointer}
button:focus-visible{outline:3px solid var(--accent);outline-offset:2px}
.choices button{display:block;width:100%;margin:.5rem 0;text-align:start}
.choices button[aria-pressed=true]{border:2px solid var(--accent);font-weight:600}.choices small{color:var(--accent)}
.actions form{display:inline-block;margin-inline-end:.5rem}
ul{list-style:none;margin:0;padding:0}li{padding:.5rem 0;border-top:1px solid var(--line)}li:first-child{border-top:0}
"""


def _e(value):
    return html.escape(str(value), quote=True)


def _time(value, *, day=False):
    """A stored moment on the Home's own clock, kept in one piece inside Arabic text."""
    try:
        moment = datetime.fromisoformat(value.replace("Z", "+00:00")).astimezone()
    except (AttributeError, TypeError, ValueError):
        return "?"
    return f'<bdi dir="ltr">{moment.strftime("%d/%m/%Y %H:%M" if day else "%H:%M")}</bdi>'


def _language(request, client):
    """The language this user chose in Home Assistant, or else the one of their phone or browser."""
    chosen = ""
    user_id = request.headers.get("X-Remote-User-Id", "")
    if re.fullmatch(r"[0-9a-f]{32}", user_id):
        try:
            stored = json.loads((client.config_dir / ".storage" / f"frontend.user_data_{user_id}").read_text())
            chosen = stored["data"]["language"]["language"]
        except (OSError, ValueError, KeyError, TypeError, RecursionError):
            pass
    if not isinstance(chosen, str) or not chosen:
        chosen = request.headers.get("Accept-Language", "")
    # Every other language gets English. The first one named is the one preferred.
    return "ar" if re.match(r"ar\b", chosen.strip(), re.IGNORECASE) else "en"


def _form(action, button, fields):
    hidden = "".join(f'<input type="hidden" name="{name}" value="{_e(value)}">' for name, value in fields.items())
    return f'<form method="post" action="{action}">{hidden}<button>{_e(button)}</button></form>'


def _request(record, text, may):
    """The request or the visit that is going on, if any."""
    ssh = text["with_ssh"] if record.get("ssh") else ""
    if record.get("state") == "pending":
        fields = {"request_id": record.get("request_id", ""), "token": record.get("approval_token", "")}
        parts = [f'<section><h2>{_e(text["request"])}</h2><p>',
                 _e(text["wants"]).format(minutes=_e(record.get("minutes", "?")), ssh=_e(ssh),
                                          time=_time(record.get("approval_expires_at"))), "</p>"]
        actions = "".join(_form(name, text[name], fields) for name in ("approve", "decline") if name in may)
    elif record.get("state") == "active":
        parts = [f'<section><h2>{_e(text["active"])}</h2><p>',
                 _e(text["until"]).format(ssh=_e(ssh), time=_time(record.get("expires_at"))), "</p>"]
        actions = _form("end", text["end"], {"token": record.get("end_token", "")}) if "end" in may else ""
    else:
        return ""
    return "".join([*parts, f'<div class="actions">{actions}</div>' if actions else "", "</section>"])


def _visit(visit, text):
    """One line of the recent visits."""
    state = visit.get("state")
    if state == "active":
        how = _e(text["still"])
    elif state == "ended":
        how = _e(text["ended"]).format(time=_time(visit.get("ended_at")))
    else:
        how = _e(text.get(state, "?"))
    return f'<li>{_time(visit.get("started_at") or visit.get("asked_at"), day=True)}<br><span class="quiet">{how}</span></li>'


def _subscription(client, text):
    """Until when the subscription runs, once Darak has said so."""
    known = subscription.read(client)
    if known is None:
        return ""
    ends_on = known["ends_on"]
    if ends_on is None:
        says = f'<p>{_e(text["no_end"])}</p>'
    else:
        past = ends_on < consent._now(client).astimezone().date()
        day = f'<bdi dir="ltr">{ends_on.strftime("%d/%m/%Y")}</bdi>'
        says = f'<p>{_e(text["ended_on" if past else "ends"]).format(day=day)}</p><p class="quiet">{_e(text["after"])}</p>'
    return f'<section><h2>{_e(text["subscription"])}</h2>{says}</section>'


def _page(language, body):
    text = TEXT[language]
    return (f'<!doctype html><html lang="{language}" dir="{"rtl" if language == "ar" else "ltr"}"><head><meta charset="utf-8">'
            '<meta name="viewport" content="width=device-width, initial-scale=1">'
            f'<title>{text["title"]}</title><style>{STYLE}</style></head><body><h1>{text["title"]}</h1>{body}</body></html>')


def _answer(language, body, status=200):
    return web.Response(text=_page(language, body), status=status, content_type="text/html", charset="utf-8")


def _notice(text, notice):
    return f'<p class="notice" role="alert">{_e(text[notice])}</p>' if notice else ""


async def _render(client, language, *, status=200, notice=None, may=()):
    text = TEXT[language]
    try:
        mode = await consent.session_mode(client)
    except CommandError:
        mode, notice, status = None, notice or "error", 502
    await consent.expire_pending(client)
    record = consent.read_request(client) or {}
    visits = consent.recent_visits(client)
    if "mode" in may:
        choices = "".join(
            f'<button name="mode" value="{key}" aria-pressed="{"true" if key == mode else "false"}">{_e(text[key])}'
            + (f' <small>({_e(text["chosen"])})</small>' if key == mode else "") + "</button>"
            for key in consent.MODES)
        choices = f'<form class="choices" method="post" action="mode">{choices}</form>'
    else:
        choices = f'<p><strong>{_e(text.get(mode, "?"))}</strong></p>'
    recent = "".join(_visit(visit, text) for visit in visits)
    return _answer(language, "".join([
        _notice(text, notice), _request(record, text, may),
        f'<section><h2>{_e(text["visits"])}</h2><p>{_e(text["about"])}</p><p>{_e(text["choose"])}:</p>{choices}</section>',
        f'<section><h2>{_e(text["recent"])}</h2>',
        f"<ul>{recent}</ul>" if recent else f'<p class="quiet">{_e(text["none"])}</p>', "</section>", _subscription(client, text)]), status)


async def _fields(request, expected):
    if request.content_type != "application/x-www-form-urlencoded":
        raise ValueError
    if request.content_length is not None and request.content_length > MAX_BODY_BYTES:
        raise ValueError
    try:
        data = await request.post()
    except (web.HTTPException, ValueError, UnicodeDecodeError):
        raise ValueError from None
    if set(data.keys()) != set(expected):
        raise ValueError
    result = {}
    for field in expected:
        values = data.getall(field, [])
        if len(values) != 1 or not isinstance(values[0], str) or len(values[0]) > 256:
            raise ValueError
        result[field] = values[0]
    return result


def _whose(user, headers):
    """None for an account of the Home's own people. Darak must not be able to let itself in, so also:
    "darak_account" for its service account, a technician or the owner of a prepared hub, and
    "managed" for one that Darak made for a Homeowner and can sign in with."""
    names = [headers.get("X-Remote-User-Name"), user.get("username")]
    credentials = user.get("credentials", [])
    if not isinstance(credentials, list):
        return "darak_account"
    names += [credential.get("username") for credential in credentials if isinstance(credential, dict)]
    names = [name for name in names if isinstance(name, str)]
    if (any(name.casefold() in {USERNAME.casefold(), TECH_USERNAME.casefold(), BOX_OWNER} for name in names)
            or user.get("system_generated") is True or user.get("name") == TECH_DISPLAY_NAME):
        return "darak_account"
    try:
        managed = any(MANAGED_USERNAME.fullmatch(name) for name in names) or managed_user_is_stored(user["id"])
    except Exception:
        managed = True
    return "managed" if managed else None


async def _refusal(request, client):
    """What keeps this user from deciding here: None or a key of the texts. Home Assistant says who they are."""
    user_id = request.headers.get("X-Remote-User-Id", "")
    if not user_id:
        return "admins"
    try:
        users, = await client.admin_ws([{"type": "config/auth/list"}])
    except Exception:
        return "error"
    if not isinstance(users, list):
        return "error"
    user = next((item for item in users if isinstance(item, dict) and item.get("id") == user_id), None)
    groups = user.get("group_ids") if user else None
    if (not user or user.get("is_active") is False
            or not (user.get("is_owner") is True or isinstance(groups, list) and "system-admin" in groups)):
        return "admins"
    return _whose(user, request.headers)


ACTIONS = {
    # The event in the log, and what the form sends.
    "approve": ("support_request_approved", ("request_id", "token")),
    "decline": ("support_request_declined", ("request_id", "token")),
    "end": ("support_request_ended", ("token",)),
    "mode": ("support_mode_changed", ("mode",)),
}
# What each kind of user may do. Whoever is not in here doesn't even see the page.
MAY = {None: tuple(ACTIONS), "managed": ("decline", "end"), "darak_account": ()}


def create_ingress_app(client):
    @web.middleware
    async def boundary(request, handler):
        if request.remote != TRUSTED_SOURCE:
            response = web.Response(status=403, text="Forbidden")
        else:
            try:
                response = await handler(request)
            except web.HTTPException as exc:
                response = exc
        response.headers.update(HEADERS)
        return response

    def turn_away(language, refusal):
        return _answer(language, _notice(TEXT[language], refusal), 502 if refusal == "error" else 403)

    async def index(request):
        language = _language(request, client)
        refusal = await _refusal(request, client)
        if refusal not in MAY:
            return turn_away(language, refusal)
        return await _render(client, language, notice=refusal, may=MAY[refusal])

    async def not_found(request):
        return web.Response(status=404, text="Not found")

    async def action(request):
        name = request.path.lstrip("/")
        event, expected = ACTIONS[name]
        try:
            values = await _fields(request, expected)
            if name == "mode" and values["mode"] not in consent.MODES:
                raise ValueError
        except ValueError:
            return web.Response(status=400, text="Bad request")
        language = _language(request, client)
        refusal = await _refusal(request, client)
        may = MAY.get(refusal, ())
        if name not in may:
            LOGGER.info('{"event": "ingress_action_refused", "action": "%s"}', name)
            if refusal not in MAY:
                return turn_away(language, refusal)
            return await _render(client, language, status=403, notice=refusal, may=may)
        try:
            if name == "approve":
                await consent.approve(client, values["request_id"], values["token"])
            elif name == "decline":
                await consent.decline(client, values["request_id"], values["token"])
            elif name == "end":
                await consent.end_now(client, values["token"])
            else:
                await consent.set_mode(client, values["mode"])
        except Exception as exc:
            if isinstance(exc, CommandError) and exc.code == "conflict":
                return await _render(client, language, status=409, notice="conflict", may=may)
            LOGGER.info('{"event": "ingress_action_failed", "action": "%s"}', name)
            return await _render(client, language, status=502, notice="error", may=may)
        LOGGER.info('{"event": "%s"}', event)
        raise web.HTTPSeeOther("./")

    app = web.Application(middlewares=[boundary], client_max_size=MAX_BODY_BYTES)
    app.router.add_get("/", index, allow_head=False)
    for name in ACTIONS:
        app.router.add_post(f"/{name}", action, name=name)
    app.router.add_route("*", "/{tail:.*}", not_found)
    return app
