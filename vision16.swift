import Foundation
import Vision

// Run locally on the pinned entry crops. Keep all line candidates private.
for line in try String(contentsOfFile: "raw/platts15.tsv", encoding: .utf8).split(separator:"\n") {
    let id = String(line.split(separator:"\t")[0])
    let request = VNRecognizeTextRequest()
    request.recognitionLevel = .accurate
    request.usesLanguageCorrection = false
    let available = try request.supportedRecognitionLanguages()
    if id == "45" { print("languages\t" + available.joined(separator:",")) }
    request.recognitionLanguages = ["ur-PK", "ar-SA", "en-US"].filter { available.contains($0) }
    let url = URL(fileURLWithPath: "reports/m13/entry-\(id).png")
    try VNImageRequestHandler(url:url).perform([request])
    let lines = (request.results ?? []).compactMap { $0.topCandidates(1).first?.string }
    print(id + "\t" + lines.joined(separator:" "))
}
