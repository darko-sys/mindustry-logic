#!/usr/bin/env python3
"""Builds code and schematics of Storage Control 2. Standard library only. Run: python storage_control_generator.py"""
import base64, os, struct, zlib

LIMIT = 95                              # percent, everything above is unloaded
# one unloader per pair, the fuller item of the two wins. First item: upper row of the display, second: lower row
PAIRS = [("surge-alloy", "copper"), ("phase-fabric", "lead"), ("plastanium", "metaglass"), ("silicon", "coal"),
         ("graphite", "scrap"), ("titanium", "spore-pod"), ("thorium", "pyratite"), ("blast-compound", "sand")]
ITEM_ID = {"copper": 0, "lead": 1, "metaglass": 2, "graphite": 3, "sand": 4, "coal": 5, "titanium": 6, "thorium": 7, "scrap": 8,
           "silicon": 9, "plastanium": 10, "phase-fabric": 11, "surge-alloy": 12, "spore-pod": 13, "blast-compound": 14, "pyratite": 15}

def code():
    o = []
    def a(t): o.extend(l.strip() for l in t.strip().split('\n'))
    a(f"""# Storage Control 2: shows 16 items of a storage and unloads what gets too full
    # Links: display1, message1, unloader1 to unloader8 and one storage (container, vault or core)
    set LIMIT {LIMIT}
    set index -1
    # --- the storage is the linked block with the largest capacity
    search:
    set i 0
    set cap 0
    next:
    getlink b i
    jump done equal b null
    sensor c b @itemCapacity
    select index greaterThan c cap i index
    select storage greaterThan c cap b storage
    op max cap cap c
    op add i i 1
    jump next always
    done:
    jump found greaterThan cap 100
    print "[scarlet]Storage Control: no storage linked"
    printflush message1
    set index -1
    jump search always
    found:
    op mul max cap LIMIT
    op div max max 100
    op div scale 88 cap
    op mul line max scale
    op add line2 line 88
    print "[accent]Storage Control 2[]\\nby [royal]Darkanoid[]\\nunloads above "
    print LIMIT
    print " %"
    printflush message1
    # --- control all unloaders, draw half of the display, repeat for the other half
    main:""")
    for half in (0, 1):
        a("op add back @counter 1\njump control always")
        if not half: a("draw clear 64 64 64 0 0 0")
        y = 88 - 88 * half
        for shade in (0, 1):
            a(f"draw color {(128, 192)[shade ^ half]} {(128, 192)[shade ^ half]} {(128, 192)[shade ^ half]} 255 0 0")
            for k in range(shade, 8, 2): a(f"op mul h {'ab'[half]}{k+1} scale\ndraw rect {1 + 22*k} {y} 22 h 0 0")
        for k in range(8): a(f"draw image {12 + 22*k} {y + 12} @{PAIRS[k][half]} 22 0 0")
        if half: a("draw color 255 0 0 255 0 0\ndraw stroke 2 0 0 0 0 0\ndraw line 0 line 176 line 0 0\ndraw line 0 line2 176 line2 0 0\ndrawflush display1")
    a("""jump main always
    # --- search again if the storage was removed, rebuilt, linked anew or enlarged
    control:
    getlink b index
    jump search notEqual b storage
    sensor c b @itemCapacity
    jump search notEqual c cap""")
    for k, (p, q) in enumerate(PAIRS, 1):
        a(f"""# unloader{k}: {p} or {q}
        sensor a{k} storage @{p}
        sensor b{k} storage @{q}
        select item greaterThan a{k} b{k} @{p} @{q}
        op max n a{k} b{k}
        op greaterThan on n max
        control config unloader{k} item 0 0 0
        control enabled unloader{k} on 0 0 0""")
    a("set @counter back")
    return '\n'.join(o), sum(not l.startswith('#') and not l.endswith(':') for l in o)

# ---- schematic format
def utf(s): b = s.encode(); return struct.pack('>H', len(b)) + b
def cfg(c):
    if c is None: return b'\0'
    if isinstance(c, str): return b'\x04\x01' + utf(c)
    if isinstance(c, bytes): return b'\x0e' + struct.pack('>i', len(c)) + c
    if isinstance(c, tuple): return b'\x05' + struct.pack('>bh', *c)
    return b'\x08' + struct.pack('>b', len(c)) + b''.join(struct.pack('>hh', *p) for p in c)
def processor(src, links):
    b = src.encode()
    return zlib.compress(b'\x01' + struct.pack('>i', len(b)) + b + struct.pack('>i', len(links)) + b''.join(utf(n) + struct.pack('>hh', x, y) for n, x, y in links))
def pack(title, desc, blocks):
    low = min(b[2] for b in blocks); blocks = [(k, x, y - low if low < 0 else y, c) for k, x, y, c in blocks]
    size = {"large-logic-display": 3, "vault": 1}; kinds = list(dict.fromkeys(b[0] for b in blocks))
    w = 1 + max(b[1] + size.get(b[0], 0) for b in blocks); h = 1 + max(b[2] + size.get(b[0], 0) for b in blocks)
    tags = (("name", title), ("labels", "[]"), ("description", desc))
    out = struct.pack('>hh', w, h) + bytes([len(tags)]) + b''.join(utf(k) + utf(v) for k, v in tags)
    out += bytes([len(kinds)]) + b''.join(utf(k) for k in kinds) + struct.pack('>i', len(blocks))
    for k, x, y, c in blocks: out += bytes([kinds.index(k)]) + struct.pack('>i', (x << 16) | y) + cfg(c) + b'\0'
    return b'msch\x01' + zlib.compress(out, 9)

UNLOADERS = [(8, 4), (9, 4), (10, 4), (11, 3), (11, 2), (11, 1), (10, 0), (9, 0)]
BURNERS = [(8, 5), (9, 5), (10, 5), (12, 3), (12, 2), (12, 1), (10, -1), (9, -1)]
def layout(burn):
    src, _ = code(); px, py = 6, 1
    links = [("display1", 2, 2), ("vault1", 9, 2), ("message1", 6, 0)] + [(f"unloader{k+1}", *u) for k, u in enumerate(UNLOADERS)]
    b = [("large-logic-display", 2, 2, None), ("vault", 9, 2, None), ("message", 6, 0, "")]
    b += [("unloader", *u, (0, ITEM_ID[PAIRS[k][0]])) for k, u in enumerate(UNLOADERS)]
    if burn: nx, ny = 12, 4; b += [("incinerator", *u, None) for u in BURNERS] + [("power-node", nx, ny, [(x - nx, y - ny) for x, y in BURNERS])]
    b.append(("micro-processor", px, py, processor(src, [(n, x - px, y - py) for n, x, y in links])))
    return b

if __name__ == '__main__':
    s, n = code(); print(n, "instructions"); os.makedirs('output', exist_ok=True)
    open('output/storage_control.mlog', 'w', encoding='utf8', newline='\n').write(s + '\n')
    text = f"Shows 16 items of a vault and unloads everything above {LIMIT} %. Input on the left side of the vault. "
    for f, t, d, burn in (("Storage_Control", "Storage Control 2", "Connect conveyors to the 8 unloaders.", 0),
                          ("Storage_Control_Incinerators", "Storage Control 2 with incinerators", "The surplus is burned. Connect the power node.", 1)):
        m = pack(t, text + d, layout(burn)); open(f'output/{f}.msch', 'wb').write(m); open(f'output/{f}.txt', 'w').write(base64.b64encode(m).decode())
