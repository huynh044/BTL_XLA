import cv2
from PyQt5.QtCore import QThread, pyqtSignal
from core.image_processor import ImageProcessor

class CameraThread(QThread):
    change_pixmap_signal = pyqtSignal(object) 
    update_info_signal = pyqtSignal(int) # Signal mới: Gửi số người đếm được về UI

    def __init__(self):
        super().__init__()
        self._run_flag = True
        self.lower = 50
        self.upper = 150
        self.enable_face = False # Mặc định tắt để đỡ lag

    def run(self):
        cap = cv2.VideoCapture(0, cv2.CAP_DSHOW)
        
        if not cap.isOpened():
            print("❌ Lỗi Camera")
            return

        while self._run_flag:
            ret, frame = cap.read()
            if ret:
                # Gọi hàm xử lý mới (nhận về cả ảnh và số lượng mặt)
                processed_frame, count = ImageProcessor.process_frame(
                    frame, self.lower, self.upper, self.enable_face
                )
                
                # Gửi dữ liệu đi
                self.change_pixmap_signal.emit(processed_frame)
                
                # Chỉ gửi số đếm nếu đang bật chức năng tìm mặt
                if self.enable_face:
                    self.update_info_signal.emit(count)
                else:
                    self.update_info_signal.emit(-1) # -1 nghĩa là đang tắt
            
            self.msleep(30)
        
        cap.release()

    def update_params(self, lower, upper):
        self.lower = lower
        self.upper = upper

    def toggle_face_detection(self, is_enabled):
        """Hàm bật tắt chế độ đếm người"""
        self.enable_face = is_enabled

    def stop(self):
        self._run_flag = False
        self.wait()