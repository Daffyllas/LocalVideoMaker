# -*- coding: utf-8 -*-
"""Write a Synfig document. Nothing here knows what a character is.

Units, not pixels. A .sif canvas is measured in abstract units and the
view-box says how many of them the image covers, which is the whole reason
this can feed a 1280x720 cut and a 1080x1920 one from the same numbers.
"""
import io

HEAD = ('<?xml version="1.0" encoding="UTF-8"?>\n'
        '<canvas version="1.2" width="%(w)d" height="%(h)d" '
        'xres="2834.645752" yres="2834.645752" gamma-r="1.0" gamma-g="1.0" '
        'gamma-b="1.0" view-box="%(vx0).6f %(vy0).6f %(vx1).6f %(vy1).6f" '
        'antialias="1" fps="%(fps).6f" begin-time="0f" end-time="%(end)df" '
        'bgcolor="%(bg)s">\n')


def col(rgb, a=1.0):
    """sRGB 0-255 in, linear-ish sif colour out.

    Synfig stores colour with a gamma of 1.0 here (set on the canvas), so the
    plain 0-1 value is what lands on screen. Doing anything cleverer is how
    our ink stops matching the ink the Python renderer draws.
    """
    r, g, b = [max(0.0, min(1.0, c / 255.0)) for c in rgb[:3]]
    return ('<color><r>%.6f</r><g>%.6f</g><b>%.6f</b><a>%.6f</a></color>'
            % (r, g, b, a))


def _p(name, inner):
    return '      <param name="%s">%s</param>\n' % (name, inner)


def _real(v):
    return '<real value="%.10f"/>' % v


def _int(v):
    return '<integer value="%d"/>' % v


def _bool(v):
    return '<bool value="%s"/>' % ('true' if v else 'false')


def _vec(x, y):
    return '<vector><x>%.10f</x><y>%.10f</y></vector>' % (x, y)


def bline(pts, loop=False, widths=None):
    """A spline through points, with no tangents - corners, like our art.

    Our limbs are polylines. Giving them tangents would round the elbow and
    the knee into a curve, which is a different character.
    """
    o = ['<bline type="bline_point" loop="%s">' % ('true' if loop else 'false')]
    for i, (x, y) in enumerate(pts):
        wv = 1.0 if widths is None else float(widths[i])
        o.append('<entry><composite type="bline_point">'
                 '<point>%s</point><width>%s</width>'
                 '<origin><real value="0.5"/></origin>'
                 '<split><bool value="false"/></split>'
                 '<t1><radial_composite type="vector">'
                 '<radius><real value="0.0"/></radius>'
                 '<theta><angle value="0.0"/></theta></radial_composite></t1>'
                 '<t2><radial_composite type="vector">'
                 '<radius><real value="0.0"/></radius>'
                 '<theta><angle value="0.0"/></theta></radial_composite></t2>'
                 # 1.2 splits the tangent into radius and angle, separately.
                 # Leaving these out is not a default, it is a parse error.
                 '<split_radius><bool value="true"/></split_radius>'
                 '<split_angle><bool value="false"/></split_angle>'
                 '</composite></entry>' % (_vec(x, y), _real(wv)))
    o.append('</bline>')
    return ''.join(o)


def outline(pts, width, rgb, desc="limb", a=1.0, z=0.0, loop=False):
    """A stroke with round ends. The one shape our whole style is made of."""
    s = ['    <layer type="outline" active="true" exclude_from_rendering="false" '
         'version="0.3" desc="%s">\n' % desc]
    s.append(_p('z_depth', _real(z)))
    s.append(_p('amount', _real(a)))
    s.append(_p('blend_method', '<integer value="0" static="true"/>'))
    s.append(_p('color', col(rgb)))
    s.append(_p('origin', _vec(0.0, 0.0)))
    s.append(_p('invert', _bool(False)))
    s.append(_p('antialias', _bool(True)))
    s.append(_p('feather', _real(0.0)))
    s.append(_p('blurtype', _int(1)))
    s.append(_p('winding_style', _int(0)))
    s.append(_p('bline', bline(pts, loop)))
    s.append(_p('width', _real(width)))
    s.append(_p('expand', _real(0.0)))
    s.append(_p('sharp_cusps', _bool(False)))
    s.append(_p('round_tip[0]', _bool(True)))
    s.append(_p('round_tip[1]', _bool(True)))
    s.append(_p('homogeneous_width', _bool(True)))
    s.append('    </layer>\n')
    return ''.join(s)


def region(pts, rgb, desc="shape", a=1.0, z=0.0):
    s = ['    <layer type="region" active="true" exclude_from_rendering="false" '
         'version="0.1" desc="%s">\n' % desc]
    s.append(_p('z_depth', _real(z)))
    s.append(_p('amount', _real(a)))
    s.append(_p('blend_method', '<integer value="0" static="true"/>'))
    s.append(_p('color', col(rgb)))
    s.append(_p('origin', _vec(0.0, 0.0)))
    s.append(_p('invert', _bool(False)))
    s.append(_p('antialias', _bool(True)))
    s.append(_p('feather', _real(0.0)))
    s.append(_p('blurtype', _int(1)))
    s.append(_p('winding_style', _int(0)))
    s.append(_p('bline', bline(pts, True)))
    s.append('    </layer>\n')
    return ''.join(s)


def circle(cx, cy, r, rgb, desc="circle", a=1.0, z=0.0):
    s = ['    <layer type="circle" active="true" exclude_from_rendering="false" '
         'version="0.2" desc="%s">\n' % desc]
    s.append(_p('z_depth', _real(z)))
    s.append(_p('amount', _real(a)))
    s.append(_p('blend_method', '<integer value="0" static="true"/>'))
    s.append(_p('color', col(rgb)))
    s.append(_p('radius', _real(r)))
    s.append(_p('feather', _real(0.0)))
    s.append(_p('origin', _vec(cx, cy)))
    s.append(_p('invert', _bool(False)))
    s.append('    </layer>\n')
    return ''.join(s)


def solid(rgb, desc="bg", z=0.0):
    s = ['    <layer type="SolidColor" active="true" '
         'exclude_from_rendering="false" version="0.1" desc="%s">\n' % desc]
    s.append(_p('z_depth', _real(z)))
    s.append(_p('amount', _real(1.0)))
    s.append(_p('blend_method', '<integer value="0" static="true"/>'))
    s.append(_p('color', col(rgb)))
    s.append('    </layer>\n')
    return ''.join(s)


def canvas(layers, w, h, units_per_h=7.2, fps=24.0, end=0, bg=(1, 1, 1)):
    """Layers are given back to front - painter's order.

    Measured, not assumed: two overlapping squares in a generated document
    put the SECOND one on top. So the list reads the way you build a
    picture - sky, then hills, then ground, then the person, then the grass
    in front of his shins - and the file is written in that order.

    This is worth being blunt about because getting it backwards does not
    look like a layer-order bug. It looks like the character has vanished,
    or like the ground is haunted, and it cost an hour before a two-square
    test settled it.
    """
    half_h = units_per_h * 0.5
    half_w = half_h * (float(w) / float(h))
    head = HEAD % dict(w=w, h=h, vx0=-half_w, vy0=half_h, vx1=half_w,
                       vy1=-half_h, fps=fps, end=int(end),
                       bg="%.6f %.6f %.6f %.6f" % (bg[0], bg[1], bg[2], 1.0))
    return head + ''.join(layers) + '</canvas>\n'


def write(path, text):
    with io.open(path, 'w', encoding='utf-8') as fh:
        fh.write(text)
    return path


def image(filename, x0, y0, x1, y1, desc="image", a=1.0, z=0.0):
    """A PNG placed in the canvas by its two corners.

    This is how our real head gets in. Synfig moves it, scales it and rotates
    it; it does not need to know what a face is.
    """
    s = ['    <layer type="import" active="true" exclude_from_rendering="false" '
         'version="0.1" desc="%s">\n' % desc]
    s.append(_p('z_depth', _real(z)))
    s.append(_p('amount', _real(a)))
    s.append(_p('blend_method', '<integer value="0" static="true"/>'))
    s.append(_p('tl', _vec(x0, y0)))
    s.append(_p('br', _vec(x1, y1)))
    s.append(_p('c', _int(1)))
    s.append(_p('gamma_adjust', _real(1.0)))
    s.append('      <param name="filename"><string>%s</string></param>\n'
             % filename)
    s.append(_p('time_offset', '<time value="0s"/>'))
    s.append('    </layer>\n')
    return ''.join(s)


def group(layers, desc="group", origin=(0.0, 0.0), z=0.0, a=1.0,
          offset=(0.0, 0.0), angle=0.0, scale=(1.0, 1.0), travel=None,
          fade=None):
    """An inline canvas holding other layers.

    Two reasons this is the right unit rather than a nicety. It isolates
    compositing, which is what stops a background layer reaching up through
    the stack and eating an image layer - the bug that cost an hour. And it
    gives the whole character ONE handle: animate the group's transformation
    and everybody inside travels together, which is what a walk across the
    frame actually is.
    """
    s = ['    <layer type="group" active="true" exclude_from_rendering="false" '
         'version="0.3" desc="%s">\n' % desc]
    s.append(_p('z_depth', _real(z)))
    s.append(_p('amount', anim_real(fade, "linear") if fade else _real(a)))
    s.append(_p('blend_method', '<integer value="0" static="true"/>'))
    s.append(_p('origin', _vec(origin[0], origin[1])))
    # `travel` animates the whole group across the frame. This is what a walk
    # across a shot actually is - the cycle puts the feet in the right place
    # relative to the body, and this carries the body. The two have to agree:
    # the group must cover one stride per cycle or the planted foot scrapes,
    # which is the only way to get foot contact right and the first thing an
    # eye notices when it is wrong.
    _off = anim_vec(travel, "linear") if travel else _vec(offset[0], offset[1])
    s.append('      <param name="transformation">'
             '<composite type="transformation">'
             '<offset>%s</offset>'
             '<angle><angle value="%.6f"/></angle>'
             '<skew_angle><angle value="0.0"/></skew_angle>'
             '<scale>%s</scale>'
             '</composite></param>\n'
             % (_off, angle, _vec(scale[0], scale[1])))
    s.append('      <param name="canvas">\n')
    s.append('        <canvas>\n')
    s.append(''.join(layers))
    s.append('        </canvas>\n')
    s.append('      </param>\n')
    s.append(_p('time_dilation', _real(1.0)))
    s.append(_p('time_offset', '<time value="0s"/>'))
    s.append(_p('children_lock', _bool(False)))
    s.append(_p('outline_grow', _real(0.0)))
    s.append(_p('z_range', _bool(False)))
    s.append(_p('z_range_position', _real(0.0)))
    s.append(_p('z_range_depth', _real(0.0)))
    s.append(_p('z_range_blur', _real(0.0)))
    s.append('    </layer>\n')
    return ''.join(s)


# ------------------------------------------------------------- animation
# A parameter with waypoints instead of a value. This is the part of Synfig
# we are actually here for: our renderer can say where a limb is at time t,
# but it cannot be handed four poses and asked to find the moments between
# them with weight in the movement.
#
# `before`/`after` are the interpolation either side of a waypoint:
#   clamped   smooth, and never overshoots. The safe one.
#   auto      smooth, and DOES overshoot slightly - which is anticipation
#             and follow-through, and is why a movement reads as a body
#             rather than as a slider.
#   halt      ease. Flat at the waypoint, so a pose settles and holds.
#   linear    constant speed. Almost always wrong for a limb.
#   constant  no interpolation at all. A cut.
def anim_vec(track, interp="clamped"):
    """[(seconds, (x, y)), ...] -> an animated vector."""
    o = ['<animated type="vector">']
    for item in track:
        t, v = item[0], item[1]
        ia = item[2] if len(item) > 2 else interp
        ib = item[3] if len(item) > 3 else ia
        o.append('<waypoint time="%.4fs" before="%s" after="%s">%s</waypoint>'
                 % (t, ib, ia, _vec(v[0], v[1])))
    o.append('</animated>')
    return ''.join(o)


def anim_real(track, interp="clamped"):
    o = ['<animated type="real">']
    for item in track:
        t, v = item[0], item[1]
        ia = item[2] if len(item) > 2 else interp
        ib = item[3] if len(item) > 3 else ia
        o.append('<waypoint time="%.4fs" before="%s" after="%s">%s</waypoint>'
                 % (t, ib, ia, _real(v)))
    o.append('</animated>')
    return ''.join(o)


def bline_anim(tracks, loop=False, interp="clamped"):
    """One spline whose every point moves. `tracks` is a list, one per point,
    each of them [(seconds, (x, y)), ...]."""
    o = ['<bline type="bline_point" loop="%s">' % ('true' if loop else 'false')]
    for tr in tracks:
        pt = (anim_vec(tr, interp) if isinstance(tr, list) and tr
              and not isinstance(tr[0], (int, float)) else _vec(tr[0], tr[1]))
        o.append('<entry><composite type="bline_point">'
                 '<point>%s</point><width><real value="1.0"/></width>'
                 '<origin><real value="0.5"/></origin>'
                 '<split><bool value="false"/></split>'
                 '<t1><radial_composite type="vector">'
                 '<radius><real value="0.0"/></radius>'
                 '<theta><angle value="0.0"/></theta></radial_composite></t1>'
                 '<t2><radial_composite type="vector">'
                 '<radius><real value="0.0"/></radius>'
                 '<theta><angle value="0.0"/></theta></radial_composite></t2>'
                 '<split_radius><bool value="true"/></split_radius>'
                 '<split_angle><bool value="false"/></split_angle>'
                 '</composite></entry>' % pt)
    o.append('</bline>')
    return ''.join(o)


def outline_anim(tracks, width, rgb, desc="limb", a=1.0, z=0.0, loop=False,
                 interp="clamped"):
    s = ['    <layer type="outline" active="true" exclude_from_rendering="false" '
         'version="0.3" desc="%s">\n' % desc]
    s.append(_p('z_depth', _real(z)))
    s.append(_p('amount', _real(a)))
    s.append(_p('blend_method', '<integer value="0" static="true"/>'))
    s.append(_p('color', col(rgb)))
    s.append(_p('origin', _vec(0.0, 0.0)))
    s.append(_p('invert', _bool(False)))
    s.append(_p('antialias', _bool(True)))
    s.append(_p('feather', _real(0.0)))
    s.append(_p('blurtype', _int(1)))
    s.append(_p('winding_style', _int(0)))
    s.append(_p('bline', bline_anim(tracks, loop, interp)))
    s.append(_p('width', _real(width)))
    s.append(_p('expand', _real(0.0)))
    s.append(_p('sharp_cusps', _bool(False)))
    s.append(_p('round_tip[0]', _bool(True)))
    s.append(_p('round_tip[1]', _bool(True)))
    s.append(_p('homogeneous_width', _bool(True)))
    s.append('    </layer>\n')
    return ''.join(s)


def circle_anim(track, r, rgb, desc="circle", a=1.0, z=0.0, interp="clamped"):
    s = ['    <layer type="circle" active="true" exclude_from_rendering="false" '
         'version="0.2" desc="%s">\n' % desc]
    s.append(_p('z_depth', _real(z)))
    s.append(_p('amount', _real(a)))
    s.append(_p('blend_method', '<integer value="0" static="true"/>'))
    s.append(_p('radius', _real(r)))
    s.append(_p('feather', _real(0.0)))
    s.append(_p('origin', anim_vec(track, interp)))
    s.append(_p('invert', _bool(False)))
    s.append('    </layer>\n')
    return ''.join(s)


def image_anim(filename, tl_track, br_track, desc="image", a=1.0, z=0.0,
               interp="clamped", fade=None):
    s = ['    <layer type="import" active="true" exclude_from_rendering="false" '
         'version="0.1" desc="%s">\n' % desc]
    s.append(_p('z_depth', _real(z)))
    s.append(_p('amount', anim_real(fade, "constant") if fade else _real(a)))
    s.append(_p('blend_method', '<integer value="0" static="true"/>'))
    s.append(_p('tl', anim_vec(tl_track, interp)))
    s.append(_p('br', anim_vec(br_track, interp)))
    s.append(_p('c', _int(1)))
    s.append(_p('gamma_adjust', _real(1.0)))
    s.append('      <param name="filename"><string>%s</string></param>\n' % filename)
    s.append(_p('time_offset', '<time value="0s"/>'))
    s.append('    </layer>\n')
    return ''.join(s)
