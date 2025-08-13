#!/usr/bin/env python3
"""
Debug match creation issue
"""

import requests
import json

base_url = "https://matchpoint-3.preview.emergentagent.com"
api_url = f"{base_url}/api"

def debug_match_creation():
    print("🔍 Debugging Match Creation")
    print("=" * 50)
    
    # Get existing clubs
    response = requests.get(f"{api_url}/clubs")
    clubs = response.json()
    if not clubs:
        print("No clubs found")
        return
    
    club_id = clubs[-1]['id']  # Use the latest club
    print(f"Using club: {club_id}")
    
    # Get club players
    response = requests.get(f"{api_url}/clubs/{club_id}/players", params={'ladder_type': 'mens'})
    print(f"Get players status: {response.status_code}")
    if response.status_code == 200:
        players = response.json()
        print(f"Found {len(players)} male players")
        
        if len(players) >= 2:
            player1_id = players[0]['membership']['player_id']
            player2_id = players[1]['membership']['player_id']
            
            print(f"Player 1: {player1_id}")
            print(f"Player 2: {player2_id}")
            
            # Try to create a match
            match_data = {
                "club_id": club_id,
                "ladder_type": "mens",
                "challenger_id": player2_id,  # Player 2 challenges Player 1
                "defender_id": player1_id,
                "match_date": "2024-01-15T10:00:00",  # Use datetime format
                "set1": "6-4",
                "set2": "6-3",
                "set3": ""
            }
            
            response = requests.post(f"{api_url}/matches", json=match_data)
            print(f"Match creation status: {response.status_code}")
            print(f"Response: {response.text}")
        else:
            print("Not enough players to create a match")
    else:
        print(f"Error getting players: {response.text}")

if __name__ == "__main__":
    debug_match_creation()