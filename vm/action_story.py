"""Deterministic interaction recipes and contact geometry for visual boards."""
import copy
import math

ACTIONS = ('pick', 'give', 'put', 'pour', 'spill', 'open', 'close', 'break', 'sit', 'walk', 'flow')
SYMBOLS = ('cup', 'jug', 'puddle', 'door', 'gear', 'machine')


def recipe(parts, items, line, fail):
    # action | subject | target | optional cue word (@word)
    if len(parts) not in (3, 4) or parts[0] not in ACTIONS:
        fail(line, '[action] needs action | subject | target | optional @word')
    kind, who, target = parts[:3]
    if who not in items or target not in items:
        fail(line, 'action subject and target must name existing items')
    if who == target:
        fail(line, 'an action needs two different items')
    if len(parts) == 4 and (not parts[3].startswith('@') or len(parts[3]) < 2):
        fail(line, 'the optional action start is a word such as @spills')
    a, b = items[who], items[target]
    if any('x' not in o or 'y' not in o for o in (a,b)):
        fail(line, 'place action subjects and targets before their first interaction')
    actor = a['symbol'].startswith('actor:')
    if kind in ('pick', 'give', 'put', 'sit', 'walk') and not actor:
        fail(line, f'{kind} needs an actor item as its subject')
    if kind == 'give' and not b['symbol'].startswith('actor:'):
        fail(line, 'give needs another actor as its target')
    if kind in ('give', 'put') and not a.get('carrying'):
        fail(line, 'pick something up before giving or putting it down')
    if kind == 'give' and b.get('carrying'):
        fail(line, 'the receiving actor already holds an object')
    if kind == 'pick' and (a.get('carrying') or b.get('owner') or b.get('parent')):
        fail(line, 'pick needs an empty hand and a free object')
    if kind == 'pick' and b['symbol'].startswith('actor:'):
        fail(line, 'pick supports props, not lifting people')
    if kind == 'sit' and b['symbol'] != 'seat':
        fail(line, 'sit needs a seat item')
    if kind in ('pour', 'spill'):
        if a['symbol'] not in ('cup', 'jug') or a.get('owner') or a.get('parent'):
            fail(line, 'pour/spill needs a free cup or jug; put it down first')
        allowed = ('cup', 'jug') if kind == 'pour' else ('puddle',)
        if b['symbol'] not in allowed:
            fail(line, 'pour needs a cup/jug; spill needs a puddle')
        if b.get('owner') or b.get('parent'):
            fail(line, 'the receiving container must be free')
    if kind in ('open', 'close') and b['symbol'] != 'door':
        fail(line, 'open/close needs a door as its target')
    if kind == 'break' and b['symbol'] not in ('box', 'gear', 'machine'):
        fail(line, 'break supports boxes, gears and machines')
    if a.get('parent'):
        fail(line, 'actions cannot reposition a manually attached subject')
    return dict(kind=kind, who=who, target=target, cue=parts[3][1:] if len(parts)==4 else None, line=line)


def affected(a, items):
    keys = {a['who'], a['target']}
    carried = items[a['who']].get('carrying')
    if carried:
        keys.add(carried)
    return keys


def commit(items, a):
    """Persist semantic endpoints, independent of aspect ratio."""
    who, target = a['who'], a['target']
    x, y = items[who], items[target]
    k = a['kind']
    if k in ('pick', 'give', 'put', 'sit', 'walk'):
        x['rig'] = True
        x['near_point'] = {f:y[f] for f in ('x','y','size')}
        x['near_gap'] = .6 if k == 'pick' else 1.25
        x['seated'] = None
    if k == 'pick':
        x['carrying'] = target
        y['owner'] = who
    elif k == 'give':
        prop = x.pop('carrying')
        y.update(rig=True, carrying=prop)
        items[prop]['owner'] = target
    elif k == 'put':
        prop = x.pop('carrying')
        items[prop].pop('owner', None)
        items[prop]['on'] = target
    elif k == 'sit':
        x['seated'] = target
    elif k in ('pour', 'spill'):
        amount = min(x['value'], 100-y['value'])
        a['amount'] = amount
        x['value'] -= amount
        y['value'] += amount
    elif k in ('open', 'close'):
        y['opening'] = 1 if k == 'open' else 0
        if x['symbol'].startswith('actor:'):
            x.update(rig=True, near_point={f:y[f] for f in ('x','y','size')})
    elif k == 'break':
        y['broken'] = 1
    elif k == 'flow':
        y['activated'] = True


def ease(t):
    t = max(0., min(1., t))
    return t*t*(3-2*t)


def lerp(a, b, t):
    return (a[0]+(b[0]-a[0])*t, a[1]+(b[1]-a[1])*t)


def evaluate(scene, objects, layout, size, t, duration, cue):
    """Resolve contacts in pixels, avoiding frame-percentage anatomy errors."""
    W,H=size;unit=min(size)
    pos={k:(v[0]*W/100,v[1]*H/100) for k,v in layout.items()}
    radii={k:unit*v['size']/100 for k,v in objects.items()}
    base=copy.deepcopy(objects)
    effects=[]
    def grip(k):
        x,y=pos[k];r=radii[k]
        return x+r*.60,y+r*.15
    def surface(k):
        x,y=pos[k];r=radii[k]
        return x,y-r*.75
    def resolve(k, visiting=None):
        visiting=set() if visiting is None else visiting
        if k in visiting:
            return pos[k]
        visiting.add(k);o=objects[k];r=radii[k]
        if o.get('seated'):
            seat=o['seated'];sx,sy=resolve(seat,visiting)
            pos[k]=(sx,sy+radii[seat]*.2-r*.3)
        elif o.get('near_point'):
            dest=o['near_point'];px,py=dest['x']*W/100,dest['y']*H/100
            pos[k]=(px-unit*dest['size']/100-r*o.get('near_gap',1.25),py-(r*.15 if o.get('near_gap')==.6 else 0))
        if o.get('owner'):
            resolve(o['owner'],visiting)
            gx,gy=grip(o['owner']);pos[k]=(gx+r,gy)
        elif o.get('on'):
            resolve(o['on'],visiting);sx,sy=surface(o['on']);pos[k]=(sx,sy-r*.75)
        return pos[k]
    for key in objects:resolve(key)
    for a in scene.get('actions',[]):
        start=cue(a['cue'])/max(.01,duration) if a.get('cue') else 0
        p=max(0,min(1,(t-start)/max(.01,1-start)))
        who,target=a['who'],a['target'];k=a['kind']
        x,y=objects[who],objects[target];r=radii[who];tr=radii[target]
        origin=pos[who];dest=pos[target]
        if k in ('pick','give','put','sit','walk','open','close') and x['symbol'].startswith('actor:'):
            x['rig']=True
            approach=(dest[0]-tr-r*1.25,dest[1])
            # A carried object must not become the actor's approach target.
            if k=='pick':approach=(dest[0]-r*.6-tr,dest[1]-r*.15)
            pos[who]=lerp(origin,approach,ease(p/.3))
            x['_stride']=math.sin(p/.3*math.pi*4)*.15 if 0<p<.3 else 0
            if k=='sit':
                seated=(dest[0],dest[1]+tr*.2-r*.3)
                pos[who]=lerp(pos[who],seated,ease((p-.3)/.35))
                x['_sit']=ease((p-.3)/.35)
            elif k=='pick':
                hand=grip(who);edge=(dest[0]-tr,dest[1])
                reach=ease((p-.3)/.25)
                x['_hand']=lerp(hand,edge,reach) if p<.55 else lerp(edge,hand,ease((p-.55)/.25))
                if p>=.55:pos[target]=(x['_hand'][0]+tr,x['_hand'][1])
            elif k=='give':
                prop=x['carrying'];pr=radii[prop];y['rig']=True
                sender=grip(who);receiver=grip(target)
                travel=ease((p-.3)/.45)
                pos[prop]=lerp((sender[0]+pr,sender[1]),(receiver[0]+pr,receiver[1]),travel)
                contact=(pos[prop][0]-pr,pos[prop][1])
                x['_hand']=contact if p<.75 else lerp(contact,sender,ease((p-.75)/.25))
                y['_hand']=lerp(receiver,contact,ease((p-.3)/.35))
            elif k=='put':
                prop=x['carrying'];pr=radii[prop];hand=grip(who);sx,sy=surface(target)
                end=(sx,sy-pr*.75)
                pos[prop]=lerp((hand[0]+pr,hand[1]),end,ease((p-.3)/.4))
                contact=(pos[prop][0]-pr,pos[prop][1])
                x['_hand']=contact if p<.7 else lerp(contact,hand,ease((p-.7)/.3))
            elif k in ('open','close'):
                handle=(dest[0]+tr*.35,dest[1])
                x['_hand']=lerp(grip(who),handle,ease((p-.3)/.25))
        if k in ('pour','spill'):
            lift=ease(p/.25);tilt=ease((p-.25)/.15)*(1-ease((p-.78)/.22))
            pouring=(dest[0]-tr-r*.2,dest[1]-tr-r*.6)
            pos[who]=lerp(origin,pouring,lift*(1-ease((p-.78)/.22)))
            x['rotation']=65*tilt
            amount=min(base[who]['value'],100-base[target]['value'])
            q=ease((p-.4)/.38)
            x['value']=base[who]['value']-amount*q
            y['value']=base[target]['value']+amount*q
            if .4<p<.78 and amount>0:
                effects.append(('liquid',(pos[who][0]+r*.7,pos[who][1]),(dest[0],dest[1]-tr*.4),x['colour']))
        elif k in ('open','close'):
            initial=base[target].get('opening',0)
            y['opening']=initial+((1 if k=='open' else 0)-initial)*ease((p-.55)/.3)
            if x.get('rig'):
                handle=(dest[0]-tr*.65+tr*1.25*(1-.85*y['opening'])-tr*.10,dest[1])
                reach=ease((p-.3)/.25)*(1-ease((p-.85)/.15))
                x['_hand']=lerp(grip(who),handle,reach)
        elif k=='break':
            # Short anticipation, visible impact, persistent separated pieces.
            y['_shake']=math.sin(p*65)*tr*.06 if .2<p<.42 else 0
            y['broken']=max(base[target].get('broken',0),ease((p-.4)/.25))
            if .4<p<.55:effects.append(('impact',dest,dest,'#e5b542'))
        elif k=='flow':
            effects.append(('signal',origin,lerp(origin,dest,ease(p/.75)),x['colour']))
            y['_glow']=ease((p-.7)/.2)
        # Reattach stationary carried props after their owner's approach.
        if x.get('carrying') and k not in ('give','put'):
            prop=x['carrying'];gx,gy=grip(who);pos[prop]=(gx+radii[prop],gy)
    for key,o in objects.items():
        if o.get('rig'):
            if o.get('seated') and '_sit' not in o:o['_sit']=1
            if '_hand' in o:
                o['_hand_offset']=((o['_hand'][0]-pos[key][0])/radii[key],(o['_hand'][1]-pos[key][1])/radii[key])
    return objects,pos,effects


def symbol(draw,obj,c,r,ink):
    x,y=c;col=obj['colour'];w=max(2,round(r*.05));name=obj['symbol']
    if name in ('cup','jug'):
        draw.rounded_rectangle((x-r*.65,y-r*.8,x+r*.5,y+r*.8),radius=r*.12,fill='#fffaf2',outline=ink,width=w)
        level=y+r*.7-r*1.4*obj['value']/100
        draw.rectangle((x-r*.56,level,x+r*.41,y+r*.7),fill=col)
        draw.arc((x+r*.25,y-r*.5,x+r,y+r*.45),-90,90,fill=ink,width=w)
        if name=='jug':draw.line([(x-r*.65,y-r*.8),(x-r*.95,y-r*.9),(x-r*.65,y-r*.5)],fill=ink,width=w)
    elif name=='puddle':
        q=obj['value']/100
        if q>0:draw.ellipse((x-r*q,y-r*.22*q,x+r*q,y+r*.22*q),fill=col)
    elif name=='door':
        draw.rectangle((x-r*.65,y-r,x+r*.65,y+r),fill='#303344',outline=ink,width=w)
        width=r*1.25*(1-.85*obj.get('opening',0))
        draw.polygon([(x-r*.65,y-r),(x-r*.65+width,y-r*.9),(x-r*.65+width,y+r*.9),(x-r*.65,y+r)],fill=col,outline=ink)
        draw.ellipse((x-r*.65+width-w*3,y-w,x-r*.65+width-w,y+w),fill='#f4d371')
    else:
        broken=obj.get('broken',0);dx=obj.get('_shake',0)
        if name=='gear':
            for sign in (-1,1):
                pts=[]
                for j in range(13):
                    a=(-math.pi/2 if sign==1 else math.pi/2)+j*math.pi/12
                    rad=r*(1 if j%2==0 else .78)
                    pts.append((x+dx+sign*r*.4*broken+math.cos(a)*rad,y+math.sin(a)*rad+broken*r*.15))
                pts.append((x+dx+sign*r*.4*broken,y))
                draw.polygon(pts,fill=col,outline=ink)
        else:
            for sign in (-1,1):
                xx=x+dx+sign*r*.4*broken
                left,right=(xx-r,xx) if sign<0 else (xx,xx+r)
                draw.polygon([(left,y-r*.7),(right,y-r*.7),(right,y+r*.7),(left,y+r*.7)],fill=col,outline=ink)
                if name=='machine':
                    draw.ellipse((left+r*.2,y-r*.4,left+r*.5,y-r*.1),fill=('#75da83' if obj.get('activated') or obj.get('_glow',0)>.5 else '#e8c059'))


def effects(draw,events,unit):
    for kind,a,b,col in events:
        if kind=='liquid':draw.line([a,((a[0]+b[0])/2,b[1]-unit*.08),b],fill=col,width=max(2,int(unit*.014)),joint='curve')
        elif kind=='signal':
            draw.line([a,b],fill=col,width=max(2,int(unit*.008)))
            r=unit*.018;draw.ellipse((b[0]-r,b[1]-r,b[0]+r,b[1]+r),fill=col)
        elif kind=='impact':
            for i in range(8):
                angle=i*math.pi/4
                draw.line([(a[0]+math.cos(angle)*unit*.1,a[1]+math.sin(angle)*unit*.1),(a[0]+math.cos(angle)*unit*.15,a[1]+math.sin(angle)*unit*.15)],fill=col,width=3)

