#!/bin/zsh
# 把「方案编辑页」里某个已有方案的五个部位（主要属性、追加属性）各截一张图备份。
#   backup.sh <备份目录> <方案号 1|2|3>
# 前提：游戏停在该套装的方案编辑页（标题“锁定方案 / <套装名>”）。只点页签，不改任何勾选。
# 输出：<备份目录>/方案<N>_<花|羽|沙|杯|头>_<主|副>.png，共 10 张。
HERE=${0:A:h}; OUT=$1; N=$2
[ -z "$OUT" -o -z "$N" ] && { echo "用法：backup.sh <备份目录> <方案号>"; exit 1; }
GC_DIR=${GC_DIR:-${TMPDIR:-/tmp}/genshin-gc}; export GC_DIR
mkdir -p "$OUT"
SY=(140 211 281)                       # 左侧 方案一/二/三 的 y
$HERE/gc.sh 148 ${SY[$N]} 1.2 >/dev/null || exit $?
PARTS=(花 羽 沙 杯 头); PX=(366 560 752 944 1137)
for i in 1 2 3 4 5; do
  $HERE/gc.sh ${PX[$i]} 128 1.0 >/dev/null || exit $?
  $HERE/gc.sh 513 180 1.0 >/dev/null || exit $?; cp $GC_DIR/g_s.png "$OUT/方案${N}_${PARTS[$i]}_主.png"
  $HERE/gc.sh 990 180 1.0 >/dev/null || exit $?; cp $GC_DIR/g_s.png "$OUT/方案${N}_${PARTS[$i]}_副.png"
done
echo "ok 已备份 方案$N -> $OUT"
