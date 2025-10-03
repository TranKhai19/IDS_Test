import asyncio
from scapy.all import sniff
from collections import defaultdict
import time
import aiohttp
import json
from datetime import datetime
from api_server import send_websocket_alert  # Import hàm gửi cảnh báo từ api_server.py

INTERFACE = 'eth0'  # Trong WSL, dùng 'eth0' (kiểm tra bằng ip addr show)
API_URL = 'http://0.0.0.0:8000/predict'
ALERT_THRESHOLD = 0.7

flows = defaultdict(list)
capture_start = time.time()

def extract_features(flow_packets):
    if not flow_packets:
        return None
    start_time = min(p.time for p in flow_packets)
    end_time = max(p.time for p in flow_packets)
    duration = end_time - start_time
    # Giả sử fwd từ src (đơn giản hóa)
    fwd_bytes = sum(len(p) for p in flow_packets if p.src == flow_packets[0].src)
    bwd_bytes = sum(len(p) for p in flow_packets if p.dst == flow_packets[0].src)
    total_fwd_packets = sum(1 for p in flow_packets if p.src == flow_packets[0].src)
    total_bwd_packets = len(flow_packets) - total_fwd_packets
    features = {
        'Flow Duration': duration,
        'Total Fwd Packets': total_fwd_packets,
        'Total Bwd Packets': total_bwd_packets,
        'Total Length of Fwd Packets': fwd_bytes,
        'Total Length of Bwd Packets': bwd_bytes,
        'Flow Bytes/s': (fwd_bytes + bwd_bytes) / duration if duration > 0 else 0,
        # Thêm features khác từ training_columns.pkl nếu cần
    }
    return features

def packet_handler(packet):
    if packet.haslayer('IP'):
        src, dst = packet['IP'].src, packet['IP'].dst
        flow_id = (src, dst, packet['IP'].proto)
        flows[flow_id].append(packet)

async def send_to_api_and_alert(features):
    payload = {'features': features}
    async with aiohttp.ClientSession() as session:
        async with session.post(API_URL, json=payload) as resp:
            result = await resp.json()
            if result['confidence'] > ALERT_THRESHOLD and result['prediction'] != 'Benign':
                alert_time = time.time()
                alert_latency = alert_time - capture_start
                print(f"ALERT: {result['prediction']} (Confidence: {result['confidence']:.2f}) - Latency: {alert_latency:.2f}s")
                await send_websocket_alert(result)  # Xem Bước 7
            return result

async def aggregate_and_predict():
    while True:
        await asyncio.sleep(1)  # Aggregate mỗi 1s cho độ trễ <3s
        for flow_id, packets in list(flows.items()):
            features = extract_features(packets)
            if features:
                await send_to_api_and_alert(features)
        flows.clear()
        capture_start = time.time()

async def main():
    # Sniff non-blocking
    sniff_task = asyncio.create_task(asyncio.to_thread(sniff, iface=INTERFACE, prn=packet_handler, store=0))
    aggregate_task = asyncio.create_task(aggregate_and_predict())
    await asyncio.gather(sniff_task, aggregate_task)

if __name__ == "__main__":
    asyncio.run(main())