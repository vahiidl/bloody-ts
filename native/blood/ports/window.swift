import AppKit
import CoreGraphics

// A separate application, without permission to synthesize global input.
// Leave Input Monitoring untouched on the hosted runner.
if CommandLine.arguments[1] == "foreground" {
    let app = NSApplication.shared
    app.setActivationPolicy(.regular)
    app.finishLaunching()
    let window = NSWindow(contentRect: NSRect(x: 60, y: 60, width: 320, height: 160),
                          styleMask: [.titled], backing: .buffered, defer: false)
    window.title = "Foreground test"
    window.makeKeyAndOrderFront(nil)
    app.activate(ignoringOtherApps: true)
    RunLoop.current.run(until: Date(timeIntervalSinceNow: 1.2))
    guard app.isActive && window.isKeyWindow else {exit(1)}
    exit(0)
}

let pid = Int(CommandLine.arguments[1])!
if let app = NSRunningApplication(processIdentifier: pid_t(pid)) {
    app.unhide()
    app.activate(options: [])
}
for _ in 0..<50 {
    let windows = CGWindowListCopyWindowInfo([.optionOnScreenOnly], kCGNullWindowID) as? [[String:Any]] ?? []
    for item in windows where item[kCGWindowOwnerPID as String] as? Int == pid {
        if let number = item[kCGWindowNumber as String] as? Int,
           item[kCGWindowLayer as String] as? Int == 0 {
            print(number)
            exit(0)
        }
    }
    Thread.sleep(forTimeInterval: 0.2)
}
let all = CGWindowListCopyWindowInfo([.optionAll], kCGNullWindowID) as? [[String:Any]] ?? []
let owned = all.filter { $0[kCGWindowOwnerPID as String] as? Int == pid }
let detail = "No visible window for app. Total windows owned by app: \(owned.count)\n"
FileHandle.standardError.write(Data(detail.utf8))
exit(1)
