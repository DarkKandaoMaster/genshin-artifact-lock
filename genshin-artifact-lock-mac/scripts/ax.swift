// 检查宿主程序（运行脚本的终端 / VS Code 等）的两项系统权限。
// 输出两行：accessibility true/false、screen true/false；任一为 false 时退出码 1。
import ApplicationServices
import CoreGraphics
import Foundation
let ax = AXIsProcessTrusted() && CGPreflightPostEventAccess()
let sc = CGPreflightScreenCaptureAccess()
print("accessibility", ax)
print("screen", sc)
exit(ax && sc ? 0 : 1)
