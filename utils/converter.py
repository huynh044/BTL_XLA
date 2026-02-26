from PyQt5.QtGui import QImage, QPixmap
from PyQt5.QtCore import Qt

def convert_cv_to_qt(cv_img, display_width, display_height):
    """
    Chuyển đổi numpy array (OpenCV) sang QPixmap (PyQt)
    """
    h, w, ch = cv_img.shape
    bytes_per_line = ch * w
    
    # Tạo QImage từ dữ liệu byte
    convert_to_Qt_format = QImage(cv_img.data, w, h, bytes_per_line, QImage.Format_RGB888)
    
    # Scale ảnh cho vừa khung hiển thị mà vẫn giữ tỷ lệ (Aspect Ratio)
    p = convert_to_Qt_format.scaled(display_width, display_height, Qt.KeepAspectRatio)
    
    return QPixmap.fromImage(p)