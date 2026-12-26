import {readFileSync} from 'node:fs'
import {strict as assert} from 'node:assert'
import {Tournament,localTime,positions,cueTime} from '../src/race.ts'
const roster=JSON.parse(readFileSync('src/racers.json','utf8'))
let finished=0,changes=0,slow=Infinity,fast=0,cues=0,peakCueError=0
for(let seed=0;seed<256;seed++){
  const world=new Tournament(roster,seed)
  assert.equal(new Set(world.slots).size,30)
  assert.equal(world.heats[6].lanes.length,0)
  world.simulate()
  assert(!world.heats[8].done)
  assert.equal(world.next(),8)
  for(const h of world.heats){
    const n=h.index===8?4:h.index<6?5:6
    assert.equal(h.lanes.length,n)
    assert.equal(new Set(h.lanes.map(a=>a.id)).size,n)
    for(const e of h.lanes){
      let last=0
      for(let f=1;f<=840;f++){
        const t=localTime(e,f/60)
        assert(t>last)
        slow=Math.min(slow,(t-last)*60)
        fast=Math.max(fast,(t-last)*60)
        last=t
      }
      assert.equal(last,14)
    }
    for(let view=0;view<5;view++)for(const target of [2.12,5,6.33,7.7,9,11.16,13.1]){
      const selected=h.lanes.at(-1),clock=cueTime(h,view,selected.id,target)
      const tracked=view===1||view===0&&target===13.1?positions(h,clock)[0].local:localTime(view===0?h.lanes[0]:selected,clock)
      const error=Math.abs(target-tracked)
      assert(error<1e-6,'marker '+view+' '+target+' '+error)
      peakCueError=Math.max(peakCueError,error)
      cues++
    }
    let previous=-1
    for(let f=10;f<=140;f++){
      const lead=positions(h,f/10)[0]
      if(previous>=0&&lead.id!==previous) changes++
      previous=lead.id
    }
    world.complete(h.index)
    assert.deepEqual(positions(h,14).map(a=>a.id),h.results.map(a=>a.id))
    finished++
  }
  const state=world.snapshot(8)
  const reload=new Tournament(roster,state.seed,state.done)
  assert.deepEqual(reload.heats,world.heats)
}
console.log(JSON.stringify({seeds:256,heats:finished,leadChanges:changes,minWarp:slow,maxWarp:fast,cues,peakCueError},null,2))
