import QtQuick
import qs.Commons
import qs.Commons as Commons
import qs.Ui

Column {
  id: card
  LayoutMirroring.enabled: strings.rtl
  LayoutMirroring.childrenInherit: true
  required property var info
  signal command(var args)
  readonly property var people: Array.from(info.people || []).slice(0,128)
  readonly property var bookmarks: Array.from(info.bookmarks || []).slice(0,3)
  spacing: Style.space(9)
  AppStrings { id: strings; requested: card.info.language || "" }
  component Label: Text {
    width: parent.width
    textFormat: Text.PlainText
    horizontalAlignment: Text.AlignLeft
    elide: Text.ElideRight
    maximumLineCount: 1
    color: Commons.Color.popups.text
    font.family: Style.font.family
    font.pixelSize: Style.font.body
  }
  component Action: Button {
    foreground: Commons.Color.popups.text
    bordered: true
  }
  Label {
    text: card.info.server || "Bloody TS"
    font.pixelSize: Style.font.subtitle
    font.bold: true
  }
  Label {
    text: card.info.channel || strings.t(card.info.connected ? "online" : "offline")
    opacity: 0.78
  }
  ListView {
    width: parent.width
    height: Math.min(5, count) * Style.space(26)
    visible: count > 0
    clip: true
    model: card.people
    delegate: Item {
      required property var modelData
      width: ListView.view.width
      height: Style.space(26)
      Rectangle {
        anchors.verticalCenter: parent.verticalCenter
        width: Style.space(7); height: width; radius: width / 2
        anchors.left: parent.left
        color: modelData.talking ? Commons.Color.accent : Commons.Color.popups.text
        opacity: modelData.talking ? 1 : 0.32
      }
      Label {
        anchors.verticalCenter: parent.verticalCenter
        anchors.left: parent.left
        anchors.leftMargin: Style.space(17)
        width: parent.width - Style.space(17)
        text: String(modelData.name).slice(0,128)
        font.bold: !!modelData.talking
        color: modelData.talking ? Commons.Color.accent : Commons.Color.popups.text
      }
    }
  }
  Row {
    width: parent.width
    spacing: Style.space(6)
    visible: !!card.info.connected
    Action {
      width: (parent.width - 2*parent.spacing)/3
      text: strings.t(card.info.mic ? "mic" : "micOff")
      selected: !card.info.mic
      onClicked: card.command(["mic"])
    }
    Action {
      width: (parent.width - 2*parent.spacing)/3
      text: strings.t(card.info.sound ? "sound" : "soundOff")
      selected: !card.info.sound
      onClicked: card.command(["sound"])
    }
    Action {
      width: (parent.width - 2*parent.spacing)/3
      text: strings.t(card.info.away ? "back" : "away")
      selected: !!card.info.away
      onClicked: card.command(["away"])
    }
  }
  Row {
    width: parent.width
    spacing: Style.space(10)
    Label { id: volume; width: implicitWidth; text: strings.t("volume"); anchors.verticalCenter: parent.verticalCenter }
    PanelSlider {
      id: slider
      // PanelSlider uses absolute track coordinates. Transform both paint and input.
      LayoutMirroring.enabled: false
      transform: Scale { origin.x: slider.width / 2; xScale: strings.rtl ? -1 : 1 }
      width: parent.width - volume.width - number.width - 2*parent.spacing
      value: card.info.volume ?? 100
      integer: true; step: 5; maximum: 200
      fillColor: Commons.Color.accent
      trackColor: Qt.alpha(Commons.Color.popups.text, 0.2)
      knobColor: Commons.Color.popups.text
      onReleased: v => card.command(["volume", String(Math.round(v))])
    }
    Label {
      id: number
      width: Style.space(52)
      anchors.verticalCenter: parent.verticalCenter
      horizontalAlignment: Text.AlignRight
      text: strings.rtl ? slider.liveValue.toLocaleString(Qt.locale(strings.code || strings.system.language), "f", 0) + "٪"
                        : Commons.I18n.formatNumber(slider.liveValue) + "%"
    }
  }
  Label {
    visible: card.bookmarks.length > 0 || !card.info.connected
    text: strings.t(card.bookmarks.length ? "recent" : "empty")
    font.bold: card.bookmarks.length > 0
    wrapMode: Text.Wrap
    maximumLineCount: 2
  }
  Repeater {
    model: card.bookmarks
    Action {
      required property var modelData
      width: card.width
      leftAlign: true
      bordered: false
      iconText: "󰓎"
      text: String(modelData.name).slice(0,128).replace(/</g, "‹").replace(/>/g, "›")
      onClicked: if (/^[0-9a-f]{16}$/.test(modelData.id)) card.command(["connect", modelData.id])
    }
  }
  Row {
    width: parent.width
    spacing: Style.space(6)
    Action {
      width: card.info.connected ? (parent.width - parent.spacing)/2 : parent.width
      text: strings.t("open")
      selected: true
      onClicked: card.command(["show"])
    }
    Action {
      visible: !!card.info.connected
      width: (parent.width - parent.spacing)/2
      text: strings.t("leave")
      onClicked: card.command(["disconnect"])
    }
  }
}
