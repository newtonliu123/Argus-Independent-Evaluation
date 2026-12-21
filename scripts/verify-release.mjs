import fs from 'node:fs'
import { createHash, verify, createPublicKey } from 'node:crypto'
import assert from 'node:assert/strict'
import { fileURLToPath } from 'node:url'
process.chdir(fileURLToPath(new URL('..',import.meta.url)))
const read=p=>fs.readFileSync(p), json=p=>JSON.parse(read(p))
const cfg=json('local-only/app.json').updater
const feed=json('local-only/latest-v2.json')
const update=feed.platforms['windows-x86_64-nsis']
const bytes=read('local-only/Argus_0.9.1_x64-setup.exe')
const b64=x=>Buffer.from(x,'base64')
const lines=x=>b64(x).toString('utf8').trim().split(/\r?\n/)
const key=(prefix,raw)=>createPublicKey({key:Buffer.concat([Buffer.from(prefix,'hex'),raw]),type:'spki',format:'der'})
const pub=b64(lines(cfg.pubkey)[1])
const [,s,trust,g]=lines(update.signature), packet=b64(s), sig=packet.subarray(10)
assert.equal(feed.version,'0.9.1')
assert.equal(packet.subarray(0,2).toString(),'ED')
assert(pub.subarray(2,10).equals(packet.subarray(2,10)))
const ed=key('302a300506032b6570032100',pub.subarray(10))
assert.equal(trust,'trusted comment: version:0.9.1')
const validData=data=>verify(null,createHash('blake2b512').update(data).digest(),ed,sig)
assert(validData(bytes))
assert(!validData(bytes.subarray(1)))
assert(verify(null,Buffer.concat([sig,Buffer.from('version:0.9.1')]),ed,b64(g)))
const pq=b64(update.pqSignature)
const raw=cfg.pqPubkeys.map(b64).find(r=>createHash('sha256').update(r).digest().subarray(0,8).equals(pq.subarray(0,8)))
assert(raw)
const pk=key('308207b2300b0609608648016503040312038207a100',raw)
const msg=Buffer.from('artifact:windows-x86_64-installer\nversion:0.9.1\nsha512:'+createHash('sha512').update(bytes).digest('hex')+'\n')
assert(verify(null,msg,{key:pk,context:Buffer.from('argus-update-v1')},pq.subarray(8)))
const result={node:process.version,openssl:process.versions.openssl,sha256:createHash('sha256').update(bytes).digest('hex'),minisign:true,version:feed.version,truncatedRejected:true,mlDsa65:true,pqRequired:cfg.pqRequired}
console.log(result)
