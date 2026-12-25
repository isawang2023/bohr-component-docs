// Figma Plugin API. Prepend "const request = <JSON>;" in the host.
// Read one component set or the requested reference roots on one page.
const {fileKey, page, setId, controlName, roots} = request
if (!fileKey || (figma.fileKey && fileKey !== figma.fileKey)) throw Error("file mismatch")
const p = await figma.getNodeByIdAsync(page)
if (p?.type !== "PAGE") throw Error("missing page " + page)
await figma.setCurrentPageAsync(p)
function belongs(node) {
  while (node && node.type !== "PAGE") node = node.parent
  return node?.id === page
}
function checked(data) {
  const bytes = encodeURIComponent(JSON.stringify(data)).replace(/%[0-9A-F]{2}/g, "_").length
  if (bytes > 44000) throw Error("readback too large, split the read: " + bytes)
  return data
}
if (roots) {
  const role = request.templateRole
  const template = role === "header" || role === "footer"
  const source = template ? await figma.getNodeByIdAsync(setId) : null
  if (template && (source?.type !== "COMPONENT" || source.remote || !source.key))
    throw Error("missing local " + role + " component")
  // Include hidden instance descendants, e.g. optional controls in table headers.
  figma.skipInvisibleInstanceChildren = false
  if (figma.skipInvisibleInstanceChildren) throw Error("cannot inspect hidden descendants")
  if (!roots.length || new Set(roots).size !== roots.length) throw Error("invalid roots")
  const refs = []
  for (const id of roots) {
    const root = await figma.getNodeByIdAsync(id)
    if (!root || !belongs(root) || !("findAllWithCriteria" in root)) throw Error("invalid root " + id)
    let nodes, slots
    if (template) {
      const shown = n => n.visible && n.opacity !== 0
      const containers = root.children.filter(n => shown(n) && n.name === "Container")
      if (!shown(root) || containers.length !== 1) throw Error("ambiguous Examples container")
      const visible = containers[0].children.filter(shown)
      // Check the actual position even when the layer is static or renamed.
      const edge = role === "header" ? visible[0] : visible[visible.length - 1]
      const pattern = role === "header" ? /header|页头|页眉/i : /footer|页脚/i
      slots = visible.filter(n => n === edge || pattern.test(n.name))
      nodes = (role === "header" ? visible : slots).filter(n => n.type === "INSTANCE")
    } else {
      nodes = root.findAllWithCriteria({types:["INSTANCE"]})
      if (root.type === "INSTANCE") nodes.unshift(root)
    }
    const matches = []
    const unresolved = []
    for (let start = 0; start < nodes.length; start += 50) {
      const batch = nodes.slice(start, start + 50)
      const mains = await Promise.all(batch.map(i => i.getMainComponentAsync()))
      batch.forEach((i, j) => {
        const main = mains[j]
        if (!main) { unresolved.push(i.id); return }
        const owner = main.parent?.type === "COMPONENT_SET" ? main.parent : main
        if (owner.id !== setId && !(request.setKey && owner.key === request.setKey)) return
        let a = i
        const chain = []
        const hidden = []
        while (a && a.type !== "DOCUMENT") {
          chain.push([a.id, a.name, a.type])
          if (a.visible === false) hidden.push(a.id)
          if (a.id === id) break
          a = a.parent
        }
        if (a?.id !== id) throw Error("incomplete chain " + i.id)
        const match = {id:i.id, main:main.id, mainKey:main.key, setId:owner.id,
                       setKey:owner.key, remote:owner.remote, chain, hidden}
        if (role === "footer") Object.assign(match, {overrides:i.overrides,
          sizing:[i.layoutSizingHorizontal, i.layoutSizingVertical]})
        matches.push(match)
      })
    }
    const ref = {id, matches, unresolved, scanned:nodes.length}
    if (template) ref[role + "Slots"] = slots.map(n => [n.id, n.type])
    refs.push(ref)
  }
  return checked({fileKey, page, setId, refs, sourceKey:source?.key})
}
const s = await figma.getNodeByIdAsync(setId)
if (!s || !["COMPONENT_SET","COMPONENT"].includes(s.type) ||
    s.parent?.type === "COMPONENT_SET" || !belongs(s) || s.remote) throw Error("invalid local source")
const def = JSON.parse(JSON.stringify(s.componentPropertyDefinitions))
const targets = {}
for (const [name, d] of Object.entries(def)) {
  if (d.type !== "INSTANCE_SWAP") continue
  const m = await figma.getNodeByIdAsync(d.defaultValue)
  if (m?.type !== "COMPONENT") throw Error("unresolved default " + name)
  targets[name] = {id:m.id, type:m.type, name:m.name, key:m.key, remote:m.remote}
  if (d.preferredValues) {
    d.preferredCount = d.preferredValues.length
    delete d.preferredValues
  }
}
const members = s.type === "COMPONENT" ? [s] : s.children
const variants = await Promise.all(members.map(async v => {
  if (v.type !== "COMPONENT") throw Error("unexpected child " + v.id)
  const axes = s.type === "COMPONENT" ? {} : v.variantProperties
  if (request.measurement === "whole") {
    if (controlName || request.controlIds) throw Error("choose one measurement")
    const row = {id:v.id, key:v.key, axes, outer:[v.width,v.height], measurement:"whole"}
    if (row.outer.some(n => n < 0.00005)) {
      const visible = v.children.filter(n => n.visible)
      const line = visible[0]
      const bounds = line?.absoluteRenderBounds
      if (visible.length !== 1 || line.type !== "LINE" || !bounds || !line.opacity ||
          !line.strokes.some(p => p.visible !== false && p.opacity !== 0))
        throw Error("missing visible line evidence " + v.id)
      row.line = {id:line.id, type:line.type, visible:line.visible, stroke_px:line.strokeWeight,
                  render_px:[bounds.width,bounds.height]}
    }
    return row
  }
  const exact = request.controlIds?.[v.id]
  const hits = v.findAll(n => {
    if (exact ? n.id !== exact : n.name !== controlName) return false
    if (!exact && request.excludeParent && n.parent?.name === request.excludeParent) return false
    let a = n
    while (a && a.id !== v.id) {
      if (!a.visible) return false
      a = a.parent
    }
    return a?.id === v.id
  })
  if (hits.length !== 1) throw Error("control ambiguous or missing " + v.id)
  const c = hits[0]
  if (!c) throw Error("missing control " + v.id)
  const control = {id:c.id, name:c.name, size:[c.width,c.height]}
  const data = {id:v.id, key:v.key, axes, outer:[v.width,v.height], control}
  if (c.type === "INSTANCE") {
    const m = await c.getMainComponentAsync()
    if (!m) throw Error("missing control main " + c.id)
    control.main = m.id
    if (c.componentPropertyReferences?.mainComponent)
      data.binding = {mainComponent:c.componentPropertyReferences.mainComponent}
  }
  return data
}))
return checked({fileKey, page, kind:s.type, name:s.name, id:s.id, key:s.key, def, variants, targets, refs:[]})
