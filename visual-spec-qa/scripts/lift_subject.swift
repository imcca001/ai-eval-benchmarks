import Foundation
import Vision
import CoreImage
import AppKit

guard CommandLine.arguments.count >= 3 else {
    fputs("Usage: lift_subject <input_path> <output_png_path>\n", stderr)
    exit(1)
}

let inPath = CommandLine.arguments[1]
let outPath = CommandLine.arguments[2]
let inURL = URL(fileURLWithPath: inPath)

guard let ciImage = CIImage(contentsOf: inURL) else {
    fputs("Failed to load image: \(inPath)\n", stderr)
    exit(1)
}

let request = VNGenerateForegroundInstanceMaskRequest()
let handler = VNImageRequestHandler(ciImage: ciImage, options: [:])
do {
    try handler.perform([request])
    guard let result = request.results?.first else {
        fputs("No foreground subject found in \(inPath)\n", stderr)
        exit(1)
    }
    let maskBuffer = try result.generateScaledMaskForImage(forInstances: result.allInstances, from: handler)
    let maskCI = CIImage(cvPixelBuffer: maskBuffer)
    let blend = CIFilter(name: "CIBlendWithMask")!
    blend.setValue(ciImage, forKey: kCIInputImageKey)
    blend.setValue(CIImage.empty(), forKey: kCIInputBackgroundImageKey)
    blend.setValue(maskCI, forKey: kCIInputMaskImageKey)
    guard let outputCI = blend.outputImage else {
        fputs("Blend failed\n", stderr)
        exit(1)
    }
    let ctx = CIContext(options: nil)
    let colorSpace = CGColorSpace(name: CGColorSpace.sRGB)!
    guard let cgImg = ctx.createCGImage(outputCI, from: ciImage.extent, format: .RGBA8, colorSpace: colorSpace) else {
        fputs("CGImage render failed\n", stderr)
        exit(1)
    }
    let rep = NSBitmapImageRep(cgImage: cgImg)
    guard let pngData = rep.representation(using: .png, properties: [:]) else {
        fputs("PNG encode failed\n", stderr)
        exit(1)
    }
    try pngData.write(to: URL(fileURLWithPath: outPath))
    print("OK \(outPath) \(cgImg.width)x\(cgImg.height)")
} catch {
    fputs("Error: \(error)\n", stderr)
    exit(1)
}
