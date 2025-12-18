import cv2

class VideoReader:
    def __init__(self, video_path):
        self.cap = cv2.VideoCapture(video_path)

    def read(self):
        """
        Return:
        - ret (bool)
        - frame (BGR image)
        """
        if not self.cap.isOpened():
            return False, None

        ret, frame = self.cap.read()
        if not ret:
            # ulang dari awal kalau habis
            self.cap.set(cv2.CAP_PROP_POS_FRAMES, 0)
            ret, frame = self.cap.read()

        return ret, frame

    def release(self):
        if self.cap:
            self.cap.release()
