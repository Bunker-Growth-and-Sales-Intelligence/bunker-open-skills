// Acha nomes de pessoas reais nos prints com o OCR do macOS (Vision) e imprime a caixa, para borrar.
//   swiftc -O achar_nomes.swift -o achar_nomes && ./achar_nomes "nome completo|sobrenome" *.png > nomes.tsv
// Saída: arquivo<TAB>x<TAB>y<TAB>largura<TAB>altura<TAB>linha lida, em px do print. Confira no olho: nome partido em duas
// linhas escapa do OCR.
import Foundation
import Vision
import AppKit
let args = CommandLine.arguments
let nomes = args[1].split(separator: "|").map { $0.lowercased() }
for path in args.dropFirst(2) {
  guard let img = NSImage(contentsOfFile: path), let cg = img.cgImage(forProposedRect: nil, context: nil, hints: nil) else { continue }
  let W = CGFloat(cg.width), H = CGFloat(cg.height)
  let req = VNRecognizeTextRequest()
  req.recognitionLevel = .accurate
  req.usesLanguageCorrection = false
  try? VNImageRequestHandler(cgImage: cg).perform([req])
  for obs in (req.results ?? []) {
    guard let cand = obs.topCandidates(1).first else { continue }
    let s = cand.string
    for n in nomes {
      guard let r = s.lowercased().range(of: n) else { continue }
      let rr = Range(uncheckedBounds: (lower: s.index(s.startIndex, offsetBy: s.lowercased().distance(from: s.lowercased().startIndex, to: r.lowerBound)), upper: s.index(s.startIndex, offsetBy: s.lowercased().distance(from: s.lowercased().startIndex, to: r.upperBound))))
      if let box = try? cand.boundingBox(for: rr) {
        let b = box.boundingBox
        print("\((path as NSString).lastPathComponent)\t\(Int(b.minX*W) - 6)\t\(Int((1-b.maxY)*H) - 6)\t\(Int(b.width*W) + 12)\t\(Int(b.height*H) + 12)\t\(s)")
      }
    }
  }
}
