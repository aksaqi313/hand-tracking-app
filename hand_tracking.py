import cv2
import mediapipe as mp
import time

# ==================== CAMERA CONFIGURATION ====================
# Choose your camera source by uncommenting ONE option below:

# ✅ Option 1: Laptop/PC Webcam (Default - Works on all computers)
# CAMERA_SOURCE = 0  # Disabled - using mobile camera instead

# 🔴 ACTIVE: Your Mobile Camera (DroidCam - Virtual Camera)
# Make sure DroidCam is connected via the DroidCam Client on your PC
CAMERA_SOURCE = 1  # DroidCam virtual camera

# Alternative: Direct WiFi streaming (if virtual camera doesn't work)
# CAMERA_SOURCE = 'http://192.168.95.151:4747/video'

# 📱 ANDROID OPTIONS:

# Option 2A: IP Webcam (Android - WiFi)
# Download: https://play.google.com/store/apps/details?id=com.pas.webcam
# Steps: 
#   1. Install "IP Webcam" app from Play Store
#   2. Open the app and scroll down, tap "Start Server"
#   3. Note the IP address shown (e.g., http://192.168.1.5:8080)
#   4. Replace the URL below with your IP address (keep /video at the end)
# CAMERA_SOURCE = 'http://192.168.1.5:8080/video'

# Option 2B: DroidCam (Android - WiFi or USB)
# Download: https://play.google.com/store/apps/details?id=com.dev47apps.droidcam
# Steps:
#   1. Install DroidCam on your phone AND PC (download from www.dev47apps.com)
#   2. Open the app on both devices
#   3a. For WiFi: Use the virtual camera (usually index 1 or 2)
#   3b. For USB: Connect phone via USB, enable USB debugging, use index 1
# CAMERA_SOURCE = 1  # Try 1, 2, or 3 if this doesn't work

# Option 2C: iVCam (Android/iOS - WiFi or USB)
# Download Android: https://play.google.com/store/apps/details?id=com.e2esoft.ivcam
# Steps:
#   1. Install iVCam on phone and PC (download PC client from www.e2esoft.com)
#   2. Connect phone and PC to same WiFi OR connect via USB
#   3. Virtual camera will appear (usually index 1 or 2)
# CAMERA_SOURCE = 1  # Try 1 or 2

# 🍎 iOS (iPhone/iPad) OPTIONS:

# Option 3A: iVCam (iOS - WiFi or USB) - RECOMMENDED for iOS
# Download: https://apps.apple.com/us/app/ivcam-webcam/id1164464478
# Steps:
#   1. Install iVCam on iPhone and PC (download PC client from www.e2esoft.com)
#   2. Connect to same WiFi OR connect via USB cable
#   3. Launch app on both devices - virtual camera appears automatically
#   4. Use virtual camera index (try 1 or 2)
# CAMERA_SOURCE = 1  # Virtual camera index
# OR for direct streaming (if supported):
# CAMERA_SOURCE = 'http://YOUR_IPHONE_IP:8080/video'

# Option 3B: EpocCam by Elgato (iOS/Android - WiFi or USB)
# Download: https://apps.apple.com/us/app/epoccam-webcam-for-mac-and-pc/id435355256
# Steps:
#   1. Install EpocCam on iPhone/iPad
#   2. Install EpocCam drivers on PC (from www.elgato.com/epoccam)
#   3. Connect via WiFi or USB
#   4. Virtual camera appears (usually index 1 or 2)
# CAMERA_SOURCE = 1  # Try 1 or 2

# Option 3C: Camo (iOS/Android - WiFi or USB)
# Download: https://apps.apple.com/us/app/camo-webcam-for-mac-and-pc/id1514199064
# Steps:
#   1. Install Camo app on phone
#   2. Install Camo Studio on PC (from reincubate.com/camo)
#   3. Connect via WiFi or USB
#   4. Virtual camera appears automatically
# CAMERA_SOURCE = 1  # Try 1 or 2

# Option 3D: Iriun Webcam (iOS/Android - WiFi or USB)
# Download iOS: https://apps.apple.com/app/iriun-webcam/id1439948830
# Download Android: https://play.google.com/store/apps/details?id=com.jacksoftw.webcam
# Steps:
#   1. Install Iriun on phone and PC (download from iriun.com)
#   2. Connect to same WiFi OR USB
#   3. Virtual camera appears (index 1 or 2)
# CAMERA_SOURCE = 1  # Try 1 or 2

# 🎥 OTHER OPTIONS:

# Option 4: External USB Webcam (HD Camera, etc.)
# Just plug in your USB webcam and use index 1 or 2
# CAMERA_SOURCE = 2  # Try different numbers: 1, 2, 3, etc.

# Option 5: Custom RTSP/HTTP Stream (Advanced)
# For custom IP camera streams or RTSP sources
# CAMERA_SOURCE = 'rtsp://username:password@192.168.1.10:554/stream1'
# CAMERA_SOURCE = 'http://192.168.1.20:8080/stream.mjpg'

# ==============================================================

def try_camera_sources(sources):
    """Try multiple camera sources and return the first one that works"""
    for source in sources:
        print(f"Trying camera source: {source}")
        cap = cv2.VideoCapture(source)
        
        if cap.isOpened():
            # Test if we can actually read a frame
            ret, frame = cap.read()
            if ret and frame is not None:
                print(f"✓ Successfully connected to camera: {source}")
                return cap
            else:
                cap.release()
        
        print(f"✗ Failed to connect to: {source}")
    
    return None

# Try to open the camera with fallback options
camera_sources = [CAMERA_SOURCE, 0, 1, 2]  # Try primary source, then fallbacks
cap = try_camera_sources(camera_sources)

# Check if any camera source worked
if cap is None or not cap.isOpened():
    print("\n" + "="*50)
    print("ERROR: Could not open any camera source!")
    print("="*50)
    print("\nTroubleshooting:")
    print("1. For laptop webcam: Make sure no other app is using it")
    print("2. For IP Webcam:")
    print("   - Install 'IP Webcam' app on your phone")
    print("   - Start the server in the app")
    print("   - Update CAMERA_SOURCE with your phone's IP")
    print("   - Make sure phone and PC are on the same WiFi")
    print("3. For USB camera: Try changing CAMERA_SOURCE to 1 or 2")
    print("="*50 + "\n")
    exit()

mpHands = mp.solutions.hands
# Increased detection confidence for better accuracy and stability
hands = mpHands.Hands(
    max_num_hands=2,
    min_detection_confidence=0.75,  # Higher threshold for more stable detection
    min_tracking_confidence=0.75     # Better tracking stability
)
mpDraw = mp.solutions.drawing_utils

pTime = 0
cTime = 0

# ==================== VIDEO RECORDING SETUP ====================
import datetime
recording = False
video_writer = None
output_filename = None

def start_recording(frame_width, frame_height):
    """Start recording the video output"""
    global video_writer, output_filename, recording
    
    # Create filename with timestamp
    timestamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
    output_filename = f"hand_tracking_recording_{timestamp}.mp4"
    
    # Define codec and create VideoWriter object
    # Using MP4V codec for .mp4 files (widely compatible)
    fourcc = cv2.VideoWriter_fourcc(*'mp4v')
    fps = 20.0  # Recording FPS
    video_writer = cv2.VideoWriter(output_filename, fourcc, fps, (frame_width, frame_height))
    
    if video_writer.isOpened():
        recording = True
        print(f"\n🔴 RECORDING STARTED - Saving to: {output_filename}")
        print("Press 'R' again to stop recording\n")
        return True
    else:
        print("\n❌ ERROR: Could not start recording!")
        return False

def stop_recording():
    """Stop the recording and save the file"""
    global video_writer, recording, output_filename
    
    if video_writer is not None:
        video_writer.release()
        video_writer = None
        recording = False
        print(f"\n✅ RECORDING STOPPED - Video saved as: {output_filename}\n")
    
print("\n" + "="*60)
print("📹 VIDEO RECORDING CONTROLS:")
print("="*60)
print("Press 'R' - Start/Stop Recording")
print("Press 'Q' - Quit Application")
print("="*60 + "\n")

# Tip IDs for each finger
tipIds = [4, 8, 12, 16, 20]

def calculate_angle(p1, p2, p3):
    """
    Calculate angle at point p2 formed by points p1-p2-p3
    Returns angle in degrees (0-180)
    """
    import math
    
    # Get coordinates (p = [id, x, y])
    x1, y1 = p1[1], p1[2]
    x2, y2 = p2[1], p2[2]
    x3, y3 = p3[1], p3[2]
    
    # Calculate vectors
    v1 = [x1 - x2, y1 - y2]
    v2 = [x3 - x2, y3 - y2]
    
    # Calculate dot product and magnitudes
    dot_product = v1[0] * v2[0] + v1[1] * v2[1]
    mag1 = math.sqrt(v1[0]**2 + v1[1]**2)
    mag2 = math.sqrt(v2[0]**2 + v2[1]**2)
    
    # Avoid division by zero
    if mag1 == 0 or mag2 == 0:
        return 0
    
    # Calculate angle
    cos_angle = dot_product / (mag1 * mag2)
    cos_angle = max(-1, min(1, cos_angle))  # Clamp to [-1, 1]
    angle = math.acos(cos_angle)
    
    return math.degrees(angle)


def get_hand_orientation(lmList):
    """
    Detect if hand is facing forward/backward (valid) or rotated sideways (invalid)
    Returns True if hand orientation is valid for counting
    """
    import math
    
    if len(lmList) < 21:
        return False
    
    # Get key landmarks: wrist(0), index MCP(5), pinky MCP(17)
    wrist = lmList[0]
    index_mcp = lmList[5]
    pinky_mcp = lmList[17]
    
    # Calculate hand width (distance between index and pinky MCP)
    hand_width = math.sqrt((index_mcp[1] - pinky_mcp[1])**2 + (index_mcp[2] - pinky_mcp[2])**2)
    
    # Calculate hand length (average distance from wrist to finger MCPs)
    middle_mcp = lmList[9]
    hand_length = math.sqrt((middle_mcp[1] - wrist[1])**2 + (middle_mcp[2] - wrist[2])**2)
    
    # If hand is rotated sideways, width appears larger relative to length
    # Valid orientation: width/length ratio should be reasonable (< 1.2)
    if hand_length == 0:
        return False
    
    width_to_length_ratio = hand_width / hand_length
    
    # Also check if fingers are clearly visible by checking middle finger alignment
    middle_tip = lmList[12]
    finger_visibility = math.sqrt((middle_tip[1] - middle_mcp[1])**2 + (middle_tip[2] - middle_mcp[2])**2)
    
    # Hand is valid if:
    # 1. Width/length ratio is reasonable (not too wide = rotated)
    # 2. Fingers extend clearly from palm
    is_valid = width_to_length_ratio < 1.2 and finger_visibility > hand_width * 0.3
    
    return is_valid


def is_finger_straight(lmList, mcp_id, pip_id, dip_id, tip_id):
    """
    Check if a finger is fully straight by calculating angles at joints
    A straight finger should have angles close to 180° at PIP and DIP joints
    """
    import math
    
    # Calculate angle at PIP joint (MCP -> PIP -> DIP)
    angle_pip = calculate_angle(lmList[mcp_id], lmList[pip_id], lmList[dip_id])
    
    # Calculate angle at DIP joint (PIP -> DIP -> TIP)
    angle_dip = calculate_angle(lmList[pip_id], lmList[dip_id], lmList[tip_id])
    
    # Finger is straight if both angles are > 160° (strict but practical)
    # Higher threshold = more strict (requires straighter fingers)
    STRAIGHTNESS_THRESHOLD = 160
    
    is_straight = angle_pip > STRAIGHTNESS_THRESHOLD and angle_dip > STRAIGHTNESS_THRESHOLD
    
    return is_straight


def distance(p1, p2):
    """Calculate Euclidean distance between two points"""
    import math
    return math.sqrt((p1[1] - p2[1])**2 + (p1[2] - p2[2])**2)


def is_thumb_straight(lmList):
    """
    Check if thumb is extended using simpler angle check
    Thumb landmarks: 1(CMC), 2(MCP), 3(IP), 4(Tip)
    """
    import math
    
    # Calculate angle at IP joint (landmarks 2-3-4)
    angle_ip = calculate_angle(lmList[2], lmList[3], lmList[4])
    
    # Thumb is extended if angle at IP joint is > 140° (more lenient)
    THUMB_STRAIGHTNESS_THRESHOLD = 140
    
    is_straight = angle_ip > THUMB_STRAIGHTNESS_THRESHOLD
    
    return is_straight


def countFingers(lmList, handedness, landmark_list=None):
    """
    Count fingers using STRICT detection:
    - Only count fully open and straight fingers
    - Angle-based straightness validation (160° threshold)
    - Thumb angle validation (140° threshold)
    - Hand orientation checking
    - Strict distance thresholds (1.6x for fingers, 1.1x for thumb)
    
    Returns: (total_count, fingers_list)
        - total_count: number of fingers up
        - fingers_list: [thumb, index, middle, ring, pinky] (1=up, 0=down)
    """
    if len(lmList) == 0:
        return 0, [0, 0, 0, 0, 0]
    
    import math
    
    # Check hand orientation - only count if hand is facing forward/backward
    if not get_hand_orientation(lmList):
        return 0, [0, 0, 0, 0, 0]  # Hand is rotated sideways or not clearly visible
    
    fingers = []
    
    # ============ THUMB DETECTION (STRICT) ============
    # Get palm center (approximate using wrist and middle MCP)
    palm_center_x = (lmList[0][1] + lmList[9][1]) / 2
    palm_center_y = (lmList[0][2] + lmList[9][2]) / 2
    palm_center = [0, palm_center_x, palm_center_y]
    
    # Calculate distances from palm center
    thumb_tip_to_palm = distance(lmList[4], palm_center)
    thumb_ip_to_palm = distance(lmList[3], palm_center)
    
    # Thumb must be:
    # 1. Straight (angle check at 140°)
    # 2. Extended from palm (distance check)
    if is_thumb_straight(lmList) and thumb_tip_to_palm > thumb_ip_to_palm * 1.1:
        fingers.append(1)
    else:
        fingers.append(0)
    
    # ============ INDEX FINGER (STRICT) ============
    # Check straightness using angle validation (160° threshold)
    if is_finger_straight(lmList, 5, 6, 7, 8):
        # Also verify with distance (strict threshold 1.6x)
        index_tip_dist = distance(lmList[8], lmList[5])
        index_pip_dist = distance(lmList[6], lmList[5])
        if index_tip_dist > index_pip_dist * 1.6:
            fingers.append(1)
        else:
            fingers.append(0)
    else:
        fingers.append(0)
    
    # ============ MIDDLE FINGER (STRICT) ============
    if is_finger_straight(lmList, 9, 10, 11, 12):
        middle_tip_dist = distance(lmList[12], lmList[9])
        middle_pip_dist = distance(lmList[10], lmList[9])
        if middle_tip_dist > middle_pip_dist * 1.6:
            fingers.append(1)
        else:
            fingers.append(0)
    else:
        fingers.append(0)
    
    # ============ RING FINGER (STRICT) ============
    if is_finger_straight(lmList, 13, 14, 15, 16):
        ring_tip_dist = distance(lmList[16], lmList[13])
        ring_pip_dist = distance(lmList[14], lmList[13])
        if ring_tip_dist > ring_pip_dist * 1.6:
            fingers.append(1)
        else:
            fingers.append(0)
    else:
        fingers.append(0)
    
    # ============ PINKY FINGER (STRICT) ============
    if is_finger_straight(lmList, 17, 18, 19, 20):
        pinky_tip_dist = distance(lmList[20], lmList[17])
        pinky_pip_dist = distance(lmList[18], lmList[17])
        if pinky_tip_dist > pinky_pip_dist * 1.6:
            fingers.append(1)
        else:
            fingers.append(0)
    else:
        fingers.append(0)
    
    return fingers.count(1), fingers

# Create a resizable window
cv2.namedWindow("Hand & Finger Counter", cv2.WINDOW_NORMAL)
cv2.resizeWindow("Hand & Finger Counter", 640, 480)

# Stability tracking for smoother counting
STABILITY_FRAMES = 3  # Require stable detection for 3 consecutive frames (faster response)
finger_count_buffer = []
stable_finger_count = 0
stable_hand_count = 0

while True:
    success, img = cap.read()
    
    # Check if frame was read successfully
    if not success or img is None:
        print("Error: Failed to capture frame from webcam")
        break
    
    img = cv2.flip(img, 1)
    imgRGB = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
    results = hands.process(imgRGB)

    totalFingers = 0
    handCount = 0
    hand_info_list = []  # Store info for each detected hand
    
    if results.multi_hand_landmarks:
        handCount = len(results.multi_hand_landmarks)
        
        for handIdx, handLms in enumerate(results.multi_hand_landmarks):
            lmList = []
            
            # Get handedness (Left or Right)
            handedness = results.multi_handedness[handIdx].classification[0].label
            
            for id, lm in enumerate(handLms.landmark):
                h, w, c = img.shape
                cx, cy = int(lm.x * w), int(lm.y * h)
                lmList.append([id, cx, cy])

            # Draw hand landmarks
            mpDraw.draw_landmarks(img, handLms, mpHands.HAND_CONNECTIONS)
            
            # Count fingers for this hand and get individual finger states
            fingersUp, finger_states = countFingers(lmList, handedness)
            totalFingers += fingersUp
            
            # Store hand info for display
            hand_info_list.append({
                'lmList': lmList,
                'handedness': handedness,
                'finger_states': finger_states,
                'fingers_up': fingersUp
            })
    
    # ============ STABILITY BUFFER ============
    # Only update the displayed count if it's stable for multiple frames
    finger_count_buffer.append(totalFingers)
    
    # Keep only the last STABILITY_FRAMES readings
    if len(finger_count_buffer) > STABILITY_FRAMES:
        finger_count_buffer.pop(0)
    
    # Check if all recent readings are the same (stable)
    if len(finger_count_buffer) == STABILITY_FRAMES:
        if all(count == finger_count_buffer[0] for count in finger_count_buffer):
            # All readings are the same - update the stable count
            stable_finger_count = finger_count_buffer[0]
            stable_hand_count = handCount
    
    # Use stable counts for display (prevents flickering)
    display_finger_count = stable_finger_count
    display_hand_count = stable_hand_count
    
    # ============ DRAW FINGER NAMES & HAND LABELS ============
    # Display finger names above each fingertip
    finger_names = ['Thumb', 'Index', 'Middle', 'Ring', 'Pinky']
    finger_tip_ids = [4, 8, 12, 16, 20]  # Landmark IDs for fingertips
    
    for hand_info in hand_info_list:
        lmList = hand_info['lmList']
        handedness = hand_info['handedness']
        finger_states = hand_info['finger_states']
        
        # Draw hand type (Left/Right) near wrist
        if len(lmList) > 0:
            wrist_x, wrist_y = lmList[0][1], lmList[0][2]
            
            # Determine background color based on hand
            hand_bg_color = (255, 200, 100) if handedness == "Right" else (100, 200, 255)
            hand_text_color = (0, 0, 139)  # Dark blue
            
            # Draw hand label with background
            label_text = f"{handedness} Hand"
            font_scale = w / 800
            thickness = 2
            
            # Get text size for background rectangle
            (text_width, text_height), baseline = cv2.getTextSize(
                label_text, cv2.FONT_HERSHEY_SIMPLEX, font_scale, thickness
            )
            
            # Draw background rectangle
            padding = 5
            label_x = wrist_x - text_width // 2
            label_y = wrist_y + int(h * 0.08)
            
            cv2.rectangle(img, 
                         (label_x - padding, label_y - text_height - padding),
                         (label_x + text_width + padding, label_y + baseline + padding),
                         hand_bg_color, cv2.FILLED)
            
            # Draw hand label text
            cv2.putText(img, label_text, (label_x, label_y), 
                       cv2.FONT_HERSHEY_SIMPLEX, font_scale, hand_text_color, thickness)
        
        # Draw finger names above each fingertip
        for idx, (finger_name, tip_id) in enumerate(zip(finger_names, finger_tip_ids)):
            if len(lmList) > tip_id:
                # Get fingertip coordinates
                tip_x, tip_y = lmList[tip_id][1], lmList[tip_id][2]
                
                # Check if this finger is up (from finger_states)
                is_finger_up = finger_states[idx] == 1
                
                # Color code: Green if finger is up (counted), Red if down
                if is_finger_up:
                    text_color = (0, 255, 0)  # Green - finger is UP/OPEN
                    bg_color = (0, 100, 0)     # Dark green background
                else:
                    text_color = (100, 100, 100)  # Gray - finger is DOWN/CLOSED
                    bg_color = (40, 40, 40)       # Dark gray background
                
                # Responsive font size
                font_scale = w / 1200
                thickness = max(1, int(w / 800))
                
                # Get text size for background
                (text_w, text_h), baseline = cv2.getTextSize(
                    finger_name, cv2.FONT_HERSHEY_SIMPLEX, font_scale, thickness
                )
                
                # Position text above fingertip
                text_x = tip_x - text_w // 2
                text_y = tip_y - 15
                
                # Draw background rectangle
                padding = 3
                cv2.rectangle(img,
                             (text_x - padding, text_y - text_h - padding),
                             (text_x + text_w + padding, text_y + baseline + padding),
                             bg_color, cv2.FILLED)
                
                # Draw finger name
                cv2.putText(img, finger_name, (text_x, text_y),
                           cv2.FONT_HERSHEY_SIMPLEX, font_scale, text_color, thickness)

    
    # Get frame dimensions for responsive design
    h, w, c = img.shape
    
    # Calculate responsive sizes (as percentages of width/height)
    box_width = int(w * 0.15)  # 15% of width
    box_height = int(h * 0.15)  # 15% of height
    margin = int(w * 0.02)  # 2% margin
    
    # Responsive font sizes
    num_font_size = int(w / 200)  # Scales with width
    label_font_size = w / 500
    fps_font_size = w / 320
    
    # Display total finger count (responsive box) - USING STABLE COUNT
    finger_y = int(h * 0.3)
    cv2.rectangle(img, (margin, finger_y), (margin + box_width, finger_y + box_height), 
                  (0, 255, 0), cv2.FILLED)
    cv2.putText(img, str(display_finger_count), (margin + int(box_width * 0.25), finger_y + int(box_height * 0.7)), 
                cv2.FONT_HERSHEY_PLAIN, num_font_size, (255, 0, 0), max(1, int(num_font_size * 1.2)))
    
    # Display "Fingers" label
    cv2.putText(img, "Fingers", (margin + 5, finger_y - 10), cv2.FONT_HERSHEY_PLAIN, 
                label_font_size, (255, 255, 255), 2)
    
    # Display hand count (responsive box) - USING STABLE COUNT

    hand_y = finger_y + box_height + int(h * 0.05)
    cv2.rectangle(img, (margin, hand_y), (margin + box_width, hand_y + box_height), 
                  (255, 165, 0), cv2.FILLED)
    cv2.putText(img, str(display_hand_count), (margin + int(box_width * 0.35), hand_y + int(box_height * 0.7)), 
                cv2.FONT_HERSHEY_PLAIN, int(num_font_size * 0.8), (0, 0, 255), max(1, int(num_font_size)))
    cv2.putText(img, "Hands", (margin + 10, hand_y - 10), cv2.FONT_HERSHEY_PLAIN, 
                label_font_size, (255, 255, 255), 2)

    # Display FPS (responsive)
    cTime = time.time()
    fps = 1 / (cTime - pTime)
    pTime = cTime

    cv2.putText(img, f'FPS: {int(fps)}', (10, int(h * 0.07)), cv2.FONT_HERSHEY_PLAIN, 
                fps_font_size, (255, 0, 255), 2)
    
    # Display recording status if recording is active
    if recording:
        # Blinking red "REC" indicator
        if int(cTime * 2) % 2 == 0:  # Blink every 0.5 seconds
            rec_text = "● REC"
            cv2.putText(img, rec_text, (w - 150, 40), cv2.FONT_HERSHEY_SIMPLEX, 
                       1.0, (0, 0, 255), 3)
        
        # Write frame to video file
        if video_writer is not None and video_writer.isOpened():
            video_writer.write(img)

    cv2.imshow("Hand & Finger Counter", img)
    key = cv2.waitKey(1) & 0xFF
    
    # Handle recording toggle (R key)
    if key == ord('r') or key == ord('R'):
        if not recording:
            # Start recording
            start_recording(w, h)
        else:
            # Stop recording
            stop_recording()
    
    # Handle quit (Q key)
    if key == ord('q') or key == ord('Q'):
        break

# Cleanup: Stop recording if still active
if recording:
    stop_recording()

cap.release()
cv2.destroyAllWindows()

