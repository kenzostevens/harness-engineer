// Evaluate as an expression in the Codex tools bridge, never in a web page.
// Select only the public conversation plane. No network or file reads from messages.
(async function capture({thread, read, turnLimit=8, itemLimit=64, until, resolveImage}) {
  function need(ok, problem) { if (!ok) throw Error(problem) }
  const seen = new Set()
  function mark(k) { need(k && !seen.has(k), "repeated or missing identifier"); seen.add(k) }
  const turns = []
  let cursor, pages=0, itemPages=0
  async function get(options) {
    const r = await read({threadId:thread,hostId:"local",itemLimit,
                          includeOutputs:true,maxOutputCharsPerItem:20000,...options})
    need(!r.isError && r.content.length===1, "reader error or split response")
    return JSON.parse(r.content[0].text)
  }
  do {
    const p=await get({turnLimit,...(cursor ? {cursor} : {})})
    pages++
    need(p.thread.id===thread && p.page.order==="newest_first","wrong source or order")
    for (const t of p.turns) {
      mark(t.id)
      const items=[...t.items]
      let next=t.nextItemCursor
      while (next) {
        mark(next)
        const q=await get({itemCursor:next})
        itemPages++
        need(q.threadId===thread && q.turnId===t.id,"wrong item page")
        items.unshift(...q.items)
        next=q.nextItemCursor
      }
      const segment=[]
      for (const x of items) {
        const row={id:x.id,turn_id:t.id,time:t.startedAt}
        if (x.type==="agentMessage") {
          need(["commentary","final_answer"].includes(x.phase),"unknown visible phase")
          Object.assign(row,{role:"assistant",phase:x.phase,text:x.text})
        } else if (x.type==="userMessage") {
          need(x.content.length && x.content[0].type==="text","unsupported user content")
          let text=x.content[0].text
          const boundary="## My request:\n"
          if (/^\s*# Files (mentioned|pasted) by the user:/.test(text) && text.includes(boundary)) {
            const i=text.indexOf(boundary)+boundary.length
            row.notice=text.slice(0,i)
            text=text.slice(i)
          }
          Object.assign(row,{role:"user",text,assets:[]})
          for (const part of x.content.slice(1)) {
            need(part.type==="localImage" && resolveImage, "supply authorized image bytes or use the local rollout")
            const a=await resolveImage(x.id,row.assets.length,part.path)
            need(a && a.base64 && a.mime,"missing attachment")
            row.assets.push(a)
          }
        } else if (x.type==="functionCallOutput" && x.namespace==="codex_app" &&
                   ["create_thread","send_message_to_thread"].includes(x.name)) {
          const s=x.output?.text
          need(typeof s==="string" && !x.output.truncated,"incomplete coordinator input")
          const m=s.match(/^<codex_delegation>\n  <source_thread_id>[^<]+<\/source_thread_id>\n  <input>([\s\S]*)<\/input>\n<\/codex_delegation>$/)
          if (!m && !s.startsWith("<codex_delegation>")) continue
          need(m,"invalid coordinator input")
          Object.assign(row,{role:"coordinator",text:m[1]})
        } else continue
        need(typeof row.text==="string" && !x.truncated,"truncated message")
        mark(row.id)
        segment.push(row)
      }
      turns.unshift(segment)
    }
    cursor=p.page.nextCursor
    need(Boolean(cursor)===p.page.hasMore,"inconsistent page boundary")
    if (cursor) mark(cursor)
  } while (cursor)
  const events=turns.flat()
  const cut=until ? events.findIndex(e=>e.id===until)+1 : events.length
  need(cut>0,"cutoff absent")
  const messages=events.slice(0,cut)
  return {source:{format:"conversation.v1",thread,complete:true,count:messages.length,messages},
          pages,itemPages,omitted:events.length-cut}
})
