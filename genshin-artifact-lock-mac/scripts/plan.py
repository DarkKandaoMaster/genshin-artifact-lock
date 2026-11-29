#!/usr/bin/env python3
"""从 references/sets.md 生成 references/plan.md：每个套装每个方案每个部位要勾什么、选几条。
用法：python3 scripts/plan.py        （改了 sets.md 或规则后重跑）

规则（用户 2026-11-30 定）：
- 追加属性默认“任意 2 条”（副词条不足 2 项时取项数）。
- 某部位勾的主词条如果也在副词条清单里（比如头勾双暴、副也要双暴），这件圣遗物不可能再出这条副词条，条数减 1。
- 一个部位里有的主词条在副词条清单里、有的不在（混选，如杯勾 攻击% + 元素、副要 攻），拆成两个方案：
  方案一放重合的主词条（条数减 1），方案二放不重合的主词条（条数不减）；方案二只配这些混选部位，其余部位留空。
- 减到 0 条时（如花海：主副都只有生命%）不勾追加属性，只按主词条锁。
"""
import re, pathlib
ROOT = pathlib.Path(__file__).resolve().parent.parent
ELEM = '火/雷/水/草/风/岩/冰 七种元素伤害'
AB = {'攻': '攻击%', '攻击': '攻击%', '生': '生命%', '生命': '生命%', '防': '防御%', '精': '精通', '精通': '精通',
      '充': '充能', '治': '治疗', '元素': ELEM, '物': '物理'}
CRIT = ('暴', '爆', '双爆', '双暴')
ORDER = ['生命值', '攻击力', '生命%', '攻击%', '防御%', '精通', '充能', '暴击率', '暴击伤害', '治疗', '物理', ELEM]

def parse(cell):
    out = []
    for t in cell.strip().split('/'):
        t = t.strip()
        add = ['暴击率', '暴击伤害'] if t in CRIT else [AB[t]]
        out += [a for a in add if a not in out]
    return sorted(out, key=ORDER.index)

def cnt(n):
    return f'{n} 条' if n > 0 else '不勾追加属性'

rows = []
for line in (ROOT / 'references/sets.md').read_text().splitlines():
    c = [x.strip() for x in line.strip().strip('|').split('|')]
    if len(c) == 6 and c[0].endswith('套'):
        rows.append(c)

out = ['# 套装锁定配置清单（由 scripts/plan.py 从 sets.md 生成，不要手改）', '',
       '每个套装：追加属性在所有方案、所有部位都勾同一组（见“副词条”）；表里只列主要属性和条数。',
       '方案二只配列出的部位，其余部位留空（游戏若不允许留空，就照抄方案一的该部位）。', '']
need2 = []
for short, name, sa, gb, hd, sub in rows:
    S = parse(sub)
    base = min(2, len(S))
    s1, s2 = [], []
    for part, M in (('花', ['生命值']), ('羽', ['攻击力']), ('沙', parse(sa)), ('杯', parse(gb)), ('头', parse(hd))):
        ov = [m for m in M if m in S]; non = [m for m in M if m not in S]
        if ov and non:
            s1.append((part, ov, base - 1)); s2.append((part, non, base))
        elif ov:
            s1.append((part, ov, base - 1))
        else:
            s1.append((part, non, base))
    if s2: need2.append(name)
    out += [f'## {name}（{short}）', '', f'副词条：{"、".join(S)}', '', '| 方案 | 部位 | 主要属性 | 条数 |', '|---|---|---|---|']
    out += [f'| 一 | {p} | {"、".join(m)} | {cnt(n)} |' for p, m, n in s1]
    out += [f'| 二 | {p} | {"、".join(m)} | {cnt(n)} |' for p, m, n in s2]
    out.append('')
out[4:4] = [f'需要方案二的套装（{len(need2)} 个）：{"、".join(need2)}', '']
(ROOT / 'references/plan.md').write_text('\n'.join(out) + '\n')
print(f'ok {len(rows)} 个套装，{len(need2)} 个需要方案二 -> references/plan.md')
