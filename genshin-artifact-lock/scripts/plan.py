#!/usr/bin/env python3
"""从 references/sets.md 生成 references/plan.md：每个套装每个方案每个部位要勾什么、选几条。
用法：
  python3 scripts/plan.py                  改了 sets.md 或规则后重跑，重新生成 plan.md
  python3 scripts/plan.py --clicks <套装全名>
      打印一行点击序列（参考坐标，含 `w 秒数` 等待），直接喂给 gc.sh -m：
      gc.sh -m $(python3 scripts/plan.py --clicks 昔时之歌)
      起点：方案编辑页，旧方案已删光（或本来为空），左侧停在任意槽位。
      内容：新建方案一 → 逐部位勾主要属性、追加属性和条数 → 保存；有方案二同样做一遍；最后点返回。

规则（用户 2026-11-30 定）：
- 追加属性默认“任意 2 条”（副词条不足 2 项时取项数）。
- 某部位勾的主词条如果也在副词条清单里（比如头勾双暴、副也要双暴），这件圣遗物不可能再出这条副词条，条数减 1。
- 一个部位里有的主词条在副词条清单里、有的不在（混选，如杯勾 攻击% + 元素、副要 攻），拆成两个方案：
  方案一放重合的主词条（条数减 1），方案二放不重合的主词条（条数不减）；方案二只配这些混选部位，其余部位留空。
- 减到 0 条时（如花海：主副都只有生命%）不勾追加属性，只按主词条锁。
"""
import re, sys, pathlib
ROOT = pathlib.Path(__file__).resolve().parent.parent
ELEM = '火/雷/水/草/风/岩/冰 七种元素伤害'
AB = {'攻': '攻击%', '攻击': '攻击%', '生': '生命%', '生命': '生命%', '防': '防御%', '精': '精通', '精通': '精通',
      '充': '充能', '治': '治疗', '元素': ELEM, '物': '物理'}
CRIT = ('暴', '爆', '双爆', '双暴')
ORDER = ['生命值', '攻击力', '生命%', '攻击%', '防御%', '精通', '充能', '暴击率', '暴击伤害', '治疗', '物理', ELEM]

# 方案编辑页的参考坐标（见 SKILL.md“方案编辑页”）
TAB_Y = 128
TAB_X = {'花': 366, '羽': 560, '沙': 752, '杯': 944, '头': 1137}
MAIN_TAB, SUB_TAB = (513, 180), (990, 180)
_COMMON = {'生命%': [(510, 238)], '攻击%': [(990, 238)], '防御%': [(510, 292)], '精通': [(990, 292)]}
MAIN = {
    '花': {'生命值': [(510, 238)]},
    '羽': {'攻击力': [(510, 238)]},
    '沙': {**_COMMON, '充能': [(510, 347)]},
    '杯': {**_COMMON, '物理': [(510, 423)],
          ELEM: [(990, 423), (510, 478), (990, 478), (510, 532), (990, 532), (510, 587), (990, 587)]},  # 火雷水草风岩冰
    '头': {**_COMMON, '暴击率': [(510, 347)], '暴击伤害': [(990, 347)], '治疗': [(510, 401)]},
}
SUB = {'生命%': (990, 271), '攻击%': (990, 326), '防御%': (990, 380), '暴击率': (510, 435), '暴击伤害': (990, 435),
       '精通': (510, 489), '充能': (990, 489)}
COUNT_Y = 585
COUNT_X = {1: 390, 2: 630, 3: 870, 4: 1110}
SLOT = {1: (148, 140), 2: (148, 211)}
NEW = SAVE = (1145, 783)
BACK = (1227, 64)


def parse(cell):
    out = []
    for t in cell.strip().split('/'):
        t = t.strip()
        add = ['暴击率', '暴击伤害'] if t in CRIT else [AB[t]]
        out += [a for a in add if a not in out]
    return sorted(out, key=ORDER.index)


def cnt(n):
    return f'{n} 条' if n > 0 else '不勾追加属性'


def load_rows():
    rows = []
    for line in (ROOT / 'references/sets.md').read_text().splitlines():
        c = [x.strip() for x in line.strip().strip('|').split('|')]
        if len(c) == 6 and c[0].endswith('套'):
            rows.append(c)
    return rows


def compute(sa, gb, hd, sub):
    """返回 (副词条, 方案一, 方案二)；方案是 [(部位, 主要属性列表, 条数)]。"""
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
    return S, s1, s2


def write_plan(rows):
    out = ['# 套装锁定配置清单（由 scripts/plan.py 从 sets.md 生成，不要手改）', '',
           '每个套装：追加属性在所有方案、所有部位都勾同一组（见“副词条”）；表里只列主要属性和条数。',
           '方案二只配列出的部位，其余部位留空（已实测可以保存）。', '']
    need2 = []
    for short, name, sa, gb, hd, sub in rows:
        S, s1, s2 = compute(sa, gb, hd, sub)
        if s2: need2.append(name)
        out += [f'## {name}（{short}）', '', f'副词条：{"、".join(S)}', '', '| 方案 | 部位 | 主要属性 | 条数 |', '|---|---|---|---|']
        out += [f'| 一 | {p} | {"、".join(m)} | {cnt(n)} |' for p, m, n in s1]
        out += [f'| 二 | {p} | {"、".join(m)} | {cnt(n)} |' for p, m, n in s2]
        out.append('')
    out[4:4] = [f'需要方案二的套装（{len(need2)} 个）：{"、".join(need2)}', '']
    (ROOT / 'references/plan.md').write_text('\n'.join(out) + '\n')
    print(f'ok {len(rows)} 个套装，{len(need2)} 个需要方案二 -> references/plan.md')


def clicks(name, S, s1, s2):
    seq = []
    pt = lambda xy: seq.append(f'{xy[0]} {xy[1]}')
    def fail(msg):
        sys.exit(f'{name}：{msg}，坐标表里没有，不生成点击序列')
    for k, scheme in ((1, s1), (2, s2)):
        if not scheme: continue
        pt(SLOT[k]); pt(NEW); seq.append('w 1')
        for part, M, n in scheme:
            pt((TAB_X[part], TAB_Y)); seq.append('w 0.5'); pt(MAIN_TAB)
            for m in M:
                if m not in MAIN[part]: fail(f'{part}的主要属性“{m}”')
                for xy in MAIN[part][m]: pt(xy)
            if n <= 0: continue
            if n not in COUNT_X: fail(f'{part}的条数 {n}')
            pt(SUB_TAB)
            for s in S:
                if s not in SUB: fail(f'追加属性“{s}”')
                pt(SUB[s])
            pt((COUNT_X[n], COUNT_Y))
        pt(SAVE); seq.append('w 3')
    pt(BACK)
    return ' '.join(seq)


if __name__ == '__main__':
    rows = load_rows()
    if len(sys.argv) == 1:
        write_plan(rows)
    elif sys.argv[1] == '--clicks' and len(sys.argv) == 3:
        hit = [r for r in rows if r[1] == sys.argv[2]]
        if not hit:
            print(f'找不到套装“{sys.argv[2]}”。可选（要写全名）：', file=sys.stderr)
            print('、'.join(r[1] for r in rows), file=sys.stderr)
            sys.exit(1)
        _, name, sa, gb, hd, sub = hit[0]
        print(clicks(name, *compute(sa, gb, hd, sub)))
    else:
        print(__doc__, file=sys.stderr); sys.exit(1)
