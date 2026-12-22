from   PySide6.QtCore \
import (
        Qt,
        Slot
       )
from   PySide6.QtWidgets \
import (
        QFrame,
        QHBoxLayout,
        QVBoxLayout,
        QGroupBox,
        QLineEdit,
        QFormLayout,
        QLabel
       )
from   PySide6.QtGui \
import (
        QPixmap
       )

from Panels.PanelFrame    import PanelFrame
from Panels.PanelTerminal import PanelTerminal


class PanelFrameTerminal(QFrame):

    # Invoked by : MainWindow::_configure_for_plot

    @Slot(str)
    def update_panel(self, target_panel, filename):

        nameMethod = "PanelDisplayTerminal::update_panel"

        plot_frame  = False
        slide_frame = False


        print(nameMethod + " : Enter")

        print(";;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;")
        print(";;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;")
        print(";;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;")
        print("filename = ", filename)
        print(";;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;")
        print(";;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;")
        print(";;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;")

        if target_panel.lower() == "left":

            self.panel_frame_a.update_panel(filename)

        elif target_panel.lower() == "right":

            self.panel_frame_b.update_panel(filename)

        else:

            raise Exception(nameMethod + " : Invalid target panel : " + target_panel)

        print(nameMethod + " : Exit")


    def __init__(self, parent=None):

        super().__init__(parent)

        self.__create_gui_components()
        self.__configure_gui_components()


    def __create_gui_components(self):

        self.layout_top            = QVBoxLayout(self)

        # self.frame_buttons         = QFrame()
        # self.layout_buttons        = QHBoxLayout(self.frame_buttons)

        # self.form                  = QFormLayout()

        self.layout_frames         = QHBoxLayout()
        self.panel_frame_a         = PanelFrame()
        self.panel_frame_b         = PanelFrame()
        self.panel_terminal        = PanelTerminal()
        # self.image                 = QPixmap("my_image.png")


    def __configure_gui_components(self):

        self.setLayout(self.layout_top)

        self.frame_file_current = QGroupBox("Animation frame panels :")
        # self.groupbox_panel_left_file_current  = QGroupBox()
        #   self.groupbox_panel_right_file_current = QGroupBox()
        self.layout_file_current = QHBoxLayout()
        self.frame_file_current.setLayout(self.layout_file_current)
        self.panel_left_label_file_current  = QLabel("Left panel filename :")
        self.panel_right_label_file_current = QLabel("Right panel filename :")
        self.panel_left_file_current        = QLineEdit()
        self.panel_right_file_current       = QLineEdit()
        self.panel_left_file_current.setReadOnly(True)
        self.panel_right_file_current.setReadOnly(True)
        # self.file_current.setFocusPolicy(Qt.FocusPolicy.NoFocus)

        self.layout_panel_left_file_details  = QVBoxLayout()
        self.layout_panel_right_file_details = QVBoxLayout()

        # self.groupbox_panel_left_file_current.setLayout(self.layout_panel_left_file_details)
        # self.groupbox_panel_right_file_current.setLayout(self.layout_panel_right_file_details)

        # self.layout_file_current.addWidget(self.groupbox_panel_left_file_current)
        # self.layout_file_current.addWidget(self.groupbox_panel_right_file_current)

        self.layout_file_current.addLayout(self.layout_panel_left_file_details)
        self.layout_file_current.addLayout(self.layout_panel_right_file_details)

        # self.layout_file_current.addLayout(self.layout_panel_left_file_details)
        # self.layout_file_current.addLayout(self.layout_panel_right_file_details)

        self.layout_panel_left_file_details.addWidget(self.panel_left_label_file_current)
        self.layout_panel_left_file_details.addWidget(self.panel_left_file_current)
        self.layout_panel_right_file_details.addWidget(self.panel_right_label_file_current)
        self.layout_panel_right_file_details.addWidget(self.panel_right_file_current)

        # self.layout_top.addWidget(QLabel("Animation frame panels :"))

        self.layout_frames.addWidget(self.panel_frame_a, stretch=1)
        self.layout_frames.addWidget(self.panel_frame_b, stretch=1)
        self.layout_top.addLayout(self.layout_frames,    stretch=1)
        self.layout_top.addWidget(self.frame_file_current)
        self.layout_top.addWidget(self.panel_terminal,   stretch=1)