#!/usr/bin/env python3
"""Builds code and schematics of Material Supply 2. Standard library only. Run: python delivery_generator.py"""
import base64, os, struct, zlib

SLOTS = 24
TARGETS = [(279, 175, "silicon"), (279, 175, "phase-fabric"), (283, 172, "phase-fabric"), (261, 141, "silicon"), (261, 141, "phase-fabric"),
           (278, 148, "phase-fabric"), (189, 245, "silicon"), (189, 245, "phase-fabric"), (214, 226, "phase-fabric"), (201, 267, "phase-fabric"),
           (132, 275, "phase-fabric")]

def code(targets):
    o = []
    def a(t): o.extend(l.strip() for l in t.strip().split('\n'))
    a("""# Material Supply 2 by Darko: units carry items from the core to the targets below
    # Links: message1 (status), switch1 (release all units that no other processor controls)
    # UNIT: who flies. KEEP: this much of every item stays in the core. FILL: refill a target below this share of its capacity
    set UNIT @flare
    set KEEP 100
    set FILL 0.6
    # --- targets: position and item, ore 0 = slot not used. Two items for one building = two slots""")
    for k in range(1, SLOTS + 1):
        x, y, i = targets[k-1] if k <= len(targets) else (0, 0, None)
        a(f"set dest{k}_x {x}\nset dest{k}_y {y}\nset ore{k} {'@' + i if i else 0}")
    a("""# --- flags of this processor: base + slot, different for every processor
    op mul base @thisx 1000
    op add base base @thisy
    op mul base base 100
    op add base base 1000000
    op add top base 99
    set all 0
    # --- release own units (start, loaded save) or all units (switch)
    init:
    set probe null
    ubind UNIT
    jump status equal @unit null
    set probe @unit
    release:
    sensor f @unit @flag
    jump free1 equal all 1
    jump next1 lessThan f base
    jump next1 greaterThan f top
    jump free2 always
    free1:
    sensor c @unit @controller
    jump free2 equal c @unit
    jump next1 notEqual c @this
    free2:
    ucontrol flag 0 0 0 0 0
    next1:
    ubind UNIT
    jump release notEqual @unit probe
    set all 0
    control enabled switch1 0 0 0 0
    # --- main loop: probe is lost when a save is loaded, like all units in variables
    main:
    jump init equal probe null
    sensor all switch1 @enabled
    jump init equal all 1
    set busy 0
    set waited wait
    set wait 0
    set low 0
    set gone 0
    jump slots equal ask 0
    # --- a target needs a unit: look for one with flag 0, 10 per pass
    set ask 0
    sensor d free @dead
    sensor f free @flag
    op or d d f
    jump locate equal d 0
    set free null
    set i 0
    scan:
    ubind UNIT
    jump init equal @unit null
    sensor f @unit @flag
    jump next2 notEqual f 0
    sensor c @unit @controlled
    jump next2 equal c @ctrlPlayer
    sensor c @unit @controller
    jump take equal c @unit
    jump take equal c @this
    next2:
    op add i i 1
    jump scan lessThan i 10
    jump locate always
    take:
    set free @unit
    locate:
    ulocate building core false @copper cx cy found core
    slots:""")
    for k in range(1, SLOTS + 1):
        a(f"""# slot {k}
        jump slot{k+1} equal ore{k} 0
        set x dest{k}_x
        set y dest{k}_y
        set item ore{k}
        set u u{k}
        set b b{k}
        set pause p{k}
        op add want base {k}
        op add back @counter 1
        jump serve always
        set u{k} u
        set b{k} b
        set p{k} pause
        slot{k+1}:""")
    a("""# --- nobody took the free unit: start again with the first slot
    jump status equal free null
    set turn 0
    status:
    print "[accent]Material Supply 2[] by [royal]Darko[]\\nunits busy: "
    print busy
    print "\\ntargets waiting for a free unit: "
    print wait
    print "\\ntargets without building: "
    print gone
    print "\\ntargets waiting for items in the core: "
    print low
    printflush message1
    jump main always
    # ===== one target: x y item, u = its unit, b = its building, pause = do not try before
    serve:
    jump there lessThanEq pause 0
    op add gone gone 1
    there:
    sensor d u @dead
    jump idle notEqual d 0
    sensor f u @flag
    op floor d f 0
    jump work equal d want
    # --- no unit: does the target need something?
    idle:
    set u null
    sensor d b @dead
    jump unknown notEqual d 0
    sensor stock b item
    sensor cap b @itemCapacity
    op max cap cap 10
    op mul cap cap FILL
    jump return greaterThanEq stock cap
    jump need always
    unknown:
    jump return lessThan @second pause
    need:
    set ask 1
    sensor s core item
    jump enough greaterThan s KEEP
    op add low low 1
    jump return always
    enough:
    jump nofree equal free null
    jump nofree lessThanEq want turn
    set u free
    set free null
    set turn want
    ubind u
    # --- cargo of the last flight: enough for half of what is missing? Otherwise refill at the core first (flag + 0.5)
    set f want
    sensor n u @totalItems
    sensor cargo u @firstItem
    jump mark equal n 0
    jump mark notEqual cargo item
    sensor stock b item
    sensor cap b @itemCapacity
    op max cap cap 10
    op sub cap cap stock
    sensor d u @itemCapacity
    op min cap cap d
    op div cap cap 2
    jump mark greaterThanEq n cap
    op add f want 0.5
    mark:
    ucontrol flag f 0 0 0 0
    jump work always
    nofree:
    op add wait wait 1
    jump return always
    # --- has a unit: load or deliver
    work:
    op add busy busy 1
    ubind u
    sensor n u @totalItems
    sensor cargo u @firstItem
    jump load equal n 0
    jump load notEqual f want
    jump deliver equal cargo item
    load:
    ulocate building core false @copper cx cy found core
    jump return equal core null
    ucontrol approach cx cy 3 0 0
    ucontrol within cx cy 7 near 0
    jump return equal near 0
    jump fetch equal n 0
    jump fetch equal cargo item
    # --- wrong cargo goes back into the core, or away if the core is full
    ucontrol itemDrop core n 0 0 0
    sensor s core cargo
    sensor cap core @itemCapacity
    jump return lessThan s cap
    ucontrol itemDrop @air n 0 0 0
    jump return always
    # --- take what is missing in the target, plus 2 for its use during the flight
    fetch:
    set have n
    sensor room u @itemCapacity
    set n room
    sensor d b @dead
    jump amount notEqual d 0
    sensor stock b item
    sensor cap b @itemCapacity
    op max cap cap 10
    op sub n cap stock
    op add n n 2
    op min n n room
    amount:
    op sub n n have
    sensor s core item
    op sub s s KEEP
    op min n n s
    jump take2 greaterThan n 0
    jump done equal have 0
    ucontrol flag want 0 0 0 0
    jump return always
    # --- loaded: fly at once, not one pass later
    take2:
    ucontrol itemTake core item n 0 0
    sensor n u @totalItems
    jump return lessThanEq n have
    ucontrol flag want 0 0 0 0
    ucontrol approach x y 2 0 0
    jump return always
    deliver:
    ucontrol approach x y 2 0 0
    ucontrol within x y 6 near 0
    jump return equal near 0
    ucontrol getBlock x y type b floor
    jump found notEqual b null
    # --- nothing there: try again later
    op add pause @second 20
    jump done always
    found:
    set pause 0
    ucontrol itemDrop b n 0 0 0
    sensor n u @totalItems
    sensor stock b item
    sensor cap b @itemCapacity
    # --- rest: do not wait with less than 3
    jump empty equal n 0
    jump done lessThan n 3
    jump return lessThan stock cap
    jump done always
    # --- keep the unit if the target needs more and nobody else waits
    empty:
    jump done greaterThan waited 0
    op max cap cap 10
    op mul cap cap FILL
    jump return lessThan stock cap
    # --- unit is free: offer it to the next targets of this pass, meanwhile fly home
    done:
    ucontrol flag 0 0 0 0 0
    ucontrol approach cx cy 6 0 0
    select free equal free null u free
    set u null
    return:
    set @counter back""")
    return '\n'.join(o), sum(not l.startswith('#') and not l.endswith(':') for l in o)

CREDITS = "[red]Material Supply 2[]\n[stat]261225[]\nby [royal]Darko[]\n[lightgray]© 2026 Darko\nmit Claude Code[]"

# ---- schematic format
def utf(s): b = s.encode(); return struct.pack('>H', len(b)) + b
def cfg(c):
    if c is None: return b'\0'
    if isinstance(c, bool): return b'\x0a' + bytes([c])
    if isinstance(c, str): return b'\x04\x01' + utf(c)
    return b'\x0e' + struct.pack('>i', len(c)) + c
def processor(src, links):
    b = src.encode()
    return zlib.compress(b'\x01' + struct.pack('>i', len(b)) + b + struct.pack('>i', len(links)) + b''.join(utf(n) + struct.pack('>hh', x, y) for n, x, y in links))
def pack(title, desc, w, h, blocks):
    kinds = list(dict.fromkeys(b[0] for b in blocks)); tags = (("name", title), ("labels", "[]"), ("description", desc))
    out = struct.pack('>hh', w, h) + bytes([len(tags)]) + b''.join(utf(k) + utf(v) for k, v in tags)
    out += bytes([len(kinds)]) + b''.join(utf(k) for k in kinds) + struct.pack('>i', len(blocks))
    for k, x, y, c in blocks: out += bytes([kinds.index(k)]) + struct.pack('>i', (x << 16) | y) + cfg(c) + b'\0'
    return b'msch\x01' + zlib.compress(out, 9)

if __name__ == '__main__':
    out = 'output'; os.makedirs(out, exist_ok=True)
    for f, title, t, d in (("Material_Supply", "Material Supply 2", TARGETS, "Flares carry silicon and phase fabric from the core to 11 targets of one certain map."),
                           ("Material_Supply_Empty", "Material Supply 2 (empty)", [], "Enter targets at the top of the code: dest1_x, dest1_y, ore1 and so on.")):
        s, n = code(t); print(f, n, "instructions", len(s), "characters")
        m = pack(title, d, 3, 3, [("logic-processor", 0, 0, processor(s, [("message1", 2, 1), ("switch1", 2, 0)])), ("message", 2, 1, ""), ("switch", 2, 0, False), ("message", 0, 2, CREDITS)])
        open(f'{out}/{f}.msch', 'wb').write(m); open(f'{out}/{f}.txt', 'w').write(base64.b64encode(m).decode()); open(f'{out}/{f}.mlog', 'w', encoding='utf8', newline='\n').write(s + '\n')
