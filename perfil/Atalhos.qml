import QtQuick
import QtQuick.Window
Window {
    id: root
    flags: Qt.FramelessWindowHint | Qt.WindowStaysOnTopHint | Qt.Tool
    visible: true
    width: Screen.width
    height: Screen.height
    visibility: Window.FullScreen
    color: "transparent"
    property var c: __COLORS__
    property real progress: 0
    function dismiss() { enter.stop(); leave.start() }
    Component.onCompleted: { requestActivate(); enter.start() }
    NumberAnimation { id: enter; target: root; property: "progress"; to: 1; duration: 220; easing.type: Easing.OutCubic }
    NumberAnimation { id: leave; target: root; property: "progress"; to: 0; duration: 125; easing.type: Easing.InQuad; onFinished: Qt.quit() }
    MouseArea {
        anchors.fill: parent
        focus: true
        Keys.onEscapePressed: root.dismiss()
        Keys.onReturnPressed: root.dismiss()
        onClicked: root.dismiss()
    }
    Rectangle {
        anchors.fill: parent
        color: "#77000000"
        opacity: root.progress
    }
    Rectangle {
        width: 790; height: 438; radius: 22
        anchors.centerIn: parent
        anchors.verticalCenterOffset: 24*(1-root.progress)
        color: root.c.bg; border.color: Qt.alpha(root.c.accent,.4)
        opacity: root.progress
        scale: Math.min(1,root.width/832,root.height/480)*(.94+.06*root.progress)
        Text { x: 32; y: 26; text: "Atalhos do XFCE"; font.pixelSize: 26; font.bold: true; color: root.c.fg }
        Text { anchors.right: parent.right; anchors.rightMargin: 32; y: 35; text: "43PR    /    SUPER + TECLA"; font.pixelSize: 13; font.bold: true; color: root.c.accent }
        Repeater {
            model: [["T","Terminal"],["E","Arquivos"],["B","Navegador"],["D","Buscar aplicativos"],["I","Configurações"],["W","Wallpapers"],["H","Guia de atalhos"],["O","Transparência"],["←  →","Encaixar janela"],["Espaço","Alternar flutuante"],["↑","Maximizar ou restaurar"],["↓","Minimizar"],["F","Tela cheia"],["Q","Fechar janela"],["1–9","Mudar de área"],["Shift + 1–9","Enviar janela para a área"]]
            Item {
                required property int index
                required property var modelData
                x: 32+372*Math.floor(index/8); y: 82+38*(index%8)
                width: 360; height: 30
                Rectangle {
                    width: 98; height: 29; radius: 7; color: root.c.surface
                    Text { anchors.centerIn: parent; text: modelData[0]; color: root.c.accent; font.bold: true; font.pixelSize: 14 }
                }
                Text { x: 112; anchors.verticalCenter: parent.verticalCenter; text: modelData[1]; color: root.c.fg; font.pixelSize: 15 }
            }
        }
        Text { x: 32; y: 398; text: "Esc ou clique para sair"; color: root.c.accent; font.pixelSize: 13 }
    }
    onClosing: Qt.quit()
}
