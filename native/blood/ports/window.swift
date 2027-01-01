import CoreGraphics
import Foundation

let pid = Int(CommandLine.arguments[1])!
let windows = CGWindowListCopyWindowInfo([.optionOnScreenOnly], kCGNullWindowID) as? [[String:Any]] ?? []
for item in windows where item[kCGWindowOwnerPID as String] as? Int == pid {
    if let number = item[kCGWindowNumber as String] as? Int,
       item[kCGWindowLayer as String] as? Int == 0 {
        print(number)
        break
    }
}
