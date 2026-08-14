import random
import time
from typing import List, Optional
from fastapi import FastAPI, HTTPException, Request, status
from fastapi.responses import JSONResponse
from pydantic import BaseModel, Field, ValidationError

app = FastAPI(
    title="OpenRTB 2.5 Mock Auction & Diagnostic Engine",
    description="Simulated RTB Auction Engine for ad serving, bid validation, and partner diagnostic telemetry.",
    version="1.0.0"
)

# --- OpenRTB 2.5 Schemas (Pydantic Data Validation) ---
class Banner(BaseModel):
    w: int = Field(..., description="Width in pixels (e.g., 300)")
    h: int = Field(..., description="Height in pixels (e.g., 250)")

class Impression(BaseModel):
    id: str = Field(..., description="Unique impression identifier")
    bidfloor: float = Field(default=0.50, description="Minimum CPM bid floor in USD")
    banner: Optional[Banner] = None

class Device(BaseModel):
    ip: str = Field(..., description="IPv4/IPv6 client address")
    ua: str = Field(..., description="User-Agent string")
    os: Optional[str] = "Android"

class BidRequest(BaseModel):
    id: str = Field(..., description="Unique auction request ID")
    imp: List[Impression] = Field(..., description="List of ad slot impressions")
    device: Optional[Device] = None
    tmax: Optional[int] = Field(default=120, description="Auction timeout limit in ms")

# --- Mock DSP Engine (Simulating Bidders) ---
class DSPBidder:
    def __init__(self, name: str, base_cpm: float):
        self.name = name
        self.base_cpm = base_cpm

    def generate_bid(self, imp_id: str, floor: float) -> Optional[dict]:
        # Simulates DSP bidding behavior with slight variation
        offered_price = round(random.uniform(self.base_cpm - 0.5, self.base_cpm + 1.5), 2)
        if offered_price < floor:
            return None  # Dropped bid: below floor price
        return {
            "dsp": self.name,
            "impid": imp_id,
            "price": offered_price,
            "adm": f"<a href='https://ad.example.com'><img src='https://via.placeholder.com/300x250?text={self.name}+Ad'/></a>"
        }

mock_dsps = [
    DSPBidder("DSP_Alpha", 1.80),
    DSPBidder("DSP_Beta", 2.20),
    DSPBidder("DSP_Gamma", 1.40)
]

# --- Endpoints ---

@app.get("/")
def health_check():
    return {"status": "HEALTHY", "service": "OpenRTB-Auction-Engine", "version": "1.0.0"}

# Replace the old @app.post("/v1/auction") function with this:

@app.post("/v1/auction")
async def run_auction(bid_request: BidRequest):
    start_time = time.time()

    # 1. Collect Bids from DSPs
    collected_bids = []
    for imp in bid_request.imp:
        for dsp in mock_dsps:
            bid = dsp.generate_bid(imp.id, imp.bidfloor)
            if bid:
                collected_bids.append(bid)

    latency_ms = round((time.time() - start_time) * 1000, 2)

    # 2. Handle No-Fill Case
    if not collected_bids:
        return JSONResponse(
            status_code=status.HTTP_204_NO_CONTENT,
            headers={
                "X-Diagnostic-Reason": "NO_FILL_FLOOR_TOO_HIGH",
                "X-Execution-Latency-ms": str(latency_ms)
            }
        )

    # 3. Second-Price Auction Clearing Logic
    sorted_bids = sorted(collected_bids, key=lambda x: x["price"], reverse=True)
    winner = sorted_bids[0]
    
    clearing_price = sorted_bids[1]["price"] + 0.01 if len(sorted_bids) > 1 else bid_request.imp[0].bidfloor

    return {
        "id": bid_request.id,
        "seatbid": [{
            "bid": [{
                "impid": winner["impid"],
                "price": round(clearing_price, 2),
                "adm": winner["adm"],
                "winner_dsp": winner["dsp"]
            }]
        }],
        "diagnostic_telemetry": {
            "total_bids_evaluated": len(mock_dsps),
            "valid_bids_submitted": len(collected_bids),
            "execution_latency_ms": latency_ms,
            "clearing_rule": "SECOND_PRICE"
        }
    }

    # 1. OpenRTB Schema Validation with Diagnostic Error Feedback
    try:
        bid_request = BidRequest(**raw_body)
    except ValidationError as e:
        return JSONResponse(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            content={
                "status": "FAILED",
                "error_code": "ERR_OPENRTB_SCHEMA_MISMATCH",
                "root_cause_analysis": e.errors(),
                "resolution": "Verify payload conforms to OpenRTB 2.5 spec (check required fields: 'id', 'imp', 'w', 'h')."
            }
        )

    # 2. Collect Bids from DSPs
    collected_bids = []
    for imp in bid_request.imp:
        for dsp in mock_dsps:
            bid = dsp.generate_bid(imp.id, imp.bidfloor)
            if bid:
                collected_bids.append(bid)

    latency_ms = round((time.time() - start_time) * 1000, 2)

    # 3. Handle No-Fill Case
    if not collected_bids:
        return JSONResponse(
            status_code=status.HTTP_204_NO_CONTENT,
            headers={
                "X-Diagnostic-Reason": "NO_FILL_FLOOR_TOO_HIGH",
                "X-Execution-Latency-ms": str(latency_ms)
            }
        )

    # 4. Second-Price Auction Clearing Logic
    sorted_bids = sorted(collected_bids, key=lambda x: x["price"], reverse=True)
    winner = sorted_bids[0]
    
    # In second-price auctions, winner pays second highest price + $0.01 (or their floor)
    clearing_price = sorted_bids[1]["price"] + 0.01 if len(sorted_bids) > 1 else bid_request.imp[0].bidfloor

    return {
        "id": bid_request.id,
        "seatbid": [{
            "bid": [{
                "impid": winner["impid"],
                "price": round(clearing_price, 2),
                "adm": winner["adm"],
                "winner_dsp": winner["dsp"]
            }]
        }],
        "diagnostic_telemetry": {
            "total_bids_evaluated": len(mock_dsps),
            "valid_bids_submitted": len(collected_bids),
            "execution_latency_ms": latency_ms,
            "clearing_rule": "SECOND_PRICE"
        }
    }