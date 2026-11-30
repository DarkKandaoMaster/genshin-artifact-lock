// 从几张图里各裁一块，竖着拼成一张 PNG，块之间留 6px 深灰分隔条。
// 用法：tile 输出.png 图1.png x0 y0 x1 y1 [图2.png x0 y0 x1 y1 ...]
// 坐标是输入图的像素坐标（左上角为原点），裁 (x0,y0) 到 (x1,y1)；超出图片的部分自动截掉。
import CoreGraphics
import Foundation
import ImageIO
import UniformTypeIdentifiers

let a = Array(CommandLine.arguments.dropFirst())
guard a.count >= 6, (a.count - 1) % 5 == 0 else {
  print("用法：tile 输出.png 图1.png x0 y0 x1 y1 [图2.png x0 y0 x1 y1 ...]"); exit(1)
}
let gap = 6
var blocks: [CGImage] = []
for i in stride(from: 1, to: a.count, by: 5) {
  let path = a[i]
  let n = a[(i + 1)...(i + 4)].compactMap { Int($0) }
  guard n.count == 4 else {
    print("坐标不是整数：\(a[(i + 1)...(i + 4)].joined(separator: " "))"); exit(1)
  }
  guard let src = CGImageSourceCreateWithURL(URL(fileURLWithPath: path) as CFURL, nil),
        let img = CGImageSourceCreateImageAtIndex(src, 0, nil) else { print("读不了图片：\(path)"); exit(1) }
  let r = CGRect(x: n[0], y: n[1], width: n[2] - n[0], height: n[3] - n[1])
    .intersection(CGRect(x: 0, y: 0, width: img.width, height: img.height))
  guard !r.isNull, r.width >= 1, r.height >= 1, let c = img.cropping(to: r) else {
    print("裁剪范围为空：\(path) \(n.map(String.init).joined(separator: " "))（图片 \(img.width)x\(img.height)）"); exit(1)
  }
  blocks.append(c)
}
let W = blocks.map { $0.width }.max()!
let H = blocks.map { $0.height }.reduce(0, +) + gap * (blocks.count - 1)
guard let ctx = CGContext(data: nil, width: W, height: H, bitsPerComponent: 8, bytesPerRow: 0,
                          space: CGColorSpaceCreateDeviceRGB(),
                          bitmapInfo: CGImageAlphaInfo.premultipliedLast.rawValue) else { print("建画布失败"); exit(1) }
ctx.setFillColor(CGColor(red: 0.25, green: 0.25, blue: 0.25, alpha: 1))
ctx.fill(CGRect(x: 0, y: 0, width: W, height: H))
var top = 0   // 从上往下排；CGContext 原点在左下角
for b in blocks {
  ctx.draw(b, in: CGRect(x: 0, y: H - top - b.height, width: b.width, height: b.height))
  top += b.height + gap
}
let out = URL(fileURLWithPath: a[0])
guard let dst = CGImageDestinationCreateWithURL(out as CFURL, UTType.png.identifier as CFString, 1, nil) else {
  print("写不了：\(a[0])"); exit(1)
}
CGImageDestinationAddImage(dst, ctx.makeImage()!, nil)
guard CGImageDestinationFinalize(dst) else { print("写入失败：\(a[0])"); exit(1) }
print("\(W)x\(H)")
