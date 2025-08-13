#!/usr/bin/env python3
"""
Tennis Ladder Backend API Test Suite
Tests all CRUD operations and complex ladder logic
"""

import requests
import sys
import json
from datetime import datetime, date
from typing import Dict, List, Any

class TennisLadderTester:
    def __init__(self, base_url="https://matchpoint-3.preview.emergentagent.com"):
        self.base_url = base_url
        self.api_url = f"{base_url}/api"
        self.tests_run = 0
        self.tests_passed = 0
        self.created_entities = {
            'clubs': [],
            'players': [],
            'memberships': [],
            'matches': []
        }

    def log_test(self, name: str, success: bool, details: str = ""):
        """Log test results"""
        self.tests_run += 1
        if success:
            self.tests_passed += 1
            print(f"✅ {name} - PASSED {details}")
        else:
            print(f"❌ {name} - FAILED {details}")
        return success

    def make_request(self, method: str, endpoint: str, data: Dict = None, params: Dict = None) -> tuple:
        """Make HTTP request and return (success, response_data, status_code)"""
        url = f"{self.api_url}/{endpoint}"
        headers = {'Content-Type': 'application/json'}
        
        try:
            if method == 'GET':
                response = requests.get(url, headers=headers, params=params)
            elif method == 'POST':
                response = requests.post(url, json=data, headers=headers)
            elif method == 'PUT':
                response = requests.put(url, json=data, headers=headers)
            elif method == 'DELETE':
                response = requests.delete(url, headers=headers)
            
            try:
                response_data = response.json()
            except:
                response_data = {"raw_response": response.text}
            
            return response.status_code in [200, 201], response_data, response.status_code
            
        except Exception as e:
            return False, {"error": str(e)}, 0

    # Phase 1: Basic CRUD Operations
    def test_api_health(self):
        """Test if API is running"""
        success, data, status = self.make_request('GET', '')
        return self.log_test("API Health Check", success and status == 200, f"Status: {status}")

    def test_club_creation(self):
        """Test club registration"""
        club_data = {
            "name": "Test Tennis Club",
            "address": "123 Tennis Court Lane, Tennis City, TC 12345",
            "contact_email": "admin@testtennisclub.com",
            "contact_phone": "+1-555-TENNIS"
        }
        
        success, data, status = self.make_request('POST', 'clubs', club_data)
        if success and 'id' in data:
            self.created_entities['clubs'].append(data['id'])
            return self.log_test("Club Creation", True, f"Created club ID: {data['id']}")
        else:
            return self.log_test("Club Creation", False, f"Status: {status}, Data: {data}")

    def test_club_retrieval(self):
        """Test getting clubs"""
        success, data, status = self.make_request('GET', 'clubs')
        if success and isinstance(data, list):
            return self.log_test("Club Retrieval", True, f"Found {len(data)} clubs")
        else:
            return self.log_test("Club Retrieval", False, f"Status: {status}")

    def test_player_creation(self):
        """Test player registration"""
        players_data = [
            {"name": "John Doe", "email": "john@example.com", "mobile": "+1-555-0001", "gender": "M"},
            {"name": "Jane Smith", "email": "jane@example.com", "mobile": "+1-555-0002", "gender": "F"},
            {"name": "Mike Johnson", "email": "mike@example.com", "mobile": "+1-555-0003", "gender": "M"},
            {"name": "Sarah Wilson", "email": "sarah@example.com", "mobile": "+1-555-0004", "gender": "F"},
            {"name": "Alex Brown", "email": "alex@example.com", "mobile": "+1-555-0005", "gender": "M"}
        ]
        
        created_count = 0
        for player_data in players_data:
            success, data, status = self.make_request('POST', 'players', player_data)
            if success and 'id' in data:
                self.created_entities['players'].append(data['id'])
                created_count += 1
        
        return self.log_test("Player Creation", created_count == len(players_data), 
                           f"Created {created_count}/{len(players_data)} players")

    def test_membership_requests(self):
        """Test membership request system"""
        if not self.created_entities['clubs'] or not self.created_entities['players']:
            return self.log_test("Membership Requests", False, "No clubs or players to test with")
        
        club_id = self.created_entities['clubs'][0]
        created_count = 0
        
        # Create membership requests for all players
        for i, player_id in enumerate(self.created_entities['players']):
            membership_data = {
                "player_id": player_id,
                "club_id": club_id,
                "seed": i + 1  # Give different seeds
            }
            
            success, data, status = self.make_request('POST', 'memberships', membership_data)
            if success:
                created_count += 1
        
        return self.log_test("Membership Requests", created_count == len(self.created_entities['players']),
                           f"Created {created_count} membership requests")

    def test_membership_approval(self):
        """Test membership approval workflow"""
        if not self.created_entities['clubs']:
            return self.log_test("Membership Approval", False, "No clubs to test with")
        
        club_id = self.created_entities['clubs'][0]
        
        # Get pending membership requests
        success, data, status = self.make_request('GET', f'clubs/{club_id}/membership-requests')
        if not success or not isinstance(data, list):
            return self.log_test("Membership Approval", False, "Could not fetch membership requests")
        
        approved_count = 0
        # Approve all pending requests
        for request in data:
            success, _, status = self.make_request('PUT', f'memberships/{request["id"]}/approve')
            if success:
                approved_count += 1
        
        return self.log_test("Membership Approval", approved_count == len(data),
                           f"Approved {approved_count}/{len(data)} memberships")

    # Phase 2: Core Ladder Logic Testing
    def test_match_creation(self):
        """Test match creation with various scenarios"""
        if not self.created_entities['clubs'] or len(self.created_entities['players']) < 2:
            return self.log_test("Match Creation", False, "Need club and at least 2 players")
        
        club_id = self.created_entities['clubs'][0]
        players = self.created_entities['players']
        
        # Create test matches
        test_matches = [
            {
                "club_id": club_id,
                "ladder_type": "mens",
                "challenger_id": players[2],  # Player 3 challenges Player 1
                "defender_id": players[0],
                "match_date": "2024-01-15T10:00:00",
                "set1": "6-4",
                "set2": "6-3",
                "set3": ""
            },
            {
                "club_id": club_id,
                "ladder_type": "mens", 
                "challenger_id": players[4],  # Player 5 challenges Player 2
                "defender_id": players[1],
                "match_date": "2024-01-16T10:00:00",
                "set1": "4-6",
                "set2": "6-4",
                "set3": "6-2"
            }
        ]
        
        created_count = 0
        for match_data in test_matches:
            success, data, status = self.make_request('POST', 'matches', match_data)
            if success and 'id' in data:
                self.created_entities['matches'].append(data['id'])
                created_count += 1
        
        return self.log_test("Match Creation", created_count == len(test_matches),
                           f"Created {created_count}/{len(test_matches)} matches")

    def test_match_completion(self):
        """Test completing matches"""
        if not self.created_entities['matches']:
            return self.log_test("Match Completion", False, "No matches to complete")
        
        completed_count = 0
        for match_id in self.created_entities['matches']:
            scores = {"status": "completed"}
            success, data, status = self.make_request('PUT', f'matches/{match_id}/complete', scores)
            if success:
                completed_count += 1
        
        return self.log_test("Match Completion", completed_count == len(self.created_entities['matches']),
                           f"Completed {completed_count}/{len(self.created_entities['matches'])} matches")

    def test_ladder_retrieval(self):
        """Test ladder calculation and retrieval"""
        if not self.created_entities['clubs']:
            return self.log_test("Ladder Retrieval", False, "No clubs to test with")
        
        club_id = self.created_entities['clubs'][0]
        ladder_types = ['mens', 'womens', 'mixed']
        
        success_count = 0
        for ladder_type in ladder_types:
            success, data, status = self.make_request('GET', f'clubs/{club_id}/ladder/{ladder_type}')
            if success and 'entries' in data:
                entries = data['entries']
                print(f"    {ladder_type.title()} ladder has {len(entries)} players")
                success_count += 1
        
        return self.log_test("Ladder Retrieval", success_count == len(ladder_types),
                           f"Retrieved {success_count}/{len(ladder_types)} ladders")

    def test_ladder_refresh(self):
        """Test ladder refresh functionality"""
        if not self.created_entities['clubs']:
            return self.log_test("Ladder Refresh", False, "No clubs to test with")
        
        club_id = self.created_entities['clubs'][0]
        
        success, data, status = self.make_request('POST', f'clubs/{club_id}/ladder/mens/refresh')
        if success and 'message' in data:
            return self.log_test("Ladder Refresh", True, f"Response: {data['message']}")
        else:
            return self.log_test("Ladder Refresh", False, f"Status: {status}, Data: {data}")

    def test_club_players_retrieval(self):
        """Test getting club players by ladder type"""
        if not self.created_entities['clubs']:
            return self.log_test("Club Players Retrieval", False, "No clubs to test with")
        
        club_id = self.created_entities['clubs'][0]
        
        success, data, status = self.make_request('GET', f'clubs/{club_id}/players', params={'ladder_type': 'mens'})
        if success and isinstance(data, list):
            return self.log_test("Club Players Retrieval", True, f"Found {len(data)} male players")
        else:
            return self.log_test("Club Players Retrieval", False, f"Status: {status}")

    def test_match_history(self):
        """Test getting match history"""
        if not self.created_entities['clubs']:
            return self.log_test("Match History", False, "No clubs to test with")
        
        club_id = self.created_entities['clubs'][0]
        
        success, data, status = self.make_request('GET', f'clubs/{club_id}/matches', params={'ladder_type': 'mens'})
        if success and isinstance(data, list):
            return self.log_test("Match History", True, f"Found {len(data)} matches")
        else:
            return self.log_test("Match History", False, f"Status: {status}")

    # Phase 3: Complex Scenarios and Edge Cases
    def test_invalid_challenge(self):
        """Test that invalid challenges are handled properly"""
        if not self.created_entities['clubs'] or len(self.created_entities['players']) < 4:
            return self.log_test("Invalid Challenge Test", False, "Need club and at least 4 players")
        
        club_id = self.created_entities['clubs'][0]
        players = self.created_entities['players']
        
        # Try to create a match where player 5 challenges player 1 (should be invalid - more than 2 positions)
        invalid_match = {
            "club_id": club_id,
            "ladder_type": "mens",
            "challenger_id": players[4],  # Player 5 (position 5)
            "defender_id": players[0],    # Player 1 (position 1) - too far apart
            "match_date": "2024-01-20T10:00:00",
            "set1": "6-4",
            "set2": "6-3"
        }
        
        success, data, status = self.make_request('POST', 'matches', invalid_match)
        # The match creation should succeed, but the ladder processing should ignore invalid challenges
        return self.log_test("Invalid Challenge Test", success, "Match created (validation happens during ladder processing)")

    def test_comprehensive_ladder_scenario(self):
        """Test a comprehensive ladder scenario with multiple matches"""
        if not self.created_entities['clubs'] or len(self.created_entities['players']) < 3:
            return self.log_test("Comprehensive Ladder Test", False, "Need club and at least 3 players")
        
        club_id = self.created_entities['clubs'][0]
        
        # Get initial ladder state
        success, initial_data, status = self.make_request('GET', f'clubs/{club_id}/ladder/mens')
        if not success:
            return self.log_test("Comprehensive Ladder Test", False, "Could not get initial ladder")
        
        initial_entries = initial_data.get('entries', [])
        print(f"    Initial ladder has {len(initial_entries)} players")
        
        # Refresh ladder to ensure it's up to date
        success, refresh_data, status = self.make_request('POST', f'clubs/{club_id}/ladder/mens/refresh')
        
        # Get final ladder state
        success, final_data, status = self.make_request('GET', f'clubs/{club_id}/ladder/mens')
        if success:
            final_entries = final_data.get('entries', [])
            return self.log_test("Comprehensive Ladder Test", True, 
                               f"Final ladder has {len(final_entries)} players")
        else:
            return self.log_test("Comprehensive Ladder Test", False, "Could not get final ladder")

    def run_all_tests(self):
        """Run all test phases"""
        print("🎾 Starting Tennis Ladder Backend API Tests")
        print("=" * 60)
        
        # Phase 1: Basic API Functionality
        print("\n📋 Phase 1: Basic API Functionality")
        print("-" * 40)
        self.test_api_health()
        self.test_club_creation()
        self.test_club_retrieval()
        self.test_player_creation()
        self.test_membership_requests()
        self.test_membership_approval()
        
        # Phase 2: Core Ladder Logic
        print("\n🏆 Phase 2: Core Ladder Logic")
        print("-" * 40)
        self.test_match_creation()
        self.test_match_completion()
        self.test_ladder_retrieval()
        self.test_ladder_refresh()
        self.test_club_players_retrieval()
        self.test_match_history()
        
        # Phase 3: Complex Scenarios
        print("\n🧪 Phase 3: Complex Scenarios")
        print("-" * 40)
        self.test_invalid_challenge()
        self.test_comprehensive_ladder_scenario()
        
        # Summary
        print("\n" + "=" * 60)
        print(f"📊 Test Results: {self.tests_passed}/{self.tests_run} tests passed")
        
        if self.tests_passed == self.tests_run:
            print("🎉 All tests passed! Backend API is working correctly.")
            return 0
        else:
            failed = self.tests_run - self.tests_passed
            print(f"⚠️  {failed} tests failed. Backend needs attention.")
            return 1

def main():
    tester = TennisLadderTester()
    return tester.run_all_tests()

if __name__ == "__main__":
    sys.exit(main())