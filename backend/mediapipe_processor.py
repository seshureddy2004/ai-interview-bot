import cv2
import mediapipe as mp
import numpy as np
from typing import Dict, List

class MediaPipeProcessor:
    def __init__(self):
        self.mp_pose = mp.solutions.pose
        self.mp_hands = mp.solutions.hands
        self.mp_face_detection = mp.solutions.face_detection
        
        self.pose = self.mp_pose.Pose(
            static_image_mode=False,
            model_complexity=1,
            smooth_landmarks=True,
            min_detection_confidence=0.3
        )
        self.hands = self.mp_hands.Hands(
            static_image_mode=False,
            max_num_hands=2,
            min_detection_confidence=0.3
        )
        self.face_detection = self.mp_face_detection.FaceDetection(
            model_selection=0,
            min_detection_confidence=0.3
        )
    
    def process_frame(self, frame: np.ndarray) -> Dict:
        """Process single frame and extract pose, hand, face data"""
        try:
            frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            h, w, c = frame.shape
            
            results = {
                'pose_landmarks': [],
                'hand_landmarks': [],
                'face_detected': False,
                'confidence_scores': {}
            }
            
            # Pose detection
            try:
                pose_results = self.pose.process(frame_rgb)
                if pose_results.pose_landmarks and len(pose_results.pose_landmarks.landmark) > 0:
                    pose_data = []
                    for landmark in pose_results.pose_landmarks.landmark:
                        pose_data.append({
                            'x': float(landmark.x),
                            'y': float(landmark.y),
                            'z': float(landmark.z),
                            'visibility': float(landmark.visibility)
                        })
                    results['pose_landmarks'] = pose_data
            except Exception as e:
                print(f"⚠️ Pose detection error: {e}")
            
            # Hand detection
            try:
                hand_results = self.hands.process(frame_rgb)
                if hand_results.multi_hand_landmarks and len(hand_results.multi_hand_landmarks) > 0:
                    for hand_landmarks in hand_results.multi_hand_landmarks:
                        hand_data = []
                        for landmark in hand_landmarks.landmark:
                            hand_data.append({
                                'x': float(landmark.x),
                                'y': float(landmark.y),
                                'z': float(landmark.z)
                            })
                        results['hand_landmarks'].append(hand_data)
            except Exception as e:
                print(f"⚠️ Hand detection error: {e}")
            
            # Face detection
            try:
                face_results = self.face_detection.process(frame_rgb)
                if face_results.detections and len(face_results.detections) > 0:
                    results['face_detected'] = True
                    for detection in face_results.detections:
                        if detection.location_data.relative_bounding_box:
                            results['confidence_scores']['face_confidence'] = float(
                                detection.location_data.relative_bounding_box.width
                            )
            except Exception as e:
                print(f"⚠️ Face detection error: {e}")
            
            return results
        except Exception as e:
            print(f"⚠️ Frame processing error: {e}")
            return {
                'pose_landmarks': [],
                'hand_landmarks': [],
                'face_detected': False,
                'confidence_scores': {}
            }
    
    def process_video(self, video_path: str) -> List[Dict]:
        """Process entire video file"""
        try:
            cap = cv2.VideoCapture(video_path)
            frame_data = []
            frame_count = 0
            
            total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
            print(f"📹 Total frames to process: {total_frames}")
            
            while cap.isOpened():
                ret, frame = cap.read()
                if not ret:
                    break
                
                # Resize frame for faster processing
                frame = cv2.resize(frame, (640, 480))
                
                frame_info = self.process_frame(frame)
                frame_info['frame_number'] = frame_count
                frame_data.append(frame_info)
                frame_count += 1
                
                if frame_count % 30 == 0:
                    progress = (frame_count / total_frames) * 100
                    print(f"   Progress: {progress:.1f}% ({frame_count}/{total_frames})")
            
            cap.release()
            print(f"✅ Completed processing {frame_count} frames")
            return frame_data
        except Exception as e:
            print(f"❌ Video processing error: {e}")
            return []
    
    def analyze_gestures(self, frame_data: List[Dict]) -> Dict:
        """Analyze gesture patterns from frame data"""
        analysis = {
            'eye_contact_score': 0.0,
            'hand_movement_score': 0.0,
            'posture_score': 0.0,
            'overall_engagement': 0.0
        }
        
        if not frame_data or len(frame_data) == 0:
            print("⚠️ No frame data to analyze")
            return analysis
        
        # Eye contact score based on face detection
        face_detected_count = sum(1 for f in frame_data if f.get('face_detected', False))
        analysis['eye_contact_score'] = (face_detected_count / len(frame_data)) * 100
        
        # Hand movement score
        hand_frames = sum(1 for f in frame_data if len(f.get('hand_landmarks', [])) > 0)
        analysis['hand_movement_score'] = (hand_frames / len(frame_data)) * 100
        
        # Posture score based on pose landmarks
        pose_frames = sum(1 for f in frame_data if len(f.get('pose_landmarks', [])) > 0)
        analysis['posture_score'] = (pose_frames / len(frame_data)) * 100
        
        # Overall engagement calculation
        total = analysis['eye_contact_score'] + analysis['hand_movement_score'] + analysis['posture_score']
        analysis['overall_engagement'] = total / 300  # Normalize to 0-1
        
        print(f"📊 Gesture Analysis Results:")
        print(f"   Eye Contact: {analysis['eye_contact_score']:.2f}%")
        print(f"   Hand Movement: {analysis['hand_movement_score']:.2f}%")
        print(f"   Posture: {analysis['posture_score']:.2f}%")
        print(f"   Overall Engagement: {analysis['overall_engagement']:.2f}")
        
        return analysis