#!/bin/zsh
# 截原神窗口，并可先点击。坐标一律用“参考坐标”：窗口宽缩放到 1280 后的截图坐标。
#
#   gc.sh                          只截图
#   gc.sh X Y [等待秒数]            点一下，等待（默认 1.5 秒）后截图
#   gc.sh -m X1 Y1 X2 Y2 ...        连续点多个位置（每次间隔 GC_GAP 秒，默认 0.9），最后截一张图；
#                                   中间写 `w 秒数` 就多等这么久，如 -m 1145 783 w 3 1227 64
#   gc.sh -d X1 Y1 X2 Y2            按住左键从 (X1,Y1) 拖到 (X2,Y2)，截图（用来滚动列表；滚轮在游戏里无效）
#   gc.sh -s Y                      列表页摘要拼图：Y 是某个方案摘要里部位图标那一行的 y（方案一默认 355）。
#                                   截标题区，再依次点花羽沙杯头图标各截一块，竖着拼成 $GC_DIR/sum.png
#
# 点击节奏可用环境变量调：GC_MOVE_MS（移到位置后等，默认 300）、GC_HOLD_MS（按住，默认 200）、GC_GAP（-m 每下间隔秒，默认 0.9）。
# 截图输出到 $GC_DIR/g_s.png（宽 1280，坐标即参考坐标），原图 $GC_DIR/g.png；-s 另出 $GC_DIR/sum.png。
# 退出码：0 正常；2 找不到游戏窗口；3 不是窗口模式；4 缺系统权限；5 缺 Swift 编译器。
HERE=${0:A:h}
GC_DIR=${GC_DIR:-${TMPDIR:-/tmp}/genshin-gc}
REF_W=1280
TB=32   # 标题栏高度（点），不随窗口缩放
mkdir -p $GC_DIR

if ! command -v swiftc >/dev/null; then
  echo "缺少 Swift 编译器。请提醒用户在终端运行：xcode-select --install（安装 Xcode 命令行工具），装好后重试。"; exit 5
fi
for t in click wid ax drag tile; do
  if [ ! -x $GC_DIR/$t ] || [ $HERE/$t.swift -nt $GC_DIR/$t ]; then swiftc -O $HERE/$t.swift -o $GC_DIR/$t 2>&1 | tail -3; fi
  [ -x $GC_DIR/$t ] || { echo "编译 $t.swift 失败"; exit 5; }
done

if ! $GC_DIR/ax >/dev/null; then
  echo "宿主程序缺少系统权限：$($GC_DIR/ax | tr '\n' ' ')"
  echo "请提醒用户：系统设置 → 隐私与安全性 → 「辅助功能」和「屏幕与系统录音」，把运行本脚本的程序（终端 / iTerm / VS Code / Claude 等）加进去并打开，然后 ⌘Q 退出该程序再重新打开。"
  exit 4
fi

read WID ONS WX WY WW WH WPID FULL <<< "$($GC_DIR/wid | head -1)"
[ -z "$WID" ] && { echo "找不到原神窗口（进程名含 wine、标题为 原神 / Genshin Impact）。确认游戏已启动；进程名或标题不同时，用环境变量 GENSHIN_OWNER / GENSHIN_TITLE 指定。"; exit 2; }
WX=${WX%.*}; WY=${WY%.*}
if [ "$FULL" = 1 ] || [ "$ONS" != 1 -a "$ONS" != true ]; then
  [ "$FULL" = 1 ] && echo "游戏是全屏模式。" || echo "游戏窗口不在当前屏幕上（多半是全屏在别的桌面空间，或被最小化了）。"
  echo "请提醒用户：在游戏里 设置 → 图像 → 显示模式 改成「窗口」，并把游戏窗口放在当前桌面、不要最小化。改好之前不要继续操作。"
  exit 3
fi
RATIO=$(( (WH - TB) * 1000 / WW ))
(( RATIO < 590 || RATIO > 660 )) && echo "提示：游戏画面宽高比不是 16:10（当前 ${WW}x${WH}），界面布局可能和参考坐标不一致，务必按截图核对。"

# 参考坐标 -> 屏幕坐标
toscr() { echo $(( WX + $1 * WW / REF_W )) $(( WY + TB + ($2 - TB) * WW / REF_W )); }
# 截窗口，缩到 1280 宽存到 $1
shot() { screencapture -x -o -l $WID $GC_DIR/g.png && sips --resampleWidth $REF_W $GC_DIR/g.png --out $1 >/dev/null; }
front() { osascript -e "tell application \"System Events\" to set frontmost of (first process whose unix id is $WPID) to true" >/dev/null 2>&1; sleep 0.8; }

if [ "$1" = "-m" ]; then
  shift; front
  while [ $# -ge 2 ]; do
    if [ "$1" = w ]; then sleep $2; else $GC_DIR/click $(toscr $1 $2); sleep ${GC_GAP:-0.9}; fi
    shift 2
  done
  sleep 0.6
elif [ "$1" = "-d" ]; then
  front; $GC_DIR/drag $(toscr $2 $3) $(toscr $4 $5); sleep 1.2
elif [ "$1" = "-s" ]; then
  [[ "$2" == <-> ]] || { echo "用法：gc.sh -s Y（Y 是摘要里部位图标那一行的参考 y）"; exit 1; }
  Y=$2; B=$(( Y + 215 < 728 ? Y + 215 : 728 ))
  front; shot $GC_DIR/s0.png || exit 1
  args=($GC_DIR/s0.png 550 165 1230 $(( Y - 25 )))
  i=1
  for x in 630 760 890 1020 1150; do   # 花 羽 沙 杯 头
    $GC_DIR/click $(toscr $x $Y); sleep 0.8; shot $GC_DIR/s$i.png || exit 1
    args+=($GC_DIR/s$i.png 555 $(( Y + 20 )) 1225 $B); (( i++ ))
  done
  msg=$($GC_DIR/tile $GC_DIR/sum.png $args) || { echo "拼图失败：$msg"; exit 1; }
  echo "ok -> $GC_DIR/sum.png"; exit 0
elif [ -n "$1" ]; then
  front; $GC_DIR/click $(toscr $1 $2); sleep ${3:-1.5}
fi
shot $GC_DIR/g_s.png && echo "ok window=${WW}x${WH} at ${WX},${WY} -> $GC_DIR/g_s.png"
