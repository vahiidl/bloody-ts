import AppKit
import CoreGraphics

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
