// Hand pose for every image in a folder, via Apple Vision (no OpenCV / ML packages needed).
// swiftc -O hands.swift -o ~/.cache/vstudio/hands ; hands <dir> > hands.json
// Output: {"000001.jpg": [ {"chirality": "left|right|?", "conf": c, "pts": {"wrist":[x,y,c], "indexTip":[x,y,c], ...}} ]}
// x, y normalised 0..1 with origin TOP-left (image coordinates).
import Foundation
import Vision
import AppKit

let dir = CommandLine.arguments[1]
let files = try FileManager.default.contentsOfDirectory(atPath: dir).filter { $0.hasSuffix(".jpg") }.sorted()
let names: [(String, VNHumanHandPoseObservation.JointName)] = [
    ("wrist", .wrist), ("thumbTip", .thumbTip), ("indexTip", .indexTip), ("indexPIP", .indexPIP), ("indexMCP", .indexMCP),
    ("middleTip", .middleTip), ("middleMCP", .middleMCP), ("ringTip", .ringTip), ("littleTip", .littleTip)]
var out: [String: [[String: Any]]] = [:]
for f in files {
    guard let img = NSImage(contentsOfFile: dir + "/" + f),
          let cg = img.cgImage(forProposedRect: nil, context: nil, hints: nil) else { continue }
    let req = VNDetectHumanHandPoseRequest()
    req.maximumHandCount = 2
    try? VNImageRequestHandler(cgImage: cg, options: [:]).perform([req])
    var hands: [[String: Any]] = []
    for obs in req.results ?? [] {
        var pts: [String: [Double]] = [:]
        for (key, jn) in names {
            if let p = try? obs.recognizedPoint(jn), p.confidence > 0.2 {
                pts[key] = [Double(p.location.x), Double(1 - p.location.y), Double(p.confidence)]
            }
        }
        var ch = "?"
        if #available(macOS 12.0, *) {
            ch = obs.chirality == .left ? "left" : (obs.chirality == .right ? "right" : "?")
        }
        hands.append(["chirality": ch, "conf": Double(obs.confidence), "pts": pts])
    }
    out[f] = hands
}
let data = try JSONSerialization.data(withJSONObject: out, options: [.sortedKeys])
FileHandle.standardOutput.write(data)
