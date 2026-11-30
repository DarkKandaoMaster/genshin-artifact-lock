// 找原神窗口，输出一行：窗口号 是否在屏 X Y 宽 高 进程号 是否全屏(1/0)（单位：点）
// 默认匹配：进程名含 "wine"（不分大小写），窗口标题为「原神」或「Genshin Impact」。
// 可用环境变量覆盖：GENSHIN_OWNER（进程名，精确匹配）、GENSHIN_TITLE（窗口标题，精确匹配）。
import CoreGraphics
import Foundation
let env = ProcessInfo.processInfo.environment
let ownerOverride = env["GENSHIN_OWNER"]
let titles = env["GENSHIN_TITLE"].map { [$0] } ?? ["原神", "Genshin Impact"]
let list = CGWindowListCopyWindowInfo([.optionAll], kCGNullWindowID) as! [[String: Any]]
let d = CGDisplayBounds(CGMainDisplayID())
for w in list {
  let owner = w[kCGWindowOwnerName as String] as? String ?? ""
  let title = w[kCGWindowName as String] as? String ?? ""
  let ownerOK = ownerOverride.map { owner == $0 } ?? owner.lowercased().contains("wine")
  guard ownerOK, titles.contains(title) else { continue }
  let b = w[kCGWindowBounds as String] as! [String: Any]
  let wd = b["Width"] as! Double, ht = b["Height"] as! Double
  let full = wd >= Double(d.width) && ht >= Double(d.height) ? 1 : 0
  print(w[kCGWindowNumber as String]!, w[kCGWindowIsOnscreen as String] ?? false, b["X"]!, b["Y"]!, Int(wd), Int(ht), w[kCGWindowOwnerPID as String]!, full)
}
