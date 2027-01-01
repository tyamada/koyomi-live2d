const {single,parts}=require('./runtime47.cjs')
const {shapes,seams}=single(0,0)
require('fs').writeFileSync('neutral47.json',JSON.stringify({parts,seams:[...seams],row:shapes.flatMap(s=>[...s.a,...s.b,s.r])}))
