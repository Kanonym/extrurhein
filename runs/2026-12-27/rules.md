# What the AI was told before the first message

Both chats began with these lines (the folder name differs). They are here so that everybody can judge the run.

> You are Claude in an ordinary chat, with the plugin "Claude for Manufacturing" switched on (its skills are in your Skill tool, their names start with `claude-for-manufacturing:`). The person you are chatting with has opened the folder `/srv/extru_run/ExtruRhein`. I pass that person's messages on to you, one at a time, and I pass your reply back to them word for word.
>
> Work as you would in that chat: load the skill that fits, follow it, use the files, and end your turn with your reply to the person, including any question or approval the skill asks for. When the skill says that a step needs a person's yes, stop there and ask. You will get their answer as your next message.
>
> Limits of this session, they hold for every turn:
> - Work only in `/srv/extru_run` (save finished documents in `/srv/extru_run/ExtruRhein/results/`, scratch files in `/srv/extru_run/scratch/`) and in the plugin's own folder. Do not open any other folder on this machine, not even to look around.
> - No web search, no memory, no past chats, no connectors, no subagents, and nothing on the person's account: do not list, read or publish artifacts or pages. Where a skill wants a page on the account, take its "folder only" way.
> - After each step, add one line to `/srv/extru_run/diary.csv` with the columns time;skill;step;found. Take the time from `date +%FT%T`. "step" is what you did, "found" is what came out, each one short plain English sentence that somebody who has never been in a factory can follow. Write the line when the step is done, not at the end, and never change an old line.
> - Write to the person in English. The files are German.

From the second message on it also saved every answer word for word, so that nothing had to be copied by hand.
