import cv2
import numpy as np

class ImageProcessor:
    # Vẫn giữ bộ nhận diện khuôn mặt Haar Cascade
    face_cascade = cv2.CascadeClassifier(cv2.data.haarcascades + 'haarcascade_frontalface_default.xml')

    @staticmethod
    def custom_rgb_to_gray(frame):
        """1. Tự code thuật toán chuyển BGR sang Xám (Không dùng cv2.cvtColor)"""
        # Công thức: Y = 0.299*R + 0.587*G + 0.114*B
        gray = np.dot(frame[..., :3], [0.114, 0.587, 0.299])
        return gray.astype(np.float32)

    @staticmethod
    def custom_sobel_edge_detection(gray, threshold):
        """2. Tự code thuật toán tìm biên Sobel (Không dùng thư viện Canny/Sobel)"""
        # Khai báo ma trận (Kernel) Sobel
        Kx = np.array([[-1, 0, 1], [-2, 0, 2], [-1, 0, 1]])
        Ky = np.array([[-1, -2, -1], [ 0, 0, 0], [ 1, 2, 1]])

        H, W = gray.shape
        # Thêm viền để nhân ma trận không bị lỗi ở mép ảnh
        padded = np.pad(gray, ((1, 1), (1, 1)), mode='edge')
        
        Gx = np.zeros_like(gray, dtype=np.float32)
        Gy = np.zeros_like(gray, dtype=np.float32)

        # Tính tích chập (Convolution) bằng Numpy Slicing thay vì dùng vòng lặp for (giúp chạy mượt không lag)
        for i in range(3):
            for j in range(3):
                Gx += padded[i:i+H, j:j+W] * Kx[i, j]
                Gy += padded[i:i+H, j:j+W] * Ky[i, j]

        # Tính độ lớn của biên theo định lý Pytago
        G = np.sqrt(Gx**2 + Gy**2)

        # Lọc biên dựa trên ngưỡng (Threshold)
        edges = np.zeros_like(G, dtype=np.uint8)
        edges[G > threshold] = 255
        
        return edges

    @staticmethod
    def process_frame(frame, lower_thresh, upper_thresh, enable_face_detect):
        """Hàm xử lý chính (Được gọi từ Camera Thread)"""
        # Resize nhẹ để đảm bảo FPS
        frame = cv2.resize(frame, (640, 480))
        
        # Gọi hàm tự code chuyển xám
        gray = ImageProcessor.custom_rgb_to_gray(frame)
        
        # Gọi hàm tự code phát hiện biên 
        # (Lấy thanh trượt Lower Threshold từ giao diện làm ngưỡng lọc biên)
        edges = ImageProcessor.custom_sobel_edge_detection(gray, lower_thresh)
        
        # Chuyển ảnh biên (1 kênh màu) sang RGB (3 kênh) để hiển thị lên App
        edges_rgb = np.zeros((480, 640, 3), dtype=np.uint8)
        
        # Tô màu xanh lá cây cho nét vẽ biên
        edges_rgb[edges == 255] = [0, 255, 0]

        # Xử lý khuôn mặt nếu Checkbox trên giao diện được bật
        face_count = 0
        if enable_face_detect:
            # Face detect yêu cầu định dạng uint8
            gray_uint8 = gray.astype(np.uint8)
            faces = ImageProcessor.face_cascade.detectMultiScale(gray_uint8, scaleFactor=1.1, minNeighbors=5, minSize=(30, 30))
            face_count = len(faces)
            
            for (x, y, w, h) in faces:
                cv2.rectangle(edges_rgb, (x, y), (x+w, y+h), (0, 0, 255), 2)
                cv2.putText(edges_rgb, "Face", (x, y-10), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 0, 255), 1)

        return edges_rgb, face_count