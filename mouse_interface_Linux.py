import sys
import time

from PySide6 import QtCore, QtWidgets, QtGui


class MouseDetector(QtCore.QObject):
    mouse_pressed = QtCore.Signal(int, int)
    def eventFilter(self, obj, event):
        if event.type() == QtCore.QEvent.Type.MouseButtonPress:
            #print('mouse pressed', obj)
            #local = event.position().toPoint()
            #window = event.scenePosition().toPoint()
            global_ = event.globalPosition().toPoint()
            self.mouse_pressed.emit(global_.x(), global_.y())
        return super().eventFilter(obj, event)


class Screenshot_window(QtWidgets.QWidget):
    closed = QtCore.Signal()          # eigenes Signal beim Schließen
    def __init__(self, parent=None):
        super().__init__(parent)
        self.p1 = None; self.p2 = None; self.t = 0.0
        self.cur = None
        self.setMouseTracking(True)



        # nur primärer Bildschirm, volle Fläche inkl. Taskleiste
        screen = QtWidgets.QApplication.primaryScreen()
        self.setGeometry(screen.geometry())

        self.bar = QtWidgets.QFrame(self)
        self.bar.setStyleSheet("background-color: rgba(255,255,255,150);")
        self.bar.setAttribute(QtCore.Qt.WidgetAttribute.WA_TransparentForMouseEvents)

        self.bar2 = QtWidgets.QFrame(self)         # Kopfleiste
        self.bar2.setStyleSheet("background-color: rgba(0,50,0,255);")
        self.label = QtWidgets.QLabel("Click on position 1", self)
        self.label.setStyleSheet(
    "font-family: 'Nunito'; font-weight: 700; font-size: 12pt; color: #FFFFFF;")

        btn = QtWidgets.QPushButton('exit', self)
        btn.clicked.connect(self.close)
        btn.setStyleSheet("""
    QPushButton {
        background-color: #EA5B0C;   /* FARBE_ORANGE */
        color: #FFFFFF;              /* FARBE_WEISS */
        border: none;
        border-radius: 3px;
        padding: 3px 14px;
        font-weight: 600;
    }
    QPushButton:hover   { background-color: rgba(234, 91, 12, 170); }
    QPushButton:pressed { background-color: rgba(234, 91, 12, 120); }
""")
        #self.inner_square = QtWidgets.QFrame(self)
        #self.inner_square.setGeometry(QtCore.QRect(100, 100,1000,1000))
        #self.inner_square.setStyleSheet("background-color: rgba(0,0,0,0); border: 2px solid #EA5B0C;")


        h = QtWidgets.QHBoxLayout(self.bar2)
        h.setContentsMargins(10, 4, 10, 4)
        h.addWidget(btn); h.addWidget(self.label); h.addStretch()
        self.setWindowFlags(QtCore.Qt.WindowType.FramelessWindowHint
                            | QtCore.Qt.WindowType.WindowStaysOnTopHint)
        self.setAttribute(QtCore.Qt.WidgetAttribute.WA_TranslucentBackground)
        self.setCursor(QtCore.Qt.CursorShape.CrossCursor)

    def mouseMoveEvent(self, event: QtGui.QMouseEvent) -> None:
        if self.p1 != None:
            self.cur = event.globalPosition().toPoint()
            self._update_mask()
            self.update()
        return super().mouseMoveEvent(event)

    def paintEvent(self, event):
        painter = QtGui.QPainter(self)
        
        if self.p1 is not None and self.cur is not None:
            start = self.mapFromGlobal(QtCore.QPoint(*self.p1))
            rect = QtCore.QRect(start, self.mapFromGlobal(self.cur)).normalized()
            painter.setPen(QtGui.QPen(QtGui.QColor(234, 91, 12,255), 2))
            painter.setBrush(QtGui.QColor(234, 91, 12, 10))
            painter.drawRect(rect)
        painter.end()

    def resizeEvent(self, e):
        self.bar.setGeometry(self.rect())
        self.bar2.setGeometry(0, 0, self.width(), 45)
        self.bar2.raise_()
        self._update_mask()
        super().resizeEvent(e)

    def _update_mask(self):
        full = QtGui.QRegion(self.bar.rect())
        if self.p1 is not None and self.cur is not None:
            a = self.bar.mapFromGlobal(QtCore.QPoint(*self.p1))
            b = self.bar.mapFromGlobal(self.cur)
            hole = QtGui.QRegion(QtCore.QRect(a, b).normalized())
            full = full.subtracted(hole)
        self.bar.setMask(full)




    @QtCore.Slot(int, int)
    def on_mouse_pressed(self, x, y):
        
        
        print(self.p1 == None, self.p2 == None)
        if (time.time() - self.t)<0.5:
            return
        else:
            if self.p1 == None:
                self.p1 = (x,y)
                self.t = time.time()
                self.label.setText(f'First Position: {x}, {y} -> Click on Position 2')
            else:
                self.p2 = (x,y)
                self.close()
    def reset(self):
        self.p1 = None
        self.p2 = None
    def closeEvent(self, event):
        self.closed.emit()
        super().closeEvent(event)
    
            
        
def get_two_points():
    app = QtWidgets.QApplication.instance() or QtWidgets.QApplication(sys.argv)

    window = Screenshot_window()
    mouse_filter = MouseDetector()
    mouse_filter.mouse_pressed.connect(window.on_mouse_pressed)
    app.installEventFilter(mouse_filter)

    loop = QtCore.QEventLoop()
    window.closed.connect(loop.quit)  # Fenster zu -> lokale Loop beenden

    window.show()
    loop.exec()                       # blockiert nur bis das Fenster zu ist

    app.removeEventFilter(mouse_filter)
    window.deleteLater()

    if window.p1 is None or window.p2 is None:
        return None                   # abgebrochen
    return [window.p1[0], window.p1[1], window.p2[0], window.p2[1]]

if __name__ == '__main__':

    print(get_two_points())
    
    


