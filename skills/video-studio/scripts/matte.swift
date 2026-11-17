// Person segmentation mattes for every image in a folder, via Apple Vision (no OpenCV / ML packages needed).
// swiftc -O matte.swift -o ~/.cache/vstudio/matte ; matte <in_dir> <out_dir> [accurate|balanced|fast]
// Writes <out_dir>/<same name>.png : 8-bit grayscale, white = person, scaled to the input image size.
import Foundation
import Vision
import AppKit
import CoreImage

let args = CommandLine.arguments
let inDir = args[1], outDir = args[2]
let q = args.count > 3 ? args[3] : "accurate"
let files = try FileManager.default.contentsOfDirectory(atPath: inDir)
    .filter { $0.hasSuffix(".jpg") || $0.hasSuffix(".png") }.sorted()
try FileManager.default.createDirectory(atPath: outDir, withIntermediateDirectories: true)
let ctx = CIContext()
let gray = CGColorSpaceCreateDeviceGray()
var n = 0
for f in files {
    guard let img = NSImage(contentsOfFile: inDir + "/" + f),
          let cg = img.cgImage(forProposedRect: nil, context: nil, hints: nil) else { continue }
    let req = VNGeneratePersonSegmentationRequest()
    req.qualityLevel = q == "fast" ? .fast : (q == "balanced" ? .balanced : .accurate)
    req.outputPixelFormat = kCVPixelFormatType_OneComponent8
    try? VNImageRequestHandler(cgImage: cg, options: [:]).perform([req])
    let name = (f as NSString).deletingPathExtension + ".png"
    let url = URL(fileURLWithPath: outDir + "/" + name)
    var ci: CIImage
    if let buf = req.results?.first?.pixelBuffer {
        ci = CIImage(cvPixelBuffer: buf)
        let sx = CGFloat(cg.width) / ci.extent.width, sy = CGFloat(cg.height) / ci.extent.height
        ci = ci.transformed(by: CGAffineTransform(scaleX: sx, y: sy))
    } else {
        ci = CIImage(color: .black).cropped(to: CGRect(x: 0, y: 0, width: cg.width, height: cg.height))
    }
    try ctx.writePNGRepresentation(of: ci, to: url, format: .L8, colorSpace: gray)
    n += 1
}
print("mattes: \(n)")
