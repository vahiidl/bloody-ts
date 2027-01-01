import QtQuick
import Quickshell
import Quickshell.Io
import qs.Commons
import qs.Commons as Commons
import qs.Ui

BarWidget {
  id: root
  moduleName: "vahid.bloody-ts"
  implicitWidth: button.implicitWidth
  implicitHeight: button.implicitHeight
  property var info: ({})
  property bool popupOpen: false
  readonly property bool live: !!info.connected
  readonly property bool transmitting: live && !!info.desktopMic
  readonly property bool muted: live && (!info.mic || !info.sound)
  readonly property int extra: muted && !vertical ? Style.space(16) : 0
  readonly property string program: Quickshell.env("HOME") + "/.local/bin/bloody-ts"
  readonly property color ink: bar ? bar.barForeground : Commons.Color.foreground
  readonly property color accent: Commons.Color.accent
  readonly property color alert: bar ? bar.urgent : Commons.Color.urgent

  function close() { popupOpen = false }
  function send(args) {
    if (moduleName !== "preview")
      Quickshell.execDetached([program, "control"].concat(args))
  }
  function tip() {
    if (!info.running) return strings.t("start")
    let lines = [live ? strings.t("online") : strings.t("offline")]
    if (live) {
      if (transmitting) lines.push(strings.t(info.micWarning ? "micWarning" : "desktopMic"))
      else if (info.micClosed) lines.push(strings.t("micClosed"))
      else if (info.talking) lines.push(strings.t("talking"))
      if (!info.mic) lines.push(strings.t("micOff"))
      if (!info.sound) lines.push(strings.t("soundOff"))
      if (info.away) lines.push(strings.t("away"))
    }
    if (info.unread > 0) lines.push(info.unreadText || strings.system.tn("unread", info.unread).arg(Commons.I18n.formatNumber(info.unread)))
    return lines.join(" · ")
  }
  AppStrings { id: strings; requested: root.info.language || "" }
  Process {
    command: [root.program, "control", "watch"]
    running: root.moduleName !== "preview"
    stdout: SplitParser {
      onRead: data => {
        if (data.length > 131072) return
        try {
          const value = JSON.parse(data)
          if (typeof value?.running !== "boolean") return
          root.info = value
          if (!value.running) root.close()
        } catch (_) {}
      }
    }
    onExited: { root.info = ({}); root.close() }
  }
  WidgetButton {
    id: button
    LayoutMirroring.enabled: strings.rtl
    LayoutMirroring.childrenInherit: true
    anchors.fill: parent
    bar: root.bar
    fixedWidth: root.vertical ? root.barSize : Style.bar.iconSlot + root.extra
    fixedHeight: root.vertical ? Style.bar.iconSlot : root.barSize
    hasVisualContent: true
    tooltipText: root.tip()
    onPressed: mouseButton => {
      if (!root.info.running) {
        if (root.moduleName !== "preview") Quickshell.execDetached([root.program])
      } else if (mouseButton === Qt.RightButton) root.send(["mic"])
      else if (mouseButton === Qt.MiddleButton) root.send(["sound"])
      else root.popupOpen = !root.popupOpen
    }
    onWheelMoved: delta => {
      if (root.info.running) root.send(["volume", delta > 0 ? "+5" : "-5"])
    }
    Mark {
      anchors.centerIn: parent
      anchors.horizontalCenterOffset: -root.extra / 2
      font.family: button.fontFamily
      scale: button.pressScale
      font.pixelSize: Style.font.icon
      color: root.live && root.info.talking ? root.accent : root.ink
      opacity: !root.info.running ? 0.4 : root.live ? 1 : 0.72
      visible: !root.transmitting && (!root.muted || !root.vertical)
    }
    Text {
      anchors.centerIn: parent
      anchors.horizontalCenterOffset: -root.extra / 2
      visible: root.transmitting
      textFormat: Text.PlainText
      text: "󰍬"
      color: root.info.micWarning ? root.alert : root.accent
      font.family: button.fontFamily
      font.pixelSize: Style.font.icon + 2
      scale: button.pressScale
    }
    Text {
      anchors.centerIn: parent
      anchors.horizontalCenterOffset: root.vertical ? 0 : Style.space(10)
      textFormat: Text.PlainText
      text: root.info.sound ? "󰍭" : "󰝟"
      color: root.alert
      font.family: button.fontFamily
      scale: button.pressScale
      font.pixelSize: Style.font.icon + 2
      visible: root.muted && (!root.vertical || !root.transmitting)
    }
    Rectangle {
      visible: !!root.info.running
      width: root.transmitting || (root.live && root.info.talking) ? Style.space(12) : Style.space(5)
      height: Style.space(3)
      radius: 2
      anchors.horizontalCenter: parent.horizontalCenter
      anchors.horizontalCenterOffset: -root.extra / 2
      anchors.bottom: parent.bottom
      anchors.bottomMargin: Style.space(2)
      color: root.info.micWarning ? root.alert : root.live ? root.accent : root.ink
      opacity: root.live ? 1 : 0.55
    }
    Rectangle {
      visible: root.info.unread > 0
      anchors.right: parent.right
      anchors.top: parent.top
      anchors.topMargin: Style.space(1)
      anchors.rightMargin: Style.space(2) + root.extra
      width: Style.space(7)
      height: width
      radius: width / 2
      color: root.alert
    }
  }

  PopupCard {
    id: popup
    anchorItem: root
    owner: root
    bar: root.bar
    open: root.popupOpen
    contentWidth: popup.fittedContentWidth(Style.space(326))
    contentHeight: popup.fittedContentHeight(card.implicitHeight)
    VoiceCard {
      id: card
      width: parent.width
      info: root.info
      onCommand: args => {
        root.send(args)
        if (["show", "connect", "disconnect"].includes(args[0])) root.close()
      }
    }
  }
}
