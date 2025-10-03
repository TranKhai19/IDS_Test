from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from xgboost import XGBClassifier
import pandas as pd
import joblib
import asyncio
import json
from datetime import datetime
from pydantic import BaseModel
from typing import Dict, List

app = FastAPI()
model = joblib.load('outputs/xgb_model.pkl')
columns = joblib.load('outputs/training_columns.pkl')
connected_clients: List[WebSocket] = []

class Features(BaseModel):
    features: Dict[str, float]

@app.post("/predict")
async def predict(features: Features):
    start_time = time.time()
    df = pd.DataFrame([features.features])
    df = df.reindex(columns=columns, fill_value=0)
    df = df.astype(float)
    prediction = model.predict(df)[0]
    probability = model.predict_proba(df)[0].max()
    predict_latency = time.time() - start_time
    result = {
        "prediction": str(prediction),
        "confidence": float(probability),
        "predict_latency": predict_latency,
        "timestamp": datetime.now().isoformat()
    }
    if result['confidence'] > 0.7 and result['prediction'] != 'Benign':
        asyncio.create_task(send_websocket_alert(result))
    return result

async def send_websocket_alert(result):
    message = json.dumps({"type": "alert", "data": result})
    disconnected = []
    for client in connected_clients:
        try:
            await client.send_text(message)
        except:
            disconnected.append(client)
    for client in disconnected:
        connected_clients.remove(client)

@app.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket):
    await websocket.accept()
    connected_clients.append(websocket)
    try:
        while True:
            await websocket.receive_text()
    except WebSocketDisconnect:
        connected_clients.remove(websocket)

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)