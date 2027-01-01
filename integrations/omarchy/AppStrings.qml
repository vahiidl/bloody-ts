import QtQuick
import qs.Commons as Commons

// Use the shell's catalogue until the client publishes an explicit choice.
QtObject {
  id: labels
  required property string requested
  readonly property bool rtl: /^(fa|ar|he|ur)(-|$)/.test(code || system.language)
  readonly property string code: /^[a-z]{2,3}(-[A-Z]{2})?$/.test(requested) ? requested : ""
  readonly property Commons.Translations system: Commons.Translations {
    directory: Qt.resolvedUrl("i18n")
  }
  readonly property Commons.WatchedFile selected: Commons.WatchedFile {
    path: labels.code ? labels.system.catalogPath(labels.code) : ""
  }
  readonly property var words: code ? system.parseCatalog(selected.text) : ({})
  function t(key) {
    return code ? words[key] || system.englishStrings[key] || key : system.t(key)
  }
}
