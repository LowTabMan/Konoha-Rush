/** Preserve the compiled player separately from the editable app.
 * Large media stays in public/. No extra npm modules for the offline viewer. */
import * as fs from 'node:fs/promises'
import path from 'node:path'
import {fileURLToPath} from 'node:url'

const root=fileURLToPath(new URL('../',import.meta.url))
const dist=path.join(root,'dist'), offline=path.join(root,'offline')
const files=['index.html',...(await fs.readdir(path.join(dist,'assets'))).sort().map(f=>'assets/'+f)]
await fs.mkdir(path.join(offline,'assets'),{recursive:true})
for(const file of files)await fs.copyFile(path.join(dist,file),path.join(offline,file))
await fs.writeFile(path.join(offline,'files.json'),JSON.stringify(files,null,2))
console.log('Offline player ready. Run node tools/offline.mjs to play.')
