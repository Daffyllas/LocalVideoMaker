"""Local, deterministic visual stories. No network, generated images or inference.

The compiler snapshots state into each beat, so scrubbing and out-of-order
previews produce the same result as export. Animation endpoints persist.
"""
import action_story as _actions
import copy
import math
import re
from PIL import Image, ImageDraw

LAYOUTS = ('compare', 'process', 'cause', 'timeline', 'route', 'cycle', 'cutaway', 'board')
SYMBOLS = ('box', 'circle', 'bar', 'water', 'plane', 'seat', 'tree', 'boat',
           'aircraft', 'belt', 'phone', 'eye', 'brain', 'cell', 'food', 'clock', 'photo', 'text') + _actions.SYMBOLS
COLOURS = {'teal': '#149caa', 'orange': '#ed9235', 'red': '#de4964',
           'blue': '#3683d8', 'purple': '#8956c7', 'green': '#26996b',
           'yellow': '#efba35', 'ink': '#24334b', 'white': '#ffffff'}
FIELDS = {'x': (0, 100), 'y': (0, 100), 'size': (2, 40), 'opacity': (0, 1),
          'value': (0, 100), 'rotation': (-360, 360), 'reveal': (0, 1)}
COMMANDS = ('visual', 'item', 'connect', 'animate', 'state', 'place', 'attach', 'perform', 'action')


def extract(text, error):
    """Remove our directives while preserving original source line numbers."""
    lines = text.splitlines()
    events = []
    for i, line in enumerate(lines):
        m = re.match(r'^\s*\[(visual|item|connect|animate|state|place|attach|perform|action)(?:\s+([^\]]*))?\]\s*(.*)$', line, re.I)
        if m:
            events.append((i + 1, m[1].lower(), (m[2] or '').strip(), m[3].strip()))
            lines[i] = ''
    return '\n'.join(lines), events


def compile_beats(beats, events, error, cast, icons=(), poses=(), moods=()):
    state = None
    pending = []
    actions = []
    index = 0

    def fail(line, message):
        raise error(f'line {line}: {message}')

    def number(value, bounds, line):
        try:
            n = float(value)
        except ValueError:
            fail(line, f'expected a number, got {value!r}')
        if not math.isfinite(n) or not bounds[0] <= n <= bounds[1]:
            fail(line, f'{value!r} must be between {bounds[0]} and {bounds[1]}')
        return n

    def symbol(value, line):
        if value.startswith('actor:'):
            if value[6:] not in cast:
                fail(line, 'actor must name a CAST character')
        elif value not in SYMBOLS and value not in icons:
            fail(line, f'unknown visual symbol {value!r}. Use {", ".join(SYMBOLS)} or an existing icon.')
        return value

    for beat in beats:
        while index < len(events) and events[index][0] < beat.get('_line', 0):
            ln, cmd, arg, rest = events[index]
            index += 1
            parts = [p.strip() for p in (rest or arg).split('|')]
            if cmd == 'visual':
                if pending or actions:
                    fail(ln, 'put a narration line or pause after animations before changing visual scenes')
                mode = arg or parts[0]
                if mode == 'title':
                    if state is None:
                        fail(ln, 'start a visual scene before changing its title')
                    state['title'] = rest
                elif mode == 'off':
                    state = None
                elif mode not in LAYOUTS:
                    fail(ln, 'visual layout must be ' + ', '.join(LAYOUTS) + ' or off')
                else:
                    state = {'layout': mode, 'title': rest if arg else '', 'items': {}, 'links': []}
                continue
            if state is None:
                fail(ln, f'[{cmd}] needs a [visual board] or another visual layout first')
            items = state['items']
            if cmd == 'item':
                if not 3 <= len(parts) <= 5:
                    fail(ln, '[item] needs id | label | symbol | optional value | optional colour')
                key, label, sym = parts[:3]
                if not re.fullmatch(r'[a-z][a-z0-9_]*', key) or key in items:
                    fail(ln, 'item ids must be unique lowercase names')
                if len(items) >= 8:
                    fail(ln, 'use at most eight items in one visual scene')
                colour = parts[4] if len(parts) > 4 else 'teal'
                if colour not in COLOURS and not re.fullmatch(r'#[a-fA-F0-9]{6}', colour):
                    fail(ln, 'use a named colour or #RRGGBB')
                items[key] = dict(id=key, label=label, symbol=symbol(sym, ln),
                                  value=number(parts[3], (0, 100), ln) if len(parts) > 3 and parts[3] else 100,
                                  colour=COLOURS.get(colour, colour), size=13, opacity=1,
                                  rotation=0, reveal=1, pose='stand', mood='neutral')
            elif cmd == 'connect':
                if len(parts) not in (2, 3) or any(p not in items for p in parts[:2]):
                    fail(ln, '[connect] needs two existing item ids and an optional label')
                state['links'].append(parts + [''] if len(parts) == 2 else parts)
            elif cmd == 'state':
                if len(parts) not in (2, 3) or parts[0] not in items:
                    fail(ln, '[state] needs item id | new label | optional new symbol')
                items[parts[0]]['label'] = parts[1]
                if len(parts) == 3:
                    items[parts[0]]['symbol'] = symbol(parts[2], ln)
            elif cmd == 'place':
                if len(parts) not in (3, 4) or parts[0] not in items:
                    fail(ln, '[place] needs item id | x percent | y percent | optional size')
                for field, val in zip(('x', 'y', 'size'), parts[1:]):
                    items[parts[0]][field] = number(val, FIELDS[field], ln)
            elif cmd == 'perform':
                if len(parts) != 3 or parts[0] not in items or not items[parts[0]]['symbol'].startswith('actor:'):
                    fail(ln, '[perform] needs actor item id | pose | mood')
                if parts[1] not in poses or parts[2] not in moods:
                    fail(ln, 'unknown actor pose or mood')
                items[parts[0]].update(pose=parts[1], mood=parts[2])
            elif cmd == 'attach':
                if len(parts) != 4 or any(k not in items for k in parts[:2]):
                    fail(ln, '[attach] needs child id | parent id | x offset | y offset')
                child, parent = parts[:2]
                ancestor = parent
                while ancestor:
                    if ancestor == child:
                        fail(ln, 'object attachments cannot form a loop')
                    ancestor = items[ancestor].get('parent')
                items[child].update(parent=parent, dx=number(parts[2],(-100,100),ln), dy=number(parts[3],(-100,100),ln))
            elif cmd == 'action':
                action = _actions.recipe(parts, items, ln, fail)
                touched = _actions.affected(action, items)
                if any(touched & _actions.affected(a, items) for a in actions):
                    fail(ln, 'actions sharing an object need separate narration lines or pauses')
                if any(a['id'] in touched for a in pending):
                    fail(ln, 'do not mix [animate] and [action] on the same objects in one beat')
                actions.append(action)
            elif cmd == 'animate':
                if len(parts) not in (3, 5) or parts[0] not in items or parts[1] not in FIELDS:
                    fail(ln, '[animate] needs item id | x/y/size/opacity/value/rotation/reveal | target | optional start% | end%')
                key, field, val = parts[:3]
                if any(key in _actions.affected(a, items) for a in actions):
                    fail(ln, 'do not mix [animate] and [action] on the same objects in one beat')
                if field in ('x', 'y') and field not in items[key]:
                    fail(ln, 'use [place] to set the starting position before animating x or y')
                if any(a['id'] == key and a['field'] == field for a in pending):
                    fail(ln, 'animate an item property only once per beat; split the narration for another movement')
                if field in ('x', 'y') and items[key].get('parent'):
                    fail(ln, 'move the parent of an attached item, or change its attachment offset')
                target = number(val, FIELDS[field], ln)
                start, end = (parts[3:5] if len(parts) == 5 else ('0', '100'))
                start = start if start.startswith('@') else number(start, (0, 99), ln) / 100
                end = number(end, (1, 100), ln) / 100
                if isinstance(start, float) and start >= end:
                    fail(ln, 'animation must finish after it starts')
                pending.append(dict(id=key, field=field, source=items[key][field], target=target,
                                    start=start, end=end, line=ln))
        if state is not None:
            if not state['items']:
                fail(beat.get('_line', 0), 'a visual scene needs at least one [item]')
            snap = copy.deepcopy(state)
            snap['animations'] = copy.deepcopy(pending)
            snap['actions'] = copy.deepcopy(actions)
            for action in actions:
                if action.get('cue') and action['cue'].lower() not in re.findall(r'\w+', beat.get('line','').lower()):
                    fail(action['line'], 'action cue must match a word in the next spoken line')
                _actions.commit(state['items'], action)
            for a in pending:
                if isinstance(a['start'], str):
                    word = a['start'][1:].lower()
                    words = re.findall(r'\w+', beat.get('line', '').lower())
                    if not word or word not in words:
                        fail(a['line'], f'animation cue {a["start"]!r} must match a word in the next narration line')
                state['items'][a['id']][a['field']] = a['target']
            beat['visual'] = snap
            # Whole-frame explanations own the composition, not the old room.
            beat['chars'] = []
            for key in ('diagram', 'social', 'title', 'endcard', 'chart', 'list', 'move', 'icon', 'mark'):
                beat.pop(key, None)
            beat['bg'] = 'card'
            pending = []
            actions = []
    while index < len(events) and events[index][1] == 'visual' and (events[index][2] or events[index][3]) == 'off':
        index += 1
    if index < len(events):
        fail(events[index][0], 'visual directions need a following narration line or pause')


def positions(scene, portrait):
    keys = list(scene['items'])
    count = len(keys)
    mode = scene['layout']
    result = {}
    for i, key in enumerate(keys):
        if mode == 'cycle':
            a = -math.pi / 2 + 2 * math.pi * i / count
            x, y = 50 + 29 * math.cos(a), 48 + 26 * math.sin(a)
        elif mode in ('process', 'cause', 'timeline', 'route'):
            x, y = ((50, 23 + 52 * i / max(1, count - 1)) if portrait else
                    (15 + 70 * i / max(1, count - 1), 48))
        else:
            cols = 1 if portrait and count <= 3 else (2 if count <= 4 else 3)
            rows = math.ceil(count / cols)
            x = (i % cols + .5) * 100 / cols
            y = 18 + (i // cols + .5) * 62 / rows
        obj = scene['items'][key]
        result[key] = (obj.get('x', x), obj.get('y', y))
    def resolve(key):
        obj = scene['items'][key]
        if obj.get('parent'):
            px, py = resolve(obj['parent'])
            return px + obj['dx'], py + obj['dy']
        return result[key]
    return {key: resolve(key) for key in keys}


def values(scene, progress, duration, cue):
    objects = copy.deepcopy(scene['items'])
    for a in scene.get('animations', []):
        start = a['start']
        if isinstance(start, str):
            start = min(.98, cue(start[1:]) / max(.01, duration))
        end = max(start + .01, a['end'])
        p = max(0, min(1, (progress - start) / (end - start)))
        p = p * p * (3 - 2 * p)
        objects[a['id']][a['field']] = a['source'] + (a['target'] - a['source']) * p
    def visibility(key):
        obj = objects[key]
        if obj.get('parent'):
            return obj['opacity'] * obj['reveal'] * visibility(obj['parent'])
        return obj['opacity'] * obj['reveal']
    opacity = {key: visibility(key) for key in objects}
    for key in objects:
        objects[key]['opacity'] = opacity[key]
        objects[key]['reveal'] = 1
    return objects


def _text(d, text, xy, width, size, font, fill, maxlines=3):
    words = str(text).split()
    for fs in range(max(10, int(size)), 8, -1):
        f = font(fs)
        lines = ['']
        for word in words:
            proposal = (lines[-1] + ' ' + word).strip()
            if d.textbbox((0, 0), proposal, font=f)[2] <= width:
                lines[-1] = proposal
            else:
                lines.append(word)
        if len(lines) <= maxlines and all(d.textbbox((0, 0), s, font=f)[2] <= width for s in lines):
            break
    for i, line in enumerate(lines):
        d.text((xy[0], xy[1] + i * (fs + 3)), line, font=f, fill=fill, anchor='mt')


def _symbol(d, obj, c, r, ink, font, icons, actor, progress):
    x, y = c
    col = obj['colour']
    w = max(2, round(r * .045))
    name = obj['symbol']
    def line(pts, colour=ink, width=w):
        d.line(pts, fill=colour, width=width, joint='curve')
    def box(coords, fill=col):
        d.rounded_rectangle(coords, radius=max(2, r*.1), fill=fill, outline=ink, width=w)
    if name in _actions.SYMBOLS or obj.get('broken'):
        _actions.symbol(d,obj,c,r,ink)
    elif name.startswith('actor:'):
        actor(d, name[6:], x, y + r, r, obj, progress)
    elif name in icons and name not in SYMBOLS:
        icons[name](d, x, y, r, col)
    elif name == 'text':
        pass
    elif name == 'bar':
        box((x-r,y-r*.3,x+r,y+r*.3),'#e5e2db')
        length = max(.01, obj['value']/100)*r*1.94
        d.rectangle((x-r*.97,y-r*.25,x-r*.97+length,y+r*.25), fill=col)
        _text(d,f'{obj["value"]:.0f}',(x,y+r*.45),r*2,r*.4,font,ink)
    elif name == 'water':
        box((x-r,y-r,x+r,y+r),'#ecf5f8')
        level = y+r-2*r*obj['value']/100
        d.rectangle((x-r+w,level,x+r-w,y+r-w),fill=col)
        for j in range(3):
            yy=level+j*r*.18
            if yy<y+r: line([(x-r*.9+k*r*.09,yy+math.sin(k*.7+progress*5)*r*.03) for k in range(21)],'#ffffff')
    elif name == 'belt':
        line([(x-r*.5,y-r*.25),(x+r*.5,y+r*.25)],'#d0a34a',w*3)
        box((x-r*.12,y-r*.1,x+r*.12,y+r*.1),'#fffaf2')
    elif name == 'aircraft':
        gap = r * .8 * (1-obj['value']/100)
        # Separate cabin halves provide an actual before/after breakup.
        for sign in (-1,1):
            xx=x+sign*gap
            if sign < 0:
                coords=[(xx-r*1.25,y-r*.45),(xx-r*.2,y-r*.45),(xx,y-r*.25),(xx-r*.12,y),(xx,y+r*.25),(xx-r*1.25,y+r*.45)]
            else:
                coords=[(xx,y-r*.3),(xx+r*.95,y-r*.45),(xx+r*1.35,y),(xx+r*.95,y+r*.45),(xx,y+r*.3),(xx+r*.12,y)]
            d.polygon(coords,fill=col,outline=ink)
            for j in range(3):
                wx=xx+sign*r*(.35+j*.25)
                d.rounded_rectangle((wx-r*.065,y-r*.2,wx+r*.065,y-r*.02),radius=max(1,r*.025),fill='#e5f4f4',outline=ink,width=w)
    elif name == 'plane':
        d.polygon([(x-r,y),(x-r*.2,y-r*.15),(x+r*.1,y-r*.9),(x+r*.35,y-r*.9),(x+r*.2,y-r*.12),(x+r,y),(x+r*.15,y+r*.15),(x-r*.1,y+r*.8),(x-r*.35,y+r*.8),(x-r*.2,y+r*.1)],fill=col,outline=ink)
    elif name == 'seat':
        box((x-r*.55,y-r,x+r*.25,y+r*.3))
        box((x-r*.55,y+r*.2,x+r*.7,y+r*.5))
        line([(x-r*.3,y+r*.5),(x-r*.3,y+r)])
        line([(x+r*.5,y+r*.5),(x+r*.5,y+r)])
    elif name == 'tree':
        line([(x,y),(x,y+r)],'#967453',w*4)
        d.ellipse((x-r,y-r,x+r,y+r*.5),fill=col,outline=ink,width=w)
    elif name == 'boat':
        d.polygon([(x-r,y),(x+r,y),(x+r*.6,y+r*.5),(x-r*.65,y+r*.5)],fill=col,outline=ink)
        line([(x,y),(x,y-r)])
        d.polygon([(x,y-r),(x+r*.8,y-r*.1),(x,y-r*.1)],fill='#fff6de',outline=ink)
    elif name == 'phone':
        box((x-r*.6,y-r,x+r*.6,y+r),ink)
        box((x-r*.48,y-r*.8,x+r*.48,y+r*.65),'#fffaf2')
        for j in range(3):
            yy=y-r*.55+j*r*.35
            d.rounded_rectangle((x-r*.35,yy,x+r*.3,yy+r*.22),radius=3,fill=col)
    elif name == 'eye':
        opening=max(.04,obj['value']/100)
        d.ellipse((x-r,y-r*.5*opening,x+r,y+r*.5*opening),fill='white',outline=ink,width=w)
        if opening>.15: d.ellipse((x-r*.24,y-r*.24*opening,x+r*.24,y+r*.24*opening),fill=col,outline=ink,width=w)
    elif name in ('circle','cell','brain'):
        d.ellipse((x-r,y-r,x+r,y+r),fill=col,outline=ink,width=w)
        if name=='cell':
            d.ellipse((x-r*.35,y-r*.35,x+r*.35,y+r*.35),fill='#fff6de',outline=ink,width=w)
        if name=='brain':
            for j in range(4):
                yy=y-r*.65+j*r*.4
                line([(x-r*.7+k*r*.14,yy+math.sin(k*1.8)*r*.1) for k in range(11)],'#fff2e8')
    elif name=='food':
        d.ellipse((x-r,y-r*.7,x+r,y+r*.7),fill='#fffaf2',outline=ink,width=w)
        for dx,dy in ((-.35,-.15),(.25,-.2),(0,.3)):
            d.ellipse((x+dx*r-r*.3,y+dy*r-r*.3,x+dx*r+r*.3,y+dy*r+r*.3),fill=col,outline=ink,width=w)
    elif name=='clock':
        d.ellipse((x-r,y-r,x+r,y+r),fill='#fffaf2',outline=ink,width=w)
        a=obj['value']/100*math.pi*2-math.pi/2
        line([(x,y-r*.4),(x,y),(x+math.cos(a)*r*.75,y+math.sin(a)*r*.75)],col,w*2)
    elif name=='photo':
        box((x-r,y-r*.8,x+r,y+r*.8),'#fffaf2')
        d.polygon([(x-r*.8,y+r*.55),(x-r*.1,y-r*.2),(x+r*.35,y+r*.1),(x+r*.8,y-r*.45),(x+r*.8,y+r*.55)],fill=col)
    else:
        box((x-r,y-r*.75,x+r,y+r*.75))


def draw(scene, size, t, duration, font, palette, icons, actor, cue):
    width, height = size
    ink = '#303344'
    image = Image.new('RGB',size,palette.get('paper','#fffaf2'))
    d=ImageDraw.Draw(image)
    unit=min(width,height)
    _text(d,scene['title'],(width*.5,height*.045),width*.9,unit*.055,font,ink,2)
    objects=values(scene,t,duration,cue)
    layout=positions(dict(scene,items=objects),height>width)
    objects, world, events = _actions.evaluate(scene, objects, layout, size, t, duration, cue)
    layout = {k:(p[0]*100/width,p[1]*100/height) for k,p in world.items()}
    links=scene['links']
    if not links and scene['layout'] in ('process','cause','timeline','route','cycle'):
        keys=list(objects)
        links=[[a,b,''] for a,b in zip(keys,keys[1:])]
        if scene['layout']=='cycle' and len(keys)>1:links.append([keys[-1],keys[0],''])
    for a,b,label in links:
        ax,ay=layout[a]; bx,by=layout[b]
        ax*=width/100;bx*=width/100;ay*=height/100;by*=height/100
        dx,dy=bx-ax,by-ay;dist=max(1,math.hypot(dx,dy));ux,uy=dx/dist,dy/dist
        ra=unit*objects[a]['size']/100*1.2;rb=unit*objects[b]['size']/100*1.2
        start=(ax+ux*ra,ay+uy*ra);end=(bx-ux*rb,by-uy*rb)
        if dist>ra+rb:
            d.line([start,end],fill='#aaa7a0',width=max(2,int(unit*.006)))
            e=unit*.02
            d.polygon([end,(end[0]-ux*e-uy*e*.5,end[1]-uy*e+ux*e*.5),(end[0]-ux*e+uy*e*.5,end[1]-uy*e-ux*e*.5)],fill=ink)
        if label:_text(d,label,((ax+bx)/2,(ay+by)/2-unit*.04),unit*.28,unit*.028,font,ink,2)
    draw_items = list(objects.items())
    if scene['layout'] == 'cutaway':
        draw_items.reverse()
    if any(o.get('rig') for o in objects.values()):
        draw_items.sort(key=lambda pair: 0 if pair[1]['symbol'] in ('seat','door') else 1 if pair[1]['symbol'].startswith('actor:') else 2)
    for key,obj in draw_items:
        x,y=layout[key]; x*=width/100;y*=height/100
        r=unit*obj['size']/100
        side=max(4,int(r*(4.6 if obj['symbol']=='aircraft' else 3.2)));layer=Image.new('RGBA',(side,side))
        if obj.get('_hand_offset'):
            side=max(side,round(r*(2*max(abs(v) for v in obj['_hand_offset'])+1)))
            layer=Image.new('RGBA',(side,side))
        ld=ImageDraw.Draw(layer)
        _symbol(ld,obj,(side/2,side/2),r,ink,font,icons,actor,t)
        if obj['rotation']:layer=layer.rotate(-obj['rotation'],resample=Image.Resampling.BICUBIC)
        alpha=layer.getchannel('A').point(lambda v:round(v*obj['opacity']*obj['reveal']))
        layer.putalpha(alpha);image.paste(layer,(round(x-side/2),round(y-side/2)),layer)
        if obj['opacity']*obj['reveal']>.1:
            labelwidth=min(width*.8,unit*(.75 if len(objects)<=2 else .43))
            _text(d,obj['label'],(x,y+r*1.25),labelwidth,unit*.035,font,ink)
    _actions.effects(d, events, unit)
    return image
