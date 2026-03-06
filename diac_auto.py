"""
DIAC PROFESSIONAL COUNTER - AUTO START VERSION
Camera starts immediately
"""

import cv2
import numpy as np
from ultralytics import YOLO
import time
from datetime import datetime
import os

os.environ["CUDA_VISIBLE_DEVICES"] = "-1"


class SimpleTracker:
    def __init__(self):
        self.tracks = {}
        self.next_id = 0
        self.unique_ids = set()
        self.min_hits = 5
        print("✅ Tracker Initialized")

    def calculate_iou(self, box1, box2):
        x1 = max(box1[0], box2[0])
        y1 = max(box1[1], box2[1])
        x2 = min(box1[2], box2[2])
        y2 = min(box1[3], box2[3])

        if x2 < x1 or y2 < y1:
            return 0.0

        intersection = (x2 - x1) * (y2 - y1)
        area1 = (box1[2] - box1[0]) * (box1[3] - box1[1])
        area2 = (box2[2] - box2[0]) * (box2[3] - box2[1])
        union = area1 + area2 - intersection

        return intersection / union if union > 0 else 0

    def update(self, detections):
        current_time = time.time()
        confirmed_ids = []

        for det in detections:
            best_match = None
            best_iou = 0.3

            for track_id, track in self.tracks.items():
                if track.get('active', False):
                    iou = self.calculate_iou(track['bbox'], det)
                    if iou > best_iou:
                        best_iou = iou
                        best_match = track_id

            if best_match is not None:
                self.tracks[best_match]['bbox'] = det
                self.tracks[best_match]['last_seen'] = current_time
                self.tracks[best_match]['hit_count'] = self.tracks[best_match].get(
                    'hit_count', 0) + 1
                self.tracks[best_match]['active'] = True

                if self.tracks[best_match]['hit_count'] >= self.min_hits:
                    confirmed_ids.append(best_match)
                    self.unique_ids.add(best_match)
            else:
                self.tracks[self.next_id] = {
                    'bbox': det,
                    'first_seen': current_time,
                    'last_seen': current_time,
                    'active': True,
                    'hit_count': 1
                }
                self.next_id += 1

        # Clean up old tracks
        for track_id in list(self.tracks.keys()):
            if current_time - self.tracks[track_id].get('last_seen', current_time) > 2.0:
                self.tracks[track_id]['active'] = False

        return confirmed_ids

    def get_total_unique(self):
        return len(self.unique_ids)

    def reset(self):
        self.tracks.clear()
        self.next_id = 0
        self.unique_ids.clear()
        print("🔄 Tracker reset")


class DIACAuto:
    def __init__(self):
        print("=" * 70)
        print("🔴⚪ DIAC AUTO COUNTER ⚪🔴")
        print("=" * 70)

        # Load YOLO
        print("\n📦 Loading YOLOv8...")
        self.model = YOLO('yolov8n.pt')
        self.model.to('cpu')
        print("✅ Model loaded")

        # Initialize tracker
        self.tracker = SimpleTracker()

        # Start camera immediately
        print("\n📹 Starting camera...")
        self.cap = cv2.VideoCapture(0, cv2.CAP_DSHOW)

        if not self.cap.isOpened():
            print("❌ Failed to open camera")
            exit()

        # Set properties
        self.cap.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
        self.cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)

        # Create window
        cv2.namedWindow('DIAC Counter', cv2.WINDOW_NORMAL)
        cv2.resizeWindow('DIAC Counter', 900, 700)

        # Statistics
        self.start_time = time.time()
        self.frame_count = 0
        self.peak = 0

        print("✅ Camera ready")
        print("\n🎮 Controls:")
        print("   R - Reset Counter")
        print("   Q - Quit")
        print("=" * 70)
        print("\n🎥 Counting started - Look at the camera window!")
        print("-" * 70)

    def run(self):
        """Main loop"""
        while True:
            try:
                # Read frame
                ret, frame = self.cap.read()
                if not ret:
                    print("❌ Failed to read frame")
                    break

                self.frame_count += 1

                # Run detection every 2 frames for speed
                if self.frame_count % 2 == 0:
                    results = self.model(frame, verbose=False)

                    # Get detections
                    detections = []
                    for r in results[0].boxes:
                        if int(r.cls[0]) == 0 and float(r.conf[0]) > 0.5:
                            x1, y1, x2, y2 = map(int, r.xyxy[0])
                            detections.append([x1, y1, x2, y2])

                    # Update tracker
                    confirmed_ids = self.tracker.update(detections)
                    current_count = len(confirmed_ids)

                    # Update peak
                    if current_count > self.peak:
                        self.peak = current_count
                        print(f"🔥 Peak: {self.peak}")

                    # Draw on frame
                    for i, box in enumerate(detections):
                        x1, y1, x2, y2 = box

                        if i < len(confirmed_ids):
                            # Confirmed person
                            person_id = confirmed_ids[i]
                            cv2.rectangle(frame, (x1, y1),
                                          (x2, y2), (0, 255, 0), 3)
                            cv2.putText(frame, f'ID:{person_id}', (x1, y1-10),
                                        cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 255, 0), 2)
                        else:
                            # Verifying
                            cv2.rectangle(frame, (x1, y1),
                                          (x2, y2), (0, 255, 255), 2)
                            cv2.putText(frame, '...', (x1, y1-10),
                                        cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 255, 255), 1)

                    # Add statistics
                    total = self.tracker.get_total_unique()
                    elapsed = time.time() - self.start_time
                    mins = int(elapsed // 60)
                    secs = int(elapsed % 60)

                    # Draw stats
                    cv2.rectangle(frame, (10, 10), (250, 120), (0, 0, 0), -1)
                    cv2.putText(frame, f"TOTAL: {total}", (20, 35),
                                cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 255), 2)
                    cv2.putText(frame, f"CURRENT: {current_count}", (20, 60),
                                cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2)
                    cv2.putText(frame, f"PEAK: {self.peak}", (20, 85),
                                cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 1)
                    cv2.putText(frame, f"TIME: {mins:02d}:{secs:02d}", (20, 110),
                                cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 1)

                    # Controls hint
                    cv2.putText(frame, "R:Reset Q:Quit", (frame.shape[1]-150, 30),
                                cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 1)

                    # Show frame
                    cv2.imshow('DIAC Counter', frame)

                # Handle keys - MUST click on the camera window first!
                key = cv2.waitKey(1) & 0xFF

                if key == ord('r') or key == ord('R'):
                    self.tracker.reset()
                    self.peak = 0
                    print("🔄 Counter reset")

                elif key == ord('q') or key == ord('Q'):
                    break

            except Exception as e:
                print(f"❌ Error: {e}")
                break

        self.cleanup()

    def cleanup(self):
        """Clean up"""
        self.cap.release()
        cv2.destroyAllWindows()

        total = self.tracker.get_total_unique()
        elapsed = time.time() - self.start_time
        mins = int(elapsed // 60)
        secs = int(elapsed % 60)

        print("\n" + "=" * 70)
        print("🏁 FINAL REPORT")
        print("=" * 70)
        print(f"TOTAL UNIQUE PEOPLE: {total}")
        print(f"PEAK CONCURRENT: {self.peak}")
        print(f"DURATION: {mins:02d}:{secs:02d}")
        print(f"FRAMES: {self.frame_count}")
        print("=" * 70)


if __name__ == "__main__":
    app = DIACAuto()
    app.run()
