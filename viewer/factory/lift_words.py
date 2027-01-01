"""All words of the start page (the lift), in one place, so that the wording is easy to change. make_start.py puts them into start_template.html.

{name} takes a number from out/lift.json, so that no number on the page is typed by hand. What the picture shows is fixed in the template.
ch: chapter 1 to 4, 0 for the opening. go: what the button says instead of "Next". u: the name in the address, so that a post can link straight to it. t: the text. s: small print. now: the time on the factory's clock.
"""
PLUGIN = "https://www.claude.com/resources/articles/claude-for-manufacturing"
DATA_ACT = "https://www.bundesnetzagentur.de/EN/Areas/Digitalisation/DataAct/DL/Factsheet2.html?nn=1108436"          # the EU's Data Act, for machines of all but small makers: the user may have the data, free of charge, since 12 September 2025
def out_(t, u): return f'<a href="{u}" target="_blank" rel="noopener">{t}</a>'

RUN, ASKED, ASKED_PLAIN = "runs/2026-12-28_lift", "2026-12-28T22:09:25", "2026-12-28T22:29:37"          # the recorded runs on this folder, with the plugin and without: the answer, the minutes and the picture of the report come from there
CHAPTERS = ["The fault", "The search", "The lists", "What it takes"]

STEPS = [
    dict(k="open", u="start", ch=0, now="09:20", h="The part is ready. The lift does not come.",
         t=["A lift for parts stands still. No red lamp, no alarm. Why?",
            "The AI Claude finds the cause in {m_found} minutes. But first somebody needs four hours to get four lists: walking, asking, waiting."],
         s="Claude for Manufacturing is an add-on for the AI Claude, for work in factories. The factory, the people and the files here are invented. The fault is modelled on one from a real plant. This page is not by Anthropic, the maker of Claude."),

    dict(k="run", u="how-it-runs", ch=1, now="", h="How it should run",
         t=["The lift carries trays with parts. The laser cuts, the press bends, the robot welds. In between the trays wait in the shelf.",
            "The office computer tells the lift what to fetch, and when."]),
    dict(k="wait", u="it-waits", ch=1, now="09:20", h="Today the lift stands still",
         t=["The laser is done with tray {tray}. The lift has the order to fetch it. It stands right next to it, its lamp is green.",
            "After five minutes it comes, as if nothing had happened. Since yesterday evening it has been late {late_till_call} times: every time."]),

    dict(k="walk", u="on-foot", ch=2, now="09:31", h="Jens from IT wants to know why",
         t=["He goes from place to place, asks, and takes a list from each."],
         stops=[("09:40", "At the laser", "The tray was out at {put_out}. The lift took it at {gone}.", "The laser is fine."),
                ("10:05", "At the lift", "Its panel says “ready”. Motor, chain, sensors: checked. Yesterday the vendor put in a new computer. Its test run was good.", "The lift is fine."),
                ("10:50", "In the office", "Last night the program got an update. But the order went out in time, and the lift confirmed it. An alarm comes only after ten minutes.", "The order is fine.")]),
    dict(k="vendor", u="the-vendor", ch=2, now="11:30", h="Then the vendor calls back", at="On the phone",
         t=["The shift leader had called him at seven.", "The lift keeps a list of its own, on its own computer. Only the vendor has the password. His technician has to come and copy it."]),

    dict(k="four", u="four-lists", ch=3, now="13:35", h="Four lists, and each looks right",
         t=["Fetching them took almost four hours. And still nobody knows why tray {tray} waited five minutes.", "Each list has its own name for the tray: {tray}, K{tray}, LHM 0{tray}."]),
    dict(k="ask", u="the-question", ch=3, now="13:35", h="Now he can ask Claude",
         t=["Claude is an AI that you write to, like ChatGPT. " + out_("Claude for Manufacturing", PLUGIN) + " gives it 17 written instructions for work in a factory: for a fault, a report, a quote."],
         can=["Read the lists", "Compare them", "Name the likely causes", "Write the report"], cannot=["Walk to the laser", "Call the vendor", "Get the password", "Repair the lift"],
         typed="The lift stands still again and again since yesterday. Green lamp, no alarm, the tray is there. In this folder is everything I could get. Why does it wait? Please answer in at most 80 words, everything else can go into a document."),
    dict(k="fit", u="two-clocks", ch=3, now="13:35", h="First question: do the clocks agree?",
         t=["Claude checks this as soon as it has read the files. The trick: look for things that stand in two lists.",
            "Try it. Move the lift’s list until everything fits."]),
    dict(k="since", u="since-when", ch=3, now="13:35", h="Since when?",
         t=["One tray can be chance. So Claude compares all {orders} orders of the seven days.",
            "Until Monday afternoon the two lists agree, to a second or two. Then the lift is four minutes behind, all at once. In between somebody was there: the vendor, with the new computer. The update came later."]),
    dict(k="found", u="the-cause", ch=3, go="Claude’s answer", now="09:24", h="The lift’s clock is four minutes behind",
         t=["The old computer got the time from the factory, by itself. The new one was set by hand, by the clock on the wall. Is that one slow, too? Nobody has looked yet.",
            "So at 09:24 it is 09:20 for the lift. It is told “from 09:20”, looks at its clock, and waits. For the lift that is no fault. That is why there is no alarm.",
            "In the real plant behind this story it was a clock, too. It took hours until somebody saw it."]),
    dict(k="answer", u="the-answer", ch=3, go="Why four hours?", now="", h="What Claude really answered",
         t=["Recorded, word for word. It did not know the cause. Two days later it found the same again: <a href=\"index.html#lift\">watch that run</a>."],
         mins=[("{m_found} min", "Cause found, by comparing every order"), ("{m_ruled} min", "Update and broken part ruled out"), ("{m_all} min", "Answer and 3-page report sent")],
         note="The first line is a fixed safety note of the add-on: switch a machine off and lock it before you touch it.",
         more=["Its report adds: once the clock is right, all late orders start at once. Nobody may reach into the lift then.",
               "<b>Without the add-on</b> Claude found the same and was done after {plain_all} minutes instead of {m_all}. The add-on brings the form: causes with proof and counter-proof, an entry for the production report."]),

    dict(k="time", u="the-hours", ch=4, now="", h="One folder saves hours, Claude saves minutes",
         t=["Going there, asking, waiting: that takes the time. Claude shortens only the comparing.",
            "This is not new. It is the old problem of the digital transformation: the data is there. But in four places, with three names for one tray and two clocks."],
         s="The times on foot and the 30 minutes are our guess, and Jens needs only 30 if he thinks of the clocks. Claude’s {m_all} minutes are measured, with the report. A second run took {m_again}."),
    dict(k="next", u="one-folder", ch=4, now="", h="How the next time takes minutes",
         li=[("One clock", "The lift gets the time from the factory again, by itself."), ("One folder", "Every hour the computers copy their lists into it. The vendor’s list, too: in the EU you usually have a " + out_("right to it", DATA_ACT) + "."), ("One table", "It says that {tray}, K{tray} and LHM 0{tray} are the same tray, and ST01 is the laser.")],
         t=["That is the real work, for people. How long it takes, we do not know. Then anybody can ask, not only Jens."],
         more=["One thing needs no AI at all: a warning when five orders in a row are late. On Monday it would have rung at {row5}, with the technician still there."]),
    dict(k="cannot", u="still-people", ch=4, now="", h="What still needs people",
         li=[("Say what nobody wrote down", "Some things only one person knows. Claude can at best tell you whom to ask."), ("Choose the files", "In another test all mailboxes of this invented factory lay in the folder. Claude opened 175 private mails and did not say so. So give it only what it may read."), ("Decide", "Somebody has to set the clock, and to answer for it.")]),
    dict(k="begin", u="how-to-begin", ch=4, now="", h="How to begin",
         first="Our folder is invented and tidy. Yours will not be.",
         ol=["Take one fault that you have solved already.", "Ask IT and the works council, the elected staff, which files may go in.", "Collect its lists in one folder. Note how long that takes.", "Ask Claude. Does it find the cause that you know?", "Then take a fault that is still open."],
         need="You need one person in charge and a Claude plan for companies: 25 dollars a month per person, in December 2026. The add-on is free."),
]

# the lists as the page shows them: English, with the original lines underneath. says: what the place itself says about its list
LISTS = {
    "laser": dict(n="The laser’s list", w="Manufacturing"),
    "lift": dict(n="The list of repairs", w="Maintenance"),
    "it": dict(n="Orders to the lift", w="Office computer"),
    "vendor": dict(n="The lift’s own list", w="The vendor"),
    "found": dict(n="The vendor’s report", w="23 November"),
}
