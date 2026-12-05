"""Props a little guy can hold, each drawn in a 100 by 100 box, always coloured.

They sit inside an <svg> that sets the ink outline, so each one only gives shapes and fills.
Solid colours only: the workbooks are printed on a printer that mishandles transparency."""


def _p_magnifier():
    return ('<path d="M62 62 L90 90" stroke-width="10"/><path d="M62 62 L90 90" stroke="#B5835A" stroke-width="5"/>'
            '<circle cx="42" cy="42" r="28" fill="#DFF3FF" stroke-width="5"/>'
            '<path d="M28 34 q4 -10 14 -12" fill="none" stroke="#fff" stroke-width="4"/>')


def _p_pencil():
    return ('<path d="M20 80 L70 30 L84 44 L34 94 Z" fill="#FFD54F"/>'
            '<path d="M70 30 L78 22 q6 -4 10 0 l4 4 q4 4 0 10 L84 44 Z" fill="#FF9AC1"/>'
            '<path d="M20 80 L34 94 L12 100 Z" fill="#F5D7B0"/><path d="M14 96 L12 100 L17 99 Z" fill="#2b2b2b"/>')


def _p_ruler():
    ticks = "".join(f'<path d="M{18 + 9 * k} 40 v{10 if k % 2 == 0 else 6}" stroke-width="2"/>' for k in range(8))
    return '<rect x="10" y="40" width="82" height="22" rx="3" fill="#FFE08A"/>' + ticks


def _p_stopwatch():
    return ('<rect x="44" y="8" width="12" height="10" rx="2" fill="#FF7F7F"/>'
            '<circle cx="50" cy="56" r="34" fill="#fff" stroke-width="5"/>'
            '<circle cx="50" cy="56" r="27" fill="#E3F3FF" stroke-width="2"/>'
            '<path d="M50 56 L50 36 M50 56 L64 64" stroke-width="4"/><circle cx="50" cy="56" r="3" fill="#2b2b2b"/>')


def _p_scale():
    return ('<path d="M50 20 V86 M34 90 H66" stroke-width="5"/><path d="M14 32 H86" stroke-width="4"/>'
            '<circle cx="50" cy="18" r="5" fill="#FFD54F"/>'
            '<path d="M14 32 L4 58 H24 Z M86 32 L76 58 H96 Z" fill="none" stroke-width="2.5"/>'
            '<path d="M2 58 q12 12 24 0 Z" fill="#A8D8FF"/><path d="M74 58 q12 12 24 0 Z" fill="#FF9AC1"/>')


def _p_ladder():
    rungs = "".join(f'<path d="M32 {20 + 16 * k} H68" stroke-width="4"/>' for k in range(5))
    return ('<path d="M30 6 L26 96 M70 6 L74 96" stroke="#B5835A" stroke-width="8"/>'
            '<path d="M30 6 L26 96 M70 6 L74 96" fill="none" stroke-width="2"/>' + rungs)


def _p_trophy():
    return ('<path d="M28 14 H72 V40 q0 22 -22 22 q-22 0 -22 -22 Z" fill="#FFD54F"/>'
            '<path d="M28 22 q-16 0 -14 14 q2 12 16 12 M72 22 q16 0 14 14 q-2 12 -16 12" fill="none" stroke-width="4"/>'
            '<path d="M44 62 h12 v14 h-12 Z" fill="#FFD54F"/><rect x="32" y="76" width="36" height="12" rx="3" fill="#B5835A"/>'
            '<path d="M50 24 l3 7 h7 l-6 4 l3 7 l-7 -4 l-7 4 l3 -7 l-6 -4 h7 Z" fill="#fff" stroke-width="1.5"/>')


def _p_book():
    return ('<path d="M50 24 Q30 14 8 20 V84 Q30 78 50 88 Z" fill="#A8D8FF"/>'
            '<path d="M50 24 Q70 14 92 20 V84 Q70 78 50 88 Z" fill="#C9A2F2"/>'
            '<path d="M18 34 q14 -4 24 2 M18 46 q14 -4 24 2 M58 36 q12 -6 24 -2 M58 48 q12 -6 24 -2" fill="none" stroke-width="2"/>')


def _p_lightbulb():
    return ('<path d="M50 8 q30 0 30 30 q0 16 -14 26 v10 h-32 v-10 q-14 -10 -14 -26 q0 -30 30 -30 Z" fill="#FFE97A"/>'
            '<rect x="36" y="74" width="28" height="14" rx="3" fill="#C8C8C8"/><path d="M42 94 h16" stroke-width="4"/>'
            '<path d="M42 56 q8 -14 16 0" fill="none" stroke-width="2.5"/>'
            '<path d="M8 20 l8 6 M92 20 l-8 6 M4 44 h9 M96 44 h-9" stroke-width="3"/>')


def _p_stethoscope():
    return ('<path d="M22 10 v26 q0 22 20 22 q20 0 20 -22 v-26" fill="none" stroke-width="5"/>'
            '<path d="M42 58 v14 q0 18 20 18 q14 0 16 -14" fill="none" stroke-width="5"/>'
            '<circle cx="78" cy="68" r="11" fill="#C8C8C8" stroke-width="4"/><circle cx="78" cy="68" r="5" fill="#fff"/>'
            '<circle cx="22" cy="10" r="4" fill="#FF7F7F"/><circle cx="62" cy="10" r="4" fill="#FF7F7F"/>')


def _p_heart():
    return '<path d="M50 88 C10 60 8 22 30 18 C42 16 48 26 50 32 C52 26 58 16 70 18 C92 22 90 60 50 88 Z" fill="#FF7F95"/>'


def _p_balloon():
    return ('<ellipse cx="54" cy="34" rx="26" ry="30" fill="#FF9AC1"/><path d="M50 64 l4 6 l4 -6 Z" fill="#FF9AC1"/>'
            '<path d="M54 70 q-10 12 0 22 q8 6 -4 8" fill="none" stroke-width="2"/>'
            '<path d="M40 22 q4 -8 12 -8" fill="none" stroke="#fff" stroke-width="4"/>')


def _p_flag():
    return ('<path d="M24 8 V96" stroke="#B5835A" stroke-width="7"/><path d="M24 8 V96" fill="none" stroke-width="1.5"/>'
            '<path d="M28 12 q20 -8 34 2 q14 10 30 2 v36 q-16 8 -30 -2 q-14 -10 -34 -2 Z" fill="#4CC98A"/>')


def _p_puzzle():
    return ('<path d="M14 30 h22 q-4 -16 14 -16 q18 0 14 16 h22 v22 q-16 -4 -16 14 q0 18 16 14 v22 h-72 Z" fill="#A98BEB"/>')


def _p_rocket():
    return ('<path d="M50 6 q24 20 20 62 h-40 q-4 -42 20 -62 Z" fill="#fff"/><circle cx="50" cy="38" r="9" fill="#A8D8FF"/>'
            '<path d="M30 54 l-14 20 h14 Z M70 54 l14 20 h-14 Z" fill="#FF7F7F"/>'
            '<path d="M40 68 q10 26 20 0 Z" fill="#FFB347"/>')


def _a_block(x, y, s, colours, glyph):
    front, top, side = colours
    d = round(s * 0.3)
    k = s / 20
    return (f'<path d="M{x} {y} l{d} {-d} h{s} l{-d} {d} Z" fill="{top}"/>'
            f'<path d="M{x + s} {y} l{d} {-d} v{s} l{-d} {d} Z" fill="{side}"/>'
            f'<rect x="{x}" y="{y}" width="{s}" height="{s}" rx="3" fill="{front}"/>'
            f'<g transform="translate({x} {y}) scale({k:.3f})"><path d="{glyph}" fill="none" '
            f'stroke-width="{3.5 / k:.2f}"/></g>')


def _p_calculator():
    keys = ""
    for r in range(4):
        for c in range(3):
            fill = "#FF7F7F" if (r, c) == (3, 2) else "#FFD54F" if c == 2 else "#fff"
            keys += f'<rect x="{28 + 16 * c}" y="{43 + 12 * r}" width="12" height="9" rx="2" fill="{fill}" stroke-width="2"/>'
    return ('<rect x="18" y="6" width="64" height="88" rx="10" fill="#A8D8FF"/>'
            '<rect x="27" y="14" width="46" height="21" rx="3" fill="#DFF3FF" stroke-width="2.5"/>'
            '<path d="M51 21 l3 -2 v12 M58 21 q1 -2 4 -2 q4 0 4 3.5 q0 3 -8 8.5 h9" fill="none" stroke-width="2.5"/>'
            + keys)


def _p_abacus():
    rows = [(32, "#FF7F7F", [24, 35, 46, 76]), (50, "#FFD54F", [24, 35, 65, 76]), (68, "#4CC98A", [24, 54, 65, 76])]
    beads = ""
    for y, fill, xs in rows:
        beads += f'<path d="M16 {y} H84" stroke-width="2.5"/>'
        beads += "".join(f'<ellipse cx="{x}" cy="{y}" rx="5.5" ry="7" fill="{fill}" stroke-width="2.5"/>' for x in xs)
    return ('<path d="M18 86 l-6 10 M82 86 l6 10" stroke="#B5835A" stroke-width="6"/>'
            '<rect x="8" y="12" width="84" height="76" rx="6" fill="#B5835A"/>'
            '<rect x="16" y="20" width="68" height="60" rx="2" fill="#FFE08A" stroke-width="2.5"/>' + beads)


def _p_protractor():
    ticks = "".join(f'<path d="M8 78 h{12 if a % 45 == 0 else 7}" stroke-width="2" transform="rotate({a} 50 78)"/>'
                    for a in range(15, 180, 15))
    return ('<path d="M6 78 A44 44 0 0 1 94 78 Z" fill="#FFE97A"/>' + ticks +
            '<path d="M30 78 A20 20 0 0 1 70 78 Z" fill="#fff" stroke-width="2.5"/>'
            '<circle cx="50" cy="78" r="3" fill="#2b2b2b" stroke="none"/>')


def _p_drawing_compass():
    return ('<path d="M47 22 L24 86" stroke-width="10"/><path d="M47 22 L24 86" stroke="#C8C8C8" stroke-width="5"/>'
            '<path d="M24 86 L21 96" stroke-width="3"/>'
            '<path d="M53 22 L72 70" stroke-width="10"/><path d="M53 22 L72 70" stroke="#C8C8C8" stroke-width="5"/>'
            '<path d="M76.7 68.3 L84.7 86.3 L75.3 89.8 L67.3 71.8 Z" fill="#FFD54F"/>'
            '<path d="M84.7 86.3 L83.3 96.5 L75.3 89.8 Z" fill="#F5D7B0"/>'
            '<path d="M50 4 V12" stroke-width="7"/><path d="M50 4 V12" stroke="#FF7F7F" stroke-width="3"/>'
            '<circle cx="50" cy="18" r="8" fill="#FF7F7F"/><circle cx="50" cy="18" r="2.5" fill="#2b2b2b" stroke="none"/>')


def _p_chalkboard():
    return ('<path d="M20 78 L12 96 M80 78 L88 96" stroke-width="9"/>'
            '<path d="M20 78 L12 96 M80 78 L88 96" stroke="#B5835A" stroke-width="4"/>'
            '<rect x="4" y="12" width="92" height="68" rx="4" fill="#B5835A"/>'
            '<rect x="12" y="20" width="76" height="50" rx="2" fill="#3E7D5A" stroke-width="2.5"/>'
            '<path d="M20 36 l5 -4 v22 M33 43 h11 M38.5 37.5 v11 M51 37 q1 -5 6.5 -5 q6.5 0 6.5 6 q0 5 -13 16 h14 '
            'M70 41 h10 M70 48 h10" fill="none" stroke="#fff" stroke-width="3"/>'
            '<rect x="62" y="72" width="14" height="5" rx="2" fill="#fff" stroke-width="2"/>')


def _p_eraser():
    return ('<g transform="rotate(-20 50 50)">'
            '<path d="M14 60 l4 8 h68 l-4 -8 Z" fill="#E87DA8"/>'
            '<rect x="14" y="32" width="72" height="30" rx="6" fill="#FF9AC1"/>'
            '<path d="M58 32 H80 q6 0 6 6 v18 q0 6 -6 6 H58 Z" fill="#A8D8FF"/>'
            '<path d="M22 40 h22" stroke="#fff" stroke-width="4"/></g>'
            '<circle cx="20" cy="88" r="3" fill="#FF9AC1" stroke-width="2"/>'
            '<circle cx="32" cy="92" r="2.5" fill="#FF9AC1" stroke-width="2"/>')


def _p_scissors():
    return ('<path d="M60 70 L26 10 q-5 -4 -6 3 L48 64 Z" fill="#C8C8C8"/>'
            '<path d="M40 70 L74 10 q5 -4 6 3 L52 64 Z" fill="#C8C8C8"/>'
            '<path d="M44 70 L38 74 M56 70 L62 74" stroke-width="6"/>'
            '<circle cx="32" cy="82" r="13" fill="#FF7F7F"/><circle cx="32" cy="82" r="6" fill="#fff"/>'
            '<circle cx="68" cy="82" r="13" fill="#FF7F7F"/><circle cx="68" cy="82" r="6" fill="#fff"/>'
            '<circle cx="50" cy="58" r="4" fill="#2b2b2b"/>')


def _p_glue():
    return ('<path d="M44 26 L48 6 h4 L56 26 Z" fill="#FFB347"/>'
            '<rect x="36" y="24" width="28" height="14" rx="3" fill="#FF7F7F"/>'
            '<rect x="24" y="36" width="52" height="58" rx="10" fill="#fff"/>'
            '<rect x="24" y="52" width="52" height="26" fill="#FFB347" stroke-width="2.5"/>'
            '<path d="M50 56 q-7 9 -7 13 a7 7 0 0 0 14 0 q0 -4 -7 -13 Z" fill="#fff" stroke-width="2.5"/>'
            '<path d="M32 44 v4" stroke="#C8C8C8" stroke-width="4"/>')


def _p_crayon():
    return ('<g transform="rotate(35 50 55)">'
            '<path d="M40 30 L46 12 q4 -4 8 0 L60 30 Z" fill="#A98BEB"/>'
            '<rect x="40" y="28" width="20" height="66" rx="3" fill="#A98BEB"/>'
            '<rect x="40" y="40" width="20" height="44" fill="#C9A2F2" stroke-width="2.5"/>'
            '<path d="M40 46 h20 M40 78 h20" stroke-width="2"/>'
            '<path d="M44 56 q3 -4 6 0 q3 4 6 0 M44 66 q3 -4 6 0 q3 4 6 0" fill="none" stroke-width="2"/></g>')


def _p_paintbrush():
    return ('<g transform="rotate(35 50 50)">'
            '<path d="M45 42 L43 92 q7 5 14 0 L55 42 Z" fill="#B5835A"/>'
            '<rect x="42" y="30" width="16" height="14" rx="2" fill="#C8C8C8"/>'
            '<path d="M42 30 q-3 -14 8 -26 q11 12 8 26 Z" fill="#4CC98A"/>'
            '<path d="M46 22 q0 -6 3 -10" fill="none" stroke="#fff" stroke-width="3"/></g>')


def _p_palette():
    return ('<path d="M50 10 C80 8 96 30 92 52 C88 72 70 68 66 80 C62 94 38 94 22 84 C4 70 6 28 26 16 '
            'C34 12 42 10 50 10 Z" fill="#F5D7B0"/>'
            '<circle cx="46" cy="74" r="7" fill="#fff"/>'
            '<circle cx="30" cy="34" r="8" fill="#FF7F7F" stroke-width="2.5"/>'
            '<circle cx="52" cy="25" r="8" fill="#FFD54F" stroke-width="2.5"/>'
            '<circle cx="73" cy="31" r="8" fill="#4CC98A" stroke-width="2.5"/>'
            '<circle cx="80" cy="52" r="7" fill="#A8D8FF" stroke-width="2.5"/>'
            '<circle cx="25" cy="58" r="8" fill="#C9A2F2" stroke-width="2.5"/>')


def _p_dice():
    pips = "".join(f'<circle cx="{x}" cy="{y}" r="4.5" fill="#2b2b2b" stroke="none"/>'
                   for x, y in [(25, 47), (53, 47), (39, 61), (25, 75), (53, 75)])
    return ('<path d="M14 36 L36 14 H86 L64 36 Z" fill="#DFF3FF"/>'
            '<path d="M64 36 L86 14 V64 L64 86 Z" fill="#A8D8FF"/>'
            '<rect x="14" y="36" width="50" height="50" rx="4" fill="#fff"/>' + pips +
            '<ellipse cx="50" cy="25" rx="5" ry="3" fill="#2b2b2b" stroke="none"/>'
            '<ellipse cx="70.5" cy="43" rx="2.6" ry="4.2" fill="#2b2b2b" stroke="none"/>'
            '<ellipse cx="79.5" cy="57" rx="2.6" ry="4.2" fill="#2b2b2b" stroke="none"/>')


def _p_clock():
    ticks = "".join(f'<path d="M50 34 v5" stroke-width="3" transform="rotate({a} 50 56)"/>' for a in range(0, 360, 90))
    return ('<path d="M28 84 l-8 10 M72 84 l8 10" stroke-width="5"/>'
            '<circle cx="24" cy="24" r="12" fill="#FFD54F"/><circle cx="76" cy="24" r="12" fill="#FFD54F"/>'
            '<path d="M50 20 v-8" stroke-width="4"/>'
            '<circle cx="50" cy="56" r="36" fill="#FF7F7F"/><circle cx="50" cy="56" r="27" fill="#fff" stroke-width="2.5"/>'
            + ticks + '<path d="M50 56 V40 M50 56 H64" stroke-width="4"/><circle cx="50" cy="56" r="3" fill="#2b2b2b"/>')


def _p_hourglass():
    return ('<path d="M26 16 H74 Q74 40 54 50 Q74 60 74 84 H26 Q26 60 46 50 Q26 40 26 16 Z" fill="#DFF3FF"/>'
            '<path d="M34 30 H66 Q62 40 52 47 H48 Q38 40 34 30 Z" fill="#FFD54F" stroke-width="2"/>'
            '<path d="M50 50 V68" stroke="#FFB347" stroke-width="2.5"/>'
            '<path d="M31 84 Q34 66 50 64 Q66 66 69 84 Z" fill="#FFD54F" stroke-width="2"/>'
            '<rect x="16" y="6" width="68" height="11" rx="4" fill="#B5835A"/>'
            '<rect x="16" y="83" width="68" height="11" rx="4" fill="#B5835A"/>')


def _p_calendar():
    return ('<rect x="10" y="16" width="80" height="78" rx="7" fill="#fff"/>'
            '<path d="M10 23 q0 -7 7 -7 H83 q7 0 7 7 V36 H10 Z" fill="#FF7F7F"/>'
            '<rect x="25" y="6" width="8" height="18" rx="4" fill="#C8C8C8"/>'
            '<rect x="67" y="6" width="8" height="18" rx="4" fill="#C8C8C8"/>'
            '<path d="M32 52 l7 -6 v36 M52 54 q1 -8 10 -8 q10 0 10 9 q0 8 -20 27 h22" fill="none" stroke-width="5"/>')


def _p_backpack():
    return ('<path d="M40 18 q10 -16 20 0" fill="none" stroke-width="5"/>'
            '<path d="M20 36 q0 -22 30 -22 q30 0 30 22 V84 q0 8 -8 8 H28 q-8 0 -8 -8 Z" fill="#4CC98A"/>'
            '<path d="M24 42 q26 10 52 0" fill="none" stroke-width="2.5"/>'
            '<path d="M30 60 H70 V80 q0 6 -6 6 H36 q-6 0 -6 -6 Z" fill="#9BE08F"/>'
            '<rect x="45" y="54" width="10" height="12" rx="2" fill="#FFD54F" stroke-width="2.5"/>'
            '<path d="M30 26 q4 -6 10 -7" fill="none" stroke="#fff" stroke-width="4"/>')


def _p_notebook():
    rings = "".join(f'<ellipse cx="21" cy="{18 + 11 * k}" rx="8" ry="3" fill="none" stroke-width="2.5"/>' for k in range(7))
    return ('<rect x="20" y="8" width="68" height="86" rx="5" fill="#A8D8FF"/>'
            '<rect x="38" y="24" width="38" height="20" rx="3" fill="#fff" stroke-width="2.5"/>'
            '<path d="M44 34 h26" stroke-width="2.5"/>' + rings)


def _p_sticky_note():
    return ('<g transform="rotate(-6 50 50)">'
            '<path d="M14 14 H86 V66 L66 86 H14 Z" fill="#FFE97A"/>'
            '<path d="M86 66 L66 86 V70 q0 -4 4 -4 Z" fill="#FFD54F"/>'
            '<path d="M24 32 h44 M24 46 h40 M24 60 h28" stroke-width="2.5"/></g>')


def _p_magnet():
    return ('<path d="M18 10 V52 a32 32 0 0 0 64 0 V10 H62 V52 a12 12 0 0 1 -24 0 V10 Z" fill="#FF7F7F"/>'
            '<rect x="18" y="10" width="20" height="14" fill="#C8C8C8"/>'
            '<rect x="62" y="10" width="20" height="14" fill="#C8C8C8"/>'
            '<path d="M25 58 q2 14 12 20" fill="none" stroke="#fff" stroke-width="4"/>'
            '<path d="M10 8 l-6 -4 M8 20 h-6 M90 8 l6 -4 M92 20 h6" stroke-width="3"/>')


def _p_globe():
    return ('<path d="M23 71 A38 38 0 0 0 77 17" fill="none" stroke-width="9"/>'
            '<path d="M23 71 A38 38 0 0 0 77 17" fill="none" stroke="#B5835A" stroke-width="4"/>'
            '<circle cx="50" cy="44" r="31" fill="#A8D8FF"/>'
            '<path d="M30 28 q10 -10 20 -2 q4 8 -4 12 q-4 8 -12 4 q-8 -6 -4 -14 Z" fill="#4CC98A" stroke-width="2.5"/>'
            '<path d="M58 46 q10 -4 14 4 q2 10 -6 16 q-8 2 -8 -8 q-4 -6 0 -12 Z" fill="#4CC98A" stroke-width="2.5"/>'
            '<path d="M36 60 q6 -2 8 4" fill="none" stroke-width="2.5"/>'
            '<path d="M50 82 V90" stroke-width="6"/>'
            '<rect x="30" y="88" width="40" height="8" rx="4" fill="#B5835A"/>')


def _p_microscope():
    return ('<path d="M62 84 Q80 60 58 32" fill="none" stroke-width="16"/>'
            '<path d="M62 84 Q80 60 58 32" fill="none" stroke="#A98BEB" stroke-width="10"/>'
            '<rect x="14" y="82" width="66" height="13" rx="5" fill="#A98BEB"/>'
            '<g transform="rotate(-25 46 36)">'
            '<rect x="38" y="62" width="12" height="8" rx="2" fill="#C8C8C8"/>'
            '<rect x="35" y="18" width="18" height="46" rx="4" fill="#fff"/>'
            '<rect x="37" y="5" width="14" height="14" rx="2" fill="#C8C8C8"/></g>'
            '<rect x="20" y="66" width="50" height="7" rx="2" fill="#C8C8C8"/>'
            '<rect x="30" y="62" width="22" height="4" fill="#A8D8FF" stroke-width="2"/>'
            '<circle cx="70" cy="52" r="6" fill="#FFD54F"/>')


def _p_telescope():
    return ('<path d="M48 54 L28 96 M48 54 L68 96 M48 54 V96" stroke-width="8"/>'
            '<path d="M48 54 L28 96 M48 54 L68 96 M48 54 V96" stroke="#B5835A" stroke-width="3.5"/>'
            '<g transform="rotate(-30 50 44)">'
            '<rect x="6" y="38" width="12" height="12" rx="2" fill="#C8C8C8"/>'
            '<rect x="14" y="34" width="60" height="20" rx="4" fill="#A8D8FF"/>'
            '<rect x="70" y="30" width="16" height="28" rx="3" fill="#A98BEB"/>'
            '<path d="M24 39 h30" stroke="#fff" stroke-width="4"/></g>'
            '<circle cx="48" cy="52" r="5" fill="#FFD54F"/>'
            '<path d="M18 8 v10 M13 13 h10" stroke-width="2.5"/>')


def _p_test_tube():
    return ('<g transform="rotate(20 50 50)">'
            '<path d="M38 10 V78 a12 12 0 0 0 24 0 V10 Z" fill="#fff"/>'
            '<path d="M38 50 V78 a12 12 0 0 0 24 0 V50 Z" fill="#4CC98A" stroke-width="2.5"/>'
            '<path d="M38 10 V78 a12 12 0 0 0 24 0 V10" fill="none"/>'
            '<rect x="33" y="5" width="34" height="8" rx="3" fill="#fff"/>'
            '<circle cx="46" cy="64" r="3" fill="#fff" stroke-width="2"/>'
            '<circle cx="54" cy="76" r="4" fill="#fff" stroke-width="2"/>'
            '<circle cx="50" cy="38" r="3" fill="#fff" stroke-width="2"/></g>')


def _p_beaker():
    body = "M16 10 H80 V84 q0 8 -8 8 H30 q-8 0 -8 -8 V22 Q22 12 16 10 Z"
    return (f'<path d="{body}" fill="#fff"/>'
            '<path d="M22 46 H80 V84 q0 8 -8 8 H30 q-8 0 -8 -8 Z" fill="#C9A2F2" stroke-width="2.5"/>'
            f'<path d="{body}" fill="none"/>'
            '<path d="M66 26 h14 M72 36 h8 M66 46 h14 M72 56 h8 M66 66 h14" stroke-width="2.5"/>'
            '<circle cx="36" cy="64" r="4" fill="#fff" stroke-width="2"/>'
            '<circle cx="48" cy="76" r="3" fill="#fff" stroke-width="2"/>'
            '<circle cx="40" cy="36" r="3" fill="#fff" stroke-width="2"/>')


def _p_atom():
    orbits = "".join(f'<ellipse cx="50" cy="50" rx="42" ry="15" fill="none" stroke-width="3.5" '
                     f'transform="rotate({a} 50 50)"/>' for a in (0, 60, 120))
    return (orbits + '<circle cx="50" cy="50" r="10" fill="#FF7F7F"/>'
            '<circle cx="8" cy="50" r="5" fill="#A8D8FF" stroke-width="2.5"/>'
            '<circle cx="71" cy="86.4" r="5" fill="#FFD54F" stroke-width="2.5"/>'
            '<circle cx="71" cy="13.6" r="5" fill="#4CC98A" stroke-width="2.5"/>')


def _p_bar_chart():
    return ('<rect x="22" y="58" width="16" height="30" fill="#A8D8FF"/>'
            '<rect x="44" y="38" width="16" height="50" fill="#FFD54F"/>'
            '<rect x="66" y="18" width="16" height="70" fill="#FF7F7F"/>'
            '<path d="M12 8 V88 H94" fill="none" stroke-width="4"/>')


def _p_pie_chart():
    return ('<circle cx="47" cy="54" r="38" fill="#A8D8FF"/>'
            '<path d="M47 54 L85 54 A38 38 0 0 1 20.1 80.9 Z" fill="#FF7F7F"/>'
            '<path d="M52 48 V10 A38 38 0 0 1 90 48 Z" fill="#FFD54F"/>'
            '<path d="M26 36 q4 -8 12 -12" fill="none" stroke="#fff" stroke-width="4"/>')


def _p_number_blocks():
    one = "M8 6 L11 4 V16"
    two = "M6 7 q1 -3 4 -3 q4 0 4 3.5 q0 3 -8 8.5 h8"
    three = "M6 4.5 h8 l-4 4.5 q5 0 5 3.5 q0 3.5 -5 3.5 q-3 0 -4 -2"
    return (_a_block(6, 58, 34, ("#FF7F7F", "#FFB3B3", "#E86A6A"), one)
            + _a_block(46, 58, 34, ("#A8D8FF", "#DFF3FF", "#7FBCEB"), two)
            + _a_block(28, 18, 34, ("#FFD54F", "#FFE97A", "#F0B93A"), three))


def _p_abc_blocks():
    a = "M5 16 L10 4 L15 16 M7 12 h6"
    b = "M6 16 V4 h4.5 q3.5 0 3.5 3 q0 3 -3.5 3 H6 M10.5 10 q4 0 4 3 q0 3 -4 3 H6"
    c = "M15 6 q-2 -2 -5 -2 q-5 0 -5 6 q0 6 5 6 q3 0 5 -2"
    return (_a_block(6, 58, 34, ("#4CC98A", "#9BE08F", "#3AA873"), a)
            + _a_block(46, 58, 34, ("#C9A2F2", "#E2CCFA", "#A98BEB"), b)
            + _a_block(28, 18, 34, ("#FFB347", "#FFE08A", "#E8963A"), c))


def _p_set_square():
    ticks = "".join(f'<path d="M{22 + 8 * k} 90 v{-7 if k % 2 == 0 else -4}" stroke-width="2"/>' for k in range(8))
    return ('<path d="M12 90 V10 L90 90 Z" fill="#9BE08F"/>'
            '<path d="M24 76 V40 L60 76 Z" fill="#fff" stroke-width="2.5"/>' + ticks)


def _p_pencil_case():
    teeth = "".join(f'<path d="M{18 + 5 * k} 39 v5" stroke-width="1.5"/>' for k in range(13))
    return ('<g transform="rotate(10 62 20)"><rect x="56" y="4" width="14" height="32" rx="2" fill="#FFE08A"/>'
            '<path d="M56 12 h5 M56 20 h7 M56 28 h5" stroke-width="2"/></g>'
            '<path d="M26 34 L36 8 L44 11 L36 36 Z" fill="#FFD54F"/>'
            '<path d="M36 8 L42 0.5 L44 11 Z" fill="#F5D7B0"/>'
            '<path d="M10 42 q0 -12 12 -12 H78 q12 0 12 12 V78 q0 14 -14 14 H24 q-14 0 -14 -14 Z" fill="#C9A2F2"/>'
            + teeth + '<path d="M14 42 H86" stroke-width="2.5"/>'
            '<rect x="74" y="42" width="7" height="16" rx="3" fill="#FFD54F" stroke-width="2.5"/>'
            '<path d="M50 80 C34 70 34 58 42 58 C46 58 49 61 50 64 C51 61 54 58 58 58 C66 58 66 70 50 80 Z" '
            'fill="#FF9AC1" stroke-width="2.5"/>')


def _p_stapler():
    return ('<path d="M6 76 H94 V86 q0 6 -6 6 H12 q-6 0 -6 -6 Z" fill="#C8C8C8"/>'
            '<rect x="16" y="64" width="72" height="10" rx="2" fill="#C8C8C8" stroke-width="2.5"/>'
            '<path d="M10 70 Q10 50 30 48 L80 40 Q95 40 93 56 L91 64 Q90 68 86 68 H10 Z" fill="#FF7F7F"/>'
            '<circle cx="18" cy="64" r="4" fill="#fff" stroke-width="2.5"/>'
            '<path d="M32 54 Q56 49 80 46" fill="none" stroke="#fff" stroke-width="4"/>'
            '<path d="M60 26 v-8 h22 v8" fill="none" stroke="#C8C8C8" stroke-width="7"/>'
            '<path d="M60 26 v-8 h22 v8" fill="none" stroke-width="2"/>')


def _p_paperclip():
    clip = "M40 34 V64 a8 8 0 0 0 16 0 V22 a16 16 0 0 0 -32 0 V66 a24 24 0 0 0 48 0 V30"
    return (f'<g transform="rotate(25 48 50)"><path d="{clip}" fill="none" stroke-width="10"/>'
            f'<path d="{clip}" fill="none" stroke="#A8D8FF" stroke-width="5"/></g>')


def _p_pushpin():
    return ('<g transform="rotate(30 50 50)">'
            '<path d="M50 54 V96" stroke-width="7"/><path d="M50 54 V95" stroke="#C8C8C8" stroke-width="3"/>'
            '<path d="M40 16 L44 42 H56 L60 16 Z" fill="#FF7F7F"/>'
            '<rect x="28" y="40" width="44" height="14" rx="7" fill="#FF7F7F"/>'
            '<rect x="33" y="6" width="34" height="12" rx="6" fill="#FF7F7F"/>'
            '<path d="M39 11 h8" stroke="#fff" stroke-width="3"/></g>')


def _p_bookmark():
    return ('<path d="M28 6 H72 V94 L50 76 L28 94 Z" fill="#FF9AC1"/>'
            '<path d="M50 24 l5 10 h11 l-9 7 l4 11 l-11 -7 l-11 7 l4 -11 l-9 -7 h11 Z" fill="#FFD54F" stroke-width="2.5"/>'
            '<path d="M36 64 h28" stroke-width="2.5"/>')


def _p_diploma():
    return ('<g transform="rotate(-30 50 50)">'
            '<rect x="8" y="38" width="84" height="24" rx="12" fill="#fff"/>'
            '<ellipse cx="86" cy="50" rx="6" ry="12" fill="#F5D7B0"/>'
            '<path d="M86 50 q3 -4 0 -6" fill="none" stroke-width="2"/>'
            '<rect x="44" y="37" width="12" height="26" fill="#FF7F7F" stroke-width="2.5"/></g>'
            '<path d="M47 54 L38 82 L44 79 L46 86 L54 58 Z" fill="#FF7F7F" stroke-width="2.5"/>'
            '<path d="M53 54 L62 82 L56 79 L54 86 L46 58 Z" fill="#FF7F7F" stroke-width="2.5"/>'
            '<circle cx="50" cy="51" r="7" fill="#FFD54F" stroke-width="2.5"/>')


def _p_gold_star():
    return ('<path d="M50 8 L61.8 35.8 L91.8 38.4 L69 58.2 L75.9 87.6 L50 72 L24.1 87.6 L31 58.2 L8.2 38.4 '
            'L38.2 35.8 Z" fill="#FFD54F" stroke-width="3.5"/>'
            '<path d="M34 44 L42 42" stroke="#fff" stroke-width="4"/>'
            '<path d="M86 10 v10 M81 15 h10 M12 74 v8 M8 78 h8" stroke-width="2.5"/>')


def _p_laptop():
    return ('<path d="M18 20 h64 q4 0 4 4 v44 h-72 v-44 q0 -4 4 -4 Z" fill="#C8C8C8"/>'
            '<rect x="21" y="26" width="58" height="36" rx="2" fill="#A8D8FF"/>'
            '<path d="M28 36 q6 -6 14 -4" fill="none" stroke="#fff" stroke-width="4"/>'
            '<path d="M4 68 h92 l-6 14 h-80 Z" fill="#C8C8C8"/><path d="M40 75 h20" stroke-width="2.5"/>')


def _p_keyboard():
    keys = "".join(f'<rect x="{10 + 12 * k}" y="{37 + 12 * r}" width="9" height="8" rx="1.5" fill="#fff" stroke-width="2"/>'
                   for r in range(2) for k in range(7))
    return ('<rect x="4" y="30" width="92" height="44" rx="6" fill="#A98BEB"/>' + keys +
            '<rect x="28" y="61" width="44" height="8" rx="1.5" fill="#fff" stroke-width="2"/>')


def _p_computer_mouse():
    return ('<path d="M50 30 q0 -14 14 -18 q14 -4 14 -10" fill="none" stroke-width="3"/>'
            '<path d="M50 30 q24 0 24 26 v10 q0 26 -24 26 q-24 0 -24 -26 v-10 q0 -26 24 -26 Z" fill="#DFF3FF"/>'
            '<path d="M26 54 h48 M50 30 v24" fill="none" stroke-width="2.5"/>'
            '<rect x="46" y="36" width="8" height="12" rx="4" fill="#FF9AC1" stroke-width="2"/>'
            '<path d="M33 64 q0 10 6 16" fill="none" stroke="#fff" stroke-width="4"/>')


def _p_floppy_disk():
    return ('<path d="M10 10 h66 l14 14 v66 h-80 Z" fill="#A98BEB"/>'
            '<rect x="28" y="10" width="40" height="26" fill="#C8C8C8"/>'
            '<rect x="54" y="15" width="8" height="16" rx="1" fill="#fff" stroke-width="2"/>'
            '<rect x="22" y="50" width="56" height="40" fill="#fff"/>'
            '<path d="M30 62 h40 M30 74 h28" stroke="#FF7F7F" stroke-width="3"/>')


def _p_microchip():
    pins = "".join(f'<path d="M{33 + 11.3 * k:.1f} 10 v14 M{33 + 11.3 * k:.1f} 76 v14 '
                   f'M10 {33 + 11.3 * k:.1f} h14 M76 {33 + 11.3 * k:.1f} h14" stroke-width="4"/>' for k in range(4))
    return (pins + '<rect x="22" y="22" width="56" height="56" rx="6" fill="#4CC98A"/>'
            '<rect x="37" y="37" width="26" height="26" rx="3" fill="#FFD54F" stroke-width="2.5"/>'
            '<circle cx="30" cy="30" r="3" fill="#fff" stroke-width="1.5"/>')


def _p_gear():
    teeth = "".join(f'<rect x="42" y="6" width="16" height="22" rx="3" fill="#C8C8C8" transform="rotate({45 * k} 50 50)"/>'
                    for k in range(8))
    return (teeth + '<circle cx="50" cy="50" r="32" fill="#C8C8C8"/>'
            '<circle cx="50" cy="50" r="12" fill="#fff"/>'
            '<path d="M30 40 q4 -10 14 -14" fill="none" stroke="#fff" stroke-width="4"/>')


def _p_wrench():
    return ('<g transform="rotate(45 50 50)">'
            '<path d="M42 6 V18 H58 V6 q14 4 14 18 q0 16 -14 20 v40 q0 7 -8 7 q-8 0 -8 -7 v-40 '
            'q-14 -4 -14 -20 q0 -14 14 -18 Z" fill="#C8C8C8"/>'
            '<circle cx="50" cy="80" r="3.5" fill="#fff" stroke-width="2"/></g>')


def _p_screwdriver():
    return ('<g transform="rotate(40 50 50)">'
            '<rect x="45" y="10" width="10" height="46" fill="#C8C8C8"/>'
            '<path d="M45 10 h10 v-4 h-10 Z" fill="#2b2b2b"/>'
            '<rect x="35" y="52" width="30" height="42" rx="10" fill="#FF7F7F"/>'
            '<path d="M44 62 v22 M56 62 v22" stroke-width="2.5"/></g>')


def _p_hammer():
    return ('<rect x="44" y="30" width="12" height="64" rx="5" fill="#B5835A"/>'
            '<path d="M24 16 h44 q12 0 22 -8 q-2 20 -22 26 h-44 Z" fill="#C8C8C8"/>'
            '<rect x="10" y="12" width="16" height="26" rx="3" fill="#C8C8C8"/>'
            '<path d="M32 22 h24" stroke="#fff" stroke-width="3.5"/>')


def _p_toolbox():
    return ('<path d="M34 30 v-14 h32 v14" fill="none" stroke-width="6"/>'
            '<rect x="8" y="28" width="84" height="60" rx="5" fill="#FF7F7F"/>'
            '<path d="M8 50 h84" stroke-width="3"/>'
            '<rect x="42" y="44" width="16" height="13" rx="2" fill="#FFD54F"/>'
            '<path d="M16 38 h20" stroke="#fff" stroke-width="4"/>')


def _p_map():
    return ('<path d="M8 20 L36 12 L64 20 L92 12 V80 L64 88 L36 80 L8 88 Z" fill="#FFE08A"/>'
            '<path d="M14 40 q10 -14 18 -4 q4 10 -6 14 q-10 2 -12 -10 Z" fill="#9BE08F" stroke-width="2"/>'
            '<path d="M36 12 V80 M64 20 V88" stroke-width="2.5"/>'
            '<path d="M18 74 q14 -22 30 -10 q14 12 22 -14 q4 -12 10 -16" fill="none" stroke="#FF7F7F" '
            'stroke-width="3.5" stroke-dasharray="5 6"/>'
            '<path d="M76 22 l10 10 M86 22 l-10 10" stroke="#FF7F7F" stroke-width="5"/>')


def _p_compass_rose():
    return ('<circle cx="50" cy="50" r="30" fill="#DFF3FF"/>'
            '<path d="M50 50 L72 28 L56 50 Z M50 50 L72 72 L50 56 Z M50 50 L28 72 L44 50 Z M50 50 L28 28 L50 44 Z" '
            'fill="#C8C8C8" stroke-width="2"/>'
            '<path d="M50 4 L58 42 L96 50 L58 58 L50 96 L42 58 L4 50 L42 42 Z" fill="#fff"/>'
            '<path d="M50 4 L58 42 L50 50 L42 42 Z" fill="#FF7F7F"/>'
            '<circle cx="50" cy="50" r="4" fill="#2b2b2b"/>')


def _p_signpost():
    return ('<path d="M50 10 V92" stroke-width="11"/><path d="M50 10 V92" stroke="#B5835A" stroke-width="6"/>'
            '<path d="M32 94 h36" stroke-width="4"/>'
            '<path d="M28 14 h54 l10 11 l-10 11 h-54 Z" fill="#4CC98A"/>'
            '<path d="M72 44 h-54 l-10 11 l10 11 h54 Z" fill="#FFD54F"/>')


def _p_traffic_cone():
    return ('<path d="M42 12 q8 -4 16 0 l20 70 h-56 Z" fill="#FFB347"/>'
            '<path d="M35 34 H65 L69 50 H31 Z" fill="#fff"/>'
            '<path d="M28 60 H72 L75 72 H25 Z" fill="#fff"/>'
            '<rect x="8" y="80" width="84" height="12" rx="3" fill="#FFB347"/>')


def _p_maze():
    return ('<rect x="10" y="10" width="80" height="80" rx="4" fill="#DFF3FF" stroke="none"/>'
            '<path d="M10 26 V90 H74 M90 74 V10 H26" fill="none" stroke-width="5"/>'
            '<path d="M26 26 V74 H58 M42 10 V26 H74 V58 M42 42 V58 H58 V42" fill="none" stroke-width="5"/>'
            '<circle cx="18" cy="17" r="5" fill="#4CC98A" stroke-width="2"/>'
            '<path d="M82 78 l2 5 h5 l-4 3 l2 5 l-5 -3 l-5 3 l2 -5 l-4 -3 h5 Z" fill="#FFD54F" stroke-width="1.5"/>')


def _p_rope():
    coil = ("M50 50 A4 4 0 0 1 58 50 A8 8 0 0 1 42 50 A12 12 0 0 1 66 50 A16 16 0 0 1 34 50 "
            "A20 20 0 0 1 74 50 A24 24 0 0 1 26 50 A28 28 0 0 1 82 50 q0 26 -8 40")
    return (f'<path d="{coil}" fill="none" stroke-width="11"/>'
            f'<path d="{coil}" fill="none" stroke="#F5D7B0" stroke-width="6"/>'
            '<path d="M71 87 l6 4 M73 82 l6 3" stroke-width="2"/>')


def _p_chain():
    ring = 'fill="none" stroke-width="10"/>'
    inner = 'fill="none" stroke="#C8C8C8" stroke-width="4.5"/>'
    return ('<g transform="rotate(-30 50 50)">'
            f'<ellipse cx="24" cy="50" rx="17" ry="11" {ring}<ellipse cx="24" cy="50" rx="17" ry="11" {inner}'
            f'<ellipse cx="76" cy="50" rx="17" ry="11" {ring}<ellipse cx="76" cy="50" rx="17" ry="11" {inner}'
            '<rect x="33" y="44" width="34" height="12" rx="6" fill="#C8C8C8"/>'
            '<path d="M41 50 h18" stroke-width="2.5"/></g>')


def _p_bucket():
    return ('<path d="M18 32 Q50 -12 82 32" fill="none" stroke-width="4"/>'
            '<path d="M14 30 h72 l-8 60 h-56 Z" fill="#A8D8FF"/>'
            '<path d="M18 58 h64" stroke-width="2.5"/>'
            '<ellipse cx="50" cy="30" rx="36" ry="8" fill="#DFF3FF"/>'
            '<path d="M24 44 l3 34" stroke="#fff" stroke-width="4"/>')


def _p_funnel():
    return ('<path d="M8 16 h84 l-34 40 v34 h-16 v-34 Z" fill="#FFB347"/>'
            '<ellipse cx="50" cy="16" rx="42" ry="7" fill="#FFE08A"/>'
            '<path d="M24 28 l14 16" stroke="#fff" stroke-width="4"/>')


def _p_faucet():
    return ('<rect x="4" y="28" width="16" height="32" rx="3" fill="#C8C8C8"/>'
            '<path d="M44 36 v-14" stroke-width="6"/>'
            '<rect x="28" y="12" width="32" height="10" rx="5" fill="#FF7F7F"/>'
            '<path d="M20 36 h40 q20 0 20 20 v10 h-16 v-8 q0 -6 -6 -6 h-38 Z" fill="#C8C8C8"/>'
            '<path d="M26 42 h28" stroke="#fff" stroke-width="3"/>'
            '<path d="M72 74 q-7 10 -7 14 a7 7 0 0 0 14 0 q0 -4 -7 -14 Z" fill="#A8D8FF"/>')


def _p_pipe():
    bend = "M10 34 H44 Q66 34 66 56 V90"
    return (f'<path d="{bend}" fill="none" stroke-width="27" stroke-linecap="butt"/>'
            f'<path d="{bend}" fill="none" stroke="#4CC98A" stroke-width="21" stroke-linecap="butt"/>'
            '<path d="M22 29 H40" stroke="#fff" stroke-width="4"/>'
            '<rect x="4" y="16" width="12" height="36" rx="2" fill="#9BE08F"/>'
            '<rect x="48" y="84" width="36" height="12" rx="2" fill="#9BE08F"/>')


def _p_coins():
    stack = "".join(f'<path d="M12 {y} v8 a22 7 0 0 0 44 0 v-8 Z" fill="#FFD54F"/>'
                    f'<ellipse cx="34" cy="{y}" rx="22" ry="7" fill="#FFE97A"/>' for y in (82, 71, 60, 49))
    return (stack + '<circle cx="74" cy="60" r="20" fill="#FFD54F"/>'
            '<circle cx="74" cy="60" r="13" fill="#FFE97A" stroke-width="2.5"/>'
            '<path d="M66 54 q2 -6 8 -7" fill="none" stroke="#fff" stroke-width="3.5"/>')


def _p_piggy_bank():
    return ('<rect x="26" y="66" width="12" height="22" rx="4" fill="#FF9AC1"/>'
            '<rect x="60" y="66" width="12" height="22" rx="4" fill="#FF9AC1"/>'
            '<path d="M86 52 q12 -2 8 -12 q-4 -6 -8 0" fill="none" stroke-width="3"/>'
            '<path d="M26 34 l-2 -18 l18 10 Z" fill="#FF9AC1"/>'
            '<ellipse cx="52" cy="54" rx="36" ry="28" fill="#FF9AC1"/>'
            '<ellipse cx="16" cy="58" rx="8" ry="11" fill="#FF7F95"/>'
            '<circle cx="14" cy="54" r="1.8" fill="#2b2b2b" stroke="none"/><circle cx="14" cy="62" r="1.8" fill="#2b2b2b" stroke="none"/>'
            '<circle cx="32" cy="46" r="3" fill="#2b2b2b" stroke="none"/>'
            '<path d="M46 31 h18" stroke-width="5"/>'
            '<ellipse cx="55" cy="14" rx="7" ry="10" fill="#FFD54F"/>'
            '<path d="M64 42 q10 2 14 10" fill="none" stroke="#fff" stroke-width="4"/>')


def _p_key():
    return ('<g transform="rotate(-30 50 50)">'
            '<path d="M44 44 h48 v12 h-6 v12 h-8 v-12 h-6 v8 h-8 v-8 h-20 Z" fill="#FFD54F"/>'
            '<circle cx="28" cy="50" r="20" fill="#FFD54F"/><circle cx="22" cy="50" r="7" fill="#fff"/>'
            '<path d="M24 36 q10 -2 16 6" fill="none" stroke="#fff" stroke-width="3.5"/></g>')


def _p_padlock():
    shackle = "M30 46 V30 q0 -20 20 -20 q20 0 20 20 V46"
    return (f'<path d="{shackle}" fill="none" stroke-width="13"/>'
            f'<path d="{shackle}" fill="none" stroke="#C8C8C8" stroke-width="7"/>'
            '<rect x="18" y="44" width="64" height="48" rx="8" fill="#FFD54F"/>'
            '<circle cx="50" cy="62" r="6" fill="#2b2b2b"/><path d="M47 64 h6 l2 14 h-10 Z" fill="#2b2b2b"/>'
            '<path d="M26 54 v14" stroke="#fff" stroke-width="4"/>')


def _p_envelope():
    return ('<rect x="8" y="22" width="84" height="58" rx="4" fill="#DFF3FF"/>'
            '<path d="M10 78 L38 52 M90 78 L62 52" fill="none" stroke-width="2.5"/>'
            '<path d="M8 26 L50 56 L92 26" fill="#fff"/>'
            '<path d="M50 64 C38 56 40 48 46 48 C48 48 50 50 50 52 C50 50 52 48 54 48 C60 48 62 56 50 64 Z" '
            'fill="#FF7F7F" stroke-width="2"/>')


def _p_flashlight():
    return ('<path d="M64 32 L96 16 V84 L64 68 Z" fill="#FFE97A" stroke="none"/>'
            '<path d="M76 26 l14 -6 M80 50 h14 M76 74 l14 6" stroke="#FFB347" stroke-width="3"/>'
            '<rect x="4" y="40" width="46" height="20" rx="4" fill="#A98BEB"/>'
            '<path d="M48 40 L62 30 V70 L48 60 Z" fill="#A98BEB"/>'
            '<ellipse cx="62" cy="50" rx="4" ry="20" fill="#FFE97A"/>'
            '<rect x="20" y="35" width="12" height="6" rx="2" fill="#FF7F7F" stroke-width="2"/>')


def _p_binoculars():
    return ('<rect x="40" y="34" width="20" height="14" rx="3" fill="#C8C8C8"/>'
            '<rect x="18" y="12" width="18" height="16" rx="3" fill="#C8C8C8"/>'
            '<rect x="64" y="12" width="18" height="16" rx="3" fill="#C8C8C8"/>'
            '<rect x="10" y="24" width="34" height="46" rx="10" fill="#A98BEB"/>'
            '<rect x="56" y="24" width="34" height="46" rx="10" fill="#A98BEB"/>'
            '<circle cx="27" cy="72" r="17" fill="#A98BEB"/><circle cx="27" cy="72" r="11" fill="#A8D8FF"/>'
            '<circle cx="73" cy="72" r="17" fill="#A98BEB"/><circle cx="73" cy="72" r="11" fill="#A8D8FF"/>'
            '<path d="M21 68 q2 -4 6 -5 M67 68 q2 -4 6 -5" fill="none" stroke="#fff" stroke-width="3.5"/>')


def _p_stack_of_plates():
    colours = ("#A8D8FF", "#fff", "#FF9AC1", "#fff", "#A8D8FF")
    plates = "".join(f'<path d="M8 {80 - 11 * k} h84 q-4 9 -16 9 h-52 q-12 0 -16 -9 Z" fill="{c}"/>'
                     for k, c in enumerate(colours))
    return (plates + '<ellipse cx="50" cy="36" rx="42" ry="9" fill="#A8D8FF"/>'
            '<ellipse cx="50" cy="36" rx="25" ry="5" fill="#DFF3FF" stroke-width="2"/>')


def _p_ticket():
    return ('<path d="M8 28 h84 v14 a8 8 0 0 0 0 16 v14 h-84 v-14 a8 8 0 0 0 0 -16 Z" fill="#FFB347"/>'
            '<path d="M70 32 V68" stroke-width="2.5" stroke-dasharray="4 5"/>'
            '<path d="M38 34 l4 9 h10 l-8 6 l4 10 l-10 -6 l-10 6 l4 -10 l-8 -6 h10 Z" fill="#FFE97A" stroke-width="2"/>')


def _p_tree_diagram():
    edges = '<path d="M50 16 L28 48 M50 16 L72 48 M28 48 L14 82 M28 48 L40 82 M72 48 L60 82 M72 48 L86 82" stroke-width="3"/>'
    nodes = [(50, 16, "#FFB347"), (28, 48, "#A8D8FF"), (72, 48, "#A8D8FF"),
             (14, 82, "#9BE08F"), (40, 82, "#9BE08F"), (60, 82, "#9BE08F"), (86, 82, "#9BE08F")]
    return edges + "".join(f'<circle cx="{x}" cy="{y}" r="10" fill="{c}"/>' for x, y, c in nodes)


def _p_network_graph():
    nodes = [(20, 26, "#FF9AC1"), (58, 14, "#FFD54F"), (86, 42, "#A8D8FF"),
             (68, 82, "#9BE08F"), (22, 76, "#C9A2F2"), (48, 48, "#FFB347")]
    edges = [(0, 1), (1, 2), (2, 3), (3, 4), (4, 0), (0, 5), (5, 3), (1, 5), (5, 2)]
    lines = "".join(f'M{nodes[a][0]} {nodes[a][1]} L{nodes[b][0]} {nodes[b][1]} ' for a, b in edges)
    return (f'<path d="{lines}" stroke-width="3"/>' +
            "".join(f'<circle cx="{x}" cy="{y}" r="10" fill="{c}"/>' for x, y, c in nodes))


def _p_bridge():
    posts = "".join(f'<path d="M{x} 24 V36" stroke-width="3"/>' for x in range(10, 95, 12))
    return ('<path d="M24 92 q7 -5 14 0 t14 0 t14 0 t14 0" fill="none" stroke="#A8D8FF" stroke-width="5"/>'
            + posts + '<path d="M6 24 H94" stroke-width="4"/>'
            '<path d="M4 36 H96 V88 H82 Q82 54 50 54 Q18 54 18 88 H4 Z" fill="#F5D7B0"/>'
            '<path d="M4 44 H96" stroke-width="2.5"/>'
            '<path d="M8 60 h8 M84 70 h8 M10 76 h6" stroke-width="2"/>')


def _p_train():
    return ('<circle cx="40" cy="10" r="6" fill="#fff"/><circle cx="50" cy="6" r="4" fill="#fff"/>'
            '<rect x="18" y="22" width="12" height="24" fill="#A98BEB"/>'
            '<rect x="14" y="18" width="20" height="8" rx="2" fill="#A98BEB"/>'
            '<rect x="8" y="44" width="52" height="30" rx="6" fill="#4CC98A"/>'
            '<rect x="58" y="28" width="34" height="46" rx="3" fill="#FF7F7F"/>'
            '<rect x="66" y="36" width="18" height="14" rx="2" fill="#DFF3FF"/>'
            '<rect x="54" y="20" width="42" height="9" rx="3" fill="#A98BEB"/>'
            '<path d="M8 64 L2 82 H12 Z" fill="#FFD54F"/>'
            + "".join(f'<circle cx="{x}" cy="80" r="11" fill="#C8C8C8"/><circle cx="{x}" cy="80" r="3" fill="#2b2b2b"/>'
                      for x in (26, 52, 78)))


def _p_toy_car():
    return ('<g transform="translate(0 8)">'
            '<path d="M8 66 v-14 q0 -6 6 -6 h12 l12 -18 h28 l14 18 h6 q6 0 6 6 v14 Z" fill="#FF7F7F"/>'
            '<path d="M32 46 l8 -12 h10 v12 Z M56 46 v-12 h8 l9 12 Z" fill="#DFF3FF" stroke-width="2.5"/>'
            '<circle cx="89" cy="54" r="3" fill="#FFE97A" stroke-width="2"/>'
            '<circle cx="28" cy="68" r="11" fill="#2b2b2b"/><circle cx="28" cy="68" r="4" fill="#C8C8C8" stroke="none"/>'
            '<circle cx="72" cy="68" r="11" fill="#2b2b2b"/><circle cx="72" cy="68" r="4" fill="#C8C8C8" stroke="none"/>'
            '</g>')


def _p_battery():
    return ('<rect x="40" y="8" width="20" height="10" rx="2" fill="#C8C8C8"/>'
            '<rect x="24" y="16" width="52" height="78" rx="7" fill="#fff"/>'
            '<rect x="31" y="48" width="38" height="39" rx="3" fill="#4CC98A" stroke-width="2"/>'
            '<path d="M50 24 v16 M42 32 h16" stroke-width="4"/>'
            '<path d="M38 56 v22" stroke="#fff" stroke-width="3.5"/>')


def _p_plug():
    return ('<rect x="34" y="4" width="9" height="22" rx="2" fill="#C8C8C8"/>'
            '<rect x="57" y="4" width="9" height="22" rx="2" fill="#C8C8C8"/>'
            '<path d="M50 66 v6 q0 12 -14 12 q-16 0 -18 12" fill="none" stroke-width="5"/>'
            '<path d="M24 24 h52 v22 q0 20 -20 20 h-12 q-20 0 -20 -20 Z" fill="#FFB347"/>'
            '<path d="M32 32 v12" stroke="#fff" stroke-width="4"/>')


def _tube(d, colour, outer=12, inner=6):
    return (f'<path d="{d}" fill="none" stroke-width="{outer}"/>'
            f'<path d="{d}" fill="none" stroke="{colour}" stroke-width="{inner}"/>')


def _p_bandage():
    holes = "".join(f'<circle cx="{x}" cy="{y}" r="1.8" fill="#B5835A" stroke="none"/>'
                    for x in (16, 24, 76, 84) for y in (45, 55))
    return ('<g transform="rotate(-35 50 50)">'
            '<rect x="4" y="34" width="92" height="32" rx="16" fill="#F5D7B0"/>'
            '<rect x="34" y="37" width="32" height="26" rx="4" fill="#fff" stroke-width="2.5"/>'
            + holes +
            '<path d="M40 44 h4 M48 44 h4 M56 44 h4 M40 56 h4 M48 56 h4 M56 56 h4" stroke="#FF9AC1" stroke-width="2.5"/>'
            '</g>')


def _p_first_aid_kit():
    return ('<path d="M36 30 v-10 q0 -6 6 -6 h16 q6 0 6 6 v10" fill="none" stroke-width="6"/>'
            '<rect x="8" y="28" width="84" height="62" rx="9" fill="#FF7F7F"/>'
            '<path d="M8 42 H92" stroke-width="2.5"/>'
            '<path d="M43 46 h14 v11 h11 v14 h-11 v11 h-14 v-11 h-11 v-14 h11 Z" fill="#fff"/>'
            '<path d="M16 36 h10" stroke="#fff" stroke-width="4"/>')


def _p_thermometer():
    ticks = "".join(f'<path d="M58 {18 + 9 * k} h-6" stroke-width="2"/>' for k in range(5))
    return ('<g transform="rotate(-35 50 50)">'
            '<rect x="40" y="6" width="20" height="72" rx="10" fill="#fff"/>'
            '<rect x="46" y="38" width="8" height="40" fill="#FF7F7F" stroke="none"/>'
            + ticks +
            '<circle cx="50" cy="80" r="14" fill="#FF7F7F"/>'
            '<path d="M44 76 q2 -5 6 -6" fill="none" stroke="#fff" stroke-width="3"/>'
            '</g>')


def _p_syringe():
    return ('<g transform="rotate(45 50 50)">'
            '<path d="M50 24 V10" stroke-width="6"/><path d="M38 8 H62" stroke-width="7"/>'
            '<rect x="38" y="24" width="24" height="50" rx="4" fill="#DFF3FF"/>'
            '<rect x="41" y="50" width="18" height="21" rx="2" fill="#A8D8FF" stroke="none"/>'
            '<path d="M32 24 H68" stroke-width="6"/>'
            '<path d="M38 36 h7 M38 44 h7 M38 52 h7 M38 60 h7" stroke-width="2"/>'
            '<rect x="45" y="74" width="10" height="7" rx="2" fill="#C8C8C8"/>'
            '<path d="M50 81 V94" stroke-width="2.5"/>'
            '</g>')


def _p_pill_bottle():
    ridges = "".join(f'<path d="M{34 + 8 * k} 12 v12" stroke-width="2"/>' for k in range(5))
    return ('<rect x="22" y="26" width="56" height="68" rx="9" fill="#FFB347"/>'
            '<rect x="26" y="8" width="48" height="20" rx="4" fill="#fff"/>' + ridges +
            '<rect x="29" y="44" width="42" height="32" rx="3" fill="#fff"/>'
            '<path d="M36 54 h28 M36 62 h20" stroke-width="2.5"/>'
            '<rect x="48" y="65" width="16" height="8" rx="4" fill="#FF9AC1" stroke-width="2"/>'
            '<path d="M29 34 v4" stroke="#fff" stroke-width="4"/>')


def _p_ice_pack():
    return ('<rect x="8" y="20" width="84" height="64" rx="16" fill="#A8D8FF"/>'
            '<path d="M8 32 H92 M8 72 H92" stroke-width="2"/>'
            '<rect x="22" y="40" width="22" height="22" rx="4" fill="#DFF3FF" transform="rotate(-12 33 51)"/>'
            '<rect x="52" y="42" width="24" height="24" rx="4" fill="#fff" transform="rotate(10 64 54)"/>'
            '<path d="M27 46 l5 -1 M57 48 l5 1" stroke="#fff" stroke-width="3"/>'
            '<path d="M16 27 h12" stroke="#fff" stroke-width="3"/>')


def _p_ambulance():
    return ('<rect x="26" y="16" width="16" height="10" rx="3" fill="#FF7F7F"/>'
            '<rect x="6" y="24" width="60" height="52" rx="6" fill="#fff"/>'
            '<path d="M64 38 h16 l14 18 v20 h-30 Z" fill="#fff"/>'
            '<path d="M68 43 h10 l10 12 h-20 Z" fill="#A8D8FF" stroke-width="2.5"/>'
            '<rect x="6" y="60" width="88" height="7" fill="#FF7F7F" stroke-width="2"/>'
            '<path d="M31 32 h8 v8 h8 v8 h-8 v8 h-8 v-8 h-8 v-8 h8 Z" fill="#FF7F7F"/>'
            '<circle cx="24" cy="78" r="11" fill="#2b2b2b"/><circle cx="24" cy="78" r="4" fill="#C8C8C8"/>'
            '<circle cx="76" cy="78" r="11" fill="#2b2b2b"/><circle cx="76" cy="78" r="4" fill="#C8C8C8"/>')


def _p_stretcher():
    return ('<path d="M20 60 L40 84 M40 60 L20 84 M60 60 L80 84 M80 60 L60 84" stroke-width="4"/>'
            '<path d="M2 60 H98" stroke-width="5"/>'
            '<rect x="8" y="40" width="84" height="16" rx="6" fill="#A8D8FF"/>'
            '<ellipse cx="22" cy="36" rx="13" ry="7" fill="#fff"/>'
            '<path d="M40 44 H84" stroke="#fff" stroke-width="3"/>'
            + "".join(f'<circle cx="{x}" cy="88" r="5" fill="#C8C8C8"/>' for x in (20, 40, 60, 80)))


def _p_oxygen_tank():
    return ('<rect x="44" y="10" width="12" height="16" rx="2" fill="#C8C8C8"/>'
            '<path d="M56 16 h6" stroke-width="4"/>'
            '<circle cx="70" cy="16" r="10" fill="#fff"/><path d="M70 16 l5 -5" stroke-width="2.5"/>'
            '<rect x="30" y="24" width="40" height="72" rx="16" fill="#4CC98A"/>'
            '<rect x="30" y="50" width="40" height="18" fill="#fff"/>'
            '<circle cx="45" cy="59" r="5" fill="none" stroke-width="2.5"/>'
            '<path d="M53 57 q3 -3 5 0 q0 3 -5 6 h5" fill="none" stroke-width="2"/>'
            '<path d="M38 34 v10 M38 76 v8" stroke="#fff" stroke-width="4"/>')


def _p_bp_cuff():
    ticks = "".join(f'<path d="M72 14 v4" stroke-width="2" transform="rotate({a} 72 30)"/>'
                    for a in (-100, -60, -20, 20, 60, 100))
    return ('<path d="M24 46 q-2 22 18 24" fill="none" stroke-width="3"/>'
            '<path d="M46 30 h8" stroke-width="3"/>'
            '<path d="M6 18 q20 -8 40 0 v30 q-20 -8 -40 0 Z" fill="#A98BEB"/>'
            '<path d="M12 22 q14 -5 28 0 M12 40 q14 -5 28 0" fill="none" stroke="#fff" stroke-width="2.5"/>'
            '<circle cx="72" cy="30" r="20" fill="#fff" stroke-width="4"/>' + ticks +
            '<path d="M72 30 L82 20" stroke="#FF7F7F" stroke-width="3"/><circle cx="72" cy="30" r="3" fill="#2b2b2b"/>'
            '<rect x="40" y="64" width="8" height="8" rx="2" fill="#C8C8C8"/>'
            '<ellipse cx="44" cy="84" rx="12" ry="13" fill="#2b2b2b"/>'
            '<path d="M38 80 q1 -5 5 -6" fill="none" stroke="#fff" stroke-width="2.5"/>')


def _p_clipboard():
    return ('<rect x="16" y="12" width="68" height="84" rx="6" fill="#B5835A"/>'
            '<rect x="24" y="22" width="52" height="66" rx="2" fill="#fff"/>'
            '<rect x="36" y="6" width="28" height="14" rx="4" fill="#C8C8C8"/>'
            '<path d="M34 38 h32 M34 50 h32 M34 62 h20" stroke-width="2.5"/>'
            '<path d="M34 76 l5 5 l9 -10" fill="none" stroke="#4CC98A" stroke-width="4"/>')


def _p_gloves():
    fingers = "".join(f'<rect x="{x}" y="{y}" width="10" height="{h}" rx="5" fill="#A8D8FF"/>'
                      for x, y, h in ((30, 20, 34), (40, 12, 40), (50, 14, 38), (60, 22, 30)))
    return (fingers +
            '<rect x="10" y="48" width="30" height="11" rx="5.5" fill="#A8D8FF" transform="rotate(-35 36 56)"/>'
            '<rect x="29" y="40" width="42" height="42" rx="12" fill="#A8D8FF"/>'
            '<path d="M38 46 v10" stroke="#fff" stroke-width="3"/>'
            '<rect x="32" y="76" width="36" height="18" rx="4" fill="#DFF3FF"/>'
            '<path d="M32 82 H68" stroke-width="2"/>')


def _p_face_mask():
    return ('<path d="M22 34 q-18 2 -16 16 q2 14 16 10 M78 34 q18 2 16 16 q-2 14 -16 10" fill="none" stroke-width="3"/>'
            '<path d="M22 28 q28 -8 56 0 v36 q-28 14 -56 0 Z" fill="#A8D8FF"/>'
            '<path d="M24 42 q26 -6 52 0 M24 54 q26 -6 52 0" fill="none" stroke-width="2"/>'
            '<path d="M38 28 q12 -3 24 0" fill="none" stroke="#fff" stroke-width="3"/>')


def _p_splint():
    return ('<g transform="rotate(-30 50 50)">'
            '<rect x="38" y="6" width="24" height="88" rx="7" fill="#FFB347"/>'
            '<rect x="43" y="12" width="14" height="76" rx="5" fill="#A8D8FF" stroke-width="2"/>'
            '<rect x="32" y="24" width="36" height="11" rx="2" fill="#FF9AC1"/>'
            '<rect x="32" y="64" width="36" height="11" rx="2" fill="#FF9AC1"/>'
            '<rect x="58" y="25" width="7" height="9" fill="#C8C8C8" stroke-width="2"/>'
            '<rect x="58" y="65" width="7" height="9" fill="#C8C8C8" stroke-width="2"/>'
            '</g>')


def _p_defibrillator():
    def paddle(x, y):
        return (f'<rect x="{x - 4}" y="{y - 16}" width="8" height="17" rx="3" fill="#FF7F7F"/>'
                f'<rect x="{x - 11}" y="{y}" width="22" height="9" rx="3" fill="#C8C8C8"/>')
    return ('<path d="M44 46 q0 -12 14 -18 M60 46 q12 -2 22 -8" fill="none" stroke-width="2.5"/>'
            + paddle(58, 18) + paddle(82, 28) +
            '<rect x="6" y="46" width="64" height="46" rx="7" fill="#4CC98A"/>'
            '<path d="M30 52 l-10 16 h9 l-5 16 l16 -21 h-9 l7 -11 Z" fill="#FFE97A" stroke-width="2.5"/>'
            '<rect x="44" y="54" width="20" height="14" rx="2" fill="#DFF3FF" stroke-width="2.5"/>'
            '<path d="M46 62 h4 l2 -4 l3 7 l2 -3 h5" fill="none" stroke-width="2"/>'
            '<circle cx="54" cy="80" r="5" fill="#FF7F7F"/>')


def _p_radio():
    return ('<path d="M22 22 q-6 8 0 16 M14 16 q-11 14 0 28" fill="none" stroke-width="3"/>'
            '<rect x="56" y="4" width="8" height="26" rx="4" fill="#2b2b2b"/>'
            '<rect x="36" y="16" width="8" height="12" rx="2" fill="#C8C8C8"/>'
            '<rect x="30" y="26" width="40" height="68" rx="8" fill="#FFD54F"/>'
            '<rect x="37" y="34" width="26" height="14" rx="2" fill="#DFF3FF" stroke-width="2.5"/>'
            '<path d="M38 58 h24 M38 64 h24 M38 70 h24" stroke-width="2.5"/>'
            '<circle cx="50" cy="83" r="5" fill="#FF7F7F"/>')


def _p_siren():
    return ('<path d="M50 4 v9 M20 20 l7 7 M80 20 l-7 7 M6 46 h9 M94 46 h-9" stroke-width="4"/>'
            '<path d="M28 72 V48 q0 -26 22 -26 q22 0 22 26 V72 Z" fill="#FF7F7F"/>'
            '<path d="M28 56 H72" stroke-width="2"/>'
            '<path d="M37 44 q2 -9 9 -12" fill="none" stroke="#fff" stroke-width="5"/>'
            '<rect x="20" y="70" width="60" height="18" rx="4" fill="#C8C8C8"/>'
            '<path d="M28 79 h44" stroke="#fff" stroke-width="3"/>')


def _p_sling():
    return (_tube("M14 46 L34 8 q16 -6 32 0 L84 46", "#A8D8FF", 10, 5) +
            '<rect x="8" y="34" width="76" height="18" rx="9" fill="#F5D7B0"/>'
            '<ellipse cx="86" cy="42" rx="9" ry="9" fill="#F5D7B0"/>'
            '<path d="M6 44 q44 12 86 0 q-6 34 -42 46 q-36 -12 -44 -46 Z" fill="#A8D8FF"/>'
            '<path d="M24 58 q26 18 52 0" fill="none" stroke-width="2"/>'
            '<path d="M14 52 q6 3 12 4" fill="none" stroke="#fff" stroke-width="3"/>')


def _p_tweezers():
    return ('<g transform="rotate(25 50 50)">'
            '<path d="M44 12 L30 88 q2 5 6 2 L50 30 L64 90 q4 3 6 -2 L56 12 q-6 -8 -12 0 Z" fill="#C8C8C8"/>'
            '<path d="M41 40 l-3 14 M59 40 l3 14" stroke-width="2"/>'
            '<path d="M46 14 l-2 10" stroke="#fff" stroke-width="2.5"/>'
            '</g>')


def _p_cotton_swab():
    return ('<path d="M24 76 L76 24" stroke-width="10"/><path d="M24 76 L76 24" stroke="#DFF3FF" stroke-width="5"/>'
            '<ellipse cx="18" cy="82" rx="16" ry="10" fill="#fff" transform="rotate(-45 18 82)"/>'
            '<ellipse cx="82" cy="18" rx="16" ry="10" fill="#fff" transform="rotate(-45 82 18)"/>'
            '<path d="M12 80 q2 -4 6 -6 M76 16 q2 -4 6 -6" fill="none" stroke="#A8D8FF" stroke-width="2.5"/>')


def _p_eye_chart():
    def letter_e(x, y, s, w):
        return f'<path d="M{x + s} {y} H{x} V{y + s} H{x + s} M{x} {y + s / 2} H{x + s * 0.8}" fill="none" stroke-width="{w}"/>'

    def letter_m(x, y, s, w):
        return f'<path d="M{x} {y + s} V{y} H{x + s} V{y + s} M{x + s / 2} {y} V{y + s * 0.8}" fill="none" stroke-width="{w}"/>'
    return ('<rect x="16" y="4" width="68" height="92" rx="4" fill="#fff"/>'
            + letter_e(38, 12, 24, 6) + letter_m(28, 46, 13, 4) + letter_e(57, 46, 13, 4)
            + letter_e(28, 68, 8, 3) + letter_m(46, 68, 8, 3) + letter_e(64, 68, 8, 3) +
            '<path d="M24 82 H76" stroke="#FF7F7F" stroke-width="3"/>'
            '<path d="M28 88 h5 M38 88 h5 M48 88 h5 M58 88 h5 M68 88 h4" stroke-width="2"/>')


def _p_tooth():
    return ('<path d="M50 22 C38 12 20 12 18 30 C16 46 24 54 26 66 C28 80 30 92 38 92 C46 92 44 72 50 72 '
            'C56 72 54 92 62 92 C70 92 72 80 74 66 C76 54 84 46 82 30 C80 12 62 12 50 22 Z" fill="#fff"/>'
            '<path d="M28 34 q2 -10 12 -12" fill="none" stroke="#A8D8FF" stroke-width="4"/>'
            '<path d="M84 8 v10 M79 13 h10" stroke="#FFD54F" stroke-width="3"/>')


def _p_bone():
    return ('<g transform="rotate(-30 50 50)">'
            '<path d="M34.4 44 H65.6 A13 13 0 1 1 86.3 50 A13 13 0 1 1 65.6 56 H34.4 '
            'A13 13 0 1 1 13.7 50 A13 13 0 1 1 34.4 44 Z" fill="#FFF3D6"/>'
            '<path d="M14 36 q2 -6 8 -7 M38 48 H62" fill="none" stroke="#F5D7B0" stroke-width="3"/>'
            '</g>')


def _p_brain():
    return ('<path d="M54 74 h12 l2 18 h-10 Z" fill="#FF9AC1"/>'
            '<path d="M30 76 C14 76 8 62 14 52 C6 42 12 26 26 26 C30 14 46 12 52 20 C60 10 78 14 80 28 '
            'C94 32 94 50 86 56 C92 70 80 82 66 78 C60 86 40 86 30 76 Z" fill="#FF9AC1"/>'
            '<path d="M22 42 q8 -4 12 4 q4 8 12 4 M56 32 q8 -6 16 2 M28 62 q8 -6 16 0 q6 6 14 0 '
            'M66 50 q8 -2 10 6 M52 22 q-2 10 4 16" fill="none" stroke-width="2.5"/>'
            '<path d="M24 32 q4 -4 8 -4" fill="none" stroke="#fff" stroke-width="3"/>')


def _p_lungs():
    return ('<path d="M44 30 C30 26 10 44 10 70 C10 88 26 94 40 88 C46 84 46 70 46 56 Z" fill="#FF9AC1"/>'
            '<path d="M56 30 C70 26 90 44 90 70 C90 88 74 94 60 88 C54 84 54 70 54 56 Z" fill="#FF9AC1"/>'
            + _tube("M50 6 V40", "#fff", 11, 5) +
            '<path d="M50 40 Q46 50 32 56 M50 40 Q54 50 68 56 M38 52 l-4 10 M62 52 l4 10" fill="none" stroke-width="3"/>'
            '<path d="M18 62 q2 -12 10 -18" fill="none" stroke="#fff" stroke-width="3"/>')


def _p_anatomical_heart():
    return (_tube("M28 48 V10", "#A8D8FF") +
            _tube("M54 16 V4 M63 15 V5 M72 20 V10", "#FF7F7F", 10, 4) +
            _tube("M50 44 V28 q0 -12 14 -12 q12 0 14 12 v12", "#FF7F7F") +
            _tube("M60 46 L38 26", "#A98BEB", 13, 7) +
            '<path d="M28 44 C14 56 20 82 48 94 C76 86 90 62 82 46 C74 32 54 34 48 40 C42 34 34 38 28 44 Z" fill="#FF7F7F"/>'
            '<path d="M54 52 q8 18 0 34" fill="none" stroke-width="2.5"/>'
            '<path d="M28 56 q2 -6 6 -8" fill="none" stroke="#fff" stroke-width="3"/>')


def _p_red_cross():
    return ('<path d="M37 10 h26 v27 h27 v26 h-27 v27 h-26 v-27 h-27 v-26 h27 Z" fill="#FF7F7F" stroke-width="4"/>'
            '<path d="M44 18 v14" stroke="#fff" stroke-width="4"/>')


def _p_wheelchair():
    return ('<rect x="24" y="10" width="11" height="44" rx="3" fill="#A8D8FF"/>'
            '<path d="M26 14 H12" stroke-width="6"/>'
            '<rect x="30" y="44" width="40" height="11" rx="3" fill="#A8D8FF"/>'
            '<path d="M66 54 L80 82 M76 82 h14" stroke-width="5"/>'
            '<circle cx="84" cy="90" r="6" fill="#C8C8C8"/>'
            '<path d="M40 40 V88 M16 64 H64" stroke-width="2"/>'
            '<circle cx="40" cy="64" r="26" fill="none" stroke-width="10"/>'
            '<circle cx="40" cy="64" r="26" fill="none" stroke="#C8C8C8" stroke-width="5"/>'
            '<circle cx="40" cy="64" r="5" fill="#C8C8C8"/>')


def _p_crutch():
    return ('<g transform="rotate(15 50 50)">'
            + _tube("M38 16 L46 64 M62 16 L54 64", "#B5835A", 8, 3.5) + _tube("M50 66 V88", "#B5835A", 9, 4) +
            '<rect x="28" y="6" width="44" height="12" rx="6" fill="#C8C8C8"/>'
            '<rect x="39" y="40" width="22" height="8" rx="3" fill="#A98BEB"/>'
            '<rect x="43" y="60" width="14" height="9" rx="2" fill="#C8C8C8"/>'
            '<rect x="43" y="86" width="14" height="9" rx="3" fill="#2b2b2b"/>'
            '</g>')


def _p_hot_water_bottle():
    return ('<path d="M74 22 q-4 -6 0 -12 q4 -5 0 -9 M86 26 q-4 -6 0 -12 q4 -5 0 -9" fill="none" stroke-width="2.5"/>'
            '<path d="M38 22 h24 v8 q24 4 24 26 v26 q0 12 -12 12 h-48 q-12 0 -12 -12 v-26 q0 -22 24 -26 Z" fill="#FF9AC1"/>'
            '<rect x="40" y="8" width="20" height="16" rx="3" fill="#FFB347"/>'
            '<path d="M28 58 h44 M28 66 h44 M28 74 h44" stroke-width="2.5"/>'
            '<path d="M26 44 q2 -6 8 -8" fill="none" stroke="#fff" stroke-width="4"/>')


def _p_water_bottle():
    return ('<rect x="44" y="4" width="12" height="10" rx="3" fill="#fff"/>'
            '<rect x="34" y="12" width="32" height="18" rx="4" fill="#4CC98A"/>'
            '<rect x="28" y="28" width="44" height="66" rx="11" fill="#A8D8FF"/>'
            '<rect x="28" y="52" width="44" height="18" fill="#DFF3FF" stroke-width="2.5"/>'
            '<path d="M50 54 q-6 8 -6 10 a6 6 0 0 0 12 0 q0 -2 -6 -10 Z" fill="#A8D8FF" stroke-width="2"/>'
            '<path d="M36 36 v10 M36 76 v8" stroke="#fff" stroke-width="4"/>')


def _p_heartbeat_monitor():
    return ('<rect x="38" y="76" width="24" height="12" fill="#C8C8C8"/><path d="M26 92 H74" stroke-width="5"/>'
            '<rect x="6" y="12" width="88" height="66" rx="8" fill="#C8C8C8"/>'
            '<rect x="14" y="20" width="72" height="50" rx="4" fill="#2b2b2b"/>'
            '<path d="M18 50 H34 L40 38 L46 62 L52 30 L58 54 L62 50 H82" fill="none" stroke="#9BE08F" stroke-width="3.5"/>'
            '<path d="M76 34 c-7 -4 -7 -10 -3 -11 c2 -1 3 1 3 2 c0 -1 1 -3 3 -2 c4 1 4 7 -3 11 Z" '
            'fill="#FF7F7F" stroke="#FF7F7F" stroke-width="1"/>')


def _p_penlight():
    return ('<g transform="rotate(35 50 50)">'
            '<path d="M44 20 L32 4 H68 L56 20 Z" fill="#FFF3A0" stroke="none"/>'
            '<rect x="43" y="20" width="14" height="12" rx="3" fill="#C8C8C8"/>'
            '<ellipse cx="50" cy="20" rx="6" ry="3" fill="#FFE97A" stroke-width="2"/>'
            '<rect x="44" y="30" width="12" height="62" rx="5" fill="#A98BEB"/>'
            '<path d="M58 36 v22" stroke-width="3.5"/>'
            '<path d="M48 40 v14" stroke="#fff" stroke-width="2.5"/>'
            '</g>')


def _p_trauma_shears():
    return ('<path d="M48 52 L84 10 q8 -2 6 8 L56 56 Z" fill="#C8C8C8"/>'
            '<path d="M46 48 L92 30 q4 6 -4 10 L54 58 Z" fill="#DFF3FF"/>'
            '<path d="M50 54 L34 62 M50 54 L50 72" stroke-width="9"/>'
            '<path d="M50 54 L34 62 M50 54 L50 72" stroke="#FF7F7F" stroke-width="4"/>'
            '<ellipse cx="22" cy="68" rx="16" ry="12" fill="#FF7F7F"/><ellipse cx="22" cy="68" rx="9" ry="5" fill="#fff"/>'
            '<ellipse cx="50" cy="84" rx="12" ry="12" fill="#FF7F7F"/><ellipse cx="50" cy="84" rx="6" ry="6" fill="#fff"/>'
            '<circle cx="51" cy="53" r="4" fill="#2b2b2b"/>')


def _p_blanket():
    fringe = "".join(f'<path d="M{16 + 9 * k} 80 v10" stroke-width="3"/>' for k in range(9))
    return (fringe +
            '<rect x="10" y="12" width="80" height="68" rx="4" fill="#FF9AC1"/>'
            '<path d="M12 34 H88 M12 58 H88" stroke="#C9A2F2" stroke-width="6"/>'
            '<path d="M30 14 V78 M50 14 V78 M70 14 V78" stroke="#fff" stroke-width="5"/>'
            '<rect x="10" y="12" width="80" height="68" rx="4" fill="none"/>')


def _p_helmet():
    return ('<path d="M16 66 Q16 18 54 18 Q90 18 88 66 Z" fill="#FF7F7F"/>'
            '<path d="M8 64 H94 v5 q0 7 -7 7 H15 q-7 0 -7 -7 Z" fill="#FFD54F"/>'
            '<path d="M54 18 q-14 20 -12 46" fill="none" stroke-width="2.5"/>'
            '<path d="M64 36 h6 v6 h6 v6 h-6 v6 h-6 v-6 h-6 v-6 h6 Z" fill="#fff" stroke-width="2"/>'
            '<path d="M26 44 q4 -12 14 -18" fill="none" stroke="#fff" stroke-width="4"/>')


def _p_whistle():
    return ('<circle cx="20" cy="38" r="9" fill="none" stroke-width="4"/>'
            '<path d="M40 34 H88 q4 0 4 4 v12 q0 4 -4 4 H63.7 A24 24 0 1 1 40 34 Z" fill="#FFB347"/>'
            '<path d="M50 34 l6 8 h8 l-2 -8 Z" fill="#2b2b2b"/>'
            '<path d="M26 56 q2 -9 10 -11" fill="none" stroke="#fff" stroke-width="4"/>')


def _p_teacup():
    return ('<ellipse cx="46" cy="82" rx="40" ry="9" fill="#fff"/>'
            '<path d="M70 46 q20 -2 18 14 q-2 12 -22 10" fill="none" stroke-width="5"/>'
            '<path d="M16 40 H76 q0 38 -30 38 q-30 0 -30 -38 Z" fill="#9BE08F"/>'
            '<path d="M24 54 q4 12 14 16" fill="none" stroke="#fff" stroke-width="4"/>'
            '<path d="M36 32 q-6 -7 0 -13 q6 -6 0 -12 M56 32 q-6 -7 0 -13 q6 -6 0 -12" fill="none" stroke-width="3"/>')


def _p_chopsticks():
    return ('<path d="M70 6 L14 72 M92 16 L24 80" stroke-width="9"/>'
            '<path d="M70 6 L14 72 M92 16 L24 80" stroke="#F5D7B0" stroke-width="4.5"/>'
            '<path d="M70 6 L57 21 M92 16 L78 32" stroke="#FF7F7F" stroke-width="4.5"/>'
            '<path d="M18 77 q-8 6 -2 11 q6 5 -2 10" fill="none" stroke-width="7"/>'
            '<path d="M18 77 q-8 6 -2 11 q6 5 -2 10" fill="none" stroke="#FFE08A" stroke-width="3.5"/>')


def _p_noodle_bowl():
    return ('<path d="M58 50 L84 6 M68 52 L96 12" stroke-width="7"/>'
            '<path d="M58 50 L84 6 M68 52 L96 12" stroke="#B5835A" stroke-width="3"/>'
            '<path d="M12 54 q38 -30 76 0 Z" fill="#FFE08A"/>'
            '<path d="M22 50 q6 -8 12 0 q6 8 12 0 q6 -8 12 0 q6 8 12 0 q6 -8 10 0" fill="none" stroke-width="2.5"/>'
            '<ellipse cx="32" cy="42" rx="9" ry="6" fill="#fff" stroke-width="2.5"/><circle cx="32" cy="42" r="3" fill="#FFB347" stroke-width="1.5"/>'
            '<rect x="36" y="84" width="28" height="8" rx="2" fill="#A8D8FF"/>'
            '<path d="M8 54 H92 q0 34 -42 34 q-42 0 -42 -34 Z" fill="#A8D8FF"/>'
            '<path d="M18 66 q8 -6 16 0 q8 6 16 0 q8 -6 16 0 q8 6 16 0" fill="none" stroke="#fff" stroke-width="3"/>')


def _p_dumpling():
    return ('<ellipse cx="50" cy="80" rx="44" ry="10" fill="#A8D8FF"/>'
            '<path d="M10 72 Q12 26 50 24 Q88 26 90 72 Q50 84 10 72 Z" fill="#FFF1D6"/>'
            '<path d="M30 30 q4 8 0 16 M43 25 q3 8 0 16 M57 25 q-3 8 0 16 M70 30 q-4 8 0 16" fill="none" stroke-width="2.5"/>'
            '<path d="M22 56 q2 -10 10 -14" fill="none" stroke="#fff" stroke-width="4"/>')


def _p_pizza():
    return ('<path d="M50 94 L12 26 Q50 10 88 26 Z" fill="#FFD54F"/>'
            '<path d="M12 26 Q50 10 88 26 q5 -8 -3 -13 Q50 0 15 13 q-8 5 -3 13 Z" fill="#F5D7B0"/>'
            '<circle cx="40" cy="40" r="7" fill="#FF7F7F"/><circle cx="62" cy="44" r="7" fill="#FF7F7F"/>'
            '<circle cx="47" cy="62" r="6" fill="#FF7F7F"/>'
            '<path d="M56 70 q4 -6 8 -2 q-2 6 -8 2 Z" fill="#4CC98A" stroke-width="2"/>')


def _p_gelato():
    return ('<path d="M30 50 L50 96 L70 50 Z" fill="#FFB347"/>'
            '<path d="M36 63.8 L70 50 M42 77.6 L64 63.8 M64 63.8 L30 50 M58 77.6 L36 63.8" fill="none" stroke-width="2"/>'
            '<path d="M24 52 q-4 -22 26 -24 q30 2 26 24 q-6 -4 -12 2 q-6 -6 -14 0 q-8 -6 -14 0 q-6 -6 -12 -2 Z" fill="#9BE08F"/>'
            '<circle cx="50" cy="24" r="16" fill="#FF9AC1"/>'
            '<path d="M41 18 q3 -6 9 -7" fill="none" stroke="#fff" stroke-width="4"/>'
            '<circle cx="54" cy="8" r="5" fill="#FF7F7F"/>')


def _p_coffee_mug():
    return ('<path d="M72 44 h8 q12 0 12 14 q0 14 -12 14 h-8" fill="none" stroke-width="7"/>'
            '<path d="M16 34 H74 V80 q0 12 -12 12 H28 q-12 0 -12 -12 Z" fill="#FF9AC1"/>'
            '<ellipse cx="45" cy="34" rx="29" ry="6" fill="#B5835A"/>'
            '<path d="M45 76 c-12 -8 -11 -19 -4 -19 c2 0 4 2 4 4 c0 -2 2 -4 4 -4 c7 0 8 11 -4 19 Z" fill="#fff" stroke-width="2"/>'
            '<path d="M34 25 q-6 -7 0 -12 q6 -5 0 -10 M54 25 q-6 -7 0 -12 q6 -5 0 -10" fill="none" stroke-width="3"/>')


def _p_passport():
    return ('<rect x="20" y="8" width="60" height="84" rx="6" fill="#6C8EF0"/>'
            '<path d="M28 9 V91" stroke-width="2"/>'
            '<circle cx="54" cy="42" r="16" fill="#FFD54F"/>'
            '<path d="M38 42 H70 M54 26 V58 M54 26 q-12 16 0 32 q12 -16 0 -32" fill="none" stroke-width="2"/>'
            '<rect x="40" y="70" width="28" height="6" rx="3" fill="#FFD54F" stroke-width="2"/>'
            '<rect x="44" y="80" width="20" height="4" rx="2" fill="#FFD54F" stroke-width="1.5"/>')


def _p_suitcase():
    return ('<path d="M38 24 V14 q0 -4 4 -4 h16 q4 0 4 4 V24" fill="none" stroke-width="5"/>'
            '<circle cx="26" cy="90" r="5" fill="#2b2b2b"/><circle cx="74" cy="90" r="5" fill="#2b2b2b"/>'
            '<rect x="12" y="24" width="76" height="62" rx="8" fill="#FFB347"/>'
            '<rect x="26" y="24" width="8" height="62" fill="#B5835A"/><rect x="66" y="24" width="8" height="62" fill="#B5835A"/>'
            '<path d="M50 44 l3 7 h7 l-6 4 l3 7 l-7 -4 l-7 4 l3 -7 l-6 -4 h7 Z" fill="#FFE97A" stroke-width="2"/>'
            '<path d="M18 34 v20" fill="none" stroke="#fff" stroke-width="4"/>')


def _p_umbrella():
    return ('<path d="M50 54 V82 q0 10 -9 10 q-9 0 -9 -8" fill="none" stroke-width="5"/>'
            '<path d="M50 10 V3" stroke-width="4"/>'
            '<path d="M6 54 Q8 12 50 10 Q92 12 94 54 q-11 -8 -22 0 q-11 -8 -22 0 q-11 -8 -22 0 q-11 -8 -22 0 Z" fill="#C9A2F2"/>'
            '<path d="M50 10 q-14 18 -22 44 M50 10 q14 18 22 44 M50 10 V54" fill="none" stroke-width="2.5"/>'
            '<path d="M16 38 q4 -14 16 -20" fill="none" stroke="#fff" stroke-width="4"/>')


def _p_broom():
    return ('<path d="M50 4 V60" stroke-width="9"/><path d="M50 4 V60" stroke="#B5835A" stroke-width="4"/>'
            '<path d="M38 60 H62 L84 94 q-34 6 -68 0 Z" fill="#FFE08A"/>'
            '<path d="M44 66 L32 94 M50 66 V96 M56 66 L68 94" fill="none" stroke-width="2"/>'
            '<rect x="35" y="54" width="30" height="10" rx="3" fill="#FF7F7F"/>')


def _p_watering_can():
    return ('<path d="M30 42 q16 -38 36 0" fill="none" stroke-width="6"/>'
            '<path d="M70 62 L86 32" stroke-width="10"/><path d="M70 62 L86 32" stroke="#4CC98A" stroke-width="5"/>'
            '<ellipse cx="88" cy="28" rx="5" ry="10" transform="rotate(30 88 28)" fill="#4CC98A"/>'
            '<path d="M18 40 H72 V84 q0 6 -6 6 H24 q-6 0 -6 -6 Z" fill="#4CC98A"/>'
            '<path d="M26 50 v24" fill="none" stroke="#fff" stroke-width="4"/>'
            '<path d="M92 44 q-4 6 0 8 q4 -2 0 -8 Z M84 50 q-4 6 0 8 q4 -2 0 -8 Z" fill="#A8D8FF" stroke-width="1.5"/>')


def _p_potted_plant():
    return ('<path d="M50 56 Q22 52 16 26 Q46 28 50 56 Z" fill="#4CC98A"/>'
            '<path d="M50 56 Q78 52 84 26 Q54 28 50 56 Z" fill="#9BE08F"/>'
            '<path d="M50 58 Q34 32 50 6 Q66 32 50 58 Z" fill="#4CC98A"/>'
            '<path d="M50 54 V16 M48 54 L26 32 M52 54 L74 32" fill="none" stroke-width="2"/>'
            '<path d="M28 62 H72 L66 94 H34 Z" fill="#FFB347"/>'
            '<rect x="22" y="54" width="56" height="12" rx="3" fill="#FFB347"/>')


def _p_toothbrush():
    return ('<g transform="rotate(-20 50 50)">'
            '<path d="M12 56 H62 Q68 56 70 54 H90 Q94 54 94 58 V64 Q94 68 90 68 H70 Q68 66 62 66 H12 Q6 66 6 61 '
            'Q6 56 12 56 Z" fill="#A8D8FF"/>'
            '<rect x="70" y="40" width="22" height="14" fill="#fff"/>'
            '<path d="M75 41 v12 M81 41 v12 M87 41 v12" stroke-width="2"/>'
            '<path d="M68 40 q-2 -10 8 -10 q4 -8 12 -4 q8 0 6 8 q2 6 -2 6 Z" fill="#fff"/>'
            '<path d="M74 34 q8 -6 16 -2" fill="none" stroke="#FF9AC1" stroke-width="3"/>'
            '<path d="M14 61 H50" fill="none" stroke="#fff" stroke-width="3"/></g>')


def _p_pillow():
    return ('<path d="M14 28 Q50 16 86 28 Q96 54 86 78 Q50 90 14 78 Q4 54 14 28 Z" fill="#C9A2F2"/>'
            '<path d="M14 28 l8 6 M86 28 l-8 6 M14 78 l8 -6 M86 78 l-8 -6" stroke-width="2.5"/>'
            '<circle cx="36" cy="46" r="3" fill="#fff" stroke-width="1.5"/><circle cx="62" cy="44" r="3" fill="#fff" stroke-width="1.5"/>'
            '<circle cx="48" cy="62" r="3" fill="#fff" stroke-width="1.5"/><circle cx="72" cy="64" r="3" fill="#fff" stroke-width="1.5"/>'
            '<circle cx="28" cy="64" r="3" fill="#fff" stroke-width="1.5"/>'
            '<path d="M70 4 h10 l-10 10 h10 M84 12 h6 l-6 6 h6" fill="none" stroke-width="2.5"/>')


def _p_alarm_clock():
    return ('<path d="M28 84 L20 94 M72 84 L80 94" stroke-width="5"/>'
            '<path d="M12 34 A17 17 0 0 1 36 12 Z" fill="#FFD54F"/><path d="M64 12 A17 17 0 0 1 88 34 Z" fill="#FFD54F"/>'
            '<path d="M50 22 V12" stroke-width="4"/><circle cx="50" cy="10" r="4" fill="#C8C8C8"/>'
            '<circle cx="50" cy="56" r="34" fill="#FF7F7F"/><circle cx="50" cy="56" r="26" fill="#fff"/>'
            '<path d="M50 34 v4 M50 74 v4 M28 56 h4 M68 56 h4" stroke-width="3"/>'
            '<path d="M50 56 V40 M50 56 L62 62" stroke-width="4"/><circle cx="50" cy="56" r="3" fill="#2b2b2b"/>')


def _p_shopping_bag():
    return ('<path d="M18 30 H82 L88 92 H12 Z" fill="#FF9AC1"/>'
            '<path d="M36 42 V24 q0 -14 14 -14 q14 0 14 14 V42" fill="none" stroke-width="5"/>'
            '<circle cx="36" cy="42" r="3" fill="#2b2b2b"/><circle cx="64" cy="42" r="3" fill="#2b2b2b"/>'
            '<path d="M50 80 c-12 -8 -11 -19 -4 -19 c2 0 4 2 4 4 c0 -2 2 -4 4 -4 c7 0 8 11 -4 19 Z" fill="#fff" stroke-width="2"/>'
            '<path d="M22 40 l-2 24" fill="none" stroke="#fff" stroke-width="4"/>')


def _p_phone():
    return ('<rect x="26" y="6" width="48" height="88" rx="10" fill="#A98BEB"/>'
            '<rect x="32" y="16" width="36" height="64" rx="3" fill="#DFF3FF"/>'
            '<path d="M44 11 h12" stroke-width="2.5"/><circle cx="50" cy="87" r="3.5" fill="#fff" stroke-width="2"/>'
            '<rect x="37" y="22" width="11" height="11" rx="3" fill="#FF7F7F" stroke-width="2"/>'
            '<rect x="52" y="22" width="11" height="11" rx="3" fill="#FFD54F" stroke-width="2"/>'
            '<rect x="37" y="38" width="11" height="11" rx="3" fill="#4CC98A" stroke-width="2"/>'
            '<rect x="52" y="38" width="11" height="11" rx="3" fill="#FF9AC1" stroke-width="2"/>')


def _p_headphones():
    return ('<path d="M18 60 V48 q0 -36 32 -36 q32 0 32 36 V60" fill="none" stroke-width="10"/>'
            '<path d="M18 60 V48 q0 -36 32 -36 q32 0 32 36 V60" fill="none" stroke="#A98BEB" stroke-width="5"/>'
            '<rect x="24" y="54" width="10" height="28" rx="4" fill="#C8C8C8"/>'
            '<rect x="66" y="54" width="10" height="28" rx="4" fill="#C8C8C8"/>'
            '<rect x="6" y="48" width="22" height="40" rx="10" fill="#FF9AC1"/>'
            '<rect x="72" y="48" width="22" height="40" rx="10" fill="#FF9AC1"/>'
            '<path d="M12 58 v12" fill="none" stroke="#fff" stroke-width="3.5"/>')


def _p_camera():
    return ('<path d="M32 26 L38 14 H62 L68 26 Z" fill="#C8C8C8"/>'
            '<rect x="14" y="18" width="14" height="8" rx="2" fill="#FF7F7F"/>'
            '<rect x="8" y="26" width="84" height="58" rx="8" fill="#A8D8FF"/>'
            '<circle cx="50" cy="56" r="22" fill="#fff" stroke-width="4"/><circle cx="50" cy="56" r="13" fill="#2b2b2b"/>'
            '<circle cx="45" cy="51" r="4" fill="#fff" stroke="none"/>'
            '<circle cx="80" cy="36" r="4" fill="#FFE97A" stroke-width="2"/>')


def _p_paper_lantern():
    return ('<path d="M50 2 V12" stroke-width="3"/>'
            '<path d="M44 86 h12 l3 11 h-18 Z" fill="#FFD54F"/>'
            '<path d="M47 88 v8 M53 88 v8" stroke-width="1.5"/>'
            '<ellipse cx="50" cy="48" rx="38" ry="32" fill="#FF6B6B"/>'
            '<path d="M50 16 V80 M50 16 q-22 32 0 64 M50 16 q22 32 0 64 M50 16 q-50 32 0 64 M50 16 q50 32 0 64" fill="none" stroke-width="2"/>'
            '<rect x="36" y="11" width="28" height="8" rx="2" fill="#FFD54F"/>'
            '<rect x="36" y="77" width="28" height="9" rx="2" fill="#FFD54F"/>'
            '<path d="M20 40 q2 -10 10 -16" fill="none" stroke="#fff" stroke-width="4"/>')


def _p_hand_fan():
    return ('<path d="M50 88 L8.3 68.6 A46 46 0 0 1 91.7 68.6 Z" fill="#FF9AC1"/>'
            '<path d="M50 88 L18.4 54.5 M50 88 L33 45.3 M50 88 L50 42 M50 88 L67 45.3 M50 88 L81.6 54.5" stroke-width="2"/>'
            '<path d="M50 88 L31.9 79.5 A20 20 0 0 1 68.1 79.5 Z" fill="#B5835A"/>'
            '<circle cx="36" cy="58" r="5" fill="#fff" stroke-width="2"/><circle cx="62" cy="54" r="4" fill="#fff" stroke-width="2"/>'
            '<circle cx="74" cy="64" r="3" fill="#fff" stroke-width="2"/>'
            '<circle cx="50" cy="88" r="4" fill="#FFD54F" stroke-width="2"/>')


def _p_red_envelope():
    return ('<rect x="22" y="8" width="56" height="84" rx="5" fill="#F04E4E"/>'
            '<path d="M22 13 q0 -5 5 -5 h46 q5 0 5 5 v18 L50 46 L22 31 Z" fill="#D63A3A"/>'
            '<circle cx="50" cy="46" r="11" fill="#FFD54F"/>'
            '<path d="M50 39 l7 7 l-7 7 l-7 -7 Z" fill="#FFE97A" stroke-width="2"/>'
            '<path d="M30 78 q5 -6 10 0 q5 6 10 0 q5 -6 10 0 q5 6 10 0" fill="none" stroke="#FFD54F" stroke-width="3.5"/>'
            '<path d="M30 68 H70" fill="none" stroke="#FFD54F" stroke-width="2.5"/>')


def _p_mooncake():
    ring = [(32, 0), (27.7, 16), (16, 27.7), (0, 32), (-16, 27.7), (-27.7, 16),
            (-32, 0), (-27.7, -16), (-16, -27.7), (0, -32), (16, -27.7), (27.7, -16)]
    bumps = "".join(f'<circle cx="{50 + x}" cy="{50 + y}" r="11" fill="#E8A85C"/>' for x, y in ring)
    return (bumps + '<circle cx="50" cy="50" r="34" fill="#E8A85C" stroke="none"/>'
            '<circle cx="50" cy="50" r="22" fill="#F5C27A" stroke-width="2.5"/>'
            '<path d="M50 32 q9 18 0 36 q-9 -18 0 -36 Z M32 50 q18 9 36 0 q-18 -9 -36 0 Z" fill="#FFE08A" stroke-width="2"/>'
            '<circle cx="50" cy="50" r="3" fill="#B5835A" stroke-width="1.5"/>')


def _p_moka_pot():
    return ('<path d="M64 24 H80 q6 0 6 6 V46 q0 6 -6 6 H66" fill="none" stroke-width="8"/>'
            '<path d="M34 16 L18 10 L32 26 Z" fill="#C8C8C8"/>'
            '<rect x="45" y="2" width="10" height="6" rx="2" fill="#2b2b2b"/>'
            '<path d="M28 16 L36 7 H64 L72 16 Z" fill="#C8C8C8"/>'
            '<path d="M30 16 H70 L62 52 H38 Z" fill="#C8C8C8"/>'
            '<path d="M42 16 L45 52 M58 16 L55 52" stroke-width="2"/>'
            '<rect x="35" y="50" width="30" height="7" rx="1" fill="#9E9E9E"/>'
            '<path d="M38 57 H62 L72 94 H28 Z" fill="#C8C8C8"/>'
            '<path d="M45 57 L41 94 M55 57 L59 94" stroke-width="2"/>'
            '<circle cx="36" cy="76" r="3" fill="#FFD54F" stroke-width="2"/>'
            '<path d="M36 22 l4 22" fill="none" stroke="#fff" stroke-width="3"/>')


def _p_spaghetti():
    return ('<g transform="rotate(30 78 30)"><path d="M78 52 V24" stroke-width="5"/>'
            '<path d="M71 6 V16 q0 8 7 8 q7 0 7 -8 V6 M78 6 V22" fill="none" stroke-width="3"/></g>'
            '<ellipse cx="50" cy="70" rx="46" ry="22" fill="#fff"/>'
            '<path d="M16 68 q2 -28 34 -30 q32 2 34 30 q-34 10 -68 0 Z" fill="#FFE08A"/>'
            '<path d="M24 64 q10 -14 26 -14 q16 0 26 12 M32 70 q8 -10 18 -10 q12 0 18 8" fill="none" stroke-width="2"/>'
            '<path d="M32 44 q4 -12 18 -12 q14 0 18 12 q-8 6 -18 4 q-10 2 -18 -4 Z" fill="#FF7F7F"/>'
            '<circle cx="42" cy="38" r="7" fill="#B5835A"/><circle cx="58" cy="40" r="7" fill="#B5835A"/>'
            '<path d="M48 28 q4 -8 10 -6 q-2 8 -10 6 Z" fill="#4CC98A" stroke-width="2"/>')


def _p_lemon():
    return ('<path d="M14 54 q-6 -4 -2 -10 q10 -26 40 -28 q28 0 40 24 q4 6 -2 10 q-10 28 -40 28 q-28 0 -36 -24 Z" fill="#FFD54F"/>'
            '<path d="M60 22 q10 -18 30 -14 q-10 18 -30 14 Z" fill="#4CC98A"/>'
            '<path d="M62 20 q12 -6 24 -10" fill="none" stroke-width="2"/>'
            '<path d="M28 42 q8 -12 22 -14" fill="none" stroke="#fff" stroke-width="5"/>')


def _p_frying_pan():
    return ('<path d="M68 62 L90 84" stroke-width="13"/><path d="M68 62 L90 84" stroke="#B5835A" stroke-width="7"/>'
            '<circle cx="42" cy="44" r="36" fill="#7A7A7A"/><circle cx="42" cy="44" r="28" fill="#A6A6A6"/>'
            '<path d="M28 42 q-4 -16 12 -16 q16 -2 18 12 q4 16 -14 18 q-18 2 -16 -14 Z" fill="#fff" stroke-width="2"/>'
            '<circle cx="43" cy="43" r="7" fill="#FFD54F" stroke-width="2"/>'
            '<path d="M14 36 q4 -14 16 -22" fill="none" stroke="#fff" stroke-width="3"/>')


def _p_rice_bowl():
    return ('<path d="M12 56 q0 -6 6 -8 q2 -10 12 -10 q4 -10 14 -8 q8 -8 18 -2 q10 -2 14 8 q10 2 10 12 q4 2 4 8 Z" fill="#fff"/>'
            '<path d="M32 46 l4 -2 M48 38 l4 2 M62 44 l3 -3 M44 50 l4 1 M72 50 l3 -2 M24 52 l3 1" stroke-width="2"/>'
            '<rect x="36" y="84" width="28" height="8" rx="2" fill="#FF7F7F"/>'
            '<path d="M8 56 H92 q0 32 -42 32 q-42 0 -42 -32 Z" fill="#FF7F7F"/>'
            '<circle cx="30" cy="68" r="4" fill="#fff" stroke-width="2"/><circle cx="50" cy="72" r="4" fill="#fff" stroke-width="2"/>'
            '<circle cx="70" cy="68" r="4" fill="#fff" stroke-width="2"/>')


def _p_laundry_basket():
    return ('<path d="M16 42 q2 -18 18 -14 L44 42 Z" fill="#A8D8FF"/>'
            '<path d="M36 42 q6 -26 24 -18 q8 4 8 18 Z" fill="#FF9AC1"/>'
            '<path d="M58 42 q8 -26 26 -12 L84 42 Z" fill="#FFE97A"/>'
            '<path d="M10 40 H90 L82 92 H18 Z" fill="#F5D7B0"/>'
            '<path d="M15 60 H85 M17 76 H83 M30 46 L32 92 M50 46 V92 M70 46 L68 92" fill="none" stroke-width="2"/>'
            '<rect x="6" y="36" width="88" height="10" rx="4" fill="#B5835A"/>')


def _p_sock():
    return ('<path d="M34 8 H64 V56 L82 66 q14 8 6 22 q-8 10 -22 4 L38 80 q-10 -6 -6 -18 L34 8 Z" fill="#FF7F7F"/>'
            '<path d="M76 62 q14 8 10 22 q-6 10 -18 8 q10 -12 8 -30 Z" fill="#FFD54F" stroke-width="2.5"/>'
            '<path d="M33 60 q10 2 14 20 q-6 2 -9 0 q-10 -6 -6 -18 Z" fill="#FFD54F" stroke-width="2.5"/>'
            '<path d="M36 30 H62 M36 40 H62" fill="none" stroke="#fff" stroke-width="4"/>'
            '<rect x="31" y="6" width="36" height="12" rx="3" fill="#fff"/>')


def _p_wallet():
    return ('<rect x="28" y="14" width="50" height="30" rx="2" fill="#9BE08F"/>'
            '<circle cx="53" cy="24" r="5" fill="#fff" stroke-width="2"/>'
            '<rect x="8" y="30" width="84" height="58" rx="8" fill="#B5835A"/>'
            '<rect x="14" y="36" width="72" height="46" rx="5" fill="none" stroke="#F5D7B0" stroke-width="2" stroke-dasharray="4 4"/>'
            '<path d="M60 46 H92 V72 H60 q-6 0 -6 -6 V52 q0 -6 6 -6 Z" fill="#D9A57A"/>'
            '<circle cx="66" cy="59" r="4" fill="#FFD54F" stroke-width="2"/>')


def _p_airplane():
    return ('<g transform="rotate(45 50 50)">'
            '<path d="M50 38 L8 60 V68 L50 56 L92 68 V60 Z" fill="#A8D8FF"/>'
            '<rect x="24" y="58" width="8" height="12" rx="3" fill="#C8C8C8" stroke-width="2"/>'
            '<rect x="68" y="58" width="8" height="12" rx="3" fill="#C8C8C8" stroke-width="2"/>'
            '<path d="M50 76 L32 88 V94 L50 88 L68 94 V88 Z" fill="#A8D8FF"/>'
            '<path d="M50 4 q8 0 8 14 V80 q0 14 -8 14 q-8 0 -8 -14 V18 q0 -14 8 -14 Z" fill="#fff"/>'
            '<path d="M45 16 q5 -6 10 0 v4 h-10 Z" fill="#2b2b2b" stroke-width="2"/></g>')


def _p_bicycle():
    frame = "M24 66 L50 66 L70 40 M24 66 L40 40 L50 66 M40 40 H70 L76 66"
    return ('<circle cx="24" cy="66" r="18" fill="#fff" stroke-width="5"/><circle cx="76" cy="66" r="18" fill="#fff" stroke-width="5"/>'
            '<circle cx="24" cy="66" r="3" fill="#2b2b2b"/><circle cx="76" cy="66" r="3" fill="#2b2b2b"/>'
            f'<path d="{frame}" fill="none" stroke-width="8"/>'
            f'<path d="{frame}" fill="none" stroke="#4CC98A" stroke-width="4"/>'
            '<path d="M40 40 L38 32 M70 40 L66 26 H78" fill="none" stroke-width="4"/>'
            '<path d="M28 28 h18 q2 5 -4 7 h-10 q-6 -2 -4 -7 Z" fill="#2b2b2b"/>'
            '<circle cx="50" cy="66" r="5" fill="#FFD54F" stroke-width="2"/>')


def _p_sponge():
    return ('<circle cx="24" cy="22" r="8" fill="#DFF3FF" stroke-width="2"/><circle cx="42" cy="12" r="6" fill="#DFF3FF" stroke-width="2"/>'
            '<circle cx="62" cy="22" r="9" fill="#DFF3FF" stroke-width="2"/><circle cx="80" cy="12" r="5" fill="#DFF3FF" stroke-width="2"/>'
            '<path d="M58 20 q2 -4 6 -4 M20 20 q2 -3 5 -3" fill="none" stroke="#fff" stroke-width="2"/>'
            '<rect x="10" y="48" width="80" height="38" rx="6" fill="#FFD54F"/>'
            '<rect x="10" y="36" width="80" height="16" rx="5" fill="#4CC98A"/>'
            '<circle cx="24" cy="62" r="3" fill="#FFB347" stroke-width="1.5"/><circle cx="40" cy="74" r="4" fill="#FFB347" stroke-width="1.5"/>'
            '<circle cx="60" cy="62" r="3.5" fill="#FFB347" stroke-width="1.5"/><circle cx="76" cy="74" r="3" fill="#FFB347" stroke-width="1.5"/>'
            '<circle cx="80" cy="60" r="2.5" fill="#FFB347" stroke-width="1.5"/>')


def _p_candle():
    return ('<ellipse cx="50" cy="88" rx="34" ry="8" fill="#FFD54F"/>'
            '<path d="M50 34 V24" stroke-width="3"/>'
            '<rect x="34" y="34" width="32" height="54" rx="3" fill="#FF9AC1"/>'
            '<path d="M34 34 H66 V44 q-4 8 -8 0 q-4 12 -8 0 q-4 6 -8 0 q-3 10 -6 0 q-1 4 -2 0 Z" fill="#FFC9DE" stroke-width="2.5"/>'
            '<path d="M40 56 V78" fill="none" stroke="#fff" stroke-width="4"/>'
            '<path d="M50 4 q14 16 0 24 q-14 -8 0 -24 Z" fill="#FFB347"/>'
            '<path d="M50 14 q6 8 0 12 q-6 -4 0 -12 Z" fill="#FFE97A" stroke-width="1.5"/>')


def _p_spray_bottle():
    return ('<path d="M58 30 q8 10 2 22 q-6 -2 -6 -10 V30 Z" fill="#FF7F7F"/>'
            '<path d="M32 16 H72 L80 22 V30 H54 L52 38 H40 L38 28 H32 Z" fill="#FF7F7F"/>'
            '<rect x="40" y="36" width="14" height="12" fill="#fff"/>'
            '<path d="M28 46 H66 V88 q0 6 -6 6 H34 q-6 0 -6 -6 Z" fill="#A8D8FF"/>'
            '<rect x="34" y="60" width="26" height="18" rx="3" fill="#fff" stroke-width="2"/>'
            '<path d="M47 63 q-6 8 0 11 q6 -3 0 -11 Z" fill="#A8D8FF" stroke-width="1.5"/>'
            '<path d="M86 20 h6 M86 26 h9 M86 32 h6" stroke-width="2.5"/>')


def _p_magic_wand():
    return ('<path d="M16 90 L58 46" stroke-width="10"/><path d="M16 90 L58 46" stroke="#A98BEB" stroke-width="5"/>'
            '<path d="M16 90 L24 82" stroke="#fff" stroke-width="5"/>'
            '<path d="M70 6 L76 20 L91 21 L80 31 L83 46 L70 38 L57 46 L60 31 L49 21 L64 20 Z" fill="#FFD54F"/>'
            '<path d="M22 22 v10 M17 27 h10 M88 62 v8 M84 66 h8" stroke-width="3"/>')


def _p_crown():
    return ('<path d="M12 78 L10 28 L32 50 L50 18 L68 50 L90 28 L88 78 Z" fill="#FFD54F"/>'
            '<rect x="12" y="66" width="76" height="16" rx="3" fill="#FFB347"/>'
            '<circle cx="30" cy="74" r="4" fill="#FF7F7F"/><circle cx="50" cy="74" r="4" fill="#A8D8FF"/>'
            '<circle cx="70" cy="74" r="4" fill="#4CC98A"/>'
            '<circle cx="10" cy="26" r="5" fill="#FF9AC1"/><circle cx="50" cy="16" r="5" fill="#FF9AC1"/>'
            '<circle cx="90" cy="26" r="5" fill="#FF9AC1"/>')


def _p_party_hat():
    return ('<path d="M50 14 L80 84 Q50 96 20 84 Z" fill="#A8D8FF"/>'
            '<circle cx="48" cy="40" r="5" fill="#FF9AC1"/><circle cx="60" cy="62" r="5" fill="#FFD54F"/>'
            '<circle cx="38" cy="68" r="5" fill="#FF7F7F"/>'
            '<path d="M20 84 Q50 96 80 84" fill="none" stroke="#FF9AC1" stroke-width="7"/>'
            '<path d="M18 80 Q50 92 82 80" fill="none" stroke-width="2"/>'
            '<path d="M18 88 Q50 100 82 88" fill="none" stroke-width="2"/>'
            '<circle cx="50" cy="12" r="9" fill="#FFD54F"/>')


def _p_gift():
    return ('<rect x="14" y="44" width="72" height="48" rx="3" fill="#A8D8FF"/>'
            '<rect x="8" y="32" width="84" height="16" rx="3" fill="#A8D8FF"/>'
            '<rect x="43" y="32" width="14" height="60" fill="#FF9AC1"/>'
            '<path d="M50 32 Q30 6 22 18 Q16 30 50 32 Z M50 32 Q70 6 78 18 Q84 30 50 32 Z" fill="#FF9AC1"/>'
            '<circle cx="50" cy="30" r="5" fill="#FF7F7F"/>')


def _p_birthday_cake():
    candles = "".join(
        f'<rect x="{x - 3}" y="24" width="6" height="18" rx="1" fill="#A8D8FF"/>'
        f'<path d="M{x} 10 q6 8 0 12 q-6 -4 0 -12 Z" fill="#FFB347" stroke-width="2"/>' for x in (30, 50, 70))
    return (candles + '<rect x="12" y="42" width="76" height="44" rx="5" fill="#F5D7B0"/>'
            '<path d="M12 50 q0 -8 8 -8 h60 q8 0 8 8 v4 q-6 8 -12 0 q-6 8 -13 0 q-6 8 -13 0 q-6 8 -13 0 q-6 8 -13 0 q-6 8 -12 0 Z" fill="#FF9AC1"/>'
            '<path d="M8 88 H92" stroke-width="5"/>'
            '<circle cx="30" cy="72" r="3" fill="#FF7F7F" stroke="none"/><circle cx="50" cy="74" r="3" fill="#4CC98A" stroke="none"/>'
            '<circle cx="70" cy="72" r="3" fill="#A98BEB" stroke="none"/>')


def _p_cupcake():
    return ('<path d="M22 54 H78 L68 94 H32 Z" fill="#A8D8FF"/>'
            '<path d="M38 56 L42 92 M50 56 V92 M62 56 L58 92" stroke-width="2"/>'
            '<path d="M18 56 q-6 -14 10 -18 q-2 -16 16 -16 q6 -10 12 0 q18 0 16 16 q16 4 10 18 Z" fill="#FF9AC1"/>'
            '<path d="M30 40 q4 -6 12 -6" fill="none" stroke="#fff" stroke-width="4"/>'
            '<path d="M50 18 q2 -10 10 -12" fill="none" stroke-width="3"/>'
            '<circle cx="50" cy="18" r="8" fill="#FF7F7F"/>')


def _p_kite():
    return ('<path d="M50 74 q-10 8 0 14 q10 6 2 12" fill="none" stroke-width="2"/>'
            '<path d="M50 4 L50 40 L18 40 Z" fill="#FFD54F"/><path d="M50 4 L82 40 L50 40 Z" fill="#FF7F7F"/>'
            '<path d="M18 40 L50 40 L50 76 Z" fill="#FF7F7F"/><path d="M50 40 L82 40 L50 76 Z" fill="#FFD54F"/>'
            '<path d="M44 82 l-8 -4 v10 Z M56 92 l8 -4 v10 Z" fill="#A8D8FF" stroke-width="2"/>')


def _p_bubble_wand():
    return ('<path d="M18 96 L38 56" stroke-width="10"/><path d="M18 96 L38 56" stroke="#FF9AC1" stroke-width="5"/>'
            '<circle cx="46" cy="38" r="19" fill="none" stroke-width="9"/>'
            '<circle cx="46" cy="38" r="19" fill="none" stroke="#FF9AC1" stroke-width="4"/>'
            '<circle cx="80" cy="18" r="12" fill="#DFF3FF"/><path d="M74 14 q2 -4 6 -5" fill="none" stroke="#fff" stroke-width="3"/>'
            '<circle cx="84" cy="54" r="8" fill="#DFF3FF"/><circle cx="68" cy="78" r="5" fill="#DFF3FF"/>')


def _p_butterfly_net():
    return ('<path d="M12 96 L46 34" stroke-width="10"/><path d="M12 96 L46 34" stroke="#B5835A" stroke-width="5"/>'
            '<path d="M42 26 Q40 72 68 78 Q92 70 90 26 Z" fill="#fff"/>'
            '<path d="M50 30 Q54 64 66 76 M66 32 V76 M82 30 Q80 62 68 76 M46 50 H88 M54 66 H82" fill="none" stroke-width="2"/>'
            '<ellipse cx="66" cy="26" rx="24" ry="9" fill="none" stroke-width="7"/>'
            '<ellipse cx="66" cy="26" rx="24" ry="9" fill="none" stroke="#FFD54F" stroke-width="3"/>')


def _p_shovel():
    return ('<path d="M50 14 V62" stroke-width="10"/><path d="M50 14 V62" stroke="#FFD54F" stroke-width="5"/>'
            '<rect x="34" y="6" width="32" height="10" rx="5" fill="#FFD54F"/>'
            '<path d="M28 56 H72 V72 Q72 92 50 98 Q28 92 28 72 Z" fill="#FF7F7F"/>'
            '<path d="M36 64 v10" stroke="#fff" stroke-width="4"/>')


def _p_sandcastle():
    return ('<path d="M50 34 V10" stroke-width="3"/><path d="M50 10 L66 15 L50 20 Z" fill="#FF7F7F"/>'
            '<path d="M8 92 V50 h6 v7 h6 v-7 h6 v7 h6 v-7 h4 V92 Z" fill="#FFE08A"/>'
            '<path d="M92 92 V50 h-6 v7 h-6 v-7 h-6 v7 h-6 v-7 h-4 V92 Z" fill="#FFE08A"/>'
            '<path d="M34 92 V34 h7 v7 h6 v-7 h6 v7 h6 v-7 h7 V92 Z" fill="#FFE08A"/>'
            '<path d="M42 92 V78 q8 -12 16 0 V92 Z" fill="#B5835A"/>'
            '<circle cx="50" cy="56" r="5" fill="#A8D8FF"/><circle cx="21" cy="70" r="4" fill="#A8D8FF"/>'
            '<circle cx="79" cy="70" r="4" fill="#A8D8FF"/><path d="M4 92 H96" stroke-width="4"/>')


def _p_leaf():
    return ('<path d="M20 80 Q12 18 86 12 Q90 80 20 80 Z" fill="#9BE08F"/>'
            '<path d="M8 94 L74 26" fill="none" stroke-width="4"/>'
            '<path d="M36 64 L30 46 M48 52 L44 32 M60 40 L58 24 M36 64 L54 68 M48 52 L66 56 M60 40 L76 42" '
            'fill="none" stroke-width="2.5"/>')


def _p_acorn():
    return ('<path d="M26 50 Q22 82 50 96 Q78 82 74 50 Z" fill="#E0A86A"/>'
            '<path d="M38 64 q0 14 8 20" fill="none" stroke="#fff" stroke-width="4"/>'
            '<path d="M50 26 Q52 12 62 8" fill="none" stroke-width="6"/>'
            '<path d="M16 54 Q14 24 50 24 Q86 24 84 54 Q50 62 16 54 Z" fill="#B5835A"/>'
            '<path d="M28 34 L40 54 M42 28 L56 56 M58 28 L70 52 M28 46 L36 34 M40 54 L56 30 M58 56 L74 34" '
            'fill="none" stroke-width="2"/>')


def _p_apple():
    return ('<path d="M50 30 C30 16 8 30 12 56 C16 82 36 96 50 88 C64 96 84 82 88 56 C92 30 70 16 50 30 Z" fill="#FF7F7F"/>'
            '<path d="M50 30 Q50 18 56 8" fill="none" stroke="#B5835A" stroke-width="5"/>'
            '<path d="M50 30 Q50 18 56 8" fill="none" stroke-width="1.5"/>'
            '<path d="M56 20 Q66 4 84 10 Q74 26 56 20 Z" fill="#4CC98A"/>'
            '<path d="M24 46 q2 -10 12 -12" fill="none" stroke="#fff" stroke-width="5"/>')


def _p_carrot():
    return ('<path d="M66 32 Q62 10 72 4 Q78 18 66 32 Z M68 34 Q86 14 96 22 Q86 36 68 34 Z M66 32 Q74 8 88 6 Q86 24 66 32 Z" '
            'fill="#4CC98A"/>'
            '<path d="M50 26 Q72 22 76 46 L20 94 Q12 98 14 88 Z" fill="#FFB347"/>'
            '<path d="M44 42 l8 6 M34 58 l8 6 M26 74 l7 5 M60 46 l-6 -6" stroke-width="2.5"/>')


def _p_snowflake():
    arms = [(0, -1), (0.866, -0.5), (0.866, 0.5), (0, 1), (-0.866, 0.5), (-0.866, -0.5)]
    d = ""
    for dx, dy in arms:
        d += f"M50 50 L{50 + 42 * dx:.1f} {50 + 42 * dy:.1f} "
        bx, by = 50 + 26 * dx, 50 + 26 * dy
        for s in (1, -1):
            ux, uy = 0.5 * dx - s * 0.866 * dy, 0.5 * dy + s * 0.866 * dx
            d += f"M{bx:.1f} {by:.1f} L{bx + 12 * ux:.1f} {by + 12 * uy:.1f} "
    return (f'<path d="{d}" fill="none" stroke-width="11"/><path d="{d}" fill="none" stroke="#A8D8FF" stroke-width="5"/>'
            '<circle cx="50" cy="50" r="9" fill="#DFF3FF"/>')


def _p_rainbow():
    bands = "".join(f'<path d="M{50 - r} 72 A{r} {r} 0 0 1 {50 + r} 72 Z" fill="{c}"/>'
                    for r, c in ((44, "#FF7F7F"), (36, "#FFB347"), (28, "#FFE97A"), (20, "#4CC98A"), (12, "#A8D8FF")))
    return (bands + '<path d="M50 72 H38 A12 12 0 0 1 62 72 Z" fill="#fff"/>'
            '<path d="M4 82 q-2 -12 10 -12 q4 -10 14 -4 q10 0 8 10 q2 8 -6 8 h-20 q-8 0 -6 -2 Z" fill="#fff"/>'
            '<path d="M64 82 q-2 -12 10 -12 q4 -10 14 -4 q10 0 8 10 q2 8 -6 8 h-20 q-8 0 -6 -2 Z" fill="#fff"/>')


def _p_moon():
    return ('<path d="M60 10 A40 40 0 1 0 90 72 A32 32 0 0 1 60 10 Z" fill="#FFE97A"/>'
            '<path d="M26 40 q4 -12 14 -18" fill="none" stroke="#fff" stroke-width="5"/>'
            '<circle cx="34" cy="64" r="4" fill="#FFD54F" stroke-width="2"/><circle cx="48" cy="80" r="3" fill="#FFD54F" stroke-width="2"/>')


def _p_star():
    return ('<path d="M50 10 L62 38 L92 40 L69 60 L76 90 L50 74 L24 90 L31 60 L8 40 L38 38 Z" fill="#FFD54F"/>'
            '<path d="M40 44 L46 32" fill="none" stroke="#fff" stroke-width="5"/>')


def _p_sun_hat():
    return ('<ellipse cx="50" cy="68" rx="46" ry="16" fill="#FFE08A"/>'
            '<path d="M26 68 Q26 28 50 28 Q74 28 74 68 Q50 76 26 68 Z" fill="#FFE08A"/>'
            '<path d="M27 56 Q50 64 73 56 L74 66 Q50 74 26 66 Z" fill="#FF9AC1"/>'
            '<circle cx="70" cy="56" r="6" fill="#fff"/><circle cx="70" cy="56" r="2.5" fill="#FFD54F" stroke-width="1.5"/>'
            '<path d="M36 40 q4 -6 10 -7" fill="none" stroke="#fff" stroke-width="4"/>')


def _p_music_note():
    return ('<path d="M38 74 V24 M80 64 V14" stroke-width="5"/>'
            '<path d="M36 22 L82 10 V26 L36 38 Z" fill="#2b2b2b"/>'
            '<ellipse cx="28" cy="78" rx="13" ry="10" transform="rotate(-20 28 78)" fill="#A98BEB"/>'
            '<ellipse cx="70" cy="68" rx="13" ry="10" transform="rotate(-20 70 68)" fill="#A98BEB"/>'
            '<path d="M22 74 q4 -4 10 -4" fill="none" stroke="#fff" stroke-width="3"/>')


def _p_guitar():
    strings = "".join(f'<path d="M{x} 10 V80" stroke-width="1"/>' for x in (47, 50, 53))
    return ('<g transform="rotate(35 50 50)">'
            '<rect x="45" y="6" width="10" height="44" fill="#B5835A"/>'
            '<rect x="42" y="-2" width="16" height="12" rx="3" fill="#B5835A"/>'
            '<path d="M50 36 C36 36 32 46 36 56 C22 60 26 98 50 98 C74 98 78 60 64 56 C68 46 64 36 50 36 Z" fill="#FFB347"/>'
            '<circle cx="50" cy="64" r="7" fill="#2b2b2b"/>'
            '<rect x="42" y="80" width="16" height="5" rx="1" fill="#B5835A" stroke-width="2"/>'
            + strings + '</g>')


def _p_drum():
    return ('<path d="M34 30 L14 8 M66 30 L86 8" stroke-width="8"/><path d="M34 30 L14 8 M66 30 L86 8" stroke="#F5D7B0" stroke-width="4"/>'
            '<circle cx="13" cy="7" r="5" fill="#FF9AC1"/><circle cx="87" cy="7" r="5" fill="#FF9AC1"/>'
            '<path d="M12 42 V80 Q50 100 88 80 V42 Z" fill="#FF7F7F"/>'
            '<path d="M12 54 L26 84 L38 56 L50 88 L62 56 L74 84 L88 54" fill="none" stroke="#fff" stroke-width="3"/>'
            '<path d="M12 78 Q50 98 88 78" fill="none" stroke="#FFD54F" stroke-width="6"/>'
            '<ellipse cx="50" cy="42" rx="38" ry="12" fill="#fff"/>'
            '<path d="M12 42 Q50 64 88 42" fill="none" stroke="#FFD54F" stroke-width="5"/>'
            '<ellipse cx="50" cy="42" rx="38" ry="12" fill="none"/>')


def _p_trumpet():
    return ('<path d="M24 52 Q20 70 36 70 H52 Q64 70 60 52" fill="none" stroke-width="9"/>'
            '<path d="M24 52 Q20 70 36 70 H52 Q64 70 60 52" fill="none" stroke="#FFD54F" stroke-width="4"/>'
            '<rect x="30" y="30" width="7" height="14" fill="#FFD54F" stroke-width="2.5"/>'
            '<rect x="41" y="30" width="7" height="14" fill="#FFD54F" stroke-width="2.5"/>'
            '<rect x="52" y="30" width="7" height="14" fill="#FFD54F" stroke-width="2.5"/>'
            '<rect x="28" y="26" width="11" height="5" rx="2" fill="#FFB347" stroke-width="2"/>'
            '<rect x="39" y="26" width="11" height="5" rx="2" fill="#FFB347" stroke-width="2"/>'
            '<rect x="50" y="26" width="11" height="5" rx="2" fill="#FFB347" stroke-width="2"/>'
            '<path d="M8 44 h6 v12 h-6 Z" fill="#C8C8C8"/>'
            '<path d="M14 44 H66 Q76 42 88 26 V74 Q76 58 66 56 H14 Z" fill="#FFD54F"/>'
            '<ellipse cx="88" cy="50" rx="6" ry="24" fill="#FFB347"/>'
            '<path d="M20 48 H56" stroke="#fff" stroke-width="3"/>')


def _p_microphone():
    return ('<path d="M36 54 H64 L57 94 H43 Z" fill="#A98BEB"/>'
            '<path d="M47 66 v20" stroke="#fff" stroke-width="3"/>'
            '<circle cx="50" cy="28" r="23" fill="#C8C8C8"/>'
            '<path d="M30 18 H70 M28 28 H72 M30 38 H70 M40 8 V48 M50 6 V50 M60 8 V48" stroke-width="2"/>'
            '<circle cx="50" cy="28" r="23" fill="none" stroke-width="4"/>'
            '<rect x="32" y="48" width="36" height="9" rx="3" fill="#FF9AC1"/>')


def _p_medal():
    return ('<path d="M26 4 H44 L58 50 H40 Z" fill="#A8D8FF"/><path d="M74 4 H56 L42 50 H60 Z" fill="#FF7F7F"/>'
            '<circle cx="50" cy="68" r="26" fill="#FFD54F"/><circle cx="50" cy="68" r="18" fill="none" stroke-width="2"/>'
            '<path d="M50 56 L53 63 L60 64 L54 68 L56 76 L50 72 L44 76 L46 68 L40 64 L47 63 Z" fill="#fff" stroke-width="2"/>')


def _p_rosette():
    return ('<path d="M40 58 L28 96 L38 90 L46 98 L54 62 Z" fill="#A8D8FF"/>'
            '<path d="M60 58 L72 96 L62 90 L54 98 L46 62 Z" fill="#A8D8FF"/>'
            '<path d="M50 4 L57 12 L67 9 L69 19 L79 21 L76 31 L84 38 L76 45 L79 55 L69 57 L67 67 L57 64 L50 72 L43 64 '
            'L33 67 L31 57 L21 55 L24 45 L16 38 L24 31 L21 21 L31 19 L33 9 L43 12 Z" fill="#4CC98A"/>'
            '<circle cx="50" cy="38" r="20" fill="#FFD54F"/><circle cx="50" cy="38" r="13" fill="#fff" stroke-width="2"/>'
            '<path d="M50 30 L52 36 L58 36 L53 40 L55 46 L50 42 L45 46 L47 40 L42 36 L48 36 Z" fill="#FFD54F" stroke-width="1.5"/>')


def _p_confetti_popper():
    return ('<path d="M14 92 L36 48 L58 70 Z" fill="#FF9AC1"/>'
            '<path d="M22.8 74.4 L27.2 65.6 L40.4 78.8 L31.6 83.2 Z" fill="#FFD54F"/>'
            '<ellipse cx="47" cy="59" rx="15.6" ry="6" transform="rotate(45 47 59)" fill="#FFB347"/>'
            '<rect x="56" y="26" width="8" height="8" transform="rotate(20 60 30)" fill="#A8D8FF" stroke-width="2"/>'
            '<rect x="80" y="40" width="8" height="8" transform="rotate(-25 84 44)" fill="#4CC98A" stroke-width="2"/>'
            '<circle cx="78" cy="16" r="5" fill="#FF7F7F" stroke-width="2"/><circle cx="40" cy="22" r="4" fill="#FFD54F" stroke-width="2"/>'
            '<circle cx="88" cy="70" r="4" fill="#C9A2F2" stroke-width="2"/>'
            '<path d="M66 6 q4 6 0 12 M92 20 q-6 4 -2 10 M70 56 q6 -4 12 0" fill="none" stroke-width="2.5"/>'
            '<path d="M58 50 L66 42 M50 44 L52 36 M64 60 L72 60" stroke-width="2.5"/>')


def _p_lollipop():
    return ('<path d="M50 66 V98" stroke-width="9"/><path d="M50 66 V98" stroke="#fff" stroke-width="4"/>'
            '<circle cx="50" cy="38" r="30" fill="#FF9AC1"/>'
            '<path d="M50 38 a4 4 0 0 1 8 0 a8 8 0 0 1 -16 0 a12 12 0 0 1 24 0 a16 16 0 0 1 -32 0 a20 20 0 0 1 40 0" '
            'fill="none" stroke="#fff" stroke-width="5"/>'
            '<path d="M42 70 l-10 -6 v14 Z M58 70 l10 -6 v14 Z" fill="#A8D8FF" stroke-width="2.5"/>'
            '<circle cx="50" cy="70" r="4" fill="#A8D8FF" stroke-width="2.5"/>')


def _p_cookie():
    return ('<path d="M70 17 A40 40 0 1 0 89 45 A9 9 0 0 1 80 33 A9 9 0 0 1 70 17 Z" fill="#E8B878"/>'
            '<ellipse cx="36" cy="40" rx="5" ry="4" fill="#7A4A2A" stroke-width="2"/>'
            '<ellipse cx="58" cy="36" rx="4" ry="5" fill="#7A4A2A" stroke-width="2"/>'
            '<ellipse cx="30" cy="64" rx="4" ry="5" fill="#7A4A2A" stroke-width="2"/>'
            '<ellipse cx="54" cy="58" rx="5" ry="4" fill="#7A4A2A" stroke-width="2"/>'
            '<ellipse cx="46" cy="80" rx="5" ry="4" fill="#7A4A2A" stroke-width="2"/>'
            '<ellipse cx="72" cy="70" rx="4" ry="5" fill="#7A4A2A" stroke-width="2"/>')


def _p_donut():
    sprinkles = "".join(f'<path d="M{x} {y} l{dx} {dy}" stroke="{c}" stroke-width="4"/>'
                        for x, y, dx, dy, c in ((34, 28, 5, -3, "#A8D8FF"), (62, 26, 5, 3, "#FFD54F"),
                                                (74, 48, 1, 6, "#4CC98A"), (26, 54, 2, 6, "#FFD54F"),
                                                (40, 72, 6, 1, "#A98BEB"), (64, 68, 5, -4, "#A8D8FF"),
                                                (48, 22, 6, 0, "#4CC98A")))
    return ('<circle cx="50" cy="50" r="42" fill="#E8B878"/>'
            '<path d="M50 14 q10 -2 16 4 q10 0 12 10 q10 6 8 16 q4 10 -4 16 q0 12 -12 14 q-6 8 -18 6 q-10 6 -18 -2 '
            'q-12 0 -14 -12 q-10 -6 -6 -18 q-4 -10 6 -16 q2 -12 14 -12 q6 -8 16 -6 Z" fill="#FF9AC1"/>'
            + sprinkles + '<circle cx="50" cy="50" r="11" fill="#fff"/>')


def _p_watermelon():
    seeds = "".join(f'<ellipse cx="{x}" cy="{y}" rx="2.5" ry="4" fill="#2b2b2b" stroke="none"/>'
                    for x, y in ((32, 40), (50, 44), (68, 40), (40, 56), (60, 56), (50, 66)))
    return ('<path d="M6 30 A44 44 0 0 0 94 30 Z" fill="#4CC98A"/>'
            '<path d="M13 30 A37 37 0 0 0 87 30 Z" fill="#fff" stroke="none"/>'
            '<path d="M18 30 A32 32 0 0 0 82 30 Z" fill="#FF7F7F"/>' + seeds +
            '<path d="M6 30 H94" stroke-width="3"/>')


def _p_strawberry():
    seeds = "".join(f'<ellipse cx="{x}" cy="{y}" rx="2" ry="3" fill="#FFE97A" stroke="none"/>'
                    for x, y in ((34, 46), (50, 44), (66, 46), (28, 60), (42, 58), (58, 58), (72, 60),
                                 (36, 72), (50, 72), (64, 72), (44, 84), (56, 84)))
    return ('<path d="M50 96 C22 84 10 50 22 36 Q50 24 78 36 C90 50 78 84 50 96 Z" fill="#FF7F7F"/>' + seeds +
            '<path d="M50 34 L36 24 L44 30 L26 30 L42 36 L50 42 L58 36 L74 30 L56 30 L64 24 Z" fill="#4CC98A"/>'
            '<path d="M50 30 Q50 16 58 8" fill="none" stroke-width="5"/>'
            '<path d="M50 30 Q50 16 58 8" fill="none" stroke="#4CC98A" stroke-width="2"/>')


def _p_tulip():
    return ('<path d="M50 56 V96" stroke-width="9"/><path d="M50 56 V96" stroke="#4CC98A" stroke-width="4"/>'
            '<path d="M50 92 Q26 86 22 58 Q44 64 50 86 Z" fill="#9BE08F"/>'
            '<path d="M50 92 Q74 84 78 64 Q58 68 52 86 Z" fill="#9BE08F"/>'
            '<path d="M28 14 L40 30 L50 8 L60 30 L72 14 V40 Q72 62 50 62 Q28 62 28 40 Z" fill="#FF7F7F"/>'
            '<path d="M36 36 v10" stroke="#fff" stroke-width="4"/>')


def _p_cactus():
    return ('<path d="M42 54 H28 Q22 54 22 48 V30 Q22 24 27 24 Q32 24 32 30 V44 H42 Z" fill="#4CC98A"/>'
            '<path d="M58 44 H72 Q78 44 78 38 V24 Q78 18 73 18 Q68 18 68 24 V34 H58 Z" fill="#4CC98A"/>'
            '<path d="M38 72 V22 Q38 8 50 8 Q62 8 62 22 V72 Z" fill="#4CC98A"/>'
            '<path d="M46 20 v40 M54 20 v40" stroke-width="2"/>'
            '<circle cx="50" cy="8" r="5" fill="#FF9AC1"/>'
            '<path d="M32 70 H68 L63 96 H37 Z" fill="#FFB347"/>'
            '<rect x="28" y="66" width="44" height="10" rx="3" fill="#FFB347"/>')


def _p_seashell():
    return ('<path d="M40 82 H60 L56 94 H44 Z" fill="#FF9AC1"/>'
            '<path d="M50 86 L10 46 Q6 32 16 28 Q16 14 30 14 Q38 4 50 8 Q62 4 70 14 Q84 14 84 28 Q94 32 90 46 Z" fill="#FFB0C8"/>'
            '<path d="M50 86 L14 34 M50 86 L28 18 M50 86 V10 M50 86 L72 18 M50 86 L86 34" fill="none" stroke-width="2.5"/>')


def _p_megaphone():
    return ('<path d="M36 58 V76 H48 V60" fill="#C8C8C8"/>'
            '<rect x="8" y="40" width="14" height="20" rx="3" fill="#C8C8C8"/>'
            '<path d="M20 38 L74 16 V84 L20 62 Z" fill="#FF7F7F"/>'
            '<path d="M30 44 L58 32" stroke="#fff" stroke-width="4"/>'
            '<ellipse cx="74" cy="50" rx="8" ry="34" fill="#fff"/>'
            '<path d="M86 38 q5 12 0 24 M92 30 q7 20 0 40" fill="none" stroke-width="3"/>')


PROPS = {
    "magnifier": _p_magnifier,
    "pencil": _p_pencil,
    "ruler": _p_ruler,
    "stopwatch": _p_stopwatch,
    "scale": _p_scale,
    "ladder": _p_ladder,
    "trophy": _p_trophy,
    "book": _p_book,
    "lightbulb": _p_lightbulb,
    "stethoscope": _p_stethoscope,
    "heart": _p_heart,
    "balloon": _p_balloon,
    "flag": _p_flag,
    "puzzle": _p_puzzle,
    "rocket": _p_rocket,
    "calculator": _p_calculator,
    "abacus": _p_abacus,
    "protractor": _p_protractor,
    "drawing_compass": _p_drawing_compass,
    "chalkboard": _p_chalkboard,
    "eraser": _p_eraser,
    "scissors": _p_scissors,
    "glue": _p_glue,
    "crayon": _p_crayon,
    "paintbrush": _p_paintbrush,
    "palette": _p_palette,
    "dice": _p_dice,
    "clock": _p_clock,
    "hourglass": _p_hourglass,
    "calendar": _p_calendar,
    "backpack": _p_backpack,
    "notebook": _p_notebook,
    "sticky_note": _p_sticky_note,
    "magnet": _p_magnet,
    "globe": _p_globe,
    "microscope": _p_microscope,
    "telescope": _p_telescope,
    "test_tube": _p_test_tube,
    "beaker": _p_beaker,
    "atom": _p_atom,
    "bar_chart": _p_bar_chart,
    "pie_chart": _p_pie_chart,
    "number_blocks": _p_number_blocks,
    "abc_blocks": _p_abc_blocks,
    "set_square": _p_set_square,
    "pencil_case": _p_pencil_case,
    "stapler": _p_stapler,
    "paperclip": _p_paperclip,
    "pushpin": _p_pushpin,
    "bookmark": _p_bookmark,
    "diploma": _p_diploma,
    "gold_star": _p_gold_star,
    "laptop": _p_laptop,
    "keyboard": _p_keyboard,
    "computer_mouse": _p_computer_mouse,
    "floppy_disk": _p_floppy_disk,
    "microchip": _p_microchip,
    "gear": _p_gear,
    "wrench": _p_wrench,
    "screwdriver": _p_screwdriver,
    "hammer": _p_hammer,
    "toolbox": _p_toolbox,
    "map": _p_map,
    "compass_rose": _p_compass_rose,
    "signpost": _p_signpost,
    "traffic_cone": _p_traffic_cone,
    "maze": _p_maze,
    "rope": _p_rope,
    "chain": _p_chain,
    "bucket": _p_bucket,
    "funnel": _p_funnel,
    "faucet": _p_faucet,
    "pipe": _p_pipe,
    "coins": _p_coins,
    "piggy_bank": _p_piggy_bank,
    "key": _p_key,
    "padlock": _p_padlock,
    "envelope": _p_envelope,
    "flashlight": _p_flashlight,
    "binoculars": _p_binoculars,
    "stack_of_plates": _p_stack_of_plates,
    "ticket": _p_ticket,
    "tree_diagram": _p_tree_diagram,
    "network_graph": _p_network_graph,
    "bridge": _p_bridge,
    "train": _p_train,
    "toy_car": _p_toy_car,
    "battery": _p_battery,
    "plug": _p_plug,
    "bandage": _p_bandage,
    "first_aid_kit": _p_first_aid_kit,
    "thermometer": _p_thermometer,
    "syringe": _p_syringe,
    "pill_bottle": _p_pill_bottle,
    "ice_pack": _p_ice_pack,
    "ambulance": _p_ambulance,
    "stretcher": _p_stretcher,
    "oxygen_tank": _p_oxygen_tank,
    "bp_cuff": _p_bp_cuff,
    "clipboard": _p_clipboard,
    "gloves": _p_gloves,
    "face_mask": _p_face_mask,
    "splint": _p_splint,
    "defibrillator": _p_defibrillator,
    "radio": _p_radio,
    "siren": _p_siren,
    "sling": _p_sling,
    "tweezers": _p_tweezers,
    "cotton_swab": _p_cotton_swab,
    "eye_chart": _p_eye_chart,
    "tooth": _p_tooth,
    "bone": _p_bone,
    "brain": _p_brain,
    "lungs": _p_lungs,
    "anatomical_heart": _p_anatomical_heart,
    "red_cross": _p_red_cross,
    "wheelchair": _p_wheelchair,
    "crutch": _p_crutch,
    "hot_water_bottle": _p_hot_water_bottle,
    "water_bottle": _p_water_bottle,
    "heartbeat_monitor": _p_heartbeat_monitor,
    "penlight": _p_penlight,
    "trauma_shears": _p_trauma_shears,
    "blanket": _p_blanket,
    "helmet": _p_helmet,
    "whistle": _p_whistle,
    "teacup": _p_teacup,
    "chopsticks": _p_chopsticks,
    "noodle_bowl": _p_noodle_bowl,
    "dumpling": _p_dumpling,
    "pizza": _p_pizza,
    "gelato": _p_gelato,
    "coffee_mug": _p_coffee_mug,
    "passport": _p_passport,
    "suitcase": _p_suitcase,
    "umbrella": _p_umbrella,
    "broom": _p_broom,
    "watering_can": _p_watering_can,
    "potted_plant": _p_potted_plant,
    "toothbrush": _p_toothbrush,
    "pillow": _p_pillow,
    "alarm_clock": _p_alarm_clock,
    "shopping_bag": _p_shopping_bag,
    "phone": _p_phone,
    "headphones": _p_headphones,
    "camera": _p_camera,
    "paper_lantern": _p_paper_lantern,
    "hand_fan": _p_hand_fan,
    "red_envelope": _p_red_envelope,
    "mooncake": _p_mooncake,
    "moka_pot": _p_moka_pot,
    "spaghetti": _p_spaghetti,
    "lemon": _p_lemon,
    "frying_pan": _p_frying_pan,
    "rice_bowl": _p_rice_bowl,
    "laundry_basket": _p_laundry_basket,
    "sock": _p_sock,
    "wallet": _p_wallet,
    "airplane": _p_airplane,
    "bicycle": _p_bicycle,
    "sponge": _p_sponge,
    "candle": _p_candle,
    "spray_bottle": _p_spray_bottle,
    "magic_wand": _p_magic_wand,
    "crown": _p_crown,
    "party_hat": _p_party_hat,
    "gift": _p_gift,
    "birthday_cake": _p_birthday_cake,
    "cupcake": _p_cupcake,
    "kite": _p_kite,
    "bubble_wand": _p_bubble_wand,
    "butterfly_net": _p_butterfly_net,
    "shovel": _p_shovel,
    "sandcastle": _p_sandcastle,
    "leaf": _p_leaf,
    "acorn": _p_acorn,
    "apple": _p_apple,
    "carrot": _p_carrot,
    "snowflake": _p_snowflake,
    "rainbow": _p_rainbow,
    "moon": _p_moon,
    "star": _p_star,
    "sun_hat": _p_sun_hat,
    "music_note": _p_music_note,
    "guitar": _p_guitar,
    "drum": _p_drum,
    "trumpet": _p_trumpet,
    "microphone": _p_microphone,
    "medal": _p_medal,
    "rosette": _p_rosette,
    "confetti_popper": _p_confetti_popper,
    "lollipop": _p_lollipop,
    "cookie": _p_cookie,
    "donut": _p_donut,
    "watermelon": _p_watermelon,
    "strawberry": _p_strawberry,
    "tulip": _p_tulip,
    "cactus": _p_cactus,
    "seashell": _p_seashell,
    "megaphone": _p_megaphone,
}

NAMES = list(PROPS)
