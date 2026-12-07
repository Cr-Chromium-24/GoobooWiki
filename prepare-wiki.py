#!/usr/bin/env python3
"""Apply a versioned, native VitePress extension to a fresh build copy. No network or uploads."""
import argparse, csv, hashlib, io, json, re
from pathlib import Path
from urllib.parse import urlsplit
p=argparse.ArgumentParser(description=__doc__); p.add_argument('root',type=Path); p.add_argument('--version',choices=['1.6.3','1.6.0','1.5.8'],default='1.6.3');p.add_argument('--site',default='https://cr-chromium-24.github.io/GoobooWiki/');p.add_argument('--archives',choices=['upstream','local'],default='upstream');a=p.parse_args()
r=a.root.resolve(); v=a.version; site=a.site.rstrip('/')+'/'; latest=v=='1.6.3'; base=urlsplit(site).path+('' if latest else 'v'+v+'/'); assert urlsplit(site).netloc and urlsplit(site).scheme in ('https','http')
def read(k):return (r/k).read_text()
def write(k,s):
 f=r/k; f.parent.mkdir(parents=True,exist_ok=True); f.write_text(s)
def anchor(s,old,new):
 if old not in s:raise ValueError('Incompatible upstream: '+old[:80])
 return s.replace(old,new,1)
m=json.loads(Path(__file__).with_name('wiki-1.6.3.json').read_text()); g=m['guides']; up='/pages/update/version/1.6.3/'; wiki='https://github.com/starysnow/GoobooWiki'; game='https://github.com/Tendsty/gooboo/blob/'+m['gameRelease']+'/'
links={'1.6.3':site,'1.6.0':site+'v1.6.0/' if a.archives=='local' else 'https://gooboo-wiki.vercel.app/', '1.5.8':site+'v1.5.8/' if a.archives=='local' else site+'pages/versions/#v158'}
c=read('.vitepress/config.mts'); assert 'WIKI163:prepared' not in c and 'wiki版本-'+('1.6.0' if latest else v) in c,'Use a fresh build tree from the matching original branch'
nav=',\n'.join("        {text: "+repr('v'+k)+', link: '+repr(x)+', target: "_self", rel: "noreferrer"}' for k,x in links.items())
c,n=re.subn(r"text: 'wiki版本-[^']+',\s*items: \[.*?\]",lambda _:"text: 'wiki版本-"+v+"',\n      items: [\n"+nav+'\n      ]',c,count=1,flags=re.S); assert n
c=anchor(c,'export default defineConfig({','// WIKI163:prepared\nexport default defineConfig({\n  base: '+repr(base)+",\n  srcExclude: ['.history/**', 'vitepress/**', 'js/**', 'toolscript/**', 'WIKI-1.6.3.md', 'README.md'],").replace('cleanUrls: true','cleanUrls: false').replace("href: '/favicon.ico'",'href: '+repr(base+'icons/pickaxe.svg'))
if latest:
 c=c.replace("logo: '/logo.svg'","logo: '/icons/pickaxe.svg'")
 old="{ text: '1.6.0', link: '/pages/update/version/1.6.0/' }"; c=anchor(c,old,"{ text: '切换版本', link: '/pages/versions/' },\n        { text: '1.6.3', link: '"+up+"' },\n        "+old)
# Raw data pages have thousands of formulae. Keep the original Markdown table,
# but let the game's wiki's native MathJax typeset its visible page in the browser.
# Other markdown pages keep the original server-side formula renderer unchanged.
c=anchor(c, 'md.use(mathjax3)', """md.use(mathjax3)
      for (const key of ['math_inline','math_block']) {
        const original = md.renderer.rules[key]
        md.renderer.rules[key] = (...a) => {
          if (!String(a[3]?.relativePath || '').startsWith('data/md/')) return original(...a)
          const delim = key === 'math_block' ? '$$' : '$'
          const latex = md.utils.escapeHtml(a[0][a[1]].content)
          return '<span v-pre class="wiki-native-formula">'+delim+latex+delim+'</span>'
        }
      }""")
c=anchor(c, "import path from 'path'", "import path from 'path'\nimport { existsSync } from 'node:fs'")
remote="src: 'https://cdn.jsdelivr.net/npm/mathjax@3/es5/tex-mml-chtml.js'"
c=anchor(c,remote,"src: existsSync(path.resolve(__dirname, '../public/wiki-vendor/mathjax/tex-mml-chtml.js')) ? "+repr(base+'wiki-vendor/mathjax/tex-mml-chtml.js')+" : 'https://cdn.jsdelivr.net/npm/mathjax@3.2.2/es5/tex-mml-chtml.js'")
f='.vitepress/theme/index.js'; theme=read(f)
theme="import { nextTick, onMounted, watch } from 'vue'\nimport { inBrowser, useRoute } from 'vitepress'\n"+theme
theme=anchor(theme,'...DefaultTheme,',"""...DefaultTheme,
  setup() {
    if (!inBrowser) return
    const route = useRoute()
    let serial = 0
    function onPage() {
      const n = ++serial
      if (!route.path.includes('/data/md/')) return
      let tries = 0
      const run = () => {
        if (n !== serial) return
        const mj = window.MathJax
        if (!mj?.typesetPromise) { if (++tries < 80) setTimeout(run, 150); return }
        Promise.resolve(mj.startup?.promise).then(()=>{
          if (n !== serial) return
          const nodes = Array.from(document.querySelectorAll('.wiki-native-formula')).filter(el=>!el.querySelector('mjx-container'))
          if(nodes.length) return mj.typesetPromise(nodes)
        }).catch(e=>console.warn('MathJax: ',e))
      }
      nextTick(run)
    }
    onMounted(()=>{onPage(); watch(()=>route.path,onPage,{flush:'post'})})
  },"""); write(f,theme)
write('.vitepress/config.mts',c)
f='.vitepress/theme/components/HomeLayout.vue';s=read(f);s=anchor(s,'<script setup>',"<script setup>\nimport { withBase } from 'vitepress'").replace(':href="card.link"',':href="withBase(card.link)"').replace(':src="card.iconSrc"',':src="withBase(card.iconSrc)"');write(f,s)
if not latest:print('Historical texts/data/assets unchanged; added hosting, version navigation and on-page MathJax adapter.');quit()
def article(k):return up+('' if k=='index' else k+'.html')
def fix(s):return re.sub(r'\]\((index|versions|mining|horde|systems|treasure|farm)\.md\)',lambda m:']('+article(m[1])+')',s)
summary=g['index'].split('## 1.6.0 的基础资料')[0].replace('# Gooboo 1.6.3 中文 Wiki','# Gooboo v1.6.3 更新信息')
summary=re.sub(r'这是一份面向.*?独立维护。','以下汇总 1.6.1 至 1.6.3 的规则、数值与旧档变化。各玩法的基础攻略及数据表仍在原位置。',summary)
write('pages/update/version/1.6.3/index.md',fix(summary)+'\n[切换 Wiki 版本](/pages/versions/) · [官方版本对比](https://github.com/Tendsty/gooboo/compare/v1.6.0...v1.6.3)\n')
for slug,s in g.items():
 if slug!='index':write('pages/update/version/1.6.3/'+slug+'.md',fix(s).replace('[返回首页]','[返回更新信息]'))
def segment(slug,i,j):
 s=fix(g[slug]); s=re.split(r'\n(?:源码|核对来源)：',s,maxsplit=1)[0];sections=re.split(r'\n(?=## )',s)[1:];return '\n'.join(sections[i:j]).strip()+'\n\n[完整条目、例子及源码]('+article(slug)+')\n'
for path,slug,i,j in [('mining','mining',None,None),('horde','horde',None,None),('farm','farm',0,2),('generals','systems',0,1),('village','systems',1,2),('gallery','systems',3,4)]:
 f='pages/'+path+'/index.md';t='text/v163-'+path+'.md';write(t,'## 1.6.3 玩法速查\n\n'+segment(slug,i,j));s=read(f);s=anchor(s,'</script>',"import WikiPatchNotes from '@/"+t+"';\n</script>\n\n<WikiPatchNotes />");write(f,s)
classes={'adventurer':'冒险家','archer':'弓箭手','assassin':'刺客','cultist':'邪教徒','knight':'骑士','pirate':'海盗'}
f='pages/horde/index.md';s=read(f);rows=[('horde/equipment','装备与主动技能')]+[('horde/fighterClass/'+k,n+'：勇气技能') for k,n in classes.items()]
s=anchor(s,'const tables = [','const tables = [\n'+''.join('  {id: '+repr('v163-'+k.replace('/','-'))+', title: '+repr(n)+', data: dataMap['+repr('modules/'+k)+']},\n' for k,n in rows));write(f,s)
def page(path,title,desc,rows=()):
 s='# '+title+'\n\n'+desc.strip()+'\n'
 if rows:
  s+='\n## 数据一览\n\n<script setup>\nimport { ref } from "vue"\nconst active=ref("")\n'
  for i,(k,n) in enumerate(rows):s+=f"import row{i} from '@/data/json/modules/{k}.json'\n"
  s+='</script>\n\n'
  for i,(k,n) in enumerate(rows):s+=f'<CollapsibleTable id="tbl-{i}" title="{n}" :data="row{i}" :active-id="active" @toggle="id => active = active === id ? \'\' : id" />\n\n'
 write('pages/'+path+'/index.md',s)
page('cryo-lab','冷冻实验室',segment('farm',2,3))
page('school','学校',segment('systems',2,3),[('school/book'+n,t+'课本') for n,t in [('Mining','采矿'),('Village','村庄'),('Horde','部落'),('Farm','农场'),('Gallery','画廊')]]+[('school/upgradePremium','高级升级')])
page('treasure','宝藏',segment('treasure',0,3),[('treasure/effect','效果与上限'),('treasure/modifier','修饰词'),('treasure/upgradePremium','高级升级')])
parts=[('mining','采矿'),('village','村庄'),('horde','部落'),('farm','农场'),('gallery','画廊')]
page('cards','卡片',segment('treasure',3,4),[(k+'/card',t+'卡片') for k,t in parts+[('gem','宝石')]])
page('event','事件',segment('treasure',4,5)+'\n[夜间狩猎攻略](/pages/event/nighthunt.html)',[('event/big','大型事件'),('event/relic','事件圣遗物')])
page('gems','宝石','下表列出宝石锻造和本系统的圣遗物。宝石卡片请到[卡片](/pages/cards/)查阅。',[('gem/forge','宝石锻造'),('gem/relic','圣遗物')])
page('relics','圣遗物','按来源查找圣遗物。将军任务对主动与被动的不同限制，见[将军](/pages/generals/)。',[('relic','总表'),('relic/glyph','雕文')]+[(k+'/relic',n+'圣遗物') for k,n in parts+[('general','将军'),('achievement','成就')]])
page('notes','笔记',f'发现笔记后条目才会出现在列表。按玩法筛选只显示该玩法已发现的笔记。首次发现时才触发通知；关闭笔记通知不影响收录。\n\n[笔记状态逻辑]({game}src/store/note.js) · [列表界面]({game}src/components/partial/note/NoteList.vue)')
page('tools','辅助工具','\n'.join('- ['+t+'](/pages/tools/'+k+'.html)' for k,t in [('GasCalculator','气体获取量计算'),('Crafters','工匠制品收益'),('CorruptionCalculator','压腐败所需时间'),('DamageProfiler','切割伤害占比')])+'\n\n转换器最佳转换节点在原版标为未完成。')
old=('[进入 v1.5.8]('+links['1.5.8']+')' if a.archives=='local' else '[访问作者的旧站](https://www.v158.gooboowiki.top/)；旧站部署可能要求登录。完整原始分支另见以下链接。')
page('versions','切换 Wiki 版本','## v1.6.3\n\n[玩法首页](/) · [1.6.3 更新信息]('+up+')\n\n## v1.6.0\n\n[进入 v1.6.0]('+links['1.6.0']+') · [原始源码]('+wiki+'/tree/8328a067805b6ddcd42fb29c9747b18d7de6730c)\n\n## v1.5.8 {#v158}\n\n'+old+' · [原始源码]('+wiki+'/tree/30b132281dacc90a044bce68389205eced33349a) · [完整原版 ZIP](https://github.com/starysnow/GoobooWiki/archive/30b132281dacc90a044bce68389205eced33349a.zip)\n\n原 Wiki 由 [starysnow]('+wiki+') 建立，1.6.3 在原工程上增补。')
# Cross-build URLs live outside this VitePress page set; use real navigation rather
# than passing sibling archives through Markdown's same-origin dead-link checker.
vp='pages/versions/index.md'; x=read(vp)
for archive in ('1.6.0','1.5.8'):
 label='进入 v'+archive;href=links[archive];x=x.replace('['+label+']('+href+')','<a href="'+href+'">'+label+'</a>')
write(vp,x)
s=read('index.md');s=anchor(s,'<LatestCommits />','<div class="v163-links">\n\n[1.6.3 更新信息]('+up+') · [切换 Wiki 版本](/pages/versions/)\n\n</div>\n\n<LatestCommits />\n<style>\n.v163-links {max-width:1152px;margin:0 auto 1rem;text-align:center}.v163-links a{color:var(--vp-c-brand-1);text-decoration:underline}\n</style>');write('index.md',s)
f='.vitepress/theme/components/LatestCommits.vue';write(f,read(f).replace("'starysnow/GoobooWiki'","'Cr-Chromium-24/GoobooWiki'").replace('commits?per_page=', 'commits?sha=v1.6.3&per_page='))
for path,ops in m['cells'].items():
 f='data/json/'+path;rows=json.loads(read(f))
 for idx,col,expected,edits in ops:
  value=rows[idx][col]
  if hashlib.sha256(value.encode()).hexdigest()[:16]!=expected:raise ValueError('Wrong original data: '+path+'/'+str(idx)+'/'+col)
  for i,j,s in reversed(edits):value=value[:i]+s+value[j:]
  rows[idx][col]=value
 write(f,json.dumps(rows,ensure_ascii=False,indent=2)+'\n')
 # Keep secondary CSV downloads and original stand-alone Markdown data pages in sync.
 csv_path=Path('data/csv')/Path(path).with_suffix('.csv')
 if (r/csv_path).exists():
  output=io.StringIO(newline=''); cols=list(rows[0]); writer=csv.DictWriter(output,fieldnames=cols);writer.writeheader();writer.writerows(rows);write(csv_path,output.getvalue().rstrip('\r\n'))
 md_path=Path('data/md')/Path(path).with_suffix('.md')
 if (r/md_path).exists():
  header=read(md_path).splitlines()[:2]; cols=[h.strip() for h in header[0].strip().strip('|').split('|')]; assert all(k in rows[0] for k in cols)
  write(md_path,'\n'.join(header+['| '+' | '.join(row[k].replace('|','\\|').replace('\n','<br>') for k in cols)+' |' for row in rows])+'\n')
print('Updated',len(m['cells']),'original tables;',sum(len(x) for x in m['cells'].values()),'changed cells.')
