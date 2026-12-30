import QtQuick
import QtQuick.Window

// Geometria horizontal do 43PR/dotfiles, módulos wallpapers, revisão 979ee29.
Window {
    id: root
    width: Screen.width
    height: Screen.height
    visible: true
    visibility: Window.FullScreen
    flags: Qt.FramelessWindowHint | Qt.WindowStaysOnTopHint | Qt.Tool
    color: "transparent"
    property var files: __FILES__
    property int start: Math.floor((files.length-1)/2)
    property int selected: start
    property real step: width*182/1920
    property real scroll: 0
    property real intro: 0
    property real fade: 0
    property int loaded: 0
    property int acc: 0
    property int center: start + Math.round(scroll/step)
    function mod(i,n) { return ((i%n)+n)%n }
    function move(d) { selected+=d; motion.start() }
    function apply() {
        console.warn("XFCE43_PICK",mod(selected,files.length))
        Qt.quit()
    }
    Component.onCompleted: Qt.callLater(function() { if (root.visible) root.requestActivate() })
    onActiveChanged: if (active && keyboard) keyboard.forceActiveFocus()
    Shortcut { sequence: "Left"; context: Qt.WindowShortcut; onActivated: root.move(-1) }
    Shortcut { sequence: "Right"; context: Qt.WindowShortcut; onActivated: root.move(1) }
    onClosing: Qt.quit()
    // Mola amortecida em posições por segundo. Preserva a velocidade entre comandos.
    FrameAnimation {
        id: motion
        property real speed: 0
        onTriggered: {
            const target = root.selected-root.start
            const x = root.scroll/root.step-target
            const dt = Math.min(frameTime, .05)
            const decay = Math.exp(-16*dt)
            const c = Math.cos(13*dt), s = Math.sin(13*dt)/13
            const offset = decay*(x*c+(speed+16*x)*s)
            speed = decay*(speed*c-(16*speed+425*x)*s)
            if (Math.abs(offset)<.0005 && Math.abs(speed)<.015) {
                root.scroll = target*root.step
                speed = 0
                stop()
            } else {
                root.scroll = (target+offset)*root.step
            }
        }
    }
    NumberAnimation on intro { from: 0; to: 1; duration: 620; easing.type: Easing.OutBack; easing.overshoot: 1.45 }
    NumberAnimation on fade { from: 0; to: 1; duration: 350; easing.type: Easing.InOutQuad }
    MouseArea {
        anchors.fill: parent
        id: keyboard
        focus: true
        Keys.onPressed: e => {
            if (e.key===Qt.Key_Escape) Qt.quit()
            else if (e.key===Qt.Key_Left) root.move(-1)
            else if (e.key===Qt.Key_Right) root.move(1)
            else if (e.key===Qt.Key_Return || e.key===Qt.Key_Enter) root.apply()
        }
        onClicked: Qt.quit()
        onWheel: e => root.wheelStep(e)
    }
    function wheelStep(e) {
            root.acc+=e.angleDelta.y || e.angleDelta.x
            const n=Math.trunc(root.acc/120)
            if(n) { root.move(-n); root.acc-=120*n }
        }
    component Thumb: Image {
        asynchronous: true
        cache: true
        smooth: true
        sourceSize: Qt.size(Math.round(root.step*1.6), Math.round(root.height*400/1080))
        fillMode: Image.PreserveAspectCrop
    }
    Item {
        anchors.centerIn: parent
        width: root.width
        height: root.height*500/1080
        scale: .73+.27*root.intro
        opacity: root.fade
        transform: Translate { y: (1-root.intro)*98*root.height/1080 }
        Repeater {
            model: 15
            Item {
                id: tile
                required property int index
                property int slot: root.center-7+root.mod(index-root.center+7,15)
                property real raw: (slot-root.start)*root.step-root.scroll
                property real dx: raw-Math.sign(raw)*130*root.width/1920*Math.min(1,Math.abs(raw)*2/root.width)
                property real f: Math.min(1,Math.abs(dx)*2/root.width)
                property real k: .50+.30*Math.pow(f,2.75)
                property real t: Math.max(0,(f-.65)/.35)
                property bool chosen: slot===root.selected
                x: (parent.width-width)/2+dx
                y: (parent.height-height)/2
                width: root.step*.8
                height: parent.height*.8
                scale: k/.8
                opacity: 1-t*t*(3-2*t)
                z: chosen ? 1000 : k*100
                property real angle: -Math.sign(dx)*36*Math.pow(f,1.25)*Math.PI/180
                transform: Matrix4x4 {
                    matrix: {
                        const a=tile.angle, c=Math.cos(a), s=Math.sin(a)
                        const u=tile.width/2, v=tile.height/2, p=s/Math.max(1,6*u)
                        return Qt.matrix4x4(c+u*p,0,s-c/6,u*(1-c-u*p),
                                            v*p,1,-v*c/Math.max(1,6*u),-u*v*p,
                                            0,0,1,0,p,0,-c/Math.max(1,6*u),1-u*p)
                    }
                }
                Repeater {
                    model: 4
                    Rectangle {
                        required property int index
                        anchors.fill: parent
                        anchors.margins: -index-1
                        color: "transparent"
                        border.color: "black"
                        opacity: .2*(1-index/4)
                    }
                }
                Item {
                    anchors.fill: parent
                    clip: true
                    layer.enabled: true
                    layer.smooth: true
                    Thumb {
                        property int readyCount: 0
                        onStatusChanged: {
                            const n = status===Image.Ready ? 1 : 0
                            root.loaded += n-readyCount
                            readyCount=n
                        }
                        width: parent.width*2
                        height: parent.height
                        x: -parent.width*(.5+tile.dx/root.width)
                        source: root.files[root.mod(tile.slot,root.files.length)]
                        opacity: tile.chosen ? 1 : .8
                        Behavior on opacity { NumberAnimation { duration: 150 } }
                    }
                }
                Rectangle {
                    anchors.fill: parent
                    color: "transparent"
                    border.color: "white"
                    opacity: tile.chosen ? .3 : 0
                    Behavior on opacity { NumberAnimation { duration: 150 } }
                }
                MouseArea {
                    anchors.fill: parent
                    hoverEnabled: true
                    onPositionChanged: m => {
                        if (root.intro===1 && !root.moving) root.selected=tile.slot
                    }
                    onClicked: { root.selected=tile.slot; root.apply() }
                    onWheel: e => root.wheelStep(e)
                }
            }
        }
    }
    property bool moving: motion.running
    __TEST__
    // Fila circular de 20 imagens, com 15 posições visíveis.
    Repeater {
        model: Math.min(20,root.files.length)
        Thumb {
            required property int index
            visible: false
            property int slot: root.files.length<=20 ? index :
                root.center-10+root.mod(index-root.center+10,20)
            source: root.files[root.mod(slot,root.files.length)]
        }
    }
}
