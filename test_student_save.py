#!/usr/bin/env python3
"""
Test script to verify that student data is properly saved to CSV file
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from app import HybridRecommender

def test_student_saving():
    # Create recommender instance
    recommender = HybridRecommender()
    
    # Test adding a new student
    print("Adding new student...")
    student_id = recommender.add_student(
        name="Test Student",
        branch="CSE",
        semester="4",
        cgpa="8.5",
        domains=["AI", "Programming"]
    )
    
    print(f"New student added with ID: {student_id}")
    
    # Verify student is in memory
    if student_id in recommender.students:
        student = recommender.students[student_id]
        print(f"Student in memory: {student}")
    else:
        print("ERROR: Student not found in memory")
        return False
    
    # Check if student was saved to CSV
    print("\nChecking students.csv file...")
    with open('data/students.csv', 'r') as f:
        lines = f.readlines()
        last_line = lines[-1].strip()
        print(f"Last line in CSV: {last_line}")
        
        # Check if our new student is in the last line
        if str(student_id) in last_line:
            print("SUCCESS: Student data saved to CSV file")
            return True
        else:
            print("ERROR: Student data not found in CSV file")
            return False

if __name__ == "__main__":
    success = test_student_saving()
    if success:
        print("\n✅ Test PASSED: Student data is properly saved to CSV")
    else:
        print("\n❌ Test FAILED: Student data is not being saved to CSV")