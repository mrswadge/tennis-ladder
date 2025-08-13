from fastapi import FastAPI, APIRouter, HTTPException, Query
from dotenv import load_dotenv
from starlette.middleware.cors import CORSMiddleware
from motor.motor_asyncio import AsyncIOMotorClient
import os
import logging
from pathlib import Path
from pydantic import BaseModel, Field
from typing import List, Optional, Dict, Any
import uuid
from datetime import datetime, date
from enum import Enum
import re

ROOT_DIR = Path(__file__).parent
load_dotenv(ROOT_DIR / '.env')

# MongoDB connection
mongo_url = os.environ['MONGO_URL']
client = AsyncIOMotorClient(mongo_url)
db = client[os.environ['DB_NAME']]

# Create the main app without a prefix
app = FastAPI()

# Create a router with the /api prefix
api_router = APIRouter(prefix="/api")

# Enums
class Gender(str, Enum):
    MALE = "M"
    FEMALE = "F"

class LadderType(str, Enum):
    MENS = "mens"
    WOMENS = "womens"
    MIXED = "mixed"

class PlayerStatus(str, Enum):
    PENDING = "pending"
    APPROVED = "approved"
    DECLINED = "declined"

class MatchStatus(str, Enum):
    PENDING = "pending"
    COMPLETED = "completed"
    INVALID = "invalid"

# Models
class Club(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    name: str
    address: str
    contact_email: str
    contact_phone: str
    created_at: datetime = Field(default_factory=datetime.utcnow)

class ClubCreate(BaseModel):
    name: str
    address: str
    contact_email: str
    contact_phone: str

class Player(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    name: str
    email: str
    mobile: str
    gender: Gender
    clubs: List[str] = Field(default_factory=list)  # List of club IDs
    created_at: datetime = Field(default_factory=datetime.utcnow)

class PlayerCreate(BaseModel):
    name: str
    email: str
    mobile: str
    gender: Gender

class ClubMembership(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    player_id: str
    club_id: str
    status: PlayerStatus = PlayerStatus.PENDING
    seed: int = 99  # Default seed for new players
    active: bool = True
    entry_date: Optional[datetime] = None
    created_at: datetime = Field(default_factory=datetime.utcnow)

class ClubMembershipRequest(BaseModel):
    player_id: str
    club_id: str
    seed: Optional[int] = 99

class Match(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    club_id: str
    ladder_type: LadderType
    challenger_id: str
    defender_id: str
    match_date: datetime  # Changed from date to datetime
    set1: Optional[str] = None
    set2: Optional[str] = None
    set3: Optional[str] = None
    status: MatchStatus = MatchStatus.PENDING
    status_message: str = ""
    created_at: datetime = Field(default_factory=datetime.utcnow)

class MatchCreate(BaseModel):
    club_id: str
    ladder_type: LadderType
    challenger_id: str
    defender_id: str
    match_date: datetime  # Changed from date to datetime
    set1: Optional[str] = None
    set2: Optional[str] = None
    set3: Optional[str] = None

class LadderEntry(BaseModel):
    position: int
    player_id: str
    player_name: str

class Ladder(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    club_id: str
    ladder_type: LadderType
    entries: List[LadderEntry] = Field(default_factory=list)
    last_updated: datetime = Field(default_factory=datetime.utcnow)

# Utility functions
def parse_set_score(set_score: str) -> tuple:
    """Parse a set score like '6-4' into (6, 4)"""
    if not set_score or not isinstance(set_score, str):
        return None, None
    
    match = re.match(r'^(\d+)-(\d+)$', set_score.strip())
    if match:
        return int(match.group(1)), int(match.group(2))
    return None, None

def determine_match_winner(set1: str, set2: str, set3: str) -> tuple:
    """Determine match winner and return (challenger_wins, defender_wins)"""
    challenger_sets = 0
    defender_sets = 0
    
    for set_score in [set1, set2, set3]:
        if set_score:
            c_score, d_score = parse_set_score(set_score)
            if c_score is not None and d_score is not None:
                if c_score > d_score:
                    challenger_sets += 1
                else:
                    defender_sets += 1
    
    return challenger_sets, defender_sets

async def get_club_players_by_gender(club_id: str, gender: Gender = None):
    """Get all active players for a club, optionally filtered by gender"""
    pipeline = [
        {"$match": {"club_id": club_id, "status": "approved", "active": True}},
        {"$lookup": {
            "from": "players",
            "localField": "player_id",
            "foreignField": "id",
            "as": "player_data"
        }},
        {"$unwind": "$player_data"},
    ]
    
    if gender:
        pipeline.append({"$match": {"player_data.gender": gender.value}})
    
    # Add projection to exclude ObjectId
    pipeline.append({
        "$project": {
            "_id": 0,
            "player_id": 1,
            "seed": 1,
            "entry_date": 1,
            "active": 1,
            "player_data": {
                "id": "$player_data.id",
                "name": "$player_data.name",
                "email": "$player_data.email",
                "mobile": "$player_data.mobile",
                "gender": "$player_data.gender",
                "created_at": "$player_data.created_at"
            }
        }
    })
    
    memberships = await db.memberships.aggregate(pipeline).to_list(None)
    
    return [{
        "membership": {
            "player_id": m["player_id"],
            "seed": m["seed"],
            "entry_date": m.get("entry_date"),
            "active": m["active"]
        },
        "player": m["player_data"]
    } for m in memberships]

async def process_ladder_for_club(club_id: str, ladder_type: LadderType):
    """Process and update ladder based on match results"""
    
    # Determine gender filter based on ladder type
    gender_filter = None
    if ladder_type == LadderType.MENS:
        gender_filter = Gender.MALE
    elif ladder_type == LadderType.WOMENS:
        gender_filter = Gender.FEMALE
    # For mixed, we don't filter by gender
    
    # Get all active players for this ladder
    club_players = await get_club_players_by_gender(club_id, gender_filter)
    
    if not club_players:
        return []
    
    # Get all completed matches for this ladder
    matches = await db.matches.find({
        "club_id": club_id,
        "ladder_type": ladder_type.value,
        "status": "completed"
    }).sort("match_date", 1).to_list(None)
    
    # Find first match date
    first_match_date = None
    if matches:
        first_match_date = min(match["match_date"] for match in matches)
    
    # Separate seeded players and late entrants
    seeded_players = []
    late_entrants = []
    
    for player_data in club_players:
        membership = player_data["membership"]
        player = player_data["player"]
        entry_date = membership.get("entry_date")
        
        if not first_match_date or not entry_date or entry_date <= first_match_date:
            seeded_players.append({
                "id": player["id"],
                "name": player["name"],
                "seed": membership["seed"]
            })
        else:
            late_entrants.append({
                "id": player["id"], 
                "name": player["name"],
                "entry_date": entry_date
            })
    
    # Sort seeded players by seed, then name
    seeded_players.sort(key=lambda x: (x["seed"], x["name"]))
    
    # Sort late entrants by entry date, then name
    late_entrants.sort(key=lambda x: (x.get("entry_date", datetime.now()), x["name"]))
    
    # Create initial ladder
    ladder = [p["id"] for p in seeded_players] + [p["id"] for p in late_entrants]
    
    if not matches:
        return ladder
    
    # Group matches by date
    matches_by_date = {}
    for match in matches:
        match_date = match["match_date"]
        if isinstance(match_date, datetime):
            date_key = match_date.date()
        else:
            date_key = match_date
        
        date_str = date_key.isoformat()
        if date_str not in matches_by_date:
            matches_by_date[date_str] = []
        matches_by_date[date_str].append(match)
    
    # Process matches day by day
    for date_key in sorted(matches_by_date.keys()):
        day_matches = matches_by_date[date_key]
        start_of_day_ladder = ladder.copy()
        
        for match in day_matches:
            challenger_id = match["challenger_id"]
            defender_id = match["defender_id"]
            
            # Ensure both players are in ladder
            if challenger_id not in start_of_day_ladder:
                start_of_day_ladder.append(challenger_id)
            if defender_id not in start_of_day_ladder:
                start_of_day_ladder.append(defender_id)
                
            if challenger_id not in ladder:
                ladder.append(challenger_id)
            if defender_id not in ladder:
                ladder.append(defender_id)
            
            # Validate challenge (can only challenge 1-2 positions above)
            challenger_idx = start_of_day_ladder.index(challenger_id)
            defender_idx = start_of_day_ladder.index(defender_id)
            
            valid_challenge = defender_idx == challenger_idx - 1 or defender_idx == challenger_idx - 2
            if not valid_challenge:
                continue
                
            # Determine match winner
            challenger_sets, defender_sets = determine_match_winner(
                match.get("set1", ""), 
                match.get("set2", ""), 
                match.get("set3", "")
            )
            
            # If challenger wins, move them above defender
            if challenger_sets > defender_sets:
                current_challenger_idx = ladder.index(challenger_id)
                current_defender_idx = ladder.index(defender_id)
                
                ladder.pop(current_challenger_idx)
                ladder.insert(current_defender_idx, challenger_id)
    
    return ladder

# API Routes

# Clubs
@api_router.post("/clubs", response_model=Club)
async def create_club(club_data: ClubCreate):
    club = Club(**club_data.dict())
    await db.clubs.insert_one(club.dict())
    return club

@api_router.get("/clubs", response_model=List[Club])
async def get_clubs():
    clubs = await db.clubs.find().to_list(None)
    return [Club(**club) for club in clubs]

@api_router.get("/clubs/{club_id}", response_model=Club)
async def get_club(club_id: str):
    club = await db.clubs.find_one({"id": club_id})
    if not club:
        raise HTTPException(status_code=404, detail="Club not found")
    return Club(**club)

# Players
@api_router.post("/players", response_model=Player)
async def create_player(player_data: PlayerCreate):
    player = Player(**player_data.dict())
    await db.players.insert_one(player.dict())
    return player

@api_router.get("/players", response_model=List[Player])
async def get_players():
    players = await db.players.find().to_list(None)
    return [Player(**player) for player in players]

@api_router.get("/players/{player_id}", response_model=Player)
async def get_player(player_id: str):
    player = await db.players.find_one({"id": player_id})
    if not player:
        raise HTTPException(status_code=404, detail="Player not found")
    return Player(**player)

# Club Memberships
@api_router.post("/memberships")
async def request_club_membership(membership_data: ClubMembershipRequest):
    # Check if player and club exist
    player = await db.players.find_one({"id": membership_data.player_id})
    club = await db.clubs.find_one({"id": membership_data.club_id})
    
    if not player:
        raise HTTPException(status_code=404, detail="Player not found")
    if not club:
        raise HTTPException(status_code=404, detail="Club not found")
    
    # Check if membership already exists
    existing = await db.memberships.find_one({
        "player_id": membership_data.player_id,
        "club_id": membership_data.club_id
    })
    
    if existing:
        raise HTTPException(status_code=400, detail="Membership request already exists")
    
    membership = ClubMembership(**membership_data.dict())
    await db.memberships.insert_one(membership.dict())
    return {"message": "Membership request submitted"}

@api_router.get("/clubs/{club_id}/membership-requests")
async def get_club_membership_requests(club_id: str):
    pipeline = [
        {"$match": {"club_id": club_id, "status": "pending"}},
        {"$lookup": {
            "from": "players",
            "localField": "player_id",
            "foreignField": "id",
            "as": "player_data"
        }},
        {"$unwind": "$player_data"},
        {"$project": {
            "_id": 0,  # Exclude MongoDB ObjectId
            "id": 1,
            "player_id": 1,
            "club_id": 1,
            "status": 1,
            "seed": 1,
            "active": 1,
            "entry_date": 1,
            "created_at": 1,
            "player_data": {
                "id": "$player_data.id",
                "name": "$player_data.name",
                "email": "$player_data.email",
                "mobile": "$player_data.mobile",
                "gender": "$player_data.gender",
                "created_at": "$player_data.created_at"
            }
        }}
    ]
    
    requests = await db.memberships.aggregate(pipeline).to_list(None)
    return requests

@api_router.put("/memberships/{membership_id}/approve")
async def approve_membership(membership_id: str):
    result = await db.memberships.update_one(
        {"id": membership_id},
        {
            "$set": {
                "status": "approved",
                "entry_date": datetime.utcnow()
            }
        }
    )
    
    if result.matched_count == 0:
        raise HTTPException(status_code=404, detail="Membership not found")
    
    return {"message": "Membership approved"}

@api_router.put("/memberships/{membership_id}/decline")
async def decline_membership(membership_id: str):
    result = await db.memberships.update_one(
        {"id": membership_id},
        {"$set": {"status": "declined"}}
    )
    
    if result.matched_count == 0:
        raise HTTPException(status_code=404, detail="Membership not found")
    
    return {"message": "Membership declined"}

@api_router.get("/clubs/{club_id}/players")
async def get_club_players(club_id: str, ladder_type: Optional[LadderType] = None):
    gender_filter = None
    if ladder_type == LadderType.MENS:
        gender_filter = Gender.MALE
    elif ladder_type == LadderType.WOMENS:
        gender_filter = Gender.FEMALE
    
    players = await get_club_players_by_gender(club_id, gender_filter)
    return players

# Matches
@api_router.post("/matches")
async def create_match(match_data: MatchCreate):
    # Validate that both players belong to the club and are active
    challenger_membership = await db.memberships.find_one({
        "player_id": match_data.challenger_id,
        "club_id": match_data.club_id,
        "status": "approved",
        "active": True
    })
    
    defender_membership = await db.memberships.find_one({
        "player_id": match_data.defender_id,
        "club_id": match_data.club_id,
        "status": "approved", 
        "active": True
    })
    
    if not challenger_membership or not defender_membership:
        raise HTTPException(status_code=400, detail="Both players must be active members of the club")
    
    match = Match(**match_data.dict())
    await db.matches.insert_one(match.dict())
    return match

@api_router.put("/matches/{match_id}")
async def update_match(match_id: str, match_data: Dict[str, Any]):
    result = await db.matches.update_one(
        {"id": match_id},
        {"$set": match_data}
    )
    
    if result.matched_count == 0:
        raise HTTPException(status_code=404, detail="Match not found")
    
    return {"message": "Match updated"}

@api_router.put("/matches/{match_id}/complete")
async def complete_match(match_id: str, scores: Dict[str, str]):
    # Update match with scores and mark as completed
    update_data = {
        "status": "completed",
        "status_message": "OK"
    }
    update_data.update(scores)
    
    result = await db.matches.update_one(
        {"id": match_id},
        {"$set": update_data}
    )
    
    if result.matched_count == 0:
        raise HTTPException(status_code=404, detail="Match not found")
    
    return {"message": "Match completed"}

@api_router.get("/clubs/{club_id}/matches")
async def get_club_matches(club_id: str, ladder_type: Optional[LadderType] = None):
    filter_query = {"club_id": club_id}
    if ladder_type:
        filter_query["ladder_type"] = ladder_type.value
    
    # Exclude the MongoDB ObjectId field
    matches = await db.matches.find(filter_query, {"_id": 0}).sort("match_date", -1).to_list(None)
    
    # Enrich with player names
    for match in matches:
        challenger = await db.players.find_one({"id": match["challenger_id"]}, {"_id": 0})
        defender = await db.players.find_one({"id": match["defender_id"]}, {"_id": 0})
        
        match["challenger_name"] = challenger["name"] if challenger else "Unknown"
        match["defender_name"] = defender["name"] if defender else "Unknown"
    
    return matches

# Ladders
@api_router.get("/clubs/{club_id}/ladder/{ladder_type}")
async def get_club_ladder(club_id: str, ladder_type: LadderType):
    player_ids = await process_ladder_for_club(club_id, ladder_type)
    
    ladder_entries = []
    for position, player_id in enumerate(player_ids, 1):
        player = await db.players.find_one({"id": player_id})
        if player:
            ladder_entries.append(LadderEntry(
                position=position,
                player_id=player_id,
                player_name=player["name"]
            ))
    
    return {
        "club_id": club_id,
        "ladder_type": ladder_type,
        "entries": ladder_entries,
        "last_updated": datetime.utcnow()
    }

@api_router.post("/clubs/{club_id}/ladder/{ladder_type}/refresh")
async def refresh_ladder(club_id: str, ladder_type: LadderType):
    """Force refresh of ladder calculations"""
    player_ids = await process_ladder_for_club(club_id, ladder_type)
    
    # Save updated ladder
    ladder_data = {
        "club_id": club_id,
        "ladder_type": ladder_type.value,
        "entries": [{"position": i+1, "player_id": pid} for i, pid in enumerate(player_ids)],
        "last_updated": datetime.utcnow()
    }
    
    await db.ladders.replace_one(
        {"club_id": club_id, "ladder_type": ladder_type.value},
        ladder_data,
        upsert=True
    )
    
    return {"message": "Ladder refreshed", "player_count": len(player_ids)}

# Test route
@api_router.get("/")
async def root():
    return {"message": "Tennis Ladder API is running"}

# Include the router in the main app
app.include_router(api_router)

app.add_middleware(
    CORSMiddleware,
    allow_credentials=True,
    allow_origins=os.environ.get('CORS_ORIGINS', '*').split(','),
    allow_methods=["*"],
    allow_headers=["*"],
)

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

@app.on_event("shutdown")
async def shutdown_db_client():
    client.close()