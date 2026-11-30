// 在屏幕坐标（点）处模拟一次左键单击。用法：click X Y
// 移到位置后等 GC_MOVE_MS（默认 300）、按下保持 GC_HOLD_MS（默认 200）毫秒：游戏里 80ms 时列表项只高亮不选中。
import CoreGraphics
import Foundation
let x = Double(CommandLine.arguments[1])!, y = Double(CommandLine.arguments[2])!
let p = CGPoint(x: x, y: y)
let env = ProcessInfo.processInfo.environment
let moveMs = UInt32(env["GC_MOVE_MS"] ?? "") ?? 300, holdMs = UInt32(env["GC_HOLD_MS"] ?? "") ?? 200
let src = CGEventSource(stateID: .hidSystemState)
CGEvent(mouseEventSource: src, mouseType: .mouseMoved, mouseCursorPosition: p, mouseButton: .left)!.post(tap: .cghidEventTap)
usleep(moveMs * 1000)
CGEvent(mouseEventSource: src, mouseType: .leftMouseDown, mouseCursorPosition: p, mouseButton: .left)!.post(tap: .cghidEventTap)
usleep(holdMs * 1000)
CGEvent(mouseEventSource: src, mouseType: .leftMouseUp, mouseCursorPosition: p, mouseButton: .left)!.post(tap: .cghidEventTap)
