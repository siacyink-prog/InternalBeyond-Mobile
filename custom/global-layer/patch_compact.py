import pathlib

# --- adapter: inline markers (no surrounding newlines) so IB bubble-splitting
# keeps run+ok in the same bubble and the frontend merges them into one card ---
p = pathlib.Path('/srv/racknerd-telegram/ib-adapter/adapter.js')
s = p.read_text()
old = "  return `\\n⟦TC|${tcClean(item.id)}|${status}|${kind}|${tcClean(label)}|${tcClean(detail)}|${dur}⟧\\n`;"
assert old in s, 'marker anchor'
s = s.replace(old, "  return `⟦TC|${tcClean(item.id)}|${status}|${kind}|${tcClean(label)}|${tcClean(detail)}|${dur}⟧`;", 1)
for t in ['test1|run', 'test1|ok', 'test2|run', 'test2|err', 'test3|run', 'test3|ok']:
    old_t = '"\\n⟦TC|' + t
    assert old_t in s, 'test anchor ' + t
    s = s.replace(old_t, '"⟦TC|' + t, 1)
s = s.replace('⟧\\n"', '⟧"', 6)
p.write_text(s)
print('adapter ok')

# --- frontend: compact thought-process-style cards + hide 0ms ---
p2 = pathlib.Path('/srv/racknerd-telegram/ib-sync/apply-patch.py')
s2 = p2.read_text()
old_css_start = 'TC_CSS = """<style id="ib-toolcards-css">'
i = s2.index(old_css_start)
j = s2.index('</style>"""', i) + len('</style>"""')
new_css = '''TC_CSS = """<style id="ib-toolcards-css">
details.tcard{display:block;margin:3px 0;padding:1px 0 1px 9px;border-left:2px solid var(--think-line,rgba(120,155,210,.45));max-width:100%}
details.tcard.st-err{border-left-color:#c66}
details.tcard summary{display:flex;align-items:center;gap:6px;padding:1px 2px;cursor:pointer;list-style:none;font-size:.79rem;line-height:1.5;color:var(--think,#51678f);user-select:none;-webkit-user-select:none}
details.tcard summary::-webkit-details-marker{display:none}
details.tcard summary::before{content:'›';font-size:.85rem;line-height:1;opacity:.7;transition:transform .15s;flex:none}
details.tcard[open] summary::before{transform:rotate(90deg)}
details.tcard .tcard-dot{width:6px;height:6px;border-radius:50%;background:#7a9cc6;flex:none}
details.tcard.st-run .tcard-dot{animation:tcardPulse 1.1s ease-in-out infinite}
details.tcard.st-ok .tcard-dot{background:#5da271}
details.tcard.st-err .tcard-dot{background:#c66}
@keyframes tcardPulse{0%,100%{opacity:.35}50%{opacity:1}}
details.tcard .tcard-name{font-weight:500;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}
details.tcard .tcard-dur{font-size:.7rem;opacity:.7;flex:none}
details.tcard .tcard-st{font-size:.7rem;opacity:.85;flex:none}
details.tcard .tcard-b{padding:1px 2px 3px 20px;font-size:.73rem;opacity:.8;line-height:1.5}
</style>"""'''
s2 = s2[:i] + new_css + s2[j:]
old_dur = "if(m.dur){var d=+m.dur;dur=isNaN(d)?'':(d>=1000?((d/1000).toFixed(1)+'s'):(d+'ms'))}"
assert old_dur in s2, 'dur anchor'
s2 = s2.replace(old_dur, "if(m.dur){var d=+m.dur;dur=(isNaN(d)||d===0)?'':(d>=1000?((d/1000).toFixed(1)+'s'):(d+'ms'))}", 1)
s2 = s2.replace('ib-cache-v8-sync1-img1-tc2-fs3', 'ib-cache-v9-sync1-img1-tc3-fs3')
p2.write_text(s2)
print('frontend ok')
