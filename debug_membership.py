#!/usr/bin/env python3
"""
Debug membership requests issue
"""

import requests
import json

base_url = "https://matchpoint-3.preview.emergentagent.com"
api_url = f"{base_url}/api"

def debug_membership_flow():
    print("🔍 Debugging Membership Flow")
    print("=" * 50)
    
    # 1. Create a club
    club_data = {
        "name": "Debug Tennis Club",
        "address": "123 Debug Lane",
        "contact_email": "debug@test.com",
        "contact_phone": "+1-555-DEBUG"
    }
    
    response = requests.post(f"{api_url}/clubs", json=club_data)
    print(f"1. Club Creation: Status {response.status_code}")
    if response.status_code in [200, 201]:
        club = response.json()
        club_id = club['id']
        print(f"   Created club ID: {club_id}")
    else:
        print(f"   Error: {response.text}")
        return
    
    # 2. Create a player
    player_data = {
        "name": "Debug Player",
        "email": "player@debug.com",
        "mobile": "+1-555-PLAYER",
        "gender": "M"
    }
    
    response = requests.post(f"{api_url}/players", json=player_data)
    print(f"2. Player Creation: Status {response.status_code}")
    if response.status_code in [200, 201]:
        player = response.json()
        player_id = player['id']
        print(f"   Created player ID: {player_id}")
    else:
        print(f"   Error: {response.text}")
        return
    
    # 3. Create membership request
    membership_data = {
        "player_id": player_id,
        "club_id": club_id,
        "seed": 1
    }
    
    response = requests.post(f"{api_url}/memberships", json=membership_data)
    print(f"3. Membership Request: Status {response.status_code}")
    if response.status_code in [200, 201]:
        print(f"   Response: {response.json()}")
    else:
        print(f"   Error: {response.text}")
        return
    
    # 4. Get membership requests
    response = requests.get(f"{api_url}/clubs/{club_id}/membership-requests")
    print(f"4. Get Membership Requests: Status {response.status_code}")
    print(f"   Response: {response.text}")
    
    if response.status_code == 200:
        requests_data = response.json()
        print(f"   Found {len(requests_data)} requests")
        
        if requests_data:
            # 5. Try to approve first request
            membership_id = requests_data[0]['id']
            response = requests.put(f"{api_url}/memberships/{membership_id}/approve")
            print(f"5. Approve Membership: Status {response.status_code}")
            print(f"   Response: {response.text}")
            
            # 6. Check club players
            response = requests.get(f"{api_url}/clubs/{club_id}/players")
            print(f"6. Get Club Players: Status {response.status_code}")
            print(f"   Response: {response.text}")

if __name__ == "__main__":
    debug_membership_flow()