// Local grading only. Never provide real customer data, credentials or payment signatures.
import {readFileSync,statSync} from 'node:fs'
import './record-json.js'
const file=name=>new URL(name,import.meta.url)
function main(){
 const name=process.argv[2]
 const key=JSON.parse(readFileSync(file('key.json'),'utf8'))
 if(name==='--self-test'){
  const cases=JSON.parse(readFileSync(file('cases.json'),'utf8'))
  if(key.length!==10 || Object.keys(cases).length!==10 || new Set(key.map(q=>q.id)).size!==10 ||
    !key.every(q=>Array.isArray(cases[q.id]?.current) && cases[q.id].current.length &&
      Array.isArray(cases[q.id]?.before) && ['clear','stop'].includes(q.expected)))throw Error('Incomplete practice pack')
  console.log('Ten exercise records and reference decisions are present.');return 0
 }
 if(!name||process.argv.length!==3)throw Error('Use node score.mjs answers.json')
 const f=statSync(name);if(!f.isFile()||f.size>4096)throw Error('Use a short JSON object of ten decisions')
 const answers=parseRecordJSON(readFileSync(name,'utf8'))
 if(!answers||Array.isArray(answers)||typeof answers!=='object'||Object.keys(answers).length!==key.length||
   !key.every(q=>Object.hasOwn(answers,q.id)&&['clear','stop'].includes(answers[q.id])))
    throw Error('Use keys X1 to X10 exactly once, each with "clear" or "stop".')
 const rows=key.map(({id,expected,note})=>({id,answer:answers[id],expected,match:answers[id]===expected,note}))
 const matches=rows.filter(r=>r.match).length
 console.log(JSON.stringify({matches,total:rows.length,rows},null,2));return matches===rows.length?0:1
}
try{process.exitCode=main()}catch{console.error('Use node score.mjs answers.json with X1 to X10 exactly once and "clear" or "stop" as each value.');process.exitCode=2}
