import sys
from PyQt5.QtWidgets import QApplication, QMainWindow, QWidget, QVBoxLayout, QLabel

class MainWindow(QMainWindow):
      def __init__(self):
            super().__init__()
            self.setWindowTitle("News Scraper")
            self.setMinimumSize(1200, 720)

            central = QWidget()
            self.setCentralWidget(central)
            layout = QVBoxLayout(central)

            layout.addWidget(QLabel("WWg̷͓̈́̑̓̏v̷̮͓̦͉̫̰͔̰͔̘̻̐̍̄̏͒̊̚͝b̵̨̛͍͎̔̽̐̏̉̔͘͠͠ḟ̷͕̩̟͕̝̺̰̋́̿̄̑͆e̴̢͉̯̰̬̩̮̥̎̾͑ŗ̶̨̦̠̲͖̬̩͕̙̿̆̑̈̓̔̚͜ͅg̵̨͖̹͔͇̮̩̬̀͒͛̽̃̏̈́̂̈́́̓̓͑͜v̴̨̨̫͙̖̮̖̹̩̬̞̩̈́̈́̏͌̈́̍͊͋͂͗̒̔͛̄ͅb̴̖̜͚͈̎̈r̶̢̛̹͓̳͙̠̾͊̇̓̎̈́̽͜͠3̴̢͚̝̣̮̟͎̏͋̅͗͋̌̈́̓̾͒̀̓̀͠q̶̛̝̿̓͛́͑͆̓̈́̓͝͝ą̷̹͍͖͉̮̤͍̱͇̦̠̐͝ͅr̷̢̖̰̼͎̩̱̭͖̬͆̊̑̊̈́̅͗̀͐̾͑͋͊̉̕ḅ̵͔̊̆̊̄͊̽̀̀̔̄̕͠c̵̠̼̽̍̈́̿̌̓͝f̸̯̣͇̬̰̲͓͕̮͓̹͖͊̔̃͌́̏͒͂̑̑͌̇͛̚ͅg̷̳̘̝̻̞̹̐̏̋̇̀͘͝͝3̴͙͙͑́̌͌͗̽̌͝q̷̧̞̖̻͂̅̎̑ṟ̷͕̜̭̈́͛̀̄͒̕̕c̶̗͉̺͙̋̍̇̿̔͐̀̆̏͘͝f̵̧̙̱̘̥̮̞͎̰͕͆̓̃̌̉̑̐̂̎̇̏͗͠ͅg̵̨̻̖̮̯̯̪̞͉̱͙̪͙̝̀͗͌̔̇̓͌͘̕̕͝ͅ3̸̞̥̾̾̇͒̒͂̓́̑̋̆͂͘̕͠q̴̫̤̖͎̒5̵̨̼̮̗̟̟̠̇̿̈͊́͌̈́͘͝͝r̸̺̣̲̀̈́͌"))

app = QApplication(sys.argv)
window = MainWindow()
window.show()
sys.exit(app.exec_())