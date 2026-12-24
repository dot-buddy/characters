// Plays a .saver in an ordinary window: build.sh preview
import ScreenSaver

final class App: NSObject, NSApplicationDelegate {
    var window: NSWindow!, saver: ScreenSaverView!
    func applicationDidFinishLaunching(_ n: Notification) {
        guard let path = CommandLine.arguments.dropFirst().first, let b = Bundle(path: path), b.load(), let Saver = b.principalClass as? ScreenSaverView.Type,
              let screen = NSScreen.main else { print("usage: preview <path to .saver>"); exit(1) }
        let w = (screen.frame.width * 2 / 3).rounded(), size = NSSize(width: w, height: (w * 9 / 16).rounded())
        window = NSWindow(contentRect: NSRect(origin: .zero, size: size), styleMask: [.titled, .closable, .miniaturizable], backing: .buffered, defer: false)
        window.title = "Dot Buddy"; window.isReleasedWhenClosed = false; window.center()
        saver = Saver.init(frame: NSRect(origin: .zero, size: size), isPreview: false)
        window.contentView = saver; window.makeKeyAndOrderFront(nil); NSApp.activate(ignoringOtherApps: true); saver.startAnimation()
    }
    func applicationShouldTerminateAfterLastWindowClosed(_ a: NSApplication) -> Bool { true }
}
let app = App()
NSApplication.shared.delegate = app; NSApp.setActivationPolicy(.regular); NSApp.run()
