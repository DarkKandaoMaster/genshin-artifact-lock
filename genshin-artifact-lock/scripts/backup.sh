#!/bin/zsh
# 把「方案编辑页」里某个已有方案的五个部位（主要属性、追加属性）各截一张图备份。
#   backup.sh <备份目录> <方案号 1|2|3>
# 前提：游戏停在该套装的方案编辑页（标题“锁定方案 / <套装名>”）。只点页签，不改任何勾选。
# 输出：<备份目录>/方案<N>_<花|羽|沙|杯|头>_<主|副>.png，共 10 张。
# 每张图存之前用像素校验“选中的方案/部位/主副页签”对不对，不对就重点（最多 3 次），仍不对退出码 6。
# 退出码：0 正常；1 用法错；6 页签切不过去（备份不完整，不要删除方案）；7 缺 Pillow；其它同 gc.sh。
HERE=${0:A:h}; OUT=$1; N=$2
[ -z "$OUT" -o -z "$N" ] && { echo "用法：backup.sh <备份目录> <方案号>"; exit 1; }
GC_DIR=${GC_DIR:-${TMPDIR:-/tmp}/genshin-gc}; export GC_DIR
mkdir -p "$OUT"
python3 -c "import PIL" 2>/dev/null || { echo "需要 Pillow：python3 -m pip install --user pillow"; exit 7; }
SY=(140 211 281)                       # 左侧 方案一/二/三 的 y
PARTS=(花 羽 沙 杯 头); PX=(366 560 752 944 1137)
# check <方案号> <部位序号 1-5> <主|副>：选中的页签更亮（约 227 对 50）
check() {
  python3 -I -c '
import sys
from PIL import Image
im=Image.open(sys.argv[1]).convert("RGB")
L=lambda x,y: sum(im.getpixel((x,y)))/3
n,p,m=int(sys.argv[2]),int(sys.argv[3]),sys.argv[4]
sy=[140,211,281]; px=[366,560,752,944,1137]
ok = all((L(80,sy[i])>150)==(i==n-1) for i in range(3)) \
 and all((L(px[i]-60,128)>150)==(i==p-1) for i in range(5)) \
 and ((L(400,170)>L(1100,170))==(m=="主"))
sys.exit(0 if ok else 1)' $GC_DIR/g_s.png $1 $2 $3
}
# shot <部位序号> <主|副>：依次点 方案N、部位页签、主/副页签，截图校验，不对就整套重点（最多 3 次）
shot() {
  local mx=513; [ $2 = 副 ] && mx=990
  for t in 1 2 3; do
    $HERE/gc.sh -m 148 ${SY[$N]} ${PX[$1]} 128 $mx 180 >/dev/null || exit $?
    if check $N $1 $2; then cp $GC_DIR/g_s.png "$OUT/方案${N}_${PARTS[$1]}_$2.png"; return 0; fi
    sleep 0.8
  done
  echo "切换失败：方案$N ${PARTS[$1]} $2（已重试 3 次）。备份不完整，不要删除这个方案。"; exit 6
}
for i in 1 2 3 4 5; do shot $i 主; shot $i 副; done
echo "ok 已备份 方案$N -> $OUT（10 张均已校验方案/部位/主副页签）"
