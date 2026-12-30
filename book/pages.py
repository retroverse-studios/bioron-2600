"""The words of the book, page by page.

Each page is (id, class, html). `@id@` in the text becomes the number of that page. The sums and the charts come from
draw.py, and the asserts stop the book if a sentence no longer fits them. Where the facts come from is on the last
page but one, and in TO-CHECK.md.
"""
import datetime as dt

import model
from draw import (ANSWERS, ATARI, CARD, COLOUR, DAD, DAY, FLIESS, GEORGE, MONTH, NEAR, NELL, SHARE, SPAN, STATE, VISIT, WAVES, WHO, beaten, blank_chart, card, chart,
                  crashes, crossings, days, diary, eight, gapped, heights, high, left, lines, lineup, months, near, nice, number, score, slip, spans, squares, total, years)

D = dt.date
points = {k: score(b)[0] - score(b)[1] for k, b in WHO.items()}
order = sorted(points, key=lambda k: -points[k])
WORSE = sum(total(DAD, DAD + k * DAY) < total(DAD, NELL) for k in range(days(DAD, VISIT) + 1))
BEST = max((total(DAD, DAD + k * DAY), DAD + k * DAY) for k in range(days(DAD, VISIT) + 1))

# what the words below say
assert (number(MONTH), number(NELL), days(NELL, MONTH), left(NELL, MONTH)) == (39023, 24954, 14069, [16, 13, 11])
assert days(ATARI, D(2026, 12, 30)) == 18007 and left(ATARI, D(2026, 12, 30)) == [21, 3, 22]
assert [(d.day, d.month, i, up) for d, i, up in crossings(NELL, MONTH, SPAN)] == [(3, 11, 1, False), (8, 11, 2, False), (9, 11, 0, True), (17, 11, 1, True), (21, 11, 0, False), (24, 11, 2, True), (1, 12, 1, False), (2, 12, 0, True)]
assert f"{NELL:%A}" == f"{D(2026, 11, 3):%A}" == "Tuesday"
assert round(SHARE * 100) == 20 and .52 < NEAR < .53
assert (days(DAD, CARD), left(DAD, CARD), high(DAD, CARD)) == (9959, [0, 19, 26], [None, -90, -97]) and f"{CARD:%A}" == "Saturday"
assert high(DAD, CARD + 2 * DAY) == [52, -100, -81]
assert high(DAD, NELL) == [-94, -97, -100] and f"{NELL:%A}" == "Tuesday" and WORSE == 31 and days(DAD, VISIT) == 27180
assert BEST == (300, D(1998, 12, 7)) and f"{BEST[1]:%A}" == "Monday"
assert f"{VISIT:%A}" == "Sunday" and high(DAD, VISIT) == [-100, -97, -76]
assert [model.apart(model.gap(NELL, GEORGE, p), p) for _, p in WAVES] == [0, 4, 4]
assert order == ["E", "A", "C", "F", "B", "D"] and points == {"A": 8, "B": -2, "C": 1, "D": -15, "E": 11, "F": 0} and score(NELL) == (29, 28) and beaten(NELL) == 9845
assert 644 % 23 == 644 % 28 == 0 and 644 % 33 == 17 and model.TOGETHER == 21252 and D(2000, 1, 1) + 21252 * DAY == D(2058, 3, 9)
assert 23 * 11 - 28 * 9 == 1 and 23 + 28 == 51 and 23 * 19 + 28 * 55 == 1977 and 28 * 20 - 23 * 20 == 100 and 28 * 6 - 23 * 7 == 7
assert sum(near(NELL, MONTH + k * DAY) for k in range(35)) == 20
for who, day, want in ((D(1946, 5, 18), D(1977, 10, 18), [-27, -78, -100]), (D(1937, 12, 30), D(1964, 10, 25), [-52, -78, -81]), (D(1950, 2, 10), D(1972, 9, 4), [82, 78, -100])):
    assert high(who, day) == want           # Reggie Jackson, Jim Marshall, Mark Spitz

got = {i: [(d.day, d.month, up) for d, j, up in crossings(GEORGE, D(2026, 11, 1), 50) if i == j][:3] for i in range(3)}
assert got == {0: [(9, 11, True), (21, 11, False), (2, 12, True)], 1: [(7, 11, False), (21, 11, True), (5, 12, False)], 2: [(12, 11, False), (28, 11, True), (15, 12, False)]}, got
assert left(GEORGE, D(2026, 11, 1))[0] == 15 and f"{D(2026, 11, 21):%A}" == "Saturday"
assert sum(all(model.height(d % p, p) is None for _, p in WAVES) for d in range(model.TOGETHER)) == 8
SMALL = {"BODY": 0, "FEELINGS": 1, "MIND": 2}


def say(t):
    return f'<span class="says">{t.upper()}</span>'


def wave_page(name, about):
    i = SMALL[name]
    at = spans(WAVES[i][1])
    rows = "".join(f'<tr><th style="color:{COLOUR[i]}">{STATE[k]}<br><small>{at[k]}</small></th><td>{say(a)}{say(b)}</td></tr>' for k, (_, (a, b)) in enumerate(lines(name)))
    return f'<h2 style="color:{COLOUR[i]}">{WAVES[i][0]}: {WAVES[i][1]} days</h2><p>{about}</p><table class="machine">{rows}</table>'


def together():
    want = [("ALL UP", "All three up"), ("ALL DOWN", "All three down"), ("ONLY BODY UP", "Only body up"), ("ONLY FEELINGS UP", "Only feelings up"), ("ONLY MIND UP", "Only mind up"), ("ONLY BODY DOWN", "Only body down"),
            ("ONLY FEELINGS DOWN", "Only feelings down"), ("ONLY MIND DOWN", "Only mind down"), ("ONE CROSSES", "One crosses"), ("TWO CROSS", "Two cross"), ("THREE CROSS", "All three cross")]
    all_ = dict(lines("DAY"))
    return '<table class="machine">' + "".join(f"<tr><th>{t}</th><td>{say(all_[k][0])}</td></tr>" for k, t in want) + "</table>"


def cross_table():
    head = "".join(f'<th style="color:{COLOUR[i]}">{n}</th>' for i, (n, _) in enumerate(WAVES))
    return f'<table class="people crossing"><tr><th></th>{head}</tr>' + "".join(f"<tr><td>{'up' if k % 2 == 0 else 'down'}</td><td></td><td></td><td></td></tr>" for k in range(10)) + "</table>"


def names_table():
    who = {"A": "Dr Fliess, of the nose", "B": "George", "C": "Nell", "D": "Ada Lovelace", "E": "The Atari 2600", "F": "Nell’s dad"}
    out = '<table class="plain tally"><tr><th></th><th>Who it was</th><th>Right</th><th>Wrong</th><th>Points</th></tr>'
    for k in order:
        r, w = score(WHO[k])
        p = points[k]
        out += f'<tr{" class=me" if k == "C" else ""}><td>{k}</td><td>{who[k]}</td><td>{r}</td><td>{w}</td><td>{"−" if p < 0 else ""}{abs(p)}</td></tr>'
    return out + "</table>"


def book():
    empty = lambda n, cells: "".join("<tr>" + "<td></td>" * cells + "</tr>" for _ in range(n))
    return [
        ("cover", "cover", ""),
        ("mine", "mine", '<div><h2>This book belongs to</h2><p class="line"></p><h2>who was wound up on</h2><p class="line"></p><p>and has been ticking ever since.</p></div>'),
        ("contents", "contents", "<h2>What is in it</h2>@CONTENTS@"),
        ("start", "", """<h2>Two minutes</h2><p>The idea is that somebody wound you up on the day that you were born, like a clock with three springs. Every spring makes a wave, and the waves go up and down for the rest of your life. They never stop, they never slow down, and nothing that you do makes any difference to them.</p>
<table class="plain"><tr><th>Body</th><td>goes up and down every <b>23 days</b>. Puff, and stairs.</td></tr><tr><th>Feelings</th><td>every <b>28 days</b>. How you are with people, and with the news.</td></tr><tr><th>Mind</th><td>every <b>33 days</b>. Crosswords, and where you put your keys.</td></tr></table>
<p>If the wave is above the line you are up, and if it is below the line you are down. On a day when it <b>crosses</b> the line you are supposed to look out.</p>
<p>That is a <b>biorhythm</b>. In the 1970s millions of people had heard of it, and you could have yours done by a machine for a coin.</p>
<h3>You can do it now</h3><p>You need your birthday, a pencil, and page @years@. It is one taking away and three dividings. Then you will know what sort of day the clock says you are having, and you can tell it whether it is right.</p>
<p>That is the other half of this book. It shows you how to do it, and then it shows you how to find out if it works. Not many books about it had a second half.</p>"""),
        ("not", "", """<h2>What it will not do</h2><p>It will not tell you what sort of day you are going to have. There is no scientific evidence that anybody has these waves. People have looked, very carefully, more than a hundred times. The sums are real. The clock is not.</p>
<p>So this book is for fun, and there are things that you must not use it for.</p>
<ul><li><b>Do not</b> use it to decide if you are fit to drive, or fly, or go up a ladder. If you are tired, you are tired, whatever the wave says.</li><li><b>Do not</b> use it for your health. If something hurts, or you have been low for a long time, tell a doctor and not a chart.</li><li><b>Do not</b> use it to work out when you could have a baby, or could not. The 28 has nothing to do with that. Page @clocks@ says why.</li><li><b>Do not</b> use it on anybody who works for you.</li></ul>
<h3>What it is good for</h3><p>It is a lovely thing to draw. It is a good game with a friend. And it is a very good way to learn how to test something, because it is simple, and sure of itself, and you can do the whole test at the kitchen table.</p>
<p>A chart that you do not believe in is quite safe. It is like a hat.</p>"""),
        ("days", "", f"""<h2>How old are you today?</h2><p class="part">Part one: draw your own chart</p><p>In days. That is all the clock wants to know.</p>
<p>The table on the next page gives every year a number, and every month. For any day at all, add three things:</p>
<p class="sum">the year + the month + the day</p>
<p>In a year with a star, add <b>one more</b> if the month has a star too. That is for the 29th of February.</p>
<p>Do it for today, and do it for your birthday. Then take one from the other.</p>
<h3>Nell Archer</h3><p>Nell was born on the 26th of April 1988. She would like to know about Monday the 2nd of November 2026.</p>
<table class="plain sums"><tr><td>2026</td><td>38,717</td><td></td><td>1988 *</td><td>24,837</td></tr><tr><td>November *</td><td>304</td><td></td><td>April *</td><td>90</td></tr><tr><td>the 2nd</td><td>2</td><td></td><td>the 26th</td><td>26</td></tr><tr><td></td><td></td><td></td><td>two stars</td><td>1</td></tr><tr class="last"><td></td><td><b>39,023</b></td><td></td><td></td><td><b>24,954</b></td></tr></table>
<p>There is a star on November, but there is not one on 2026, so there is nothing to add on that side.</p>
<p>39,023 − 24,954 = <b>14,069</b>. She has had fourteen thousand and sixty-nine days, and she would like some of them back.</p>"""),
        ("years", "tables", f"""<h2>Every year, and every month</h2>{years()}{months()}<p class="fine">Add the year, the month and the day. If the year and the month both have a star, add one. If you were born before 1920, well done, and take 365 off for each year, and one more for each year that would have had a star.</p>"""),
        ("left", "", """<h2>What is left over</h2><p>Now divide your days by 23, by 28 and by 33. You are not interested in the answer. You want what is <b>left over</b>, the bit that would not go in. Your telephone will only tell you the answer, so this is a job for a pencil.</p>
<p>Here is Nell’s 14,069.</p>
<table class="plain"><tr><th>Body</th><td>23 goes into it 611 times</td><td>611 × 23 = 14,053</td><td><b>16</b> left over</td></tr><tr><th>Feelings</th><td>28 goes into it 502 times</td><td>502 × 28 = 14,056</td><td><b>13</b> left over</td></tr><tr><th>Mind</th><td>33 goes into it 426 times</td><td>426 × 33 = 14,058</td><td><b>11</b> left over</td></tr></table>
<p>So her body has been round 611 times, and it is on day 16 of the next go.</p>
<h3>If you must use a telephone</h3><p>Divide, and take away the whole number, so that you have only the part after the dot. Multiply that by 23 again. 14,069 ÷ 23 is 611.6956, and 0.6956 × 23 is as near to 16 as makes no difference.</p>
<h3>Where that is</h3><p>Look up what is left over on the next page. Nell’s body is <b>94 down</b>. Her feelings are <b>22 up</b>, on the way to the line, and they cross it tomorrow. Her mind is <b>87 up</b>.</p>
<p>So on Monday she knows exactly what needs doing, and she does not feel like doing it. "They could have sent me that on a postcard," says Nell. "It is a Monday."</p>"""),
        ("places", "tables", f"<h2>Where you are</h2><p>A hundred is as far as it goes, up or down.</p>{heights()}"),
        ("draw", "", """<h2>Draw it</h2><p>The blank chart opposite has a row for every day, and time goes down the page, the way that paper comes out of a machine.</p>
<ol><li>Write the date of the first day at the top left, and then all the others. There are 33, so you will see every wave go right round.</li><li>Take a red pencil. On the first row, put a dot where your body is today.</li><li>Go down a row, and add one to what is left over. Look it up, and put a dot. After 22 comes 0, and it begins again.</li><li>When you get to the bottom, join up the dots. Go round the corners slowly. There are no points on a wave.</li><li>Now do feelings in green, up to 27 and then 0. Do mind in blue, up to 32 and then 0.</li></ol>
<h3>If you have only one pencil</h3><p>Make the body a plain line, the feelings a line of dashes, and the mind a line of dots. That is what we have done, in case somebody prints this in grey, and because not everybody can tell red from green.</p>
<h3>A quicker way</h3><p>You do not have to do every dot. Put in the days when it crosses, and the highest, and the lowest. Those are in thick letters on page @places@, or near enough. Then you can draw the rest by eye, and nobody will ever know.</p>
<h3>Keep the numbers</h3><p>Write what was left over on the first day in a corner of the chart. If you do another one next month, you can go on from there, and you never have to do the dividing again.</p>"""),
        ("blank", "sheetpage", f"<h2>Your chart</h2>{blank_chart()}"),
        ("read", "", """<h2>How to read it</h2><p>Opposite is Nell’s, from that Monday on. Every crossing has a ring round it.</p>
<h3>Up, and down</h3><p>To the right of the line is up. Up is when you are supposed to have plenty, and to be giving it out. Down is not bad. It is when you are supposed to be filling up again, like a bath.</p>
<h3>The line</h3><p>The line is where they said that you had to be careful. It is when the wave changes from one thing to the other, and for that day you are not quite either. The old books call it a <b>critical day</b>. We say <b>crossing</b>, because nobody should be told on the telephone that they are critical.</p>
<h3>All three</h3><p>Go across a row, and see who is on which side. On the 5th of November Nell’s mind is up and the other two are down. A week later her body is up, and the other two are not.</p>
<h3>When they agree</h3><p>There are days when all three are on the same side. It is about one in ten for each side. People used to look out for the good ones.</p>
<h3>What it means</h3><p>That is up to you. A chart says that you will be low on Thursday. It does not say what Thursday is going to do about it.</p>"""),
        ("example", "sheetpage", f"<h2>Nell’s November</h2>{chart(NELL, MONTH, 33, 4.55, 116, True)}"),
        ("eight", "", f"""<h2>Eight places</h2><p>Up and down is not very much to go on. So the machine cuts each wave into eight, and it has something to say about all of them. This is any of the three.</p>{eight()}
<p>You can tell which one you are in from what is left over. The next three pages have the numbers, and what the machine says. It has two sayings for each, and it takes turns. It was built to stand in an arcade, and it has never met you.</p>"""),
        ("body", "machinepage", wave_page("BODY", "The red one. How strong you are, and how long you can keep it up.")),
        ("feelings", "machinepage", wave_page("FEELINGS", "The green one. What you are like to live with.")),
        ("mind", "machinepage", wave_page("MIND", "The blue one. How quick you are, and how much of it stays in.")),
        ("together", "machinepage", f"<h2>All three</h2><p>And then it looks at who is up and who is down, and it says something about the whole of you. This is what it says half the time. The other half, you will have to go and find out.</p>{together()}"),
        ("odd", "", f"""<h2>Four odd things</h2><p>These are true for everybody. They are only sums, and you can check them on your own chart.</p>
<h3>It is always the same day of the week</h3><p>Your feelings cross every fourteen days, and that is exactly two weeks. So they always cross on the day of the week that you were born on. Nell was born on a Tuesday, and she has never had a crossing in her feelings on any other day. If you have always been funny about Wednesdays, now you know. It is still only sums.</p>
<h3>One day in five</h3><p>Three waves cross the line twice each. Put them all together, and about one day in five has something crossing. Remember that number. It comes back in part six.</p>
<h3>When you were one and three quarters</h3><p>Two waves start again together on day 644, because 23 × 28 = 644. And the third one is crossing the line that very day, on its way down. So everybody who has ever lived had a triple crossing when they were about 21 months old. It may have been the day that you put the toast in the video machine.</p>
<h3>Your second birthday</h3><p>All three start again together on day 21,252. That is 23 × 28 × 33, and it takes 58 years and a bit more than two months. If you were born on the 1st of January 2000, it is the 9th of March 2058. You get a new clock, and the same knees.</p>"""),
        ("ahead", "", """<h2>Look ahead</h2><p class="part">Part two: look ahead</p><p>This is what people wanted it for. Nobody paid fifty cents to hear about last week.</p>
<p>First, find your crossing days.</p>
<ol><li>Take what is left over for body today. If it is less than 12, take it away from 12. If it is 12 or more, take it away from 23. That is <b>how many days it is until your body crosses</b>.</li><li>Do the same for feelings, with 14 and 28.</li><li>And for mind, with 17 and 33.</li></ol>
<p>George has 15 left over for body today. He takes 15 from 23, and gets 8, so he crosses in eight days.</p>
<h3>And after that</h3><table class="plain"><tr><th>Body</th><td>12 days up, and then 11 days down</td></tr><tr><th>Feelings</th><td>14 days up, and then 14 days down</td></tr><tr><th>Mind</th><td>17 days up, and then 16 days down</td></tr></table>
<p>Go on like that, and you can fill in a year in ten minutes. You will need the back of the calendar.</p>
<h3>On the calendar</h3><p>Put a small red, green or blue ring round each of them. Use a pencil. There will be six or seven a month, and somebody is going to ask you what they are, and you will want to be able to rub them out.</p>"""),
        ("mydays", "", f"""<h2>My crossing days</h2><p>Write in the next one, and then keep adding. Each wave takes turns to go up and to go down, so start on the right line.</p>{cross_table()}<p>This is how George’s begins, if he does it on the 1st of November 2026.</p>
<table class="plain"><tr><th>Body</th><td>9 November, up</td><td>21 November, down</td><td>2 December, up</td></tr><tr><th>Feelings</th><td>7 November, down</td><td>21 November, up</td><td>5 December, down</td></tr><tr><th>Mind</th><td>12 November, down</td><td>28 November, up</td><td>15 December, down</td></tr></table>
<p>On the 21st two of them cross on one day. The books say that he should stay in bed. He has a ticket for the football.</p>"""),
        ("good", "", """<h2>A good day for it</h2><p>Then you go looking for a day. This is how they did it.</p>
<table class="plain"><tr><th>A race, or a sofa</th><td>Body up, and not crossing.</td></tr><tr><th>A party</th><td>Feelings up. Mind does not matter.</td></tr><tr><th>An exam, or a tax form</th><td>Mind up. Feelings do not matter, and it is better if you have none.</td></tr><tr><th>Saying sorry</th><td>Feelings up, and mind down, so that you do not explain.</td></tr><tr><th>Dancing</th><td>Body and feelings up. Mind as low as you can get it.</td></tr><tr><th>Saying nothing</th><td>Everything down. It is a good day for a jigsaw.</td></tr></table>
<h3>Only if it does not matter</h3><p>Do this for a party, or a match, or the day that you are going to paint the shed. Do not do it for an operation, or a long drive, or a job. If the dentist can only see you on the 9th, then the 9th is a wonderful day.</p>
<h3>And if you have no choice</h3><p>Most days come whether you want them or not. If you have looked at the chart, and it is low, you may find that you are nervous now, and you were not before. The chart did that. It is the only thing that we know for certain a chart can do.</p>
<p>So <b>do not look</b> on the morning of anything that you care about. Look the week after. It is much more fun, and the next few pages have a way to do it properly.</p>"""),
        ("spring", "", f"""<h2>What they did with it</h2><p>In February 1978 <i>Time</i> magazine went to see who was using it. It found more than you would think.</p>
<ul class="steps"><li>A <b>taxi company</b> in Denver gave its drivers the day off when all three waves were crossing.</li><li>At an <b>oil works</b> in Texas, 900 people were sent a note when they had a bad day coming.</li><li>A <b>football service</b> would tell you who was going to win, by working out the waves of the players. It was 99 dollars for a season.</li><li>There were <b>watches</b> that did it, for 169 dollars. There was a calculator that did two people at once, to see if they were in love.</li><li>An <b>airline</b> tried it on the people who mended its aeroplanes. There is more about that on page @airline@.</li></ul>
<h3>A sum for the taxi company</h3><p>How often do all three cross on the same day? In 21,252 days it happens <b>eight times</b>. That is about once in seven years. It was not a very expensive promise.</p>
<h3>And one for you</h3><p>If you are kinder to people on the days when a chart says that they are low, that is a good thing to do, and it works. You could also do it on the other days.</p>"""),
        ("two", "", """<h2>You and somebody else</h2><p>Both of you have the same three springs. You were wound up on different days, and that is the only difference there is. So you are always the same number of days apart, and you always will be.</p>
<ol><li>Find out how many days there are between your birthdays. Page @years@ will do it.</li><li>Divide it by 23, 28 and 33, and keep what is left over.</li><li>If that is more than half, take it away from the 23, or the 28, or the 33. Then you have the short way round.</li></ol>
<table class="plain"><tr><th></th><th>In step</th><th>Close</th><th>Far</th><th>Opposite</th></tr><tr><th>Body</th><td>0</td><td>1 to 5</td><td>6 to 10</td><td>11</td></tr><tr><th>Feelings</th><td>0</td><td>1 to 7</td><td>8 to 13</td><td>14</td></tr><tr><th>Mind</th><td>0</td><td>1 to 8</td><td>9 to 15</td><td>16</td></tr></table>
<h3>Is it good to be the same?</h3><p>The old books said so. Two people who are in step are up together, and you should hear them. But then they are down together as well, and nobody makes the tea.</p>
<p>If you are opposite, one of you is always up. That sounds restful, or it sounds like a seesaw.</p>
<h3>Do not choose anybody with it</h3><p>And do not let go of anybody either. There were machines in the 1970s that would tell you if you were suited. The best thing to be said about that is that it got two people to stand next to each other and wait for something to come out of a slot.</p>"""),
        ("nellgeorge", "", f"""<h2>Nell and George</h2><p>George Ash has known Nell for a long time. He was born on the 19th of October 1985, and she came 920 days later. 920 is 40 × 23, with nothing left over.</p>
<div class="three">{gapped(NELL, GEORGE, 0, MONTH)}{gapped(NELL, GEORGE, 1, MONTH)}{gapped(NELL, GEORGE, 2, MONTH)}</div>
<p>So their bodies are <b>in step</b> for as long as they live, and one line covers the other. Their feelings are four days apart, and so are their minds.</p>
<h3>What the machine says</h3>{say("Body: you flag together. One sofa will not be enough.")}{say("Feelings: one of you will say sorry first. The other is nearly there.")}{say("Mind: one gets the joke. The other gets it on the bus home.")}
<p class="after">"Which of us is it, on the bus?" says George.</p><p>Nell looks at him.</p><p>"Oh," says George.</p>"""),
        ("envelope", "", """<h2>Seal it in an envelope</h2><p>If you look at a chart in the morning, you will have that sort of day. You will notice every stair. So here is a better game.</p>
<ol><li>Think of a day that is coming, with something in it. A match, a visit, a Tuesday.</li><li>Fill in the slip on the next page. Up, down or crossing, for all three. Then write what you say will happen, in one plain line.</li><li>Fold it, and put it in an envelope. Write the date on the front. Lick it.</li><li>Put it behind the clock and <b>forget about it</b>. This is the hard part.</li><li>When the day is over, and before you open it, write on the outside how it went. One line, and be fair.</li><li>Now open it.</li></ol>
<h3>One plain line</h3><p>"It will be an emotional time" is no good. It always is. "I will lose my temper before lunch" is much better, because you may very well be wrong.</p>
<h3>Why before you open it</h3><p>Because afterwards you will remember the day to fit the letter. You will not mean to. Everybody does it, and people who are sure that they do not do it most of all.</p>
<h3>Do more than one</h3><p>One right answer is nice, and it does not mean anything. Do ten. There is a page at the back to keep them on. It is a good thing to do with a friend, and then neither of you knows what is in either envelope.</p>"""),
        ("slips", "slips", f"<h2>Two slips to copy</h2><p>Print the page again when you want more. If you cut these out, you lose the start of the story.</p>{slip()}{slip()}"),
        ("tale1", "tale", f"""<h2>The card</h2><p class="part">Part three: a whole reading</p><p>It is a Sunday in October, and Nell’s mum and dad are moving to somewhere with fewer stairs. Dad is doing the wardrobe. That means that he is sitting on the bed, trying on hats.</p>
<p>"This can go," says Nell. It is a brown jacket with a very wide collar.</p><p>"That is a good jacket."</p><p>"When did you last wear it?"</p><p>Dad has to think about it. Nell goes through the pockets. There is a bus ticket, and a comb, and a card.</p>{card()}
<p>"Oh," says Dad. "That was the machine on the pier. It had lights on it. It was ten pence."</p><p>"And did you stay at home?"</p><p>"I was already on the pier," says Dad.</p>"""),
        ("tale2", "tale", """<h2>What it said</h2><p>Nell gets a pencil. From the 19th of May 1952 to the 25th of August 1979 is 9,959 days. It goes into 23 with nothing left over. There are 19 left over for feelings, and 26 for mind.</p>
<p>"It was right," she says. "I mean that the sums are right. Body crossing, and the other two nearly at the bottom. That is a horrible card."</p>
<p>"I was with your mother," says Dad. "I was going to ask her something. I had it all worked out. And then I thought that we could have a go on the machine first."</p>
<p>"Dad."</p>
<p>"Well, I went and read it, did I not? I stood there. She said what is the matter with you, and I showed her the card. And I said, I was going to ask you to marry me, but it says here that it is a bad day."</p>
<p>Mum has come up with the tea. "I told him that he had better ask me again on Monday, then," she says. "To be on the safe side."</p>
<p>"And did he?"</p><p>"It was a bank holiday. He came round on the bus."</p>
<p>Nell does the sum for the Monday. His body was up a bit by then. His feelings were <b>100 down</b>. They cannot go any lower than that.</p>
<p>"It was worse!" says Nell.</p>
<p>"I said yes on the Saturday," says Mum. "I just wanted him to have to come back."</p>"""),
        ("tale3", "tale", f"""<h2>The bottom of the paper</h2><p>So now Nell wants to know. If the machine had been right, what was the very worst day that he ever had? She gets her telephone out for this one. It is a lot of dividing.</p>
<p>Dad has had 27,180 days. She has it add up all three waves for every one of them, and put them in order, with the lowest at the top. Then she goes down the list, reading out the dates. He does not know any of them. There is one in 1964, and he thinks that he was at school. There is one from a year last September.</p>
<p>"What did you do?"</p><p>"I expect we went to the shops," says Dad.</p>
<p>Out of all those days there are only 31 that are worse than the next one. All three of them are down at the bottom, 94 and 97 and 100. It is a Tuesday. Nell has started to read it out before she sees what it is.</p>
<p>"The 26th of April," she says, "1988."</p>
<p>Nobody says anything for a bit.</p>
<p>"I lost the car," says Dad. "I came out of the hospital, and I could not find the car. I walked round and round. I did not mind at all. I was telling people." He has still got one of the hats on. "What did it say was the <i>best</i> one?"</p>
<p>Nell looks. "Monday the 7th of December, 1998."</p><p>They all have a think. They have no idea.</p>
<p>Nell puts the jacket back in the wardrobe.</p>"""),
        ("others", "", """<h2>Reading for other people</h2><h3>What Nell did</h3><p>She did the sums, and she showed them how she did them. She did not say that the card was rubbish, because it had been in that pocket for forty-seven years. And she asked what <i>happened</i>, which is not on any chart. That is the whole trick. The paper gives you a day, and then the other person tells you about it.</p>
<h3>Backwards is better</h3><p>Do not tell people about next week. Ask them for a day that has been, a good one or a silly one. Work it out, and see what the machine would have said. You will get a story, and it will nearly always be better than the chart.</p>
<h3>Say that it is a game</h3><p>Say it first, and not at the end. Some people will be a little bit frightened of a bad day, even if they laugh. If you see that, tear it up, and do something else.</p>
<h3>If somebody is really worried</h3><p>Put the pencil down. Ask how they are, and listen. If it is serious, help them to find a person whose job it is.</p>
<h3>Do not take money</h3><p>Not even ten pence. The machine on the pier was a machine, and it did not know any better.</p>
<h3>Ask before you do somebody’s birthday</h3><p>It is theirs. Some people do not like how old it makes them, and some would rather not be told that they are on day 27,180.</p>"""),
        ("fair", "", """<h2>Does it work on you?</h2><p class="part">Part four: keep a diary</p><p>You could just look at your chart every morning, and see if it was right. Thousands of people did. It nearly always was, and page @wrong@ will tell you why that does not count.</p>
<p>Here is a way that does. It takes 33 days, and about ten seconds of every one.</p>
<ol><li>Every evening, write down how the day was.</li><li><b>Do not look at your chart</b> until it is finished. Not once. If you know that you are meant to be low, you will be.</li><li>Then a friend makes a line-up. There are six charts in it, and one of them is yours. The others belong to other people.</li><li>See which of the six fits your diary best.</li></ol>
<p>If you really do have a clock in you, then your own chart ought to fit you better than somebody else’s. If you do not, then yours is just one of six, and it will come first about <b>one time in six</b>. That is all there is to it.</p>
<h3>Would it find the clock, if there was one?</h3><p>We tried that out with a computer. We made up 2,000 people who <i>did</i> go up and down with the waves, and whose diaries agreed with them three times out of four. Their own chart came first in the line-up about 97 times in a hundred.</p>
<p>So this is a proper test. If the waves are there, and they are big enough to be any use to you, you will see them.</p>"""),
        ("ask", "", """<h2>Three questions</h2><p>Ask yourself these every evening, at about the same time. Tie it to something. When you brush your teeth is good.</p>
<table class="plain ask"><tr><th style="color:#c42c28">Body</th><td>Did I have more go in me than usual, or less?</td></tr><tr><th style="color:#1d8439">Feelings</th><td>Was I in a better mood than usual, or a worse one?</td></tr><tr><th style="color:#2262c4">Mind</th><td>Was I sharper than usual, or slower?</td></tr></table>
<p>Put a <b>+</b> for more, and a <b>−</b> for less. If it was just an ordinary day, <b>leave it empty</b>. An empty box is an answer. Most people have a lot of them.</p>
<h3>Than usual</h3><p>Usual for <i>you</i>. You are not being compared with anybody else, least of all with somebody who runs.</p>
<h3>The first thought</h3><p>Take the first thing that comes into your head. If you have to argue about it, it was ordinary.</p>
<h3>There was a reason</h3><p>You will want to say that it does not count, because you had a cold, or because of what they said in the meeting. It counts. Do not explain, and do not leave days out. The clock never said that it would stop for a cold.</p>
<h3>If you forget</h3><p>Leave that day empty, and go on. Do not fill it in on the weekend from memory. If you miss more than a week altogether, begin again. Nobody is watching.</p>
<p>The next page is the diary. Start tonight. Page @lineup@ is for your friend, so leave it alone.</p>"""),
        ("diary", "sheetpage", f"<h2>My 33 days</h2>{diary()}"),
        ("lineup", "sheetpage", f"<h2>The line-up</h2>{lineup()}"),
        ("friend", "", """<h2>For the friend</h2><p>You have been given this book because the diary is full, and because you are fair. You are going to fill in the line-up. Do not let them watch.</p>
<ol><li><b>Get five other birthdays.</b> Take any that you like, as long as it is not because you know how they will come out. Footballers will do, or cousins. With the owner of the diary, that makes six.</li><li><b>Mix them up.</b> Write them on bits of paper, and pull them out of a hat. The first is A, and so on to F. Write down who is who, and hide it.</li><li><b>Do the sums</b> for each of them, for the first day in the diary. Pages @days@ and @left@ show you how. That is three numbers each.</li><li><b>Fill in the columns.</b> There are three for everybody, B, F and M. The first row is the first day. Count down from the number that was left over, one for each row, and go back to 0 when you run out. Shade it if the wave is up. Draw a line if it crosses. Leave it white if it is down.</li></ol>
<table class="plain"><tr><th></th><th>Draw a line on</th><th>Shade</th><th>Leave white</th><th>Then back to 0 after</th></tr><tr><th>Body</th><td>0 and 12</td><td>1 to 11</td><td>13 to 22</td><td>22</td></tr><tr><th>Feelings</th><td>0 and 14</td><td>1 to 13</td><td>15 to 27</td><td>27</td></tr><tr><th>Mind</th><td>0 and 17</td><td>1 to 16</td><td>18 to 32</td><td>32</td></tr></table>
<p>It goes quite fast, as it comes in long stripes. It will take you an evening. They owe you a cake.</p>"""),
        ("count", "", f"""<h2>Count it up</h2><p>Open the book flat, with the diary on the left and the line-up on the right. The rows go straight across from one to the other. Do one person at a time.</p>
<table class="plain two"><tr><th>It is right if</th><th>It is wrong if</th></tr><tr><td>you put + and it is shaded</td><td>you put + and it is white</td></tr><tr><td>you put − and it is white</td><td>you put − and it is shaded</td></tr></table>
<p>If your box is empty, or there is a line, it does not count for anything. Take the wrong ones away from the right ones, and that is how many points they get. It may well be less than nothing.</p>
<table class="people score"><tr><th></th><th>Right</th><th>Wrong</th><th>Points</th><th>And it was</th></tr>{"".join(f"<tr><td>{c}</td><td></td><td></td><td></td><td></td></tr>" for c in "ABCDEF")}</table>
<p>Do all six before anybody says who is who. Then look.</p>
<h3>If yours did not come first</h3><p>Then somebody else’s birthday knows more about your month than your own one does. Find out who it was. You could send them a card.</p>
<h3>If it did</h3><p>Well! That happens to one person in six by luck. So do it again, with a new diary, and new people in the line-up. There is another set at the back. Two in a row is one in 36, and three is one in 216. If you get to three, please write to us. We mean it.</p>"""),
        ("nella", "sheetpage", f"<h2>Nell’s 33 days</h2>{diary(True)}"),
        ("nellb", "sheetpage", f"<h2>Nell’s line-up</h2>{lineup(True)}"),
        ("found", "", f"""<h2>Who was it?</h2><p>Nell kept hers from the 2nd of November. George did the line-up, with a ruler, because he is an engineer. She counted, and then he got out the bit of paper.</p>{names_table()}
<p>So the best fit for Nell’s November is a <b>games console</b>. George had only put it in because he ran out of cousins. Next is a nose doctor from Berlin, who died in 1928.</p>
<p>Nell is third. Out of 57 answers that counted, her own chart got 29 right and 28 wrong. A penny would do that.</p>
<h3>Against everybody</h3><p>The clock has only 21,252 different birthdays, and then it begins again. The big machine on page @machine@ tries every one of them. 9,845 of them fit Nell better than her own does.</p>
<p>"So there are thousands of people," says Nell, "who are more like me than I am."</p>
<h3>Nell is made up</h3><p>So is her diary. We made it with a sum that has some luck in it, and we made a lot of them, and kept this one because we liked who won. That is just the sort of thing that you have to watch out for. Do your own.</p>"""),
        ("machine", "", """<h2>Or let the machine do it</h2><p>There is a big BIORON on the web, and it keeps the diary for you. You tell it how the day was, and it does not show you your chart until the end. When you have done 33 days, or 66, it tries your diary against all 21,252 birthdays, and tells you where your own one came.</p>
<p>It is at <a href="https://bioron.retroverse.studio/">bioron.retroverse.studio</a>. The diary stays on your own machine. Nobody else gets it, and that includes us.</p>
<h3>How to read the answer</h3><p>If there is nothing in it, your birthday could land anywhere on the list. In the top half would be no surprise, and neither would the bottom. To be worth talking about, it should be in the <b>top one in a hundred</b>. That is number 212 or better. And then you should do it again.</p>
<h3>A longer one</h3><p>66 days is a better test than 33. If the waves are small, it takes longer to see them. But a real 33 days is better than a 66 that you gave up on, so do the short one first.</p>
<h3>And the small one</h3><p>There is a cartridge as well, for the Atari 2600, a games console from 1977. It draws the chart coming down the screen, just as it would have come out of the slot, and it says all those things on pages @body@ to @together@. It does not keep a diary. It has 128 bytes of memory, and it is using them.</p>
<p>You can play it on a web page, for nothing, at <a href="https://bioron-2600.retroverse.studio/">bioron-2600.retroverse.studio</a>.</p>"""),
        ("nose", "", """<h2>The nose doctor</h2><p class="part">Part five: where it came from</p><p>Wilhelm Fliess was a nose and throat doctor in Berlin. He was born in 1858, and one of his closest friends was Sigmund Freud.</p>
<p>He had an idea about the nose. He thought that it was joined up in some way with the rest of you, and most of all with the parts that you would not expect. In 1897 he wrote a book about that, and in the book there were two numbers, <b>23</b> and <b>28</b>.</p>
<p>28 was for women, he said, and 23 was for men, and everybody had both. He found them in illnesses, and in births, and in deaths. He went on finding them for the rest of his life. In 1906 he wrote another book, and it was much thicker.</p>
<h3>His friend</h3><p>Freud took it seriously, for a time. He even thought that he would die when he was 51, because 23 + 28 = 51.</p>
<p>He lived to be 83.</p>
<h3>There is no 33 yet</h3><p>And there were no waves. Fliess had days, and he counted them, and he did not draw anything going up and down. That came later. It is a pity, as we think he would have enjoyed it.</p>"""),
        ("quarrel", "", """<h2>A quarrel, and a third wave</h2><p>In 1904 a psychologist in Vienna called Hermann Swoboda wrote a book, and it had 23 and 28 in it. Fliess was very angry. He said that it was his idea, and that he had told it to Freud, and Freud had let it out.</p>
<p>It went to court. Swoboda sued, and he lost. Fliess and Freud were not friends any more. People still cannot agree about who was right.</p>
<h3>Then somebody noticed some students</h3><p>The third wave is the mind, with 33 days. The story is that an engineering teacher called Alfred Teltscher, in Innsbruck, looked at his students’ marks in the 1920s, and saw that they went up and down.</p>
<p>That is the story. We have looked, and other people have looked harder, and nobody seems to have found anything that he wrote down. One writer even gives him another first name. A third of the machine is standing on him.</p>
<h3>What they all had in common</h3><p>They all began with a number, and then they went to look for it. If you go through a big enough pile of days with a 23 in your hand, you will find 23s. You would find them with a 24, too, but they did not have one of those.</p>
<p>The other way is to write down what you expect, and seal it in an envelope, and <i>then</i> look. They did not do that. You have an envelope. You are ahead of them already.</p>"""),
        ("any", "", """<h2>Any number you like</h2><p>This is the best thing in the whole story, and it is only sums. Fliess had found out that he could explain nearly any number of days with his 23 and his 28. If it was not one or the other, he added them up, or took one away from the other, until it was.</p>
<p>It looked like magic. In 1966 Martin Gardner wrote about it in <i>Scientific American</i>, and he showed what was going on.</p>
<p class="sum">11 × 23 − 9 × 28 = 1</p>
<p>That is 253 − 252. So you can make <b>one</b>. And if you can make one, you can make anything. Do it seven times, and you have seven. You can do it with your age, or your door number.</p>
<table class="plain"><tr><th>7</th><td>6 × 28 − 7 × 23</td><td>days in a week</td></tr><tr><th>51</th><td>1 × 23 + 1 × 28</td><td>poor Freud</td></tr><tr><th>100</th><td>20 × 28 − 20 × 23</td><td>a century at cricket</td></tr><tr><th>1977</th><td>19 × 23 + 55 × 28</td><td>the year that the Atari 2600 came out</td></tr></table>
<h3>It is not a special pair</h3><p>You can do it with any two numbers, if there is nothing bigger than one that divides into both of them. 23 and 28 are all right. So are 5 and 7, and so are 2 and 3.</p>
<h3>Try it</h3><p>Ask somebody for a number. Say "Ah!" and look worried. Then show them how it comes out of a 5 and a 7. A rule that can explain every number has not told you anything about any of them.</p>"""),
        ("craze", "", """<h2>The craze</h2><p>Fliess and Swoboda wrote in German. Then in 1964 George Thommen, who came from Switzerland, wrote a book about it in English. It was printed again in the 1970s, and that time it sold and sold. In 1975 there was another, by Bernard Gittelson.</p>
<p>By 1978, <i>Time</i> said, there were more than a million Americans who believed in it. A computer in a shopping mall would do your chart for <b>50 cents</b>.</p>
<h3>Why then?</h3><p>We think that it was the computer. Most people had never touched one. It lived in a room of its own, and it did the wages. And here was one in a shop, with lights on it, and it knew about <i>you</i>.</p>
<p>And it is such an easy sum. It fits in a pocket calculator, and people put it on home computers as soon as there were any. When Apple printed a manual in January 1978, there was a biorhythm program in it.</p>
<h3>And it was scientific</h3><p>It had <i>bio</i> in it, and <i>rhythm</i>. There were no stars, no crystal ball and no lady with a scarf. It was a number with a wave coming out of it, and people who would never have gone near a fortune teller went and queued up for one.</p>
<p>It was a fortune teller. It had been to college, that is all.</p>"""),
        ("slot", "", """<h2>The machines</h2><p>You could get your waves in all sorts of ways.</p>
<ul class="steps"><li><b>On a calculator.</b> Casio sold one called the Biolator in 1975. An American one called Kosmos sold ten thousand a month, or so the makers told <i>Time</i>.</li><li><b>In an arcade.</b> BioRhythm III came from California. It took a quarter. You put in your birthday, and it drew your chart, and printed it on a card, and cut the card off.</li><li><b>On your desk.</b> There was a computer that did nothing else, and it was 3,000 dollars.</li><li><b>At home.</b> There was a tape for the TRS-80, a cartridge for the Bally Astrocade, and a program for Atari’s home computers.</li></ul>
<h3>But not on the 2600</h3><p>We looked, and we could not find one for the Atari 2600. That does not mean that there never was one. But there is now, and it is about fifty years late.</p>
<h3>What was clever about it</h3><p>Think about it from the machine’s side. It needs one thing from you, and you are sure to know it. The answer is different every day, so you may come back tomorrow. And it can never be caught out, because all that it ever says is that you are <i>up</i>.</p>
<p>It is one of the best coin machines that anybody ever thought of. It sold people their own birthdays.</p>"""),
        ("famous", "", """<h2>Heads I win</h2><p>The people who sold it liked famous people. Take somebody who did something amazing, or who did something dreadful, and work out the chart. If it fits, put it in the book.</p>
<h3>The swimmer</h3><p>In 1972 Mark Spitz won seven gold medals at the Olympics. When he had finished, his body was 82 up and his feelings were 78 up. There you are! His mind was 100 down, and that is as low as it goes, but it was not a spelling test.</p>
<h3>The wrong way</h3><p>In 1964 Jim Marshall picked up the ball in a game of American football, and ran 66 yards with it, all the way to the end. It was the wrong end. All three of his waves were down. There you are again!</p>
<h3>And then there is this one</h3><p>On the 18th of October 1977 Reggie Jackson hit three home runs in one game of the World Series, off three pitches, one after the other. Hardly anybody has ever had a better night. His body was 27 down. His feelings were 78 down. His mind was <b>100 down</b>.</p>
<p>You might think that somebody would have said oh dear. But one of them looked at it again, and explained that Jackson was not low. He was <i>charged</i>.</p>
<h3>So it cannot lose</h3><p>If you are up, and you win, that is the wave. If you are down, and you win, that is the wave as well. It is a very good trick, and you should watch out for it, because you will meet it in places that have nothing to do with birthdays.</p>"""),
        ("airline", "", """<h2>The airline, and the bus company</h2><h3>An airline had a go</h3><p>United Airlines tried it for about a year on the people who looked after its aeroplanes at a base in San Francisco. Then it stopped. <i>Time</i> does not say why. You would think that if it had worked, they might have kept it.</p>
<h3>A bus company in Japan</h3><p>This is the one that was in every book. There was a bus company in Japan, and it told its drivers when they had a bad day coming, and it had half as many accidents. Sometimes it was a railway.</p>
<p>In 1979 a psychologist called Terence Hines wrote about people who had gone to look for all this. The Japanese embassy had not heard of any company that did it. Neither had the trade centre, and neither had the chamber of commerce.</p>
<h3>Seven thousand accidents in Canada</h3><p>There was supposed to be a big report by the Canadian Armed Forces, on 7,000 accidents. Somebody wrote and asked them for it. A colonel went and searched, and he wrote back to say that he could not find any such thing.</p>
<h3>But it was in a book</h3><p>It was in a lot of books. They had got it out of each other. When you hear the same story in five places, find out how many places it <i>started</i> in.</p>
<p>And if a firm tells its drivers to be careful today, some of them may well be careful. It would work on any day that you picked. You could do it with a dartboard.</p>"""),
        ("sixty", "", f"""<h2>Sixty in a hundred</h2><p class="part">Part six: how it was tested</p><p>Most accidents, they said, happen on crossing days. It was sixty in a hundred. It sounds terrible, and some of those numbers were real. This is how you get them.</p>
<p>About one day in five has a crossing. But when does a day begin? Perhaps you were born at night. So, to be fair, let us say that it counts if it was on the day itself, or the one before, or the one after. That does sound fair.</p>
<p>Here is Nell’s November again, and the first week of December. The dark days have a crossing. The pale ones are next to one.</p>{squares(NELL, MONTH)}
<p>There are 35 days, and <b>20 of them are coloured in</b>. If Nell falls off her bicycle, it will most likely be on one of those. It would be if a cat had picked the day.</p>
<p>It comes to more than half of all the days there are, for everybody. So if you hear that half of all accidents happen on the bad days, ask how many bad days there are.</p>
<p>That works for a lot of other things as well. It is the most useful sentence in this book, and you do not need a birthday for it.</p>"""),
        ("crashes", "", f"""<h2>Two hundred and five crashes</h2><p>So somebody did it properly. John Shaffer and some others at Johns Hopkins, a university in Maryland, took 205 car crashes where they knew that it was the driver’s fault. They had the drivers’ birthdays, and the days of the crashes. They worked out the waves for all of them.</p>
<p>If there is nothing in it, about 20 in a hundred should have been on a crossing day, because that is how many crossing days there are.</p>{crashes()}
<p>It was 20 in a hundred.</p>
<h3>And with aeroplanes</h3><p>Other people took thousands of accidents. There were more than 13,000 at work in British Columbia, and there were naval aircraft, and a coal mine. By 1979 it had come to more than 25,000 accidents altogether, and in all of that there was no sign of a wave.</p>
<h3>It is not a sad answer</h3><p>You might think that it was a lot of work to find nothing. But look at what they found. You are just as safe on a crossing day as on any other. They found that out for you, with 25,000 accidents. You can clean the gutters on the 9th.</p>"""),
        ("studies", "", """<h2>They tried everything</h2><p>It was not only crashes. All of these were tested, and all of them were just as you would expect if there were no waves.</p>
<ul class="steps"><li><b>Baseball.</b> A hundred games in which nobody on the other side got a hit. The pitchers were not up.</li><li><b>Records.</b> More than a thousand of them, in sport. They were set on any old day.</li><li><b>Bowling.</b> A university took its own staff and students, and it cannot have been a hard thing to get them to do.</li><li><b>Mood.</b> Five different lots of people wrote down how they felt every day. Nobody found the 28.</li><li><b>Exams.</b> The marks took no notice.</li><li><b>Presidents.</b> 35 presidents of the United States had died. Ten were on a crossing day, and by luck it would be about seven. That is not enough to be worth a mention, and so we have mentioned it.</li></ul>
<h3>134 of them</h3><p>In 1998 Terence Hines went back and read every study that he could find. There were <b>134</b>. In about three dozen, somebody said that it had worked. He went through those one by one, and found mistakes in how they had been done, or how they had been counted. When the sums were done properly, there was nothing left.</p>
<h3>If you test enough things</h3><p>If you do twenty tests on nothing at all, one of them will probably look like something. That is not cheating. It is luck, and it is why you do the good one again.</p>"""),
        ("wrong", "", """<h2>The wrong chart</h2><p>James Randi was a magician who spent a lot of his time catching people out. He had a radio programme, and he had a famous biorhythm expert make some charts. One of the listeners was going to keep a diary for two months, and see how good hers was.</p>
<p>At the end of it she was amazed. It was right, she said, at least nine times out of ten.</p>
<p>Randi told her that there had been a mistake. He was very sorry, but he had sent her <i>his</i>. She said that she would check her diary against the proper one, and he sent her that.</p>
<p>This one was <b>even better</b>.</p>
<p>It was his secretary’s.</p>
<h3>She was not silly</h3><p>Everybody would do it, and you would, and we would. If you have a chart, and it says <i>low</i>, you look through your day for something low. There is always something. There was the business with the milk. And if it says <i>high</i>, there was that nice man at the bus stop.</p>
<p>A day has got everything in it. Whatever the chart says, you will find it.</p>
<h3>So that is why</h3><p>That is why you must not look before you have finished the diary. And it is why there are six charts in the line-up, and why you do not know which is yours. All those fiddly rules on page @fair@ are there because of her, and because of all of us.</p>"""),
        ("why", "", """<h2>Why it feels true</h2><p>You will do a chart for a friend, and it will be right. This is what is going on.</p>
<h3>It gets three goes</h3><p>With three waves, one of them will nearly always fit. If you are cross, and your body is up, and your mind is up, then look, there are your feelings.</p>
<h3>Down can mean anything</h3><p>Low feelings could be sad, or cross, or quiet, or tired of people. A word that is as wide as a barn door is easy to hit.</p>
<h3>You remember the good ones</h3><p>If it says that you will drop something, and you drop something, you will tell people about it for years. On all the other days you just did not drop anything, and that is not a story. Nell’s dad kept the card. He did not keep one that said Tuesday would be all right.</p>
<h3>You go and do it</h3><p>If you think that you have no energy, you will take the lift.</p>
<h3>You really do go up and down</h3><p>This is the big one. Good days and bad days come in runs, for everybody. That part is true, and anybody can see it. So when somebody says that you go up and down, you say yes, that is exactly what I am like!</p>
<p>The only thing that is wrong with it is the clock.</p>"""),
        ("clocks", "", """<h2>The clocks that you do have</h2><p>You do have a clock in you, and it has nothing to do with your birthday.</p>
<h3>The day</h3><p>Nearly every part of you knows what time it is. It is why you wake up before the alarm, and why you feel so strange after a long flight. In 2017 three people got the Nobel Prize for finding out how it works. They did it with fruit flies. There is a gene that makes something all night, and it wears away in the day, and that goes round and round.</p>
<p>And it is put right every day, by the light. That is what makes it useful. A clock that was wound up when you were born, and never looked out of the window since, would be no good to a fly.</p>
<h3>The month</h3><p>Many women have a cycle of about a month. But it is not 28 days, like a train. When more than 600,000 of them were counted, in 2019, the middle was about 29, and only about 13 in a hundred were exactly 28. It changes from one month to the next. So no sum from a birthday can tell you where you are in it, and please do not use one.</p>
<h3>Your moods</h3><p>In the 1930s Rexford Hersey asked some workmen how they felt, over and over, for a long time. They <i>did</i> go up and down. It took about five weeks on average, but for one it was three weeks, and for another it was nine, and it kept on changing.</p>
<p>So that is what you are really like. You have your own weather, and nobody has a table for it.</p>"""),
        ("games", "", """<h2>Games</h2><h3>Guess the day</h3><p>For two or more. Everybody writes down three days out of their life, a good one and a bad one and a dull one, with the dates. Swap. Work out the charts, and say which is which. You have one chance in six. Then hear the stories.</p>
<h3>Any number</h3><p>For two. One of you says a number under a hundred. The other has to make it out of 5s and 7s, by adding and taking away. Then change over. It always comes out, so go for the fewest.</p>
<h3>The commentator</h3><p>For three or more, with a match on the television. Find the birthdays of two of the players. One of you has to explain everything that they do by their waves, out loud, for ten minutes. If they are down, and they score, you say that they are <i>charged</i>.</p>
<h3>The worst fortune</h3><p>For two or more. Take turns to be the machine. You have to tell the other one that they are 100 down, in a way that makes them happy.</p>
<h3>Six envelopes</h3><p>For six people. Everybody writes their own birthday on a slip, and what their chart says for last Saturday, but <i>not</i> their name. Shuffle them. Everybody takes one and reads it out, and then you all say who had that sort of Saturday. It is hardly ever who it says.</p>"""),
        ("words", "", """<h2>Long words</h2><dl class="words"><dt>Biorhythm</dt><dd>From Greek words for <i>life</i> and for something that <i>flows</i>. It is also a proper word in biology, for things like the clock on page @clocks@.</dd>
<dt>Body, feelings, mind</dt><dd>Our names. The books say physical, emotional and intellectual.</dd>
<dt>Chance</dt><dd>What you would get if there were nothing in it. Always find out what this is <i>first</i>.</dd>
<dt>Critical day</dt><dd>What the books call a crossing.</dd>
<dt>Crossing</dt><dd>A day when a wave goes over the line. We count the day that it starts, and the day that it has got halfway by.</dd>
<dt>Cycle</dt><dd>Once round, and back to where you started.</dd>
<dt>Left over</dt><dd>What remains when you have divided. People who do sums for a living say <i>remainder</i>, or <i>modulo</i>.</dd>
<dt>Line-up</dt><dd>Six charts, and one of them is yours. The police do it with people.</dd>
<dt>Pseudoscience</dt><dd>Something that has got the white coat on, but has not done the work.</dd>
<dt>Sine wave</dt><dd>The shape of the line. It is the same shape that a swing makes, if you draw it against the time.</dd>
<dt>Bioron</dt><dd>It is what we called the machine. It is not Greek for anything.</dd></dl>"""),
        ("again", "sheetpage", f"<h2>Another chart</h2>{blank_chart()}"),
        ("diary2", "sheetpage", f"<h2>Another 33 days</h2>{diary()}"),
        ("lineup2", "sheetpage", f"<h2>Another line-up</h2>{lineup()}"),
        ("slips2", "slips", f"<h2>Two more slips</h2><p>You can cut these out. There is only a table on the back.</p>{slip()}{slip()}"),
        ("record", "", f"""<h2>My envelopes</h2><p>Write down how it went before you open it. Then tick it if it was right, and be fair.</p><table class="people envelopes"><tr><th>The day</th><th>How it went</th><th>What the envelope said</th><th>Right?</th></tr>{empty(15, 4)}</table>"""),
        ("about", "", """<h2>About this book</h2>
<p>BIORON is made by RetroVerse Studios with the help of generative AI models, under the direction of Michael Borck. The models wrote the words of this book, and the program that lays out its pages, does its sums and draws its charts. An image model painted the machine on the cover. Michael asked for a beginner’s book, and asked if it should show people how to look for the days that are coming, and how to keep a diary and check. Parts two and four are the answer. The full account is at <a href="https://bioron-2600.retroverse.studio/ai-use.html">bioron-2600.retroverse.studio/ai-use.html</a>.</p>
<p>Mistakes may remain. If you find one, please <a href="https://github.com/retroverse-studios/bioron-2600/issues">open an issue or send a pull request</a>.</p>
<h3>Who is in it</h3><p>Nell, George, and Nell’s mum and dad are made up. So are the card, and the machine on the pier. The sums in the story are real, and you can check every one of them with page @years@. The people with surnames in parts five and six are real.</p>
<h3>The others</h3><p>BIORON is one of <a href="https://fortune.retroverse.studio/">the Fortune Machines</a>. There are big ones for the web and small ones for the Atari 2600, and some of them have a book like this. George and Nell are in the ones about <a href="https://numeron.retroverse.studio/numeron-book.pdf">numbers</a>, <a href="https://astron.retroverse.studio/astron-book.pdf">stars</a> and <a href="https://sablon-2600.retroverse.studio/sablon-book.pdf">sand</a> as well.</p>
<h3>You may copy it</h3><p>This book is under <a href="https://creativecommons.org/licenses/by-nc-sa/4.0/">CC BY-NC-SA 4.0</a>. You may print it, share it and change it, if you say where it came from, share it the same way and do not sell it. The pages are A5, so two fit on a sheet of A4.</p>
<p>It is all for fun.</p>"""),
        ("sources", "", """<h2>Where it came from</h2>
<p class="fine"><b>Fliess, Swoboda and Freud.</b> Fliess’s book of 1897, at the Wellcome Collection. Encyclopedia.com on Fliess and on Swoboda. Wikipedia on Fliess. <i>Time</i>, 27 February 1978, on Freud and 51.</p>
<p class="fine"><b>Teltscher.</b> A thesis of 1981 at Emporia State University, which looked for him.</p>
<p class="fine"><b>Any number.</b> Martin Gardner’s column in <i>Scientific American</i>, July 1966. We have not read it, only what others say about it. The sums are easy to check, and we did.</p>
<p class="fine"><b>The craze.</b> <i>Behavior: Those Biorhythms and Blues</i>, in <i>Time</i>, 27 February 1978. That is where the taxis, the oil works, the football, the watches, the airline and the prices are from. <i>EE Times Japan</i> on the Casio Biolator. The manual of BioRhythm III. Apple’s manual of January 1978.</p>
<p class="fine"><b>The famous people.</b> The <i>Skeptic’s Dictionary</i>, <i>Time</i>, the Society for American Baseball Research, and the National Football League. We worked out the charts again ourselves.</p>
<p class="fine"><b>The tests.</b> Terence Hines, <i>Biorhythm Theory: A Critical Review</i>, in the <i>Skeptical Inquirer</i>, summer 1979. That one we have read, and most of part six comes from it. The 134 studies are in his longer one, in <i>Psychological Reports</i> 83, 1998. We have not read that, and what we say about it is from Wikipedia and the <i>Skeptic’s Dictionary</i>. The crashes are in Hines and in <i>Time</i>.</p>
<p class="fine"><b>The wrong chart.</b> The <i>Skeptic’s Dictionary</i>, on biorhythms.</p>
<p class="fine"><b>The real clocks.</b> The Nobel Assembly’s announcement for 2017. J. R. Bull and others, in <i>npj Digital Medicine</i>, 2019, on 612,613 cycles, and University College London about it. Hersey’s workmen are in Hines, 1979.</p>
<p class="fine"><b>Ours.</b> The line-up, the envelope, what the gaps between two people mean, and everything that the machine says. What we could not find a good source for is on a list at <a href="https://bioron-2600.retroverse.studio/to-check.html">bioron-2600.retroverse.studio/to-check.html</a>.</p>"""),
        ("back", "back", ""),
    ]


CONTENTS = [("start", "Two minutes"), ("days", "Part one: draw your own chart"), ("body", "What the machine says"), ("ahead", "Part two: look ahead"), ("two", "You and somebody else"), ("envelope", "Seal it in an envelope"),
            ("tale1", "Part three: a whole reading"), ("fair", "Part four: keep a diary"), ("found", "How Nell got on"), ("nose", "Part five: where it came from"), ("sixty", "Part six: how it was tested"), ("why", "Why it feels true"),
            ("games", "Games"), ("words", "Long words"), ("again", "More pages to fill in"), ("sources", "Where it came from")]
