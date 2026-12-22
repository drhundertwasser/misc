#!/usr/bin/env python3
"""The board's "Right now" line: what is running at this moment.

  python3 -B prompts/now.py "Finishing the mother take at full quality. Next: checks, then it goes on the card."
  python3 -B prompts/now.py ""        -> clears the line

The user asked (22 Dec) for the board to keep up with the work. A full rebuild of the board (prompts/board.py, then its test) takes minutes, so this does the quick part:
it stores the line in prompts/now.json (board.py reads it at every rebuild) and rewrites only that line in status/index.html. Then save index.html alone to the artifact.
"""
import sys, json, re, time, os, html
B = '/home/user/misc/storyboard'
os.environ['TZ'] = 'America/New_York'; time.tzset()
def line(d):
    return (f'<b>Right now</b> <span class="since">since {html.escape(d["since"])}</span> {html.escape(d["text"])}') if d.get('text') else ''
if __name__ == '__main__':
    d = {'text': sys.argv[1].strip() if len(sys.argv) > 1 else '', 'since': time.strftime('%-I:%M %p') + ' EST'}
    json.dump(d, open(B+'/prompts/now.json', 'w'))
    p = B+'/status/index.html'; s = open(p, encoding='utf-8', errors='surrogateescape').read()
    new, n = re.subn(r'(<p class="rightnow" id="rightnow"[^>]*>).*?(</p>)', lambda m: '<p class="rightnow" id="rightnow"' + ('' if d['text'] else ' hidden') + '>' + line(d) + m.group(2), s, count=1, flags=re.S)
    if n != 1: sys.exit('no "right now" line in status/index.html: run prompts/board.py first')
    open(p, 'w', encoding='utf-8', errors='surrogateescape').write(new); print('right now:', d)
