const fs = require('node:fs'), crypto=require('node:crypto');
const key=Buffer.from((process.env.APK_TEST_KEY||'').trim(),'base64');
if(key.length!==32)throw Error('missing test decryption key');
for(const name of ['old','new']){
  const data=fs.readFileSync(name+'.apk.aesgcm');
  const decipher=crypto.createDecipheriv('aes-256-gcm',key,data.subarray(0,12));
  decipher.setAuthTag(data.subarray(12,28));
  fs.writeFileSync(name+'.apk',Buffer.concat([decipher.update(data.subarray(28)),decipher.final()]),{mode:0o600});
}
