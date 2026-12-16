import {resolve} from 'node:path'
export default function(pi) {
  let n=0
  pi.on('tool_call', async (event,ctx) => {
    const allowed=['task_plan.md','findings.md','progress.md'].map(name=>resolve(ctx.cwd,name))
    if (++n>12 || event.toolName!=='read' || !allowed.includes(resolve(ctx.cwd,event.input.path||'.'))) {
      return {block:true,reason:'Read only the three named fixture files. If blocked, answer with available evidence.'}
    }
  })
}
