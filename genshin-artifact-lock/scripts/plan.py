#!/usr/bin/env python3
"""从 references/sets.md 生成锁定方案清单：每个套装每个方案每个部位勾什么主要属性、追加属性、选几条。
用法：
  python3 scripts/plan.py                  改了 sets.md 或规则后重跑，生成 references/plan.md（默认：通用双暴开着）
  python3 scripts/plan.py --no-generic     通用双暴关着时用，生成 references/plan-no-generic.md
  python3 scripts/plan.py --wipe           打印删光旧方案的点击序列（方案三→二→一各点 垃圾桶→确认；空槽位没有垃圾桶，点了无反应）
  python3 scripts/plan.py [--no-generic] --clicks <套装全名>
      打印一行点击序列（参考坐标，含 `w 秒数` 等待），直接喂给 gc.sh -m：
      gc.sh -m $(python3 scripts/plan.py --clicks 昔时之歌)
      起点：方案编辑页，旧方案已删光（或本来为空），左侧停在任意槽位。
      内容：依次新建方案一、二、三 → 逐部位勾主要属性、追加属性和条数 → 保存；最后点返回。

规则（用户 2026-11-30 定）。记号：副 = sets.md「副」列；辅 = 「辅助副词条」列；全 = 副 ∪ 辅；暴/爆/双暴 = 暴击率 + 暴击伤害。
- 花、羽：辅 非空时配一条：主词条固定，追加属性 = 辅，条数 min(2, |辅|)。辅 为空不配。
  --no-generic 时再加一条：追加属性 暴击率 + 暴击伤害，2 条。
- 沙、杯、头：主词条按表取（杯的“元素”= 七种元素伤害，「元素」列有值时只取那一种；“物”= 物理）。追加属性一律 = 全。
  常见主词条（生命%、攻击%、防御%）：条数 k = min(2, |全 − {主词条}|)；稀有主词条（其余）：k = min(1, |全 − {主词条}|)。
  k = 0 表示不勾追加属性。同部位、同一档、k 相同的主词条合成一条规则。
  默认（通用双暴开着）：k = 2 且 全 − {主词条} ⊆ {暴击率, 暴击伤害} 的主词条已被通用双暴完全覆盖，不配。
- 精通杯：每个套装的杯再加一条：主词条 精通，追加属性 充能 + 暴击率 + 暴击伤害，1 条；杯的稀有规则里已有精通时不加。
- 装方案：每个部位的规则按 常见 → 稀有 → 精通杯 排，第 i 条放进方案 i；方案数 = 各部位规则数的最大值。
  同一部位追加属性和条数完全相同的规则合并成一条（锁定结果不变）；合并后仍超过 3 条就报错退出。
"""
import sys, pathlib
ROOT = pathlib.Path(__file__).resolve().parent.parent
ELEMS = ['火', '雷', '水', '草', '风', '岩', '冰']
ELEM = '火/雷/水/草/风/岩/冰 七种元素伤害'
ONE = {e: f'{e}元素伤害' for e in ELEMS}
AB = {'攻': '攻击%', '攻击': '攻击%', '生': '生命%', '生命': '生命%', '防': '防御%', '精': '精通', '精通': '精通',
      '充': '充能', '治': '治疗', '元素': ELEM, '物': '物理'}
CRIT = ('暴', '爆', '双爆', '双暴')
CRITS = {'暴击率', '暴击伤害'}
COMMON = ('生命%', '攻击%', '防御%')
ORDER = ['生命值', '攻击力', '生命%', '攻击%', '防御%', '精通', '充能', '暴击率', '暴击伤害', '治疗', '物理', ELEM,
         *ONE.values()]
CN = {1: '一', 2: '二', 3: '三'}

# 方案编辑页的参考坐标（见 SKILL.md“方案编辑页”）
TAB_Y = 128
TAB_X = {'花': 366, '羽': 560, '沙': 752, '杯': 944, '头': 1137}
MAIN_TAB, SUB_TAB = (513, 180), (990, 180)
_COMMON = {'生命%': [(510, 238)], '攻击%': [(990, 238)], '防御%': [(510, 292)], '精通': [(990, 292)]}
_ELEM_XY = [(990, 423), (510, 478), (990, 478), (510, 532), (990, 532), (510, 587), (990, 587)]  # 火雷水草风岩冰
MAIN = {
    '花': {'生命值': [(510, 238)]},
    '羽': {'攻击力': [(510, 238)]},
    '沙': {**_COMMON, '充能': [(510, 347)]},
    '杯': {**_COMMON, '物理': [(510, 423)], ELEM: _ELEM_XY, **{ONE[e]: [xy] for e, xy in zip(ELEMS, _ELEM_XY)}},
    '头': {**_COMMON, '暴击率': [(510, 347)], '暴击伤害': [(990, 347)], '治疗': [(510, 401)]},
}
SUB = {'生命%': (990, 271), '攻击%': (990, 326), '防御%': (990, 380), '暴击率': (510, 435), '暴击伤害': (990, 435),
       '精通': (510, 489), '充能': (990, 489)}
COUNT_Y = 585
COUNT_X = {1: 390, 2: 630, 3: 870, 4: 1110}
SLOT = {1: (148, 140), 2: (148, 211), 3: (148, 281)}
NEW = SAVE = (1145, 783)
TRASH, CONFIRM = (766, 783), (776, 571)
BACK = (1227, 64)
PARTS = ('花', '羽', '沙', '杯', '头')


def srt(xs):
    return sorted(set(xs), key=ORDER.index)


def parse(cell, elem=''):
    out = []
    for t in cell.strip().split('/'):
        t = t.strip()
        if not t:
            continue
        if t in CRIT:
            out += ['暴击率', '暴击伤害']
        elif t == '元素' and elem:
            out.append(ONE[elem])
        else:
            out.append(AB[t])
    return srt(out)


def load_rows():
    rows = []
    for line in (ROOT / 'references/sets.md').read_text().splitlines():
        c = [x.strip() for x in line.strip().strip('|').split('|')]
        if len(c) == 8 and c[0].endswith('套'):
            rows.append(c)
    return rows


def compute(row, generic=True):
    """返回 (信息, 方案列表)；方案是 [(部位, 主要属性列表, 追加属性列表, 条数)]，条数 0 = 不勾追加属性。"""
    short, name, sa, gb, hd, sub, aux, elem = row
    S, A = parse(sub), parse(aux)
    F = srt(S + A)
    rules = {p: [] for p in PARTS}
    for part, fixed in (('花', '生命值'), ('羽', '攻击力')):
        if A:
            rules[part].append(([fixed], A, min(2, len(A))))
        if not generic:
            rules[part].append(([fixed], ['暴击率', '暴击伤害'], 2))
    for part, cell in (('沙', sa), ('杯', gb), ('头', hd)):
        for tier, cap in ((COMMON, 2), (None, 1)):
            M = [m for m in parse(cell, elem) if (m in COMMON) == (tier is not None)]
            byk = {}
            for m in M:
                k = min(cap, len(set(F) - {m}))
                if generic and k == 2 and set(F) - {m} <= CRITS:
                    continue  # 被通用双暴完全覆盖
                byk.setdefault(k, []).append(m)
            for k in sorted(byk, reverse=True):
                rules[part].append((byk[k], F, k))
        if part == '杯' and '精通' not in parse(cell, elem):
            rules[part].append((['精通'], ['充能', '暴击率', '暴击伤害'], 1))
    merged = []
    for p in PARTS:  # 追加属性和条数完全相同的规则合并成一条（锁定结果不变，少用方案、少点几下）
        m = {}
        for M, subs, k in rules[p]:
            m.setdefault((tuple(subs), k), []).extend(M)
        if len(m) < len(rules[p]):
            merged.append(p)
        rules[p] = [(srt(M), list(subs), k) for (subs, k), M in m.items()]
    over = [p for p in PARTS if len(rules[p]) > 3]
    if over:
        sys.exit(f'{name}：{"、".join(over)} 的规则超过 3 条（' +
                 '；'.join(f'{p} {len(rules[p])} 条' for p in over) + '），游戏每个套装最多 3 个方案')
    n = max(len(r) for r in rules.values())
    schemes = [[(p, *rules[p][i]) for p in PARTS if i < len(rules[p])] for i in range(n)]
    return dict(short=short, name=name, S=S, A=A, F=F, elem=elem, merged=merged), schemes


def cnt(n):
    return f'{n} 条' if n > 0 else '只按主词条锁'


def write_plan(rows, generic):
    fn = 'plan.md' if generic else 'plan-no-generic.md'
    res = [compute(r, generic) for r in rows]
    if generic:
        hd = ['# 套装锁定配置清单（默认版：通用双暴开着）', '',
              '由 scripts/plan.py 从 sets.md 生成，不要手改。默认假设「通用锁定方案」里“任意部位：追加属性同时含暴击率和暴击伤害就锁”的开关开着；'
              '开关关着时用 `python3 scripts/plan.py --no-generic` 生成的 plan-no-generic.md。']
    else:
        hd = ['# 套装锁定配置清单（--no-generic 版：通用双暴关着）', '',
              '由 `scripts/plan.py --no-generic` 从 sets.md 生成，不要手改。用于「通用锁定方案」里“任意部位双暴”开关关着的情况；开着时用 plan.md。']
    hd += ['', '## 规则摘要', '',
           '记号：副 = 套装表「副」列，辅 = 「辅助副词条」列，全 = 副 ∪ 辅。', '',
           '- 花、羽：辅 不为空时配一条，追加属性 = 辅，min(2, 辅的项数) 条；辅 为空不配。' +
           ('' if generic else '另加一条：追加属性 暴击率 + 暴击伤害，2 条。'),
           '- 沙、杯、头：追加属性 = 全。生命% / 攻击% / 防御% 主词条要 min(2, 全里除去主词条后的项数) 条；'
           '其余主词条（精通、充能、元素伤害、物理、暴击、治疗）要 min(1, …) 条。0 条 = 不勾追加属性，只按主词条锁。' +
           ('要 2 条且除去主词条后只剩双暴的，已被通用双暴覆盖，不配。' if generic else ''),
           '- 杯另加“精通杯”：主词条 精通，追加属性 充能 + 暴击率 + 暴击伤害，1 条（杯本来就勾精通的套装不加）。',
           '- 每个部位按 常见主词条 → 稀有主词条 → 精通杯 依次放进方案一、二、三；同部位追加属性和条数完全相同的合成一条。某部位在某方案里没有内容就留空（已实测可以保存）。', '']
    groups = {}
    for info, sch in res:
        groups.setdefault(len(sch), []).append(info['name'])
    hd += ['## 方案数汇总', '']
    hd += [f'- {k} 个方案（{len(v)} 个套装）：{"、".join(v)}' for k, v in sorted(groups.items())]
    out = hd + ['']
    for info, sch in res:
        meta = f'副：{"、".join(info["S"]) or "无"}；辅助副词条：{"、".join(info["A"]) or "无"}'
        if info['elem']:
            meta += f'；元素：{info["elem"]}'
        out += [f'## {info["name"]}（{info["short"]}，{len(sch)} 个方案）', '', meta, '',
                '| 方案 | 部位 | 主要属性 | 追加属性 | 条数 |', '|---|---|---|---|---|']
        for i, scheme in enumerate(sch, 1):
            for p, M, subs, k in scheme:
                out.append(f'| {CN[i]} | {p} | {"、".join(M)} | {"、".join(subs) if k else "不勾"} | {cnt(k)} |')
        out.append('')
    (ROOT / 'references' / fn).write_text('\n'.join(out))
    print(f'ok {len(rows)} 个套装 -> references/{fn}；方案数分布：' +
          '，'.join(f'{k} 个方案 {len(v)} 套' for k, v in sorted(groups.items())))


def clicks(name, schemes):
    seq = []
    pt = lambda xy: seq.append(f'{xy[0]} {xy[1]}')
    def fail(msg):
        sys.exit(f'{name}：{msg}，坐标表里没有，不生成点击序列')
    for i, scheme in enumerate(schemes, 1):
        pt(SLOT[i]); pt(NEW); seq.append('w 1')
        for part, M, subs, n in scheme:
            pt((TAB_X[part], TAB_Y)); seq.append('w 0.5'); pt(MAIN_TAB)
            for m in M:
                if m not in MAIN[part]: fail(f'{part}的主要属性“{m}”')
                for xy in MAIN[part][m]: pt(xy)
            if n <= 0: continue
            if n not in COUNT_X: fail(f'{part}的条数 {n}')
            pt(SUB_TAB)
            for s in subs:
                if s not in SUB: fail(f'追加属性“{s}”')
                pt(SUB[s])
            pt((COUNT_X[n], COUNT_Y))
        pt(SAVE); seq.append('w 3')
    pt(BACK)
    return ' '.join(seq)


if __name__ == '__main__':
    args = sys.argv[1:]
    generic = '--no-generic' not in args
    args = [a for a in args if a != '--no-generic']
    rows = load_rows()
    if not args:
        write_plan(rows, generic)
    elif args == ['--wipe']:
        print(' '.join(f'{SLOT[i][0]} {SLOT[i][1]} {TRASH[0]} {TRASH[1]} w 1 {CONFIRM[0]} {CONFIRM[1]} w 1' for i in (3, 2, 1)))
    elif args[0] == '--clicks' and len(args) == 2:
        hit = [r for r in rows if r[1] == args[1]]
        if not hit:
            print(f'找不到套装“{args[1]}”。可选（要写全名）：', file=sys.stderr)
            print('、'.join(r[1] for r in rows), file=sys.stderr)
            sys.exit(1)
        print(clicks(args[1], compute(hit[0], generic)[1]))
    else:
        print(__doc__, file=sys.stderr); sys.exit(1)
