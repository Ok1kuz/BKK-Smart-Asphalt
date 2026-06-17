import logging
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

# ตั้งค่า Log เพื่อให้ขึ้นข้อความวิ่งบนหน้าจอ Terminal ตอนเดโม
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("BKK-SmartAsphalt")

app = FastAPI(
    title="BKK Smart-Asphalt AI Decision Engine",
    description="Backend Automation System for Smart Curb Infrastructure",
    version="1.0.0"
)

# เปิด CORS เพื่อให้หน้าบ้าน (Dashboard) สามารถต่อเชื่อมกับหลังบ้านนี้ได้สะดวก
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# -------------------------------------------------------------
# CONSTANTS & CONFIGURATION (ตัวแปร Logic ที่เราตั้งไว้)
# -------------------------------------------------------------
DUST_THRESHOLD = 50.0       # ค่าฝุ่น PM2.5 เกิน 50 µg/m³ (ระดับเริ่มมีผลต่อสุขภาพ)
HUMIDITY_THRESHOLD = 40.0   # ความชื้นสัมพัทธ์ต่ำกว่า 40% (สภาพผิวทางแห้งฟุ้งกระจาย)

class SensorPayload(BaseModel):
    dust_level: float
    humidity: float
    traffic_density: str  # "HIGH", "MEDIUM", "LOW"

@app.get("/")
def read_root():
    return {"status": "ONLINE", "system": "BKK Smart-Asphalt Control Unit"}

# -------------------------------------------------------------
# MAIN CORE LOGIC (สมองกลประมวลผล)
# -------------------------------------------------------------
@app.post("/api/v1/infrastructure/control")
async def process_control_logic(payload: SensorPayload):
    logger.info(f"📥 Received Telemetry -> Dust: {payload.dust_level} µg/m³, Humid: {payload.humidity}%, Traffic: {payload.traffic_density}")
    
    try:
        # ตรรกะการตัดสินใจควบคุมคันหินอัจฉริยะ (ตรงตามสเปกหน้าจอ Dashboard)
        if payload.dust_level > DUST_THRESHOLD and payload.humidity < HUMIDITY_THRESHOLD:
            pump_status = "ON"
            water_flow_rate = 1.2  # จ่ายน้ำระบบซึมแรงดันต่ำ 1.2 ลิตร/นาที
            system_message = "CRITICAL: High dust & low humidity detected. Activating Smart Curb capillary irrigation."
            logger.warning("🚨 SYSTEM TRIGGERED: Activating water flow to lock resuspended dust.")
        else:
            pump_status = "OFF"
            water_flow_rate = 0.0
            system_message = "NORMAL: Environmental parameters within safe limits. System on standby."
            logger.info("✅ SYSTEM STABLE: Surface moisture content is sufficient.")

        return {
            "status": "SUCCESS",
            "mode": "LIVE_API",
            "pump_status": pump_status,
            "water_flow_rate": water_flow_rate,
            "system_message": system_message,
            "telemetry_echo": {
                "dust_level": payload.dust_level,
                "humidity": payload.humidity,
                "traffic_density": payload.traffic_density
            }
        }

    except Exception as error:
        # LAYER 1 FALLBACK: หากข้อมูลนำเข้าผิดพลาดหรือเซนเซอร์หลุด ระบบจะสลับมาโหมดปลอดภัยภายในเครื่องทันที
        logger.error(f"❌ Telemetry Error detected: {str(error)}. Switching to Local Fallback Protocol.")
        return {
            "status": "FALLBACK_ACTIVE",
            "mode": "LOCAL_FALLBACK (AUTOMATION)",
            "pump_status": "ON",  # ปลอดภัยไว้ก่อน เปิดระบบเลี้ยงความชื้นขั้นต่ำ
            "water_flow_rate": 0.5,
            "system_message": "NETWORK_ERROR: Executing embedded local safety automation rules."
        }