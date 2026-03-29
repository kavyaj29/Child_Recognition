import requests
import time
import sys

URL = "http://localhost:8080/api/v1/detections"

def send_payload(isolated=True, duration=0, cam_id="CAM-TEST", bbox=[10, 20, 100, 200]):
    ts = time.time()
    payload = {
        "camera_id": cam_id,
        "timestamp": ts,
        "child_bbox": bbox,
        "nearest_adult_distance": 350.5 if isolated else 50.0,
        "isolated": isolated,
        "isolation_start": ts - duration if isolated else None
    }
    
    try:
        r = requests.post(URL, json=payload)
        r.raise_for_status()
        print(f"✅ Success! Status: {r.json().get('alertStatus', 'UNKNOWN')}")
        return True
    except Exception as e:
        print(f"❌ Failed: {e}")
        if 'r' in locals():
            print(f"Response: {r.text}")
        return False

print("Testing un-isolated child...")
send_payload(isolated=False)

print("\nTesting 1-second isolated child (Should be PENDING)...")
send_payload(isolated=True, duration=1)

print("\nWaiting 6 seconds for server-side timer to exceed threshold...")
time.sleep(6)

print("\nTesting 6-second isolated child (Should be SENT)...")
send_payload(isolated=True, duration=6)
