import sys
import time

from PySide6 import QtCore, QtWidgets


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

        #layout = QtWidgets.QHBoxLayout()
        #layout.addWidget(QtWidgets.QLabel('exit'))
        self.p1 = None
        self.p2 = None
        self.t = 0
        self.bar = QtWidgets.QFrame(self)
        self.bar.setGeometry(QtCore.QRect(0, 0, 3000, 3000))
        self.bar.setStyleSheet("background-color: rgba(255, 255, 255, 150);")
        self.bar2 = QtWidgets.QFrame(self)
        self.bar2.setGeometry(QtCore.QRect(0, 0, 3000, 45))
        self.bar2.setStyleSheet("background-color: rgba(0, 50, 0, 255);")
        self.label = QtWidgets.QLabel("Click on position 1", self)
        
        self.label.setGeometry(QtCore.QRect(200,7,400,30))
        btn = QtWidgets.QPushButton('exit', self)
        btn.move(100,10)
        
        btn.clicked.connect(self.close)

        # Rahmenloses Fenster (nötig auf Windows, damit Transparenz klappt)
        self.setWindowFlags(QtCore.Qt.WindowType.FramelessWindowHint)
        # Hintergrund durchsichtig
        self.setAttribute(QtCore.Qt.WidgetAttribute.WA_TranslucentBackground)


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
    
    


