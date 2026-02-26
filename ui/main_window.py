from PyQt5.QtWidgets import (QMainWindow, QWidget, QLabel, QVBoxLayout, 
                             QHBoxLayout, QSlider, QGroupBox, QCheckBox) # Thêm QCheckBox
from PyQt5.QtCore import Qt
from threads.camera_thread import CameraThread
from utils.converter import convert_cv_to_qt

class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("AI Edge Detection & Face Counting")
        self.resize(1000, 700)
        
        self.setStyleSheet("""
            QMainWindow { background-color: #2b2b2b; }
            QLabel { color: white; font-weight: bold; }
            QGroupBox { color: white; border: 1px solid #555; margin-top: 10px; border-radius: 5px; }
            QGroupBox::title { subcontrol-origin: margin; left: 10px; padding: 0 5px; }
            QCheckBox { color: white; spacing: 5px; }
            QCheckBox::indicator { width: 18px; height: 18px; }
        """)

        self.setup_ui()

        self.thread = CameraThread()
        self.thread.change_pixmap_signal.connect(self.update_image)
        # Kết nối tín hiệu số người đếm được
        self.thread.update_info_signal.connect(self.update_count_info)
        self.thread.start()

    def setup_ui(self):
        self.central_widget = QWidget()
        self.setCentralWidget(self.central_widget)
        self.main_layout = QHBoxLayout(self.central_widget)

        # 1. Video Area
        self.video_layout = QVBoxLayout() # Layout con để chứa video + thông tin đếm
        
        self.image_label = QLabel("Loading...")
        self.image_label.setAlignment(Qt.AlignCenter)
        self.image_label.setStyleSheet("background-color: black; border: 2px solid #444;")
        self.image_label.setMinimumSize(640, 480)
        
        # Label hiển thị số người
        self.info_label = QLabel("")
        self.info_label.setAlignment(Qt.AlignCenter)
        self.info_label.setStyleSheet("font-size: 18px; color: #00ff00; padding: 10px;")

        self.video_layout.addWidget(self.image_label)
        self.video_layout.addWidget(self.info_label)
        self.main_layout.addLayout(self.video_layout, stretch=3)

        # 2. Controls Area
        self.controls_layout = QVBoxLayout()
        self.create_controls()
        self.main_layout.addLayout(self.controls_layout, stretch=1)

    def create_controls(self):
        # Group Canny
        group_canny = QGroupBox("Cấu hình Canny")
        layout_canny = QVBoxLayout()

        self.lbl_lower = QLabel("Lower: 50")
        self.slider_lower = QSlider(Qt.Horizontal)
        self.slider_lower.setRange(0, 255)
        self.slider_lower.setValue(50)
        self.slider_lower.valueChanged.connect(self.update_thread_params)

        self.lbl_upper = QLabel("Upper: 150")
        self.slider_upper = QSlider(Qt.Horizontal)
        self.slider_upper.setRange(0, 255)
        self.slider_upper.setValue(150)
        self.slider_upper.valueChanged.connect(self.update_thread_params)

        layout_canny.addWidget(self.lbl_lower)
        layout_canny.addWidget(self.slider_lower)
        layout_canny.addWidget(self.lbl_upper)
        layout_canny.addWidget(self.slider_upper)
        group_canny.setLayout(layout_canny)

        # Group Face Detect
        group_face = QGroupBox("Chức năng mở rộng")
        layout_face = QVBoxLayout()
        
        self.chk_face = QCheckBox("Bật đếm người (Haar Cascade)")
        self.chk_face.stateChanged.connect(self.toggle_face)
        
        layout_face.addWidget(self.chk_face)
        group_face.setLayout(layout_face)
        
        self.controls_layout.addWidget(group_canny)
        self.controls_layout.addWidget(group_face)
        self.controls_layout.addStretch()

    def update_thread_params(self):
        l = self.slider_lower.value()
        u = self.slider_upper.value()
        self.lbl_lower.setText(f"Lower: {l}")
        self.lbl_upper.setText(f"Upper: {u}")
        self.thread.update_params(l, u)

    def toggle_face(self, state):
        """Gửi lệnh bật/tắt detect face sang thread"""
        is_checked = (state == Qt.Checked)
        self.thread.toggle_face_detection(is_checked)

    def update_image(self, cv_img):
        qt_img = convert_cv_to_qt(cv_img, self.image_label.width(), self.image_label.height())
        self.image_label.setPixmap(qt_img)

    def update_count_info(self, count):
        """Cập nhật dòng chữ thông báo số người"""
        if count >= 0:
            self.info_label.setText(f"👥 Số người phát hiện: {count}")
        else:
            self.info_label.setText("")

    def closeEvent(self, event):
        self.thread.stop()
        event.accept()