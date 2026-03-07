import sys
from PyQt5.QtWidgets import (
      QApplication, QMainWindow, QWidget,
      QHBoxLayout,   # arranges things LEFT → RIGHT
      QFrame,        # a container box (like a <div>)
)

class MainWindow(QMainWindow):
      def __init__(self):
            super().__init__()
            self.setWindowTitle("NewsScraperPro")
            self.resize(1200, 750)

            central = QWidget()
            self.setCentralWidget(central)
            central.setStyleSheet("background-color: #0a0f1e;")

            layout = QHBoxLayout(central)
            layout.setSpacing(0)           
            layout.setContentsMargins(0, 0, 0, 0)  #
            self.sidebar = QFrame()
            self.sidebar.setFixedWidth(240)
            self.sidebar.setStyleSheet("""
                  QFrame {
                  /* Gradient from top to bottom, matching Figma's slate-900 to slate-950 */
                  background: qlineargradient(
                        x1:0, y1:0, x2:0, y2:1,
                        stop:0 #0f172a,
                        stop:1 #0a0f1e
                  );
                  border-right: 1px solid #1e293b;
                  }
            """)


            self.content = QFrame()
            self.content.setStyleSheet("background-color: #0a0f1e;")


            layout.addWidget(self.sidebar)  
            layout.addWidget(self.content)   

app = QApplication(sys.argv)
window = MainWindow()
window.show()
sys.exit(app.exec_())