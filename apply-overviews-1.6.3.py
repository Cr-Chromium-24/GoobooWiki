#!/usr/bin/env python3
"""Install the Chinese gameplay tables in an already prepared 1.6.3 VitePress build tree."""
import json
import re
import sys
from pathlib import Path

root = Path(sys.argv[1])
bundle = json.loads(Path(__file__).with_name('overview-data-1.6.3.json').read_text())
assert "wiki版本-1.6.3" in (root/'.vitepress/config.mts').read_text(), 'Use only in the current-version tree'
assert set(bundle['pages']) == {'mining','village','farm','gallery','cards','school','treasure','relics','gems','event'}
assert set(bundle['tables']) == set().union(*(set(p['meta']) for p in bundle['pages'].values()))
for page,catalog in bundle['pages'].items():
    folder=root/'pages'/page
    original=(folder/'index.md').read_text()
    ids=list(catalog['meta'])
    assert len(ids)==len(set(catalog['anchors'].values())) and set(ids)==set(catalog['anchors'])
    assert sorted(ids)==sorted(k for g in catalog['groups'] for k in g['keys'])
    for k in ids:
        arr=bundle['tables'][k]
        assert arr and all(r['name'] and r['fields'] for r in arr),k
        assert catalog['anchors'][k] in original, (page,k,'missing original anchor')
    data={'catalog':catalog,'rows':{k:bundle['tables'][k] for k in ids}}
    (folder/'overview-data.json').write_text(json.dumps(data,ensure_ascii=False,separators=(',',':'))+'\n')
    imports="""<script setup>
import OverviewReader from '../../.vitepress/theme/components/OverviewReader.vue'
import overview from './overview-data.json'
"""
    reader='<OverviewReader :catalog="overview.catalog" :rows="overview.rows" />'
    if page in {'mining','village','farm','gallery'}:
        # Keep existing version notes, FAQ and page layout. Drop only the old data table setup.
        assert '<template #data-section>' in original and '<template #faq-section>' in original
        old_script=re.search(r'<script setup>(.*?)</script>',original,flags=re.S)
        keep=[line for line in old_script[1].splitlines() if re.match(r'import (\w+FAQ|WikiPatchNotes) from ',line)]
        assert len(keep)==2
        revised=original[:old_script.start()]+imports+'\n'.join(keep)+'\n</script>'+original[old_script.end():]
        # A nested notes slot exists in mining. Its calculator is for an already-commented table.
        a=revised.index('<template #data-section>'); b=revised.index('<template #faq-section>',a)
        revised=revised[:a]+'<template #data-section>\n    '+reader+'\n  </template>\n  '+revised[b:]
    else:
        # These generated pages end in CollapsibleTables; retain every preceding guide or reference.
        a=original.index('## 数据一览\n')
        before=original[:a]
        assert '<CollapsibleTable' in original[a:] and not re.search(r'^#{1,6} ',original[a+len('## 数据一览\n'):],re.M)
        revised=before+'## 数据一览\n\n'+imports+'</script>\n\n'+reader+'\n'
    (folder/'index.md').write_text(revised)
print('Installed',len(bundle['pages']),'additional data overview pages.')

# Preserve the page title, layout/frontmatter and historical editions; replace the current body.
notice=root/'about/notice.md'
match=re.match(r'\A---\n.*?\n---\n', notice.read_text(), re.S)
assert match, 'Expected original notice frontmatter'
notice.write_text(match[0]+"""
# 使用须知

本 Wiki 的 1.6.3 版由 GPT-6.2 Astra 在原作者 starysnow 的 Gooboo 中文 Wiki 基础上更新。

[原作者的 GoobooWiki 仓库](https://github.com/starysnow/GoobooWiki)
""")
