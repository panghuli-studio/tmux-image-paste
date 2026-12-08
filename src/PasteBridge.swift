import AppKit
import ApplicationServices

let terminalApps: Set<String> = [
    "dev.warp.Warp-Stable", "dev.warp.Warp-Preview", "com.apple.Terminal",
    "com.googlecode.iterm2", "com.mitchellh.ghostty", "org.alacritty",
    "net.kovidgoyal.kitty", "com.github.wez.wezterm"
]
var tap: CFMachPort?

func remapPasteEvent(_ event: CGEvent) {
    event.setIntegerValueField(.keyboardEventKeycode, value: 111)
    event.flags = []
    var character: UniChar = 0xF70F
    event.keyboardSetUnicodeString(stringLength: 1, unicodeString: &character)
}

if CommandLine.arguments.contains("--self-test") {
    let event = CGEvent(keyboardEventSource: nil, virtualKey: 9, keyDown: true)!
    event.flags = .maskCommand
    remapPasteEvent(event)
    guard NSEvent(cgEvent: event)?.specialKey == .f12 else { exit(1) }
    print("F12 keyboard event: OK")
    exit(0)
}

func imageOnClipboard() -> Bool {
    let board = NSPasteboard.general
    if board.availableType(from: [.png, .tiff]) != nil { return true }
    if let urls = board.readObjects(forClasses: [NSURL.self], options: [.urlReadingFileURLsOnly: true]) as? [URL] {
        return urls.contains { NSImage(contentsOf: $0) != nil }
    }
    return false
}

let callback: CGEventTapCallBack = { _, type, event, _ in
    if type == .tapDisabledByTimeout || type == .tapDisabledByUserInput {
        if let tap { CGEvent.tapEnable(tap: tap, enable: true) }
        return Unmanaged.passUnretained(event)
    }
    guard type == .keyDown || type == .keyUp,
          event.getIntegerValueField(.keyboardEventKeycode) == 9,
          event.flags.contains(.maskCommand),
          !event.flags.contains(.maskShift),
          !event.flags.contains(.maskAlternate),
          let app = NSWorkspace.shared.frontmostApplication?.bundleIdentifier,
          terminalApps.contains(app), imageOnClipboard() else {
        return Unmanaged.passUnretained(event)
    }
    remapPasteEvent(event)
    return Unmanaged.passUnretained(event)
}

let prompt = [kAXTrustedCheckOptionPrompt.takeUnretainedValue() as String: true] as CFDictionary
if CommandLine.arguments.contains("--check-permissions") {
    exit(AXIsProcessTrusted() ? 0 : 77)
}
if CommandLine.arguments.contains("--open-permissions") {
    _ = AXIsProcessTrustedWithOptions(prompt)
    let url = URL(string: "x-apple.systempreferences:com.apple.settings.PrivacySecurity.extension?Privacy_Accessibility")!
    NSWorkspace.shared.open(url)
    exit(0)
}
if !AXIsProcessTrustedWithOptions(prompt) {
    fputs("请点击应用的“打开权限设置”，允许 tmux Image Paste Keys\n", stderr)
    while !AXIsProcessTrusted() { Thread.sleep(forTimeInterval: 2) }
}
tap = CGEvent.tapCreate(tap: .cgSessionEventTap, place: .headInsertEventTap,
    options: .defaultTap, eventsOfInterest: (1 << CGEventType.keyDown.rawValue) | (1 << CGEventType.keyUp.rawValue),
    callback: callback, userInfo: nil)
guard let tap else {
    fputs("无法建立快捷键监听，请检查辅助功能权限\n", stderr)
    exit(77)
}
let source = CFMachPortCreateRunLoopSource(kCFAllocatorDefault, tap, 0)
CFRunLoopAddSource(CFRunLoopGetCurrent(), source, .commonModes)
CGEvent.tapEnable(tap: tap, enable: true)
print("图片 ⌘V 桥接已启动；文字粘贴保持原样")
fflush(stdout)
CFRunLoopRun()
