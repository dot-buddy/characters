import ScreenSaver
import QuartzCore

// The buddies wallpaper, awake: it opens on the same picture (tools/wallpaper.py draws it; change the grid in both), then
// buddies light up one by one, and now and then one strolls between the rows while its neighbours wave.
private struct Sheet { let lit: [CGImage], dim: [CGImage], fps: Double }
private struct Buddy { let w: Int, h: Int, sheets: [String: Sheet] }
private final class Cell {
    let buddy: Buddy, x: Double, y: Double, phase: Double, lit = CALayer(), dim = CALayer()
    var glow = 0.0, until = 0.0, mood = "idle"
    init(_ b: Buddy, _ x: Double, _ y: Double, _ p: Double) { buddy = b; self.x = x; self.y = y; phase = p }
}

@objc(DotBuddySaverView)
public final class DotBuddySaverView: ScreenSaverView {
    private var buddies: [String: Buddy] = [:], cast: [String] = [], cells: [Cell] = []
    private var stage: CALayer?, built = CGSize.zero, t = 0.0, nextWake = 7.0
    private var dot = 4.375, cols = 0.0, rowTops: [Double] = []
    private let walker = CALayer()
    private var who: Buddy?, walkX = 0.0, walkY = 0.0, dir = 1.0, nextWalk = 5.0

    public override init?(frame: NSRect, isPreview: Bool) { super.init(frame: frame, isPreview: isPreview); setUp() }
    public required init?(coder: NSCoder) { super.init(coder: coder); setUp() }
    private func setUp() {
        animationTimeInterval = 1 / 20; wantsLayer = true
        DistributedNotificationCenter.default().addObserver(self, selector: #selector(ended), name: .init("com.apple.screensaver.willstop"), object: nil)
    }
    deinit { DistributedNotificationCenter.default().removeObserver(self) }
    @objc private func ended() { if !isPreview { stopAnimation() } }   // the host process can outlive the saver
    public override var hasConfigureSheet: Bool { false }
    public override func startAnimation() { super.startAnimation(); build() }
    public override func stopAnimation() { super.stopAnimation(); stage?.removeFromSuperlayer(); stage = nil; cells = []; who = nil; built = .zero }

    private static let cast = ["pip", "mandu", "nuttle", "acorn", "sprout", "cloud", "ghost", "candle", "onigiri", "pebble", "teacup", "snowman", "tangerine"]
    private static let motions = ["idle", "blink", "walk", "wave", "cheer", "happy", "hum", "yawn"]

    /// Packs bring chara.json; the built-ins are described in the platform theme's manifest.json.
    private func load() {
        guard buddies.isEmpty, let res = Bundle(for: DotBuddySaverView.self).resourceURL else { return }
        func json(_ u: URL) -> [String: Any]? { (try? Data(contentsOf: u)).flatMap { try? JSONSerialization.jsonObject(with: $0) as? [String: Any] } }
        let builtIn = json(res.appendingPathComponent("manifest.json"))?["characters"] as? [[String: Any]] ?? []
        for name in Self.cast {
            let dir = res.appendingPathComponent(name), pack = json(dir.appendingPathComponent("chara.json"))
            let info = pack ?? builtIn.first { $0["id"] as? String == name } ?? [:]
            let size = info["frame"] as? [Int] ?? [26, 26], rates = info["fps"] as? [String: Any] ?? [:], strips = info["motions"] as? [String: [String: Any]] ?? [:]
            var sheets: [String: Sheet] = [:]
            for m in Self.motions {
                guard let src = CGImageSourceCreateWithURL(dir.appendingPathComponent("\(m).png") as CFURL, nil), let im = CGImageSourceCreateImageAtIndex(src, 0, nil) else { continue }
                let fps = (rates[m] ?? strips[m]?["fps"] ?? rates["default"]) as? NSNumber
                let lit = frames(im, size[0], size[1], faint: false), dim = frames(im, size[0], size[1], faint: true)
                if !lit.isEmpty, lit.count == dim.count { sheets[m] = Sheet(lit: lit, dim: dim, fps: fps?.doubleValue ?? 3) }
            }
            if sheets["idle"] != nil { buddies[name] = Buddy(w: size[0], h: size[1], sheets: sheets) }
        }
        cast = Self.cast.filter { buddies[$0] != nil }
    }
    /// Cuts a strip into frames, in the wallpaper's colours: as drawn, or as its faint print (lighter dots show more).
    private func frames(_ im: CGImage, _ w: Int, _ h: Int, faint: Bool) -> [CGImage] {
        let W = im.width, H = im.height
        guard H >= h, let c = CGContext(data: nil, width: W, height: H, bitsPerComponent: 8, bytesPerRow: W * 4, space: CGColorSpace(name: CGColorSpace.sRGB)!, bitmapInfo: CGImageAlphaInfo.premultipliedLast.rawValue) else { return [] }
        c.draw(im, in: CGRect(x: 0, y: 0, width: W, height: H))
        guard let d = c.data?.bindMemory(to: UInt8.self, capacity: W * H * 4) else { return [] }
        let soft = [28.0, 28, 48], ink = [195.0, 185, 234]
        for i in stride(from: 0, to: W * H * 4, by: 4) {
            let on = d[i + 3] > 127, p = (0..<3).map { Double(d[i + $0]) }
            let a = !on ? 0 : faint ? 0.03 + 0.13 * (0.3 * p[0] + 0.59 * p[1] + 0.11 * p[2]) / 255 : 1
            for k in 0..<3 { d[i + k] = UInt8(((soft[k] + ((faint ? ink[k] : p[k]) - soft[k]) * 0.92) * a).rounded()) }
            d[i + 3] = UInt8((a * 255).rounded())
        }
        guard let out = c.makeImage() else { return [] }
        return (0..<(W / w)).compactMap { out.cropping(to: CGRect(x: $0 * w, y: 0, width: w, height: h)) }
    }

    private func build() {
        load(); let size = bounds.size
        guard size.width > 1, size.height > 1, !buddies.isEmpty, let root = layer else { return }
        stage?.removeFromSuperlayer(); cells = []; rowTops = []; who = nil; built = size; t = 0; nextWake = 7; nextWalk = 5
        let s = CALayer(); s.frame = CGRect(origin: .zero, size: size); s.masksToBounds = true; root.addSublayer(s); stage = s
        // The wallpaper's grid, in its pixels, scaled to this screen
        let ratio = size.width / size.height
        let (pw, n, home): (Int, Int, (Int, Int, String)) = ratio < 1 ? (2160, 5, (11, 4, "nuttle")) : ratio > 1.7 ? (3840, 5, (6, 10, "pip")) : (3024, 7, (3, 1, "tangerine"))
        let k = size.width / Double(pw), ph = Int((size.height / k).rounded()), sx = 54 * n, sy = 46 * n
        dot = Double(n) * k; cols = size.width / dot
        let g = CAGradientLayer(); g.frame = s.bounds; g.startPoint = CGPoint(x: 0.5, y: 1); g.endPoint = CGPoint(x: 0.5, y: 0)
        let stops: [(Double, [Double])] = [(0, [23, 27, 51]), (0.45, [38, 37, 70]), (0.8, [58, 47, 85]), (1, [74, 56, 96])], base = [28.0, 28, 48]
        g.colors = (0...32).map { i -> CGColor in
            let v = Double(i) / 32, u = v * v * (3 - 2 * v) * 0.35 + v * 0.65, j = min(stops.lastIndex { $0.0 <= u } ?? 0, stops.count - 2), f = (u - stops[j].0) / (stops[j + 1].0 - stops[j].0)
            let c = (0..<3).map { (m: Int) -> Double in let p = stops[j].1[m], q = stops[j + 1].1[m]; return (base[m] + (p + (q - p) * f - base[m]) * 0.92) / 255 }
            return CGColor(srgbRed: c[0], green: c[1], blue: c[2], alpha: 1)
        }
        s.addSublayer(g)
        let rows = max((ph - 10 * n) / sy, 1), oy = (ph - rows * sy) / 2 + 10 * n, ox = (pw % sx) / 2
        for r in 0..<rows {
            rowTops.append(Double(oy + r * sy) / Double(n))
            for q in -1..<(pw / sx + 2) {
                let first = r == home.0 && q == home.1, name = first ? home.2 : Self.cast[(q * 5 + r * 7 + Self.cast.count * 5) % Self.cast.count]
                guard let b = buddies[name] else { continue }
                let x = ox + q * sx + (r % 2 == 1 ? sx / 2 / n * n : 0) + 27 * n - b.w * n / 2, y = oy + r * sy + (26 - b.h) * n
                if x + b.w * n <= 0 || x >= pw { continue }
                let c = Cell(b, Double(x) / Double(n), Double(y) / Double(n), Double.random(in: 0..<20))
                for l in [c.dim, c.lit] { place(l, c.x, c.y, b); s.addSublayer(l) }
                if first { c.glow = 1; c.until = 6 }
                cells.append(c)
            }
        }
        walker.isHidden = true; s.addSublayer(walker); step(0)
    }
    private func place(_ l: CALayer, _ x: Double, _ y: Double, _ b: Buddy) {
        l.magnificationFilter = .nearest; l.minificationFilter = isPreview ? .linear : .nearest
        l.bounds = CGRect(x: 0, y: 0, width: Double(b.w) * dot, height: Double(b.h) * dot)
        l.position = CGPoint(x: (x + Double(b.w) / 2) * dot, y: bounds.height - (y + Double(b.h) / 2) * dot)
    }
    private func frame(_ b: Buddy, _ mood: String, _ clock: Double, lit: Bool) -> CGImage? {
        guard let s = b.sheets[mood] ?? b.sheets["idle"] else { return nil }
        let i = Int(clock * s.fps) % s.lit.count; return lit ? s.lit[i] : s.dim[i]
    }

    public override func animateOneFrame() {
        if stage == nil || built != bounds.size { build() }
        step(animationTimeInterval)
    }
    private func step(_ dt: Double) {
        guard stage != nil else { return }
        t += dt; CATransaction.begin(); CATransaction.setDisableActions(true); defer { CATransaction.commit() }
        if t >= nextWake, let c = cells.filter({ $0.glow < 0.05 }).randomElement() {
            c.until = t + .random(in: 5...9); c.mood = ["wave", "cheer", "happy", "hum", "yawn"].filter { c.buddy.sheets[$0] != nil }.randomElement() ?? "idle"; nextWake = t + .random(in: 3...7)
        }
        if who == nil, t >= nextWalk, rowTops.count > 1, let b = buddies[cast.randomElement() ?? "pip"] {
            who = b; dir = Bool.random() ? 1 : -1; walkX = dir > 0 ? -Double(b.w) : cols
            walkY = rowTops[.random(in: (rowTops.count / 3)..<(rowTops.count - 1))] + 36 - Double(b.h) + 13
            walker.isHidden = false; walker.opacity = 0.85; walker.transform = CATransform3DMakeScale(dir, 1, 1)
        }
        if let b = who {
            walkX += dir * dt * 13; place(walker, walkX.rounded(), walkY, b); walker.contents = frame(b, "walk", t, lit: true)
            if walkX < -Double(b.w) - 1 || walkX > cols + 1 { who = nil; walker.isHidden = true; nextWalk = t + .random(in: 6...14) }
        }
        for c in cells {
            if let b = who, abs(c.x + Double(c.buddy.w) / 2 - walkX - Double(b.w) / 2) < 24, abs(c.y + Double(c.buddy.h) - walkY - Double(b.h)) < 28 { if c.until < t { c.mood = "wave" }; c.until = max(c.until, t + 1.2) }
            let goal = t < c.until ? 1.0 : 0.0; c.glow += (goal - c.glow) * min(dt * 2.2, 1); if abs(goal - c.glow) < 0.01 { c.glow = goal }
            let clock = t + c.phase, blink = clock.truncatingRemainder(dividingBy: 5.3) < 0.18
            let mood = c.glow > 0.35 && t < c.until ? c.mood : blink ? "blink" : "idle"
            c.dim.contents = frame(c.buddy, mood, clock, lit: false); c.dim.opacity = Float(1 - c.glow)
            c.lit.isHidden = c.glow == 0; if c.glow > 0 { c.lit.contents = frame(c.buddy, mood, clock, lit: true); c.lit.opacity = Float(c.glow * 0.8) }
        }
    }
}
