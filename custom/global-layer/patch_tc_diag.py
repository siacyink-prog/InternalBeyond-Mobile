import pathlib
p = pathlib.Path('/srv/racknerd-telegram/ib-adapter/adapter.js')
s = p.read_text()

old = """      } else if ((msg.method === "item/started" || msg.method === "item/completed") && p.item && TOOL_ITEM_TYPES.has(p.item.type)) {
        const mk = toolCardMarker(p.item, msg.method === "item/started" ? "run" : "done");
        if (mk) { reasoning += mk; onDelta({ reasoning: mk }); }"""
assert old in s, 'tool branch anchor'
new = """      } else if ((msg.method === "item/started" || msg.method === "item/completed") && p.item) {
        const mk = TOOL_ITEM_TYPES.has(p.item.type) ? toolCardMarker(p.item, msg.method === "item/started" ? "run" : "done") : null;
        console.log(`[tc-diag] ${msg.method} type=${p.item.type} marker=${mk ? 1 : 0}`);
        if (mk) { reasoning += mk; onDelta({ reasoning: mk }); }"""
s = s.replace(old, new, 1)
p.write_text(s)
print('tc-diag patch ok')
