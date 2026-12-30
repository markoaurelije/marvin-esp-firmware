// Turns a font file into src/Fonts.h: 4 bits per pixel, so letters have smooth edges.
// macOS: swift tools/makefont.swift <folder with Barlow-Medium.ttf and Barlow-SemiBold.ttf> > src/Fonts.h
// The fonts are from https://github.com/google/fonts/tree/main/ofl/barlow (licence: Barlow-OFL.txt).
import Foundation
import CoreText
import CoreGraphics

let dir = CommandLine.arguments[1]
let ascii = (32...126).map { Character(UnicodeScalar($0)!) }
let all = ascii + Array("°±µΩ–")
let digits = Array("0123456789–")
let jobs: [(String, String, Double, [Character])] = [
    ("fontCount", "Barlow-SemiBold", 96, digits), ("fontTitle", "Barlow-SemiBold", 50, all), ("fontText", "Barlow-Medium", 25, all),
    ("fontSmallTitle", "Barlow-SemiBold", 19, all), ("fontSmallCount", "Barlow-SemiBold", 25, digits), ("fontSmallText", "Barlow-Medium", 13, all)]

print("// Made by tools/makefont.swift, do not edit. Font: Barlow, SIL Open Font License 1.1, see tools/Barlow-OFL.txt")
print("#pragma once\n#include \"Font.h\"\n")
for (name, file, size, chars) in jobs {
    let url = URL(fileURLWithPath: dir + "/" + file + ".ttf") as CFURL
    let desc = (CTFontManagerCreateFontDescriptorsFromURL(url) as! [CTFontDescriptor])[0]
    let font = CTFontCreateWithFontDescriptor(desc, size, nil)
    var bytes: [UInt8] = [], rows: [String] = []
    for ch in chars.sorted(by: { $0.unicodeScalars.first!.value < $1.unicodeScalars.first!.value }) {
        var u = Array(String(ch).utf16), g = [CGGlyph](repeating: 0, count: u.count)
        guard CTFontGetGlyphsForCharacters(font, &u, &g, u.count) else { fatalError("no glyph for \(ch)") }
        var adv = CGSize.zero, box = CGRect.zero
        CTFontGetAdvancesForGlyphs(font, .horizontal, g, &adv, 1)
        box = CTFontGetBoundingRectsForGlyphs(font, .horizontal, g, nil, 1)
        let x0 = Int(floor(box.minX)), y0 = Int(floor(box.minY)), w = box.isEmpty ? 0 : Int(ceil(box.maxX)) - x0, h = box.isEmpty ? 0 : Int(ceil(box.maxY)) - y0
        rows.append("{\(ch.unicodeScalars.first!.value),\(bytes.count),\(w),\(h),\(x0),\(-(y0 + h)),\(Int(adv.width.rounded()))}")
        if w == 0 { continue }
        var px = [UInt8](repeating: 0, count: w * h)
        px.withUnsafeMutableBytes { p in
            let c = CGContext(data: p.baseAddress, width: w, height: h, bitsPerComponent: 8, bytesPerRow: w, space: CGColorSpaceCreateDeviceGray(), bitmapInfo: 0)!
            c.setFillColor(gray: 1, alpha: 1)
            var at = CGPoint(x: -x0, y: -y0)
            CTFontDrawGlyphs(font, g, &at, 1, c)
        }
        var nib: [UInt8] = px.map { UInt8((Int($0) * 15 + 127) / 255) }
        if nib.count % 2 == 1 { nib.append(0) }
        for i in stride(from: 0, to: nib.count, by: 2) { bytes.append(nib[i] << 4 | nib[i + 1]) }
    }
    print("static const uint8_t \(name)Bits[] = {\(bytes.map(String.init).joined(separator: ","))};")
    print("static const Glyph \(name)Glyphs[] = {\(rows.joined(separator: ","))};")
    print("static const Font \(name) = {\(name)Bits, \(name)Glyphs, \(chars.count), \(Int(CTFontGetCapHeight(font).rounded()))};\n")
}
