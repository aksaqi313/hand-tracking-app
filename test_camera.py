import cv2

# Test different DroidCam URL formats
test_urls = [
    'http://192.168.95.151:4747/video',
    'http://192.168.95.151:4747/mjpegfeed',
    'http://192.168.95.151:4747/videofeed',
]

print("=" * 60)
print("TESTING DroidCam CONNECTION")
print("=" * 60)

for url in test_urls:
    print(f"\n🔍 Testing: {url}")
    cap = cv2.VideoCapture(url)
    
    if cap.isOpened():
        ret, frame = cap.read()
        if ret and frame is not None:
            print(f"✅ SUCCESS! Connected to: {url}")
            print(f"   Frame size: {frame.shape}")
            cap.release()
            print(f"\n🎉 Use this URL in your hand_tracking.py:")
            print(f"   CAMERA_SOURCE = '{url}'")
            break
        else:
            print(f"❌ Opened but couldn't read frame")
            cap.release()
    else:
        print(f"❌ Failed to open")

print("\n" + "=" * 60)
print("TROUBLESHOOTING TIPS:")
print("=" * 60)
print("1. Make sure DroidCam is running on your phone")
print("2. Check that 'WiFi Server' is STARTED (green indicator)")
print("3. Verify IP address in DroidCam matches: 192.168.95.151")
print("4. Ensure phone and PC are on the SAME WiFi network")
print("5. Try disabling Windows Firewall temporarily")
print("6. Check if port 4747 is blocked")
print("=" * 60)
