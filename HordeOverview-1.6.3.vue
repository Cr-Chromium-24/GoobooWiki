<script setup>
import { computed, nextTick, onMounted, onBeforeUnmount, ref, watch } from 'vue'
// One reader for the current Wiki. Each route imports only its own semantic data.
const props = defineProps({ rows: {type:Object,required:true}, catalog: {type:Object,default:null} })
const data = props.rows
const catalog = props.catalog

const groups = catalog?.groups ?? [
  { name: '装备', keys: ['equipment'] },
  { name: '职业', keys: ['adventurer','archer','assassin','cultist','knight','pirate'] },
  { name: '升级', keys: ['upgrade','upgradePrestige','upgrade2'] },
  { name: '探索', keys: ['tower','heirloom','achievement'] },
]
const meta = catalog?.meta ?? {
  equipment: ['装备与主动技能', '数值以 1 级装备、未叠层且未计熟练度为准。掉落率是最初可掉落区域的基础值；实际概率还受区域和角色属性影响。', ['被动效果', '主动技能']],
  ...Object.fromEntries(Object.entries({adventurer:'冒险家', archer:'弓箭手', assassin:'刺客', cultist:'邪教徒', knight:'骑士', pirate:'海盗'}).map(([key,title]) => [key,[title, '先看职业概况和自带技能，再按解锁等级查找后续选择。用「类型」可以只看战斗技能或被动。', ['效果','解锁','冷却','消耗']]])),
  upgrade: ['普通升级','先看每一级带来什么，再展开查价格、门槛与上限。',['升级效果','解锁条件']],
  upgradePrestige: ['声望升级','按所用资源筛选，或搜索想增强的属性。',['升级效果','解锁条件']],
  upgrade2: ['战斗通行证升级','按通行证等级查看解锁条件，再对照效果选择升级。',['升级效果','解锁条件']],
  tower: ['塔','进入一座塔消耗 1 把塔楼钥匙。每击败一名敌人可得王冠；每通过 5 层还会获得该塔的传家宝。',['解锁条件','敌人强度','每层奖励']],
  heirloom: ['传家宝','普通传家宝从稀有战利品中取得；另有六件为塔内专属。基础效果按数量线性累加，突袭强化另计。',['获取条件','基础效果']],
  achievement: ['成就','查看成就统计的是什么，以及达到各级的条件。部分里程碑还能让指定升级在重置后保留。',['统计内容','前几级门槛']],
}
const anchor = k => catalog ? catalog.anchors[k] : k === 'equipment' ? 'v163-horde-equipment' : groups[1].keys.includes(k) ? 'v163-horde-fighterClass-'+k : 'modules-horde-'+k+'-table'
const current=ref(groups[0].keys[0]), query=ref(''), filter=ref(''), limit=ref(12), top=ref(null)
const group = computed(()=>groups.find(g=>g.keys.includes(current.value)))
const entries = computed(()=>data[current.value])
const tags = computed(()=>[...new Set(entries.value.map(x=>x.tag).filter(Boolean))])
const filterLabel = computed(()=>catalog?.filters?.[current.value] ?? (group.value.name === '升级' ? '资源' : '类型'))
const officialSource = computed(()=>catalog ? ('https://github.com/Tendsty/gooboo/blob/b775d125d5b67e845a32ed05df56694b085892aa/src/js/modules/'+current.value+'.js') : 'https://github.com/Tendsty/gooboo/tree/b775d125d5b67e845a32ed05df56694b085892aa/src/js/modules/horde')
const terms = computed(()=>query.value.toLowerCase().trim().split(/\s+/).filter(Boolean))
const results = computed(()=>entries.value.map((r,i)=>({r,i})).filter(({r})=>{
  if (filter.value && r.tag!==filter.value) return false
  const haystack=[r.name,r.tag,...(r.aliases || []),...r.fields.flat(2)].join(' ').toLowerCase()
  return terms.value.every(t=>haystack.includes(t))
}))
const fieldValue = v => Array.isArray(v) ? v : [v]
function split(r) {
  const preferred=meta[current.value][2]
  let main=r.fields.filter(([l])=>preferred.includes(l))
  if(!main.length) main=r.fields.slice(0,1)
  const rest=r.fields.filter(f=>!main.includes(f))
  if(!catalog) return [main, rest] // Preserve the published Horde view.
  const overflow=[]
  const preview=main.map(([label,value])=>{
    if(!Array.isArray(value) || value.length<=4) return [label,value]
    // A seed box, for example, has 32 unlocks. Keep the row compact, but show
    // matching lines first when the reader is searching for a specific effect.
    const hits=terms.value.length ? value.filter(line=>terms.value.some(t=>line.toLowerCase().includes(t))) : []
    const ordered=hits.length ? [...hits,...value.filter(line=>!hits.includes(line))] : value
    overflow.push(['其余'+label+'（'+(value.length-2)+'项）',ordered.slice(2)])
    return [label,ordered.slice(0,2)]
  })
  return [preview,[...overflow,...rest]]
}
function choose(k, link=true) {
  current.value=k; query.value=''; filter.value=''; limit.value=12
  if(link && typeof window!=='undefined') window.history.replaceState(window.history.state,'','#'+anchor(k))
}
function readHash() {
  const hash=window.location.hash.slice(1), key=Object.keys(meta).find(k=>anchor(k)===hash)
  if(!key) return
  choose(key,false); nextTick(()=>top.value?.scrollIntoView({block:'start'}))
}
onMounted(()=>{ readHash(); window.addEventListener('hashchange',readHash) })
onBeforeUnmount(()=>window.removeEventListener('hashchange',readHash))
watch([query,filter],()=>{limit.value=12})
</script>

<template>
 <section ref="top" class="horde-guide" :aria-label="(catalog?.title ?? '部落')+'数据查询'">
  <div class="guide-nav" aria-label="选择分类" role="group">
   <button v-for="g in groups" :key="g.name" type="button" :aria-pressed="group===g" @click="choose(g.keys[0])">{{ g.name }}</button>
  </div>
  <div v-if="group.keys.length>1" class="sub-nav" :aria-label="group.name+'分类'" role="group">
   <button v-for="k in group.keys" :key="k" type="button" :aria-pressed="current===k" @click="choose(k)">{{ meta[k][0] }}</button>
  </div>
  <div class="section-head" :id="anchor(current)">
   <h3>{{ meta[current][0] }}<small>{{ entries.length }} 条</small></h3>
   <p>{{ meta[current][1] }}</p>
  </div>
  <div class="tools">
   <label class="search"><span>在本表中搜索</span><input type="search" v-model="query" placeholder="输入名称、属性或效果"></label>
   <label v-if="tags.length>1" class="filter"><span>{{ filterLabel }}</span><select v-model="filter"><option value="">全部</option><option v-for="t in tags" :key="t">{{ t }}</option></select></label>
  </div>
  <p class="result-info" role="status" aria-live="polite">共 {{ results.length }} 条<span v-if="results.length>limit">，当前显示前 {{ limit }} 条</span></p>
  <table v-if="results.length" :key="current" class="records" :aria-label="meta[current][0]">
   <thead><tr><th scope="col">条目</th><th scope="col">玩法说明</th></tr></thead>
   <tbody><tr v-for="{r,i} in results.slice(0,limit)" :key="i">
    <th scope="row"><span class="entry-name">{{ r.name }}</span><span v-if="r.tag" class="entry-tag">{{ r.tag }}</span></th>
    <td>
     <dl class="facts"><div v-for="[label,value] in split(r)[0]" :key="label"><dt>{{ label }}</dt><dd><span v-for="(line,j) in fieldValue(value)" :key="j">{{ line }}</span></dd></div></dl>
     <details v-if="split(r)[1].length" class="details"><summary>查看{{ split(r)[1].slice(0,2).map(f=>f[0]).join('、') }}{{ split(r)[1].length>2 ? '等详情' : '' }}</summary>
      <dl class="facts extra"><div v-for="[label,value] in split(r)[1]" :key="label"><dt>{{ label }}</dt><dd><span v-for="(line,j) in fieldValue(value)" :key="j">{{ line }}</span></dd></div></dl>
     </details>
    </td>
   </tr></tbody>
  </table>
  <div v-else class="empty">未找到符合条件的条目。<button type="button" @click="query='';filter=''">清除筛选</button></div>
  <button v-if="limit<results.length" class="more" type="button" @click="limit+=12">再显示 {{ Math.min(12,results.length-limit) }} 条</button>
  <p class="source">数据版本 1.6.3 · <a :href="officialSource" target="_blank" rel="noopener noreferrer">核对游戏源码</a></p>
 </section>
</template>

<style scoped>
.horde-guide{container-type:inline-size;min-width:0;scroll-margin-top:calc(var(--vp-nav-height,64px) + 18px);color:var(--vp-c-text-1);--line:var(--vp-c-divider);--soft:var(--vp-c-bg-soft);--accent:var(--vp-c-brand-1)}
.guide-nav,.sub-nav{display:flex;flex-wrap:wrap;gap:.45rem}
.guide-nav{padding:.35rem;border:1px solid var(--line);background:var(--soft);border-radius:.7rem}
.guide-nav button,.sub-nav button,.more,.empty button{border-radius:.45rem;min-height:2.55rem;line-height:1.4;cursor:pointer;font:inherit}
.guide-nav button{flex:1 1 3rem;padding:.4rem .65rem;font-weight:650;color:var(--vp-c-text-2);border:1px solid transparent}
.guide-nav button[aria-pressed=true]{background:var(--vp-c-bg);box-shadow:0 1px 3px #0002;border-color:var(--line);color:var(--accent)}
.sub-nav{margin:.75rem 0 0}.sub-nav button{padding:.33rem .7rem;font-size:.9rem;min-height:2.3rem;border:1px solid var(--line)}.sub-nav button[aria-pressed=true]{background:var(--vp-c-brand-soft);color:var(--accent);border-color:var(--accent)}
.section-head{margin:1.3rem 0 1rem}.section-head h3{display:flex;align-items:baseline;gap:.6rem;flex-wrap:wrap;margin:0;font-size:1.25rem;line-height:1.5}.section-head small,.result-info,.source{color:var(--vp-c-text-2);font-size:.82rem;font-weight:400}.section-head p{margin:.3rem 0;line-height:1.65;color:var(--vp-c-text-2);font-size:.92rem}
.tools{display:flex;gap:.65rem;flex-wrap:wrap}.tools label{display:flex;flex-direction:column;gap:.2rem;font-size:.82rem;line-height:1.5;color:var(--vp-c-text-2)}.search{flex:1 1 10rem}.filter{flex:0 1 9rem}.tools input,.tools select{width:100%;min-width:0;padding:.5rem .65rem;border:1px solid var(--line);background:var(--vp-c-bg);border-radius:.45rem;color:var(--vp-c-text-1);font-size:1rem}.tools select{appearance:auto}
.horde-guide :is(button,summary,input,select):focus-visible{outline:2px solid var(--accent);outline-offset:2px}.result-info{line-height:1.5;margin:.65rem 0}
table.records{display:table;border-collapse:collapse;table-layout:fixed;width:100%;margin:.45rem 0 0;font-size:.91rem;line-height:1.65;overflow:visible}.records th,.records td{border:0;border-bottom:1px solid var(--line);padding:.85rem .75rem;vertical-align:top;overflow-wrap:anywhere;text-align:start}.records th:first-child{width:23%}.records thead th{background:var(--soft);font-size:.83rem;color:var(--vp-c-text-2);padding:.45rem .75rem}.records tbody tr,.records tbody th,.records tbody td{background:var(--vp-c-bg)}.records tr{border:0}.entry-name{display:block;font-weight:680}.entry-tag{display:inline-block;background:var(--soft);border-radius:.3rem;font-weight:400;font-size:.74rem;padding:.04rem .4rem;color:var(--vp-c-text-2);margin-top:.32rem}
.facts,.facts div,.facts dd,.facts dt{margin:0;padding:0}.facts>div{display:grid;grid-template-columns:5em minmax(0,1fr);gap:.35rem}.facts>div+div{margin-top:.38rem}.facts dt{font-size:.81rem;color:var(--vp-c-text-2);line-height:1.85;font-weight:550}.facts dd>span{display:block}.facts dd>span+span{margin-top:.2rem}
.details{margin:.5rem 0 0}.details summary,.empty button{font-size:.82rem;color:var(--accent);cursor:pointer}.details summary{width:fit-content;text-decoration:underline;text-underline-offset:.18em}.extra{padding-top:.55rem}.more{display:block;margin:1rem auto;padding:.4rem 1.4rem;border:1px solid var(--line);color:var(--accent)}.empty{padding:1rem;background:var(--soft);border-radius:.5rem}.empty button{margin-left:.4rem}.source{margin:.9rem 0 0}
@container (max-width: 550px){table.records,.records tbody,.records tbody tr,.records tbody th,.records td{display:block;width:100%}.records thead{position:absolute;clip-path:inset(50%);overflow:hidden;width:1px;height:1px}.records tbody tr{border:1px solid var(--line);border-radius:.55rem;margin:.65rem 0;overflow:hidden}.records tbody th:first-child{width:100%;display:flex;align-items:center;flex-wrap:wrap;gap:.45rem;padding:.5rem .65rem;background:var(--soft);border:0}.entry-tag{margin:0;background:var(--vp-c-bg)}.records td{border:0;padding:.65rem}.facts>div{display:block}.facts dt{margin:0 0 .08rem}.facts>div+div{margin-top:.55rem}.tools{gap:.4rem}.filter{flex:1 1 6rem}.section-head{margin-top:1rem}}
</style>
