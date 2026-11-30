// 按住左键从 (X1,Y1) 拖到 (X2,Y2)（屏幕坐标，点）。用法：drag X1 Y1 X2 Y2
import CoreGraphics
import Foundation
let a = CommandLine.arguments.dropFirst().map { Double($0)! }
let p1 = CGPoint(x: a[0], y: a[1]), p2 = CGPoint(x: a[2], y: a[3])
let src = CGEventSource(stateID: .hidSystemState)
CGEvent(mouseEventSource: src, mouseType: .mouseMoved, mouseCursorPosition: p1, mouseButton: .left)!.post(tap: .cghidEventTap)
usleep(300000)
CGEvent(mouseEventSource: src, mouseType: .leftMouseDown, mouseCursorPosition: p1, mouseButton: .left)!.post(tap: .cghidEventTap)
usleep(200000)
let steps = 30
for i in 1...steps {
  let t = Double(i) / Double(steps)
  let p = CGPoint(x: p1.x + (p2.x - p1.x) * t, y: p1.y + (p2.y - p1.y) * t)
  CGEvent(mouseEventSource: src, mouseType: .leftMouseDragged, mouseCursorPosition: p, mouseButton: .left)!.post(tap: .cghidEventTap)
  usleep(20000)
}
usleep(300000)
CGEvent(mouseEventSource: src, mouseType: .leftMouseUp, mouseCursorPosition: p2, mouseButton: .left)!.post(tap: .cghidEventTap)
