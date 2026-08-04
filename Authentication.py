import cv2

class FaceHandAssociation:
    def __init__(self):
        # Load the face detection model
        self.face_cascade = cv2.CascadeClassifier(
            cv2.data.haarcascades + 'haarcascade_frontalface_default.xml'
        )
        self.authorized_face_bbox = None
        self.association_zone = None

    def detect_face(self, frame):
        """Detects faces and locks the first detected one."""
        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        faces = self.face_cascade.detectMultiScale(gray, 1.1, 5)

        if self.authorized_face_bbox is None and len(faces) > 0:
            self.authorized_face_bbox = faces[0]
            x, y, w, h = self.authorized_face_bbox

            # Define association zone below the face (wider and lower)
            assoc_x = x - w // 2
            assoc_y = y + h
            assoc_w = w * 2
            assoc_h = int(h * 1.5)
            self.association_zone = (assoc_x, assoc_y, assoc_w, assoc_h)
            print("Face locked. Association zone:", self.association_zone)

        return self.authorized_face_bbox, self.association_zone

    def is_hand_near_face(self, hand_bbox):
        """Checks if the hand is inside or overlapping with association zone."""
        if self.association_zone is None:
            return False

        hx, hy, hw, hh = hand_bbox
        ax, ay, aw, ah = self.association_zone

        # Overlap check
        if (hx + hw < ax) or (hx > ax + aw) or (hy + hh < ay) or (hy > ay + ah):
            return False
        return True

    def draw_zones(self, frame, hand_bboxes=[]):
        """Draws face, association zone, and hands with labels."""
        # Draw face and zone
        if self.authorized_face_bbox is not None:
            x, y, w, h = self.authorized_face_bbox
            cv2.rectangle(frame, (x, y), (x+w, y+h), (0,255,0), 2)
            if self.association_zone:
                ax, ay, aw, ah = self.association_zone
                cv2.rectangle(frame, (ax, ay), (ax+aw, ay+ah), (255, 255, 0), 2)

        # Draw hands
        for hb in hand_bboxes:
            color = (0, 255, 0) if self.is_hand_near_face(hb) else (0, 0, 255)
            label = "Authorized Hand" if color == (0, 255, 0) else "Ignored Hand"
            cv2.rectangle(frame, (hb[0], hb[1]), (hb[0]+hb[2], hb[1]+hb[3]), color, 3)
            cv2.putText(frame, label, (hb[0], hb[1]-10),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.7, color, 2)

        return frame
