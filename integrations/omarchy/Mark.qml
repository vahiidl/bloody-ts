import QtQuick
import QtQuick.Shapes

// The Bloody TS mark in one colour, for the Omarchy bar. It takes the same
// font and color as a Text icon and has its own drawing for 16, 20 and 24 px.
Item {
  id: root

  property font font
  property color color
  readonly property int side: font.pixelSize < 18 ? 16 : font.pixelSize < 22 ? 20 : 24
  readonly property var drawings: ({
    16: "M1 8V8A7 7 0 0 1 15 8V8Q16 8 16 9V10.7Q16 14 12.7 14L9.949 14A3.5 3.5 0 0 1 4 11.5C4 9.03 6.03 7.73 7.5 5C8.97 7.73 11 9.03 11 11.5A3.5 3.5 0 0 1 10.964 12H12.084Q13 12 13 11.084V8A5 5 0 0 0 3 8V10.7A1.3 1.3 0 0 1 1.7 12H1.3A1.3 1.3 0 0 1 0 10.7V9Q0 8 1 8Z",
    20: "M1 10V10A9 9 0 0 1 19 10V10Q20 10 20 11V13.7Q20 17 16.7 17L13.242 17A4.5 4.5 0 0 1 5 14.5C5 10.89 7.61 8.99 9.5 5C11.39 8.99 14 10.89 14 14.5A4.5 4.5 0 0 1 13.972 15H15.637Q17 15 17 13.637V10A7 7 0 0 0 3 10V13.6A1.4 1.4 0 0 1 1.6 15H1.4A1.4 1.4 0 0 1 0 13.6V11Q0 10 1 10Z",
    24: "M2 12V12A10 10 0 0 1 22 12V12Q23 12 23 13V15.6Q23 20 18.6 20L15.743 20A4.5 4.5 0 0 1 7 18.5C7 14.13 9.61 11.83 11.5 7C13.39 11.83 16 14.13 16 18H17.65Q19 18 19 16.65V12A7 7 0 0 0 5 12V16.2A1.8 1.8 0 0 1 3.2 18H2.8A1.8 1.8 0 0 1 1 16.2V13Q1 12 2 12Z"
  })

  implicitWidth: side
  implicitHeight: side

  Shape {
    anchors.fill: parent
    preferredRendererType: Shape.CurveRenderer

    ShapePath {
      fillColor: root.color
      strokeWidth: -1
      PathSvg { path: root.drawings[root.side] }
    }
  }
}
