"""Original, dependency-free visual explainers for the ontology wiki."""
from html import escape

CSS = '''
.visual{background:#131f2a;border:1px solid #3b5364;border-radius:16px;padding:24px;margin:0 0 32px}.visual h2{margin:0 0 8px;font-size:23px}.visual .intro,.visual figcaption{color:#b4c8d9;font-size:15px}.visual figure{margin:22px 0 0}.diagram-scroll{overflow:auto;max-width:100%}.swipe-hint{display:none}.visual svg{display:block;width:100%;min-width:640px;height:auto}.visual svg text{font-family:system-ui,sans-serif;fill:#e8f2fa;font-size:16px}.visual svg .sub{fill:#b4c8d9;font-size:13px}.visual svg .node{fill:#1b303e;stroke:#4d7186;stroke-width:1.5}.visual svg .review{fill:#263b2c;stroke:#b1d781}.visual svg .proposed{stroke-dasharray:6 4}.visual svg .edge{stroke:#83daca;stroke-width:2;fill:none;marker-end:url(#arrow)}.legend{display:flex;gap:18px;flex-wrap:wrap;font-size:13px;color:#b4c8d9;margin-top:16px}.legend i{display:inline-block;width:24px;border-top:2px solid #83daca;vertical-align:middle;margin-right:7px}.legend .dashed{border-top-style:dashed}.steps{display:flex;gap:8px;flex-wrap:wrap;margin:18px 0}.steps button{font:inherit;font-size:14px;cursor:pointer;border:1px solid #526b7d;background:#192b38;color:#dcebf6;border-radius:9px;padding:10px 13px}.steps button[aria-pressed=true]{background:#264c47;border-color:#84dbcb;color:#b9fff0}.step-detail{border-left:3px solid #84dbcb;padding:12px 18px;background:#0e1922;min-height:95px}.step-detail strong{display:block;color:#b9fff0;margin-bottom:4px}.role-grid{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:12px;margin-top:20px}.role-card{border:1px solid #496172;border-radius:12px;padding:18px}.role-card b{display:block;color:#9cf2df;font-size:18px}.role-card span{display:block;color:#bfd0df;font-size:14px;margin-top:5px}.role-card .output{border-top:1px solid #344c5c;margin-top:14px;padding-top:10px;color:#fff}.visual table{border-collapse:collapse;width:100%;font-size:14px;margin-top:20px}.visual th,.visual td{border-bottom:1px solid #3b5364;padding:12px 9px;text-align:left;vertical-align:top}.visual th{color:#9cf2df}.gate{display:flex;gap:16px;align-items:flex-start;padding:17px 0;border-bottom:1px solid #344c5c}.gate:last-child{border:0}.gate .number{border:1px solid #6e9c91;background:#203c37;color:#adf4d8;border-radius:50%;width:32px;height:32px;flex:0 0 32px;text-align:center}.gate p{margin:0;font-size:15px}.gate small{display:block;color:#aec3d5}.visual .warn{border-color:#c59f70;color:#efce9d}.caption{font-size:14px;color:#b4c8d9;margin:16px 0 0}.visual details{margin-top:12px}.visual summary{cursor:pointer;color:#9cf2df}.visual details p{margin-top:12px}@media(max-width:760px){.swipe-hint{display:block;font-size:12px;color:#b4c8d9;margin:8px 0}.visual{padding:18px 14px}.role-grid{grid-template-columns:1fr}.visual table{min-width:560px}.steps button{flex:1 1 40%}.visual h2{font-size:21px}}@media(prefers-reduced-motion:reduce){*{scroll-behavior:auto!important}}
'''
JS = '''document.querySelectorAll('[data-explainer]').forEach(group=>{group.querySelectorAll('button[data-step]').forEach(button=>button.addEventListener('click',()=>{group.querySelectorAll('button[data-step]').forEach(b=>b.setAttribute('aria-pressed',String(b===button)));group.querySelectorAll('[data-panel]').forEach(p=>p.hidden=p.dataset.panel!==button.dataset.step)}))});'''


def svg(title, content, height=340):
    return f'''<p class="swipe-hint">Swipe the diagram sideways to follow the whole flow →</p><div class="diagram-scroll" tabindex="0" role="region" aria-label="Scrollable diagram"><svg viewBox="0 0 760 {height}" role="img" aria-label="{escape(title)}"><title>{escape(title)}</title><defs><marker id="arrow" markerWidth="9" markerHeight="9" refX="7" refY="4" orient="auto"><path d="M0 0 L8 4 L0 8" fill="none" stroke="#83daca"/></marker></defs>{content}</svg></div>'''


def node(x,y,w,title,sub='',kind=''):
    return f'<rect class="node {kind}" x="{x}" y="{y}" width="{w}" height="64" rx="10"/><text x="{x+w/2}" y="{y+27}" text-anchor="middle">{escape(title)}</text><text class="sub" x="{x+w/2}" y="{y+48}" text-anchor="middle">{escape(sub)}</text>'


def arrow(path, proposed=False):
    return f'<path class="edge" d="{path}"'+(' stroke-dasharray="6 4"' if proposed else '')+'/>'


def steps(items):
    buttons=''.join(f'<button type="button" data-step="{i}" aria-pressed="{str(i==0).lower()}" aria-controls="explain-panel-{i}">{i+1}. {escape(label)}</button>' for i,(label,_,_) in enumerate(items))
    panels=''.join(f'<div id="explain-panel-{i}" data-panel="{i}"'+(' hidden' if i else '')+f'><strong>{escape(title)}</strong>{escape(body)}</div>' for i,(_,title,body) in enumerate(items))
    return f'<div data-explainer><div class="steps" aria-label="Explore the stages">{buttons}</div><div class="step-detail" aria-live="polite">{panels}</div><noscript>Enable JavaScript for step details; all stages are also explained below.</noscript></div>'


def overview():
    content=node(12,118,155,'Pocock','Agree on meaning')+node(218,30,170,'NVIDIA','Semantic mapping','proposed')+node(218,206,170,'AWS','Semantic mapping','proposed')+node(440,118,145,'Review gate','Identity + evidence','review')+node(626,118,122,'Fabio','Formal checks','proposed')
    content+=arrow('M167 150 H192 V62 H216',True)+arrow('M167 150 H192 V238 H216',True)+arrow('M388 62 H416 V150 H438',True)+arrow('M388 238 H416 V150 H438',True)+arrow('M585 150 H624',True)
    content+='<text class="sub" x="303" y="145" text-anchor="middle">Choose one if needed</text><text class="sub" x="513" y="214" text-anchor="middle">Canonical contract</text><text class="sub" x="513" y="234" text-anchor="middle">JSON → Turtle: tested</text>'
    return '<h2>One model, different jobs</h2><p class="intro">Read left to right. NVIDIA and AWS fill an overlapping role; they are alternatives here.</p>'+svg('Pocock defines meaning; NVIDIA or AWS proposes mappings; a review gate precedes Fabio formal checks. Vendor handoffs are proposed.',content,290)+'<div class="legend"><span><i class="dashed"></i>Proposed vendor handoff</span><span>Green box = human review boundary</span></div>'+steps([('Meaning','What does “book” mean?','A work, a published edition and a physical copy have different identities. Resolve that before connecting data.'),('Mappings','Connect definitions to source data','Use NVIDIA or AWS when their semantic platform is needed. A small local model can use neither.'),('Review','Accept only an explicit contract','Check identity, grain, cardinality and evidence. Our local JSON validator and Turtle exporter work at this boundary.'),('Formal checks','Check supported consequences','Open Ontologies can evaluate supported graph changes. A certificate does not establish that the input assertions are true.')])


def comparison():
    cards=[('Pocock','Meaning workshop','“Which edition does this record describe?”','Reviewed vocabulary'),('NVIDIA','Database semantic layer','“Which columns and joins answer this question?”','Candidate bindings + query context'),('AWS','Governed context platform','“How do we model and serve context in AWS?”','Ontology + source mappings'),('Fabio','Formal graph runtime','“What follows if we accept this graph change?”','Plan + scoped validation evidence')]
    return '<h2>Four tools, four different questions</h2><div class="role-grid">'+''.join(f'<div class="role-card"><b>{a}</b><span>{b}</span><p>{c}</p><span class="output">Output → {d}</span></div>' for a,b,c,d in cards)+'</div><p class="caption">NVIDIA and AWS overlap most. Pocock precedes encoding; Fabio governs formal changes. This arrangement is our synthesis of the cited sources below.</p>'


def workflow():
    return '<h2>Follow one assertion through the handoffs</h2>'+steps([('Ask','Question: how many lendable copies exist?','Counting catalog rows is not enough. Define a physical copy and what makes it lendable.'),('Define','Separate Edition from Copy','One edition can have many physical copies. Keep the source record ID and inventory ID distinct.'),('Bind','Propose the source relationship','Map the copy’s edition reference to the edition catalog key. Test missing and duplicate references.'),('Review','Promote a proposal deliberately','Record who accepted the definition and which evidence supports it. No silent title-based merges.'),('Project','Export the reviewed definitions','Our exporter emits classes, properties and annotations. Cardinality is an annotation, not an enforced OWL restriction.'),('Check','Run useful questions and change checks','Test behavior in the target system separately. Formal checks do not replace source-data or authorization tests.')])+'<p class="caption">Click a stage. The reviewed schema export is implemented; live vendor execution remains future adapter work.</p>'


def model():
    c=node(20,32,180,'Edition','Published edition')+node(20,190,180,'Copy','Physical item')+node(290,108,180,'Reviewed JSON','Identity • grain • sources','review')+node(565,108,175,'RDF / Turtle','Classes + properties')
    c+=arrow('M110 190 V98')+'<text class="sub" x="130" y="151">copyOf</text><text class="sub" x="130" y="171">many → one</text>'+arrow('M200 64 H245 V140 H288')+arrow('M200 222 H245 V140 H288')+arrow('M470 140 H563')
    return '<h2>From a domain distinction to a graph</h2>'+svg('An Edition and physical Copy remain distinct in reviewed JSON, then export as separate RDF classes connected by copyOf.',c,280)+'<div class="diagram-scroll"><table><thead><tr><th>Preserved in export</th><th>Not established by export</th></tr></thead><tbody><tr><td>Stable class IDs, definitions, domain/range</td><td>Real records refer to the same thing</td></tr><tr><td>Identity, grain, cardinality annotations</td><td>Cardinality enforcement or inference</td></tr><tr><td>Evidence source, note and reviewer</td><td>Truth of that source or actual human approval</td></tr></tbody></table></div><p class="caption">Example: two editions named “Dune” stay separate. Matching titles are a clue, not proof of identity.</p>'


def validation():
    items=[('Contract tests','8 automated tests pass','Malformed IDs, references, review metadata and projection cases.'),('Turtle syntax','Independently parsed','RDFLib accepted 34 triples and an escaping edge-case sample.'),('Vendor import + queries','Not yet tested','Requires a pinned adapter and representative question fixtures.'),('Formal proof scope','Not yet executed','Inspect supported fragments and skipped checks in the real runtime.')]
    return '<h2>A ladder of evidence</h2><p class="intro">Passing one level does not automatically pass the next.</p>'+''.join(f'<div class="gate"><span class="number {"warn" if i>1 else ""}">{i+1}</span><p><strong>{a}</strong> — {b}<small>{c}</small></p></div>' for i,(a,b,c) in enumerate(items))


def skill():
    return '<h2>The skill is a guide, not an autopilot</h2>'+steps([('Inputs','Bring the question and existing vocabulary','Start with the glossary, source schemas, example records and the decisions your system must support.'),('Decisions','Resolve meanings and choose a handoff','Challenge ambiguous nouns, choose a platform only if needed, and record unresolved mappings as proposals.'),('Outputs','Leave reviewable artifacts','Deliver definitions, an explicit mapping contract, projection losses and evidence of tests actually run.'),('Boundary','No implicit permission or truth','The skill does not install services, publish data, certify source facts or grant runtime access.')])


def sources():
    return '<h2>Keep claims connected to their evidence</h2><div class="role-grid"><div class="role-card"><b>Upstream capability</b><span>Pinned primary source</span><p>What the vendor says or implements.</p><span class="output">Source review ≠ local execution</span></div><div class="role-card"><b>Our composition</b><span>Explicit design judgment</span><p>How we propose joining the tool roles.</p><span class="output">Proposal ≠ proven compatibility</span></div><div class="role-card"><b>Local behavior</b><span>Tests + parsed output</span><p>What this repository actually ran.</p><span class="output">Local export ≠ vendor round trip</span></div><div class="role-card"><b>Formal evidence</b><span>Supported derivation scope</span><p>What follows from supplied assertions.</p><span class="output">Valid derivation ≠ true input</span></div></div>'


def visual(slug):
    body={'index':overview,'comparison':comparison,'workflow':workflow,'model':model,'validation':validation,'skill':skill,'sources':sources}[slug]()
    return f'<section class="visual" aria-label="Visual explanation">{body}</section>'
