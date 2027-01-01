import AppKit
import CoreGraphics

// A separate application on the hosted desktop. Never request or change
// runner permissions. Only exercise a synthetic hold when already allowed.
if CommandLine.arguments[1] == "foreground" {
    let app = NSApplication.shared
    app.setActivationPolicy(.regular)
    app.finishLaunching()
    let window = NSWindow(contentRect: NSRect(x: 60, y: 60, width: 320, height: 160),
                          styleMask: [.titled], backing: .buffered, defer: false)
    window.title = "Foreground test"
    window.makeKeyAndOrderFront(nil)
    app.activate(ignoringOtherApps: true)
    var down = false, up = false
    func pump(_ seconds: TimeInterval) {
        let until = Date(timeIntervalSinceNow: seconds)
        while let event = app.nextEvent(matching: .any, until: until, inMode: .default, dequeue: true) {
            if event.window == window && (event.type == .keyDown || event.type == .keyUp) && event.keyCode == 97 {
                if event.type == .keyDown { down = true } else { up = true }
            }
            app.sendEvent(event)
            if Date() >= until { break }
        }
    }
    pump(0.9)
    if !app.isActive || !window.isKeyWindow {
        NSRunningApplication.current.activate(options: [.activateIgnoringOtherApps])
        window.makeKeyAndOrderFront(nil)
        pump(0.9)
    }
    guard app.isActive && window.isKeyWindow else {
        print("The Mac runner did not grant focus to the second window")
        exit(78)
    }
    guard CommandLine.arguments.last == "talk", CGPreflightPostEventAccess(),
          CGPreflightListenEventAccess() else {
        print("No grant for a synthetic background hold on this Mac runner")
        exit(77)
    }
    guard let source = CGEventSource(stateID: .combinedSessionState),
          let press = CGEvent(keyboardEventSource: source, virtualKey: 97, keyDown: true),
          let release = CGEvent(keyboardEventSource: source, virtualKey: 97, keyDown: false)
          else {exit(2)}
    press.post(tap: .cghidEventTap)
    pump(0.7)
    let held = CGEventSource.keyState(.combinedSessionState, key: 97)
    release.post(tap: .cghidEventTap)
    pump(0.6)
    guard app.isActive && window.isKeyWindow else {exit(3)}
    guard held && down && up else {
        print("The runner did not expose a synthetic hold to the foreground test window")
        exit(77)
    }
    print("PASS foreground application received both edges")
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
