#!/usr/bin/env python3
"""
Comprehensive test script to verify that student data persistence works correctly
"""

import sys
import os
import shutil
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from app import HybridRecommender

def backup_students_csv():
    """Create a backup of the students.csv file"""
    if os.path.exists('data/students.csv'):
        shutil.copy('data/students.csv', 'data/students_backup.csv')
        print("Created backup of students.csv")

def restore_students_csv():
    """Restore the students.csv file from backup"""
    if os.path.exists('data/students_backup.csv'):
        shutil.move('data/students_backup.csv', 'data/students.csv')
        print("Restored students.csv from backup")

def test_complete_persistence():
    """Test the complete student persistence workflow"""
    print("=== Comprehensive Student Persistence Test ===\n")
    
    # Backup original file
    backup_students_csv()
    
    try:
        # Test 1: Add student and verify immediate persistence
        print("Test 1: Adding new student and verifying immediate persistence")
        recommender = HybridRecommender()
        
        initial_count = len(recommender.students)
        print(f"Initial student count: {initial_count}")
        
        # Add a new student
        new_student_id = recommender.add_student(
            name="Persistence Test Student",
            branch="CSE",
            semester="5",
            cgpa="9.2",
            domains=["AI", "Data"]
        )
        
        print(f"Added student with ID: {new_student_id}")
        
        # Verify in memory
        if new_student_id in recommender.students:
            print("✅ Student found in memory")
        else:
            print("❌ Student NOT found in memory")
            return False
        
        # Verify in CSV file
        with open('data/students.csv', 'r') as f:
            content = f.read()
            if str(new_student_id) in content:
                print("✅ Student found in CSV file")
            else:
                print("❌ Student NOT found in CSV file")
                return False
        
        # Test 2: Reload data and verify student still exists
        print("\nTest 2: Reloading data and verifying persistence")
        new_recommender = HybridRecommender()
        
        if new_student_id in new_recommender.students:
            print("✅ Student persists after reloading")
        else:
            print("❌ Student does NOT persist after reloading")
            return False
        
        # Verify student data integrity
        student_data = new_recommender.students[new_student_id]
        expected_data = {
            'name': 'Persistence Test Student',
            'branch': 'CSE',
            'semester': 5,
            'cgpa': 9.2,
            'domains': ['AI', 'Data']
        }
        
        if (student_data['name'] == expected_data['name'] and
            student_data['branch'] == expected_data['branch'] and
            student_data['semester'] == expected_data['semester'] and
            student_data['cgpa'] == expected_data['cgpa'] and
            student_data['domains'] == expected_data['domains']):
            print("✅ Student data integrity verified")
        else:
            print("❌ Student data integrity check failed")
            print(f"Expected: {expected_data}")
            print(f"Actual: {student_data}")
            return False
        
        # Test 3: Add another student and verify ID sequencing
        print("\nTest 3: Verifying student ID sequencing")
        next_student_id = new_recommender.add_student(
            name="Second Test Student",
            branch="ECE",
            semester="3",
            cgpa="7.8",
            domains=["Systems"]
        )
        
        expected_next_id = new_student_id + 1
        if next_student_id == expected_next_id:
            print(f"✅ Student ID sequencing correct: {next_student_id}")
        else:
            print(f"❌ Student ID sequencing incorrect. Expected: {expected_next_id}, Got: {next_student_id}")
            return False
        
        print("\n🎉 All tests passed! Student persistence is working correctly.")
        return True
        
    except Exception as e:
        print(f"❌ Test failed with exception: {e}")
        return False
    finally:
        # Restore original file
        restore_students_csv()

if __name__ == "__main__":
    success = test_complete_persistence()
    if success:
        print("\n✅ COMPREHENSIVE TEST PASSED")
    else:
        print("\n❌ COMPREHENSIVE TEST FAILED")