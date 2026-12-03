# Echte (gekuerzte) Daten von baystartup.de/termine, Stand 03.12.2026
LIST_HTML = """<ul class="event-list"><li id="event-16d291753e254b81bb137c1292b7bb3e" class="event-item" data-category=", Highlight-Events," data-city="München" data-title="Weihnachtliches Startup Networking von MTZ und BayStartUP">
    <a href="/termine/detailview/event-16d291753e254b81bb137c1292b7bb3e?no_cache=1">
        <div class="date">03.12.
        </div>
        <div>
            <div class="title">Weihnachtliches Startup Networking von MTZ und BayStartUP</div>
            <div class="info">
                <span>17:00 - 22:00 Uhr</span>
                <span>München</span>
                <span>MTZ und BayStartUP</span>
                    <span class="kosten">kostenfrei</span>
            </div>
        </div>
    </a>
</li>
<li id="event-3f025dccb2ef47749d30d665c11b469e" class="event-item" data-category=", Startups," data-city="" data-title="Tutorial: Goodies oder Mitarbeiter-Benefits im Startup">
    <a href="/termine/detailview/event-3f025dccb2ef47749d30d665c11b469e?no_cache=1">
        <div class="date">04.12.
        </div>
        <div>
            <div class="title">Tutorial: Goodies oder Mitarbeiter-Benefits im Startup</div>
            <div class="info">
                <span>13:30 - 14:30 Uhr</span>
                <span></span>
                <span>Versicherungskammer Bayern</span>
                    <span class="kosten">kostenfrei</span>
            </div>
        </div>
    </a>
</li></ul>"""

# Detailseite mit echtem iCal-Link (UTC-Zeiten)
DETAIL_ICS = '''<div id="3f025dccb2ef47749d30d665c11b469e" class="eventdetail" data-price="kostenfrei" data-noregistration="" data-full="" data-datum="04.12.2026" data-date="Dec 04, 2026" data-time="13:30 - 14:30 Uhr" data-title="Tutorial: Goodies oder Mitarbeiter-Benefits im Startup" data-location="https://eu01web.zoom.us/webinar/register/WN_tJKgi4K_R4-2BiL9itjNww " data-city="" data-category=", Startups," data-description="Kurzbeschreibung &amp; mehr">
<a href="data:text/calendar;charset=utf8,BEGIN:VCALENDAR%0AVERSION:2.0%0ABEGIN:VEVENT%0AURL:https://www.baystartup.de/termine/detailview/event-3f025dccb2ef47749d30d665c11b469e?no_cache=1%0ADTSTART:20261204T123000Z%0ADTEND:20261204T133000Z%0ASUMMARY:Tutorial%0ADESCRIPTION:%0ALOCATION:https://eu01web.zoom.us/webinar/register/WN_tJKgi4K_R4-2BiL9itjNww%0AEND:VEVENT%0AEND:VCALENDAR">iCal</a>'''

# (erwartet aufnehmen?, Detail-HTML ohne iCal-Link -> Fallback ueber data-datum)
def d(price, full, datum, time, title, location, city, cat):
    return (f'<div class="eventdetail" data-price="{price}" data-full="{full}" data-datum="{datum}" '
            f'data-time="{time}" data-title="{title}" data-location="{location}" data-city="{city}" data-category="{cat}">')

CASES = [
    (True,  d("kostenfrei", "", "10.12.2026", "18:00 - 20:00 Uhr", "IdeenPitch Mittelfranken: X-Mas Edition!", "Ohm Innovation Center Brucknerstraße 11 90429 Nürnberg", "Nürnberg", ", Startups, Sonstiges,")),
    (True,  d("kostenfrei", "", "10.12.2026", "13:30 - 14:30 Uhr", "Tutorial: Startup Valuation &amp; Value Creation", "https://eu01web.zoom.us/webinar/register/WN_D-DcBCv9TUuPglG4AP08Mw   ", "", ", Startups,")),
    (True,  d("kostenfrei", "", "14.12.2026", "16:00 - 17:00 Uhr", "Businessplan Wettbewerb 2027 | Phase 1: Q&amp;A-Session", "https://eu01web.zoom.us/meeting/register/1W2puNg4QeKDXAlp6__DVQ   ", "", ", Startups,")),
    (True,  d("kostenfrei", "", "27.01.2027", "17:00 - 19:30 Uhr", "Tutorial: Finanzierung innovativer Unternehmen", "https://eu01web.zoom.us/webinar/register/WN_OTHDAoTtQj6UrXooLStwmA   ", "", ", Investoren, Startups,")),
    (True,  d("kostenfrei", "", "16.03.2027", "18:00 - 22:00 Uhr", "Nürnberger Startup Demo Night &amp; Prämierung zur Phase 1", "Z-Bau Frankenstraße 200 90461 Nürnberg", "Nürnberg", ", Highlight-Events,")),
    (True,  d("kostenfrei", "", "21.07.2027", "18:00 - 23:00 Uhr", "EXKLUSIV: Prämierung zur finalen Phase im Businessplan Wettbewerb Nordbayern 2027", "Infos zur genauen Location erfolgen mit der Einladung   Nürnberg", "Nürnberg", ", Highlight-Events,")),
    (False, d("kostenfrei", "", "03.12.2026", "14:45 - 17:00 Uhr", "Präsenz-Tutorial: Wie gehe ich während meines Pitches souverän mit Druck um?", "MTZ München | E1 im 1.OG Agnes-Pockels-Bogen 1 80992 München", "München", ", Startups,")),
    (False, d("kostenpflichtig", "", "18.02.2027", "09:00 - 22:00 Uhr", "Angel-Akademie 2027 - Track C", "Kloster Holzen Klosterstraße 1 86695 Allmannshofen", "Allmannshofen", ", Investoren,")),
    (False, d("kostenpflichtig", "", "11.03.2027", "16:00 - 18:00 Uhr", "BayStartUP Tech Trends 2027", "Infos zur genauen Location folgen München  ", "", ", Investoren, Startups,")),
    (False, d("kostenfrei", "", "11.03.2027", "18:00 - 22:00 Uhr", "Prämierung zur Phase 1 im Münchener Businessplan Wettbewerb 2027", "Infos zur genauen Location folgen München  ", "", ", Highlight-Events,")),
    (False, d("kostenfrei", "", "12.05.2027", "18:00 - 22:00 Uhr", "Prämierung zur Phase 2 im Businessplan Wettbewerb Nordbayern 2027", "Infos zur genauen Location folgen   Ansbach", "Ansbach", ", Highlight-Events,")),
    (False, d("kostenfrei", "", "09.03.2027", "18:00 - 22:00 Uhr", "Prämierung Businessplan Wettbewerb Ideenreich 2027", "Infos zur genauen Location folgen   Passau", "Passau", ", Highlight-Events,")),
    (False, d("kostenfrei", "1", "04.08.2027", "17:00 - 22:00 Uhr", "Sommerfest von MTZ und BayStartUP", "MTZ - Münchner Technologiezentrum Agnes-Pockels-Bogen 1 80992 München", "München", ", Investoren, Startups, Industrie,")),
]
