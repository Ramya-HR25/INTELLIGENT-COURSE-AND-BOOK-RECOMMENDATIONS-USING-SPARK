from flask import Flask, render_template, request, render_template_string
import os
import csv
from collections import defaultdict

app = Flask(__name__)

# Hybrid recommendation system
class HybridRecommender:
    def __init__(self):
        self.students = {}
        self.courses = {}
        self.books = {}
        self.enrollments = []
        self.book_ratings = []
        self.student_clusters = {}
        self.course_stats = {}
        self.book_stats = {}
        self.student_progress = {}  # New: Track student progress
        self.book_progress = {}     # New: Track book reading progress
        self.learning_paths = {}    # New: Define learning paths
        self.load_data()
        self.compute_course_stats()
        self.compute_book_stats()
        self.initialize_learning_paths()
    
    def load_data(self):
        # Load students
        if os.path.exists('data/students.csv'):
            with open('data/students.csv', 'r') as f:
                reader = csv.DictReader(f)
                for row in reader:
                    self.students[int(row['student_id'])] = {
                        'name': row['name'],
                        'branch': row['branch'],
                        'semester': int(row['semester']),
                        'cgpa': float(row['cgpa']),
                        'domains': row.get('domains', '').split('|') if row.get('domains') else []
                    }
        
        # Load courses (focus on CSE)
        if os.path.exists('data/courses.csv'):
            with open('data/courses.csv', 'r') as f:
                reader = csv.DictReader(f)
                for row in reader:
                    if row['department'] == 'CSE':  # Focus on CSE courses
                        self.courses[int(row['course_id'])] = {
                            'course_name': row['course_name'],
                            'department': row['department'],
                            'level': int(row['level']),
                            'credits': int(row['credits']),
                            'domain': row['domain'],
                            'ideal_sem': int(row['ideal_sem']),
                            'youtube_url': row.get('youtube_url', '')
                        }
        
        # Load books
        if os.path.exists('data/books.csv'):
            with open('data/books.csv', 'r') as f:
                reader = csv.DictReader(f)
                for row in reader:
                    self.books[int(row['book_id'])] = {
                        'title': row['title'],
                        'author': row['author'],
                        'domain': row['domain'],
                        'level': int(row['level']),
                        'isbn': row['isbn'],
                        'youtube_url': row.get('youtube_url', '')
                    }
        
        # Load enrollments
        if os.path.exists('data/enrollments.csv'):
            with open('data/enrollments.csv', 'r') as f:
                reader = csv.DictReader(f)
                for row in reader:
                    self.enrollments.append({
                        'student_id': int(row['student_id']),
                        'course_id': int(row['course_id']),
                        'rating': float(row['rating'])
                    })
        
        # Load book ratings
        if os.path.exists('data/book_ratings.csv'):
            with open('data/book_ratings.csv', 'r') as f:
                reader = csv.DictReader(f)
                for row in reader:
                    self.book_ratings.append({
                        'student_id': int(row['student_id']),
                        'book_id': int(row['book_id']),
                        'rating': float(row['rating'])
                    })
        
        # Load student progress for courses
        if os.path.exists('data/student_progress.csv'):
            with open('data/student_progress.csv', 'r') as f:
                reader = csv.DictReader(f)
                for row in reader:
                    student_id = int(row['student_id'])
                    course_id = int(row['course_id'])
                    if student_id not in self.student_progress:
                        self.student_progress[student_id] = {}
                    self.student_progress[student_id][course_id] = {
                        'progress_percentage': int(row['progress_percentage']),
                        'last_accessed': row['last_accessed'],
                        'watching_hours': float(row['watching_hours'])
                    }
        
        # Load student progress for books
        if os.path.exists('data/book_progress.csv'):
            with open('data/book_progress.csv', 'r') as f:
                reader = csv.DictReader(f)
                for row in reader:
                    student_id = int(row['student_id'])
                    book_id = int(row['book_id'])
                    if student_id not in self.book_progress:
                        self.book_progress[student_id] = {}
                    self.book_progress[student_id][book_id] = {
                        'progress_percentage': int(row['progress_percentage']),
                        'last_accessed': row['last_accessed'],
                        'reading_hours': float(row['reading_hours'])
                    }
        
        # Load student clusters if available
        try:
            cluster_files = os.listdir('data')
            cluster_file = None
            for f in cluster_files:
                if f.startswith('part-'):
                    cluster_file = f
                    break
            
            if cluster_file and os.path.exists(f'data/{cluster_file}'):
                with open(f'data/{cluster_file}', 'r') as f:
                    reader = csv.DictReader(f)
                    for row in reader:
                        self.student_clusters[int(row['student_id'])] = int(row['prediction'])
        except:
            pass  # Clustering data not available
    
    def compute_course_stats(self):
        # Compute average ratings and enrollment counts for each course
        course_ratings = defaultdict(list)
        for enrollment in self.enrollments:
            course_ratings[enrollment['course_id']].append(enrollment['rating'])
        
        self.course_stats = {}
        for course_id in self.courses:
            ratings = course_ratings.get(course_id, [])
            if ratings:
                avg_rating = sum(ratings) / len(ratings)
                enrollment_count = len(ratings)
            else:
                avg_rating = 0
                enrollment_count = 0
            
            self.course_stats[course_id] = {
                'avg_rating': avg_rating,
                'enrollment_count': enrollment_count
            }
    
    def compute_book_stats(self):
        # Compute average ratings for each book
        book_ratings = defaultdict(list)
        for rating in self.book_ratings:
            book_ratings[rating['book_id']].append(rating['rating'])
        
        self.book_stats = {}
        for book_id in self.books:
            ratings = book_ratings.get(book_id, [])
            if ratings:
                avg_rating = sum(ratings) / len(ratings)
                rating_count = len(ratings)
            else:
                avg_rating = 0
                rating_count = 0
            
            self.book_stats[book_id] = {
                'avg_rating': avg_rating,
                'rating_count': rating_count
            }
    
    def get_next_student_id(self):
        if self.students:
            return max(self.students.keys()) + 1
        return 1
    
    def add_student(self, name, branch, semester, cgpa, domains=None):
        student_id = self.get_next_student_id()
        self.students[student_id] = {
            'name': name,
            'branch': branch,
            'semester': int(semester),
            'cgpa': float(cgpa),
            'domains': domains if domains else []
        }
        # Save student data to CSV file
        self.save_student_to_csv(student_id, name, branch, semester, cgpa, domains)
        return student_id
    
    def save_student_to_csv(self, student_id, name, branch, semester, cgpa, domains=None):
        """Save student data to students.csv file"""
        # Create the data row
        domains_str = '|'.join(domains) if domains else ''
        student_row = f"{student_id},{name},{branch},{semester},{cgpa},{domains_str}\n"
        
        # Append to the CSV file
        with open('data/students.csv', 'a', newline='', encoding='utf-8') as f:
            f.write(student_row)
    
    def collaborative_filtering(self, student_id, num_recommendations=10):
        # Simple collaborative filtering approach
        if student_id not in self.students:
            return []
        
        student_branch = self.students[student_id]['branch']
        student_sem = self.students[student_id]['semester']
        student_cgpa = self.students[student_id]['cgpa']
        
        # Get courses the student has already taken
        taken_courses = {e['course_id'] for e in self.enrollments if e['student_id'] == student_id}
        
        # Get courses taken by similar students (same branch)
        similar_students = {s_id for s_id, s_info in self.students.items() 
                           if s_info['branch'] == student_branch and s_id != student_id}
        
        # If no similar students, fall back to content-based
        if not similar_students:
            return []
        
        # Count how many similar students took each course
        course_popularity = defaultdict(int)
        course_ratings = defaultdict(list)
        
        for enrollment in self.enrollments:
            if (enrollment['student_id'] in similar_students and 
                enrollment['course_id'] not in taken_courses and
                enrollment['course_id'] in self.courses):
                course_popularity[enrollment['course_id']] += 1
                course_ratings[enrollment['course_id']].append(enrollment['rating'])
        
        # Calculate average ratings and create recommendations
        recommendations = []
        for course_id, count in course_popularity.items():
            if course_id in self.courses:
                avg_rating = sum(course_ratings[course_id]) / len(course_ratings[course_id])
                
                # Apply filters based on student profile
                course_info = self.courses[course_id]
                
                # Semester constraint
                if course_info['ideal_sem'] > student_sem + 2:
                    continue
                
                # CGPA constraint
                if student_cgpa < 6.0 and course_info['level'] >= 400:
                    continue
                elif student_cgpa < 7.0 and course_info['level'] >= 500:
                    continue
                
                recommendations.append({
                    'course_id': course_id,
                    'course_name': self.courses[course_id]['course_name'],
                    'level': self.courses[course_id]['level'],
                    'credits': self.courses[course_id]['credits'],
                    'domain': self.courses[course_id]['domain'],
                    'ideal_sem': self.courses[course_id]['ideal_sem'],
                    'youtube_url': self.courses[course_id].get('youtube_url', ''),
                    'popularity': count,
                    'pred_rating': round(avg_rating, 2)
                })
        
        # Sort by popularity and rating
        recommendations.sort(key=lambda x: (x['popularity'], x['pred_rating']), reverse=True)
        return recommendations[:num_recommendations]
    
    def content_based_filtering(self, student_id, num_recommendations=10):
        # Content-based filtering for new students or students with few ratings
        if student_id not in self.students:
            return []
        
        student_info = self.students[student_id]
        student_branch = student_info['branch']
        student_sem = student_info['semester']
        student_cgpa = student_info['cgpa']
        student_domains = student_info.get('domains', [])
        
        # Get courses the student has already taken
        taken_courses = {e['course_id'] for e in self.enrollments if e['student_id'] == student_id}
        
        # Score courses based on domain, semester, and popularity
        course_scores = []
        
        for course_id, course_info in self.courses.items():
            # Skip courses already taken
            if course_id in taken_courses:
                continue
            
            # Skip non-branch courses (but allow some flexibility for cross-department courses)
            if course_info['department'] != student_branch and course_info['department'] != 'Beginner':
                # Allow cross-department courses only if they're foundational (level < 300)
                if not (course_info['level'] < 300 and student_cgpa >= 6.0):
                    continue
            
            # Semester constraint: ideal_sem should be <= student_sem + 2 (more flexible)
            if course_info['ideal_sem'] > student_sem + 2:
                continue
            
            # CGPA constraint: if student has low CGPA, avoid advanced courses
            # But still allow some intermediate courses
            if student_cgpa < 6.0 and course_info['level'] >= 400:
                continue
            elif student_cgpa < 7.0 and course_info['level'] >= 500:
                continue
            
            # Calculate score based on multiple factors
            # 1. Popularity (enrollment count) - normalized
            popularity_score = min(10, self.course_stats[course_id]['enrollment_count']) / 2.0
            
            # 2. Rating (normalized to 0-5 scale)
            rating_score = self.course_stats[course_id]['avg_rating']
            
            # 3. Domain match - boost score if course domain matches student interest
            domain_bonus = 0
            if student_domains and course_info['domain'] in student_domains:
                domain_bonus = 3.0  # Significant boost for matching domains
            elif not student_domains:
                # If no domains specified, give slight boost to all courses
                domain_bonus = 0.5
            
            # 4. Semester appropriateness bonus
            sem_diff = abs(course_info['ideal_sem'] - student_sem)
            sem_bonus = max(0, 2.0 - sem_diff)  # Bonus for courses close to ideal semester
            
            # 5. Level appropriateness
            level_bonus = 0
            if student_cgpa >= 8.5 and course_info['level'] >= 400:
                level_bonus = 1.0  # High CGPA students get bonus for advanced courses
            elif student_cgpa < 7.0 and course_info['level'] < 300:
                level_bonus = 1.0  # Lower CGPA students get bonus for foundational courses
            
            total_score = popularity_score + rating_score + domain_bonus + sem_bonus + level_bonus
            
            course_scores.append({
                'course_id': course_id,
                'course_name': course_info['course_name'],
                'level': course_info['level'],
                'credits': course_info['credits'],
                'domain': course_info['domain'],
                'ideal_sem': course_info['ideal_sem'],
                'youtube_url': course_info.get('youtube_url', ''),
                'score': round(total_score, 2),
                'avg_rating': round(rating_score, 2),
                'popularity': self.course_stats[course_id]['enrollment_count'],
                'domain_match': course_info['domain'] in student_domains if student_domains else False
            })
        
        # Sort by score
        course_scores.sort(key=lambda x: x['score'], reverse=True)
        return course_scores[:num_recommendations]
    
    def get_recommendations(self, student_id, num_recommendations=10):
        # Check if student has ratings (collaborative filtering possible)
        student_ratings = [e for e in self.enrollments if e['student_id'] == student_id]
        
        # Use collaborative filtering only if student has 5+ ratings
        # Otherwise, use content-based filtering
        if len(student_ratings) >= 5:
            collab_recs = self.collaborative_filtering(student_id, num_recommendations)
            # Fallback to content-based if collaborative filtering returns nothing
            if collab_recs:
                return collab_recs
            else:
                return self.content_based_filtering(student_id, num_recommendations)
        else:
            return self.content_based_filtering(student_id, num_recommendations)
    
    def get_student_cluster(self, student_id):
        return self.student_clusters.get(student_id, -1)  # -1 if not clustered
    
    def get_book_recommendations(self, student_id, num_recommendations=10):
        # Recommend books based on student's domains and CGPA
        if student_id not in self.students:
            return []
        
        student_info = self.students[student_id]
        student_domains = student_info.get('domains', [])
        student_cgpa = student_info['cgpa']
        student_sem = student_info['semester']
        
        # Get books student has already rated
        rated_books = {r['book_id'] for r in self.book_ratings if r['student_id'] == student_id}
        
        book_scores = []
        for book_id, book_info in self.books.items():
            if book_id in rated_books:
                continue
            
            # Calculate score
            rating_score = self.book_stats[book_id]['avg_rating']
            popularity_score = min(10, self.book_stats[book_id]['rating_count']) / 2.0
            
            # Domain match bonus
            domain_bonus = 0
            if student_domains and book_info['domain'] in student_domains:
                domain_bonus = 3.0  # Significant boost for matching domains
            elif not student_domains:
                # If no domains specified, give slight boost to all books
                domain_bonus = 0.5
            
            # Level appropriateness (avoid advanced books for low CGPA)
            level_penalty = 0
            if student_cgpa < 6.0 and book_info['level'] >= 400:
                level_penalty = -2.0  # Penalty for advanced books
            elif student_cgpa < 7.0 and book_info['level'] >= 500:
                level_penalty = -1.0  # Small penalty for very advanced books
            
            total_score = rating_score + popularity_score + domain_bonus + level_penalty
            
            book_scores.append({
                'book_id': book_id,
                'title': book_info['title'],
                'author': book_info['author'],
                'domain': book_info['domain'],
                'level': book_info['level'],
                'avg_rating': round(rating_score, 2),
                'score': round(total_score, 2),
                'domain_match': book_info['domain'] in student_domains if student_domains else False,
                'youtube_url': book_info.get('youtube_url', '')
            })
        
        book_scores.sort(key=lambda x: x['score'], reverse=True)
        return book_scores[:num_recommendations]
    
    def get_unified_recommendations(self, student_id):
        # Get both course and book recommendations
        courses = self.get_recommendations(student_id, 5)
        books = self.get_book_recommendations(student_id, 5)
        return courses, books
    
    def initialize_learning_paths(self):
        # Define learning paths based on domains
        self.learning_paths = {
            'Programming': [
                {'course_id': 1, 'book_id': 7, 'prerequisites': []},  # Data Structures + Clean Code
                {'course_id': 2, 'book_id': 16, 'prerequisites': [1]},  # Algorithms + DSA Python
                {'course_id': 10, 'book_id': 10, 'prerequisites': [1, 2]},  # Python Programming + Python Crash Course
                {'course_id': 8, 'book_id': 8, 'prerequisites': [1, 2]},  # Software Engineering + Design Patterns
                {'course_id': 17, 'book_id': 14, 'prerequisites': [1, 2, 10]}  # Web Development + Node Book
            ],
            'AI': [
                {'course_id': 1, 'book_id': 16, 'prerequisites': []},  # Data Structures + DSA Python
                {'course_id': 2, 'book_id': 1, 'prerequisites': [1]},  # Algorithms + Intro to Algorithms
                {'course_id': 19, 'book_id': 11, 'prerequisites': [1, 2]},  # Data Science + ML Yearning
                {'course_id': 6, 'book_id': 2, 'prerequisites': [1, 2, 19]},  # Machine Learning + Deep Learning
                {'course_id': 7, 'book_id': 6, 'prerequisites': [1, 2, 6]}  # AI + AI Modern Approach
            ],
            'Systems': [
                {'course_id': 10, 'book_id': 12, 'prerequisites': []},  # Computer Architecture + COA Book
                {'course_id': 4, 'book_id': 3, 'prerequisites': [10]},  # Operating Systems + OS Book
                {'course_id': 3, 'book_id': 5, 'prerequisites': [10]},  # Database Systems + DB Book
                {'course_id': 8, 'book_id': 18, 'prerequisites': [4, 3]},  # Software Engineering + Distributed Systems
                {'course_id': 9, 'book_id': 20, 'prerequisites': [4, 3]}  # Compiler Design + Cloud Computing
            ],
            'Web': [
                {'course_id': 10, 'book_id': 10, 'prerequisites': []},  # Python Programming + Python Crash Course
                {'course_id': 17, 'book_id': 14, 'prerequisites': [10]},  # Web Development + Node Book
                {'course_id': 17, 'book_id': 15, 'prerequisites': [10, 17]},  # Web Development + React Book
                {'course_id': 8, 'book_id': 7, 'prerequisites': [10, 17]},  # Software Engineering + Clean Code
                {'course_id': 18, 'book_id': 20, 'prerequisites': [10, 17, 8]}  # Cloud Computing + Cloud Book
            ],
            'Networks': [
                {'course_id': 5, 'book_id': 4, 'prerequisites': []},  # Computer Networks + Networks Book
                {'course_id': 20, 'book_id': 13, 'prerequisites': [5]},  # Cyber Security + Crypto Book
                {'course_id': 4, 'book_id': 3, 'prerequisites': [5]},  # Operating Systems + OS Book
                {'course_id': 18, 'book_id': 20, 'prerequisites': [5, 20]},  # Cloud Computing + Cloud Book
                {'course_id': 7, 'book_id': 6, 'prerequisites': [5, 20]}  # AI + AI Modern Approach
            ]
        }
    
    def get_student_progress(self, student_id):
        # Get overall progress statistics for a student
        course_progress = self.student_progress.get(student_id, {})
        book_progress = self.book_progress.get(student_id, {})
        
        total_courses = len(course_progress)
        completed_courses = sum(1 for p in course_progress.values() if p['progress_percentage'] >= 90)
        avg_course_progress = sum(p['progress_percentage'] for p in course_progress.values()) / total_courses if total_courses > 0 else 0
        
        total_books = len(book_progress)
        completed_books = sum(1 for p in book_progress.values() if p['progress_percentage'] >= 90)
        avg_book_progress = sum(p['progress_percentage'] for p in book_progress.values()) / total_books if total_books > 0 else 0
        
        total_watching_hours = sum(p['watching_hours'] for p in course_progress.values())
        total_reading_hours = sum(p['reading_hours'] for p in book_progress.values())
        
        return {
            'total_courses': total_courses,
            'completed_courses': completed_courses,
            'avg_course_progress': round(avg_course_progress, 2),
            'total_books': total_books,
            'completed_books': completed_books,
            'avg_book_progress': round(avg_book_progress, 2),
            'total_watching_hours': round(total_watching_hours, 2),
            'total_reading_hours': round(total_reading_hours, 2)
        }
    
    def get_watching_hours_report(self, student_id):
        # Get detailed watching hours report for a student
        course_progress = self.student_progress.get(student_id, {})
        book_progress = self.book_progress.get(student_id, {})
        
        # Get top courses by watching hours
        top_courses = sorted(
            [(cid, self.courses.get(cid, {}), prog) for cid, prog in course_progress.items()],
            key=lambda x: x[2]['watching_hours'],
            reverse=True
        )[:5]
        
        # Get top books by reading hours
        top_books = sorted(
            [(bid, self.books.get(bid, {}), prog) for bid, prog in book_progress.items()],
            key=lambda x: x[2]['reading_hours'],
            reverse=True
        )[:5]
        
        return top_courses, top_books
    
    def get_learning_path(self, student_id, domain):
        # Get personalized learning path for a student in a specific domain
        if domain not in self.learning_paths:
            return []
        
        path = self.learning_paths[domain]
        student_course_progress = self.student_progress.get(student_id, {})
        student_book_progress = self.book_progress.get(student_id, {})
        
        enriched_path = []
        for item in path:
            course_id = item['course_id']
            book_id = item['book_id']
            
            course_progress = student_course_progress.get(course_id, {})
            book_progress = student_book_progress.get(book_id, {})
            
            enriched_item = {
                'course': self.courses.get(course_id, {}),
                'book': self.books.get(book_id, {}),
                'course_progress': course_progress.get('progress_percentage', 0),
                'book_progress': book_progress.get('progress_percentage', 0),
                'prerequisites': item['prerequisites'],
                'course_completed': course_progress.get('progress_percentage', 0) >= 90,
                'book_completed': book_progress.get('progress_percentage', 0) >= 90
            }
            enriched_path.append(enriched_item)
        
        return enriched_path
    
    def get_similar_books(self, book_id, num_recommendations=5):
        # Recommend similar books based on domain and level
        if book_id not in self.books:
            return []
        
        target_book = self.books[book_id]
        target_domain = target_book['domain']
        target_level = target_book['level']
        
        similar_books = []
        for b_id, book in self.books.items():
            if b_id == book_id:
                continue
            
            # Calculate similarity score
            domain_match = 1 if book['domain'] == target_domain else 0
            level_diff = abs(book['level'] - target_level)
            level_similarity = max(0, 1 - level_diff / 100)  # Normalize level difference
            
            similarity_score = domain_match * 0.7 + level_similarity * 0.3
            
            if similarity_score > 0:
                book_with_stats = book.copy()
                book_with_stats.update({
                    'book_id': b_id,
                    'similarity_score': round(similarity_score, 2),
                    'avg_rating': round(self.book_stats.get(b_id, {}).get('avg_rating', 0), 2)
                })
                similar_books.append(book_with_stats)
        
        # Sort by similarity score
        similar_books.sort(key=lambda x: x['similarity_score'], reverse=True)
        return similar_books[:num_recommendations]
    
    def get_trending_items(self):
        # Get top trending courses and books
        trending_courses = sorted(
            [(cid, cinfo, self.course_stats[cid]) for cid, cinfo in self.courses.items() if cid in self.course_stats],
            key=lambda x: (x[2]['enrollment_count'], x[2]['avg_rating']),
            reverse=True
        )[:10]
        
        trending_books = sorted(
            [(bid, binfo, self.book_stats[bid]) for bid, binfo in self.books.items() if bid in self.book_stats],
            key=lambda x: (x[2]['rating_count'], x[2]['avg_rating']),
            reverse=True
        )[:10]
        
        return trending_courses, trending_books
    
    def get_analytics(self):
        # Compute analytics data
        stats = []
        for course_id, course_info in self.courses.items():
            if course_id in self.course_stats:
                stats.append({
                    'course_id': course_id,
                    'course_name': course_info['course_name'],
                    'avg_rating': round(self.course_stats[course_id]['avg_rating'], 2),
                    'num_ratings': self.course_stats[course_id]['enrollment_count'],
                    'department': course_info['department'],
                    'domain': course_info['domain']
                })
        
        # Sort by average rating for top rated courses
        top_rated = sorted(stats, key=lambda x: x['avg_rating'], reverse=True)[:10]
        
        # Sort by number of ratings for most popular courses
        most_popular = sorted(stats, key=lambda x: x['num_ratings'], reverse=True)[:10]
        
        return stats, top_rated, most_popular
    
    def get_course_details(self, course_id):
        # Get detailed information about a specific course
        if course_id not in self.courses:
            return None, None
        
        course_info = self.courses[course_id]
        course_stats = self.course_stats.get(course_id, {'avg_rating': 0, 'enrollment_count': 0})
        
        return course_info, course_stats
    
    def get_similar_courses(self, course_id, num_recommendations=5):
        # Recommend similar courses based on domain and level
        if course_id not in self.courses:
            return []
        
        target_course = self.courses[course_id]
        target_domain = target_course['domain']
        target_level = target_course['level']
        
        similar_courses = []
        for c_id, course in self.courses.items():
            if c_id == course_id:
                continue
            
            # Calculate similarity score
            domain_match = 1 if course['domain'] == target_domain else 0
            level_diff = abs(course['level'] - target_level)
            level_similarity = max(0, 1 - level_diff / 100)  # Normalize level difference
            
            similarity_score = domain_match * 0.7 + level_similarity * 0.3
            
            if similarity_score > 0:
                course_with_stats = course.copy()
                course_with_stats.update({
                    'course_id': c_id,
                    'similarity_score': round(similarity_score, 2),
                    'avg_rating': round(self.course_stats.get(c_id, {}).get('avg_rating', 0), 2)
                })
                similar_courses.append(course_with_stats)
        
        # Sort by similarity score
        similar_courses.sort(key=lambda x: x['similarity_score'], reverse=True)
        return similar_courses[:num_recommendations]

# Initialize recommender
recommender = HybridRecommender()

@app.route("/")
def index():
    return render_template("index.html")

@app.route("/dashboard")
def dashboard():
    return render_template("dashboard.html")

@app.route("/book_recommendations")
def book_recommendations():
    # For demo purposes, we'll show all books with their stats
    books_with_stats = []
    for book_id, book_info in recommender.books.items():
        book_stats = recommender.book_stats.get(book_id, {'avg_rating': 0, 'rating_count': 0})
        book_with_stats = book_info.copy()
        book_with_stats.update({
            'book_id': book_id,
            'avg_rating': book_stats['avg_rating'],
            'rating_count': book_stats['rating_count']
        })
        books_with_stats.append(book_with_stats)
    
    # Sort by rating
    books_with_stats.sort(key=lambda x: x['avg_rating'], reverse=True)
    
    return render_template("book_recommendations.html", books=books_with_stats)

@app.route("/recommend", methods=["POST"])
def recommend():
    # Get form data
    student_id = request.form.get("student_id")
    name = request.form.get("name")
    branch = request.form.get("branch", "CSE")
    semester = request.form.get("semester", "1")
    cgpa = request.form.get("cgpa", "7.0")
    domains = request.form.getlist("domains")  # Get multiple selected domains
    
    # If student_id is provided, use it; otherwise create new student
    if student_id and student_id.isdigit():
        student_id = int(student_id)
        if student_id not in recommender.students:
            return render_template(
                "recommendations.html",
                error="Student ID not found.",
                recommendations=[]
            )
    else:
        # Create new student entry
        student_id = recommender.add_student(name or "New Student", branch, semester, cgpa, domains)
        # For new students, use content-based filtering
        recommendations = recommender.content_based_filtering(student_id, 10)
        student_info = recommender.students[student_id]
        
        return render_template(
            "recommendations.html",
            message=f"New student {name or 'Unknown'} registered with ID {student_id}.",
            recommendations=recommendations,
            student_id=student_id,
            student_name=student_info['name'],
            student_branch=student_info['branch'],
            student_semester=student_info['semester'],
            student_cgpa=student_info['cgpa'],
            student_domains=', '.join(student_info.get('domains', [])),
            student_cluster=recommender.get_student_cluster(student_id)
        )
    
    # Get recommendations using hybrid approach
    recommendations = recommender.get_recommendations(student_id, 10)
    
    # Get student info
    student_info = recommender.students[student_id]
    student_cluster = recommender.get_student_cluster(student_id)
    
    # Apply semester and CGPA filtering
    filtered_recommendations = []
    for rec in recommendations:
        # Semester constraint: ideal_sem should be <= student_sem + 1
        if rec['ideal_sem'] <= student_info['semester'] + 1:
            # CGPA constraint: if student has low CGPA, avoid advanced courses
            if student_info['cgpa'] >= 7.0 or rec['level'] < 400:
                filtered_recommendations.append(rec)
    
    return render_template(
        "recommendations.html",
        student_id=student_id,
        student_name=student_info['name'],
        student_branch=student_info['branch'],
        student_semester=student_info['semester'],
        student_cgpa=student_info['cgpa'],
        student_domains=', '.join(student_info.get('domains', [])),
        student_cluster=student_cluster,
        recommendations=filtered_recommendations[:10],
        error=None
    )

@app.route("/analytics")
def analytics():
    stats, top_rated, most_popular = recommender.get_analytics()
    return render_template(
        "analytics.html",
        stats=stats,
        top_rated=top_rated,
        most_popular=most_popular
    )

@app.route("/unified_recommendations/<int:student_id>")
def unified_recommendations(student_id):
    if student_id not in recommender.students:
        return render_template(
            "unified.html",
            error="Student ID not found.",
            courses=[],
            books=[]
        )
    
    student_info = recommender.students[student_id]
    courses, books = recommender.get_unified_recommendations(student_id)
    
    # Enhance books with stats
    enhanced_books = []
    for book in books:
        book_id = book['book_id']
        book_stats = recommender.book_stats.get(book_id, {'avg_rating': 0, 'rating_count': 0})
        enhanced_book = book.copy()
        enhanced_book.update({
            'avg_rating': book_stats['avg_rating'],
            'rating_count': book_stats['rating_count']
        })
        enhanced_books.append(enhanced_book)
    
    return render_template(
        "unified.html",
        student_id=student_id,
        student_name=student_info['name'],
        student_branch=student_info['branch'],
        student_semester=student_info['semester'],
        student_cgpa=student_info['cgpa'],
        student_domains=', '.join(student_info.get('domains', [])),
        courses=courses,
        books=enhanced_books,
        error=None
    )

@app.route("/trending_items")
def trending_items():
    trending_courses, trending_books = recommender.get_trending_items()
    return render_template(
        "trending.html",
        trending_courses=trending_courses,
        trending_books=trending_books
    )

@app.route("/student_progress/<int:student_id>")
def student_progress(student_id):
    if student_id not in recommender.students:
        return render_template(
            "progress.html",
            error="Student ID not found.",
            student_id=student_id
        )
    
    student_info = recommender.students[student_id]
    progress_stats = recommender.get_student_progress(student_id)
    watching_report = recommender.get_watching_hours_report(student_id)
    
    return render_template(
        "progress.html",
        student_id=student_id,
        student_name=student_info['name'],
        student_branch=student_info['branch'],
        student_semester=student_info['semester'],
        student_cgpa=student_info['cgpa'],
        student_domains=', '.join(student_info.get('domains', [])),
        progress_stats=progress_stats,
        watching_report=watching_report,
        error=None
    )

@app.route("/learning_path/<int:student_id>/<domain>")
def learning_path(student_id, domain):
    if student_id not in recommender.students:
        return render_template(
            "learning_path.html",
            error="Student ID not found.",
            student_id=student_id
        )
    
    student_info = recommender.students[student_id]
    path = recommender.get_learning_path(student_id, domain)
    
    return render_template(
        "learning_path.html",
        student_id=student_id,
        student_name=student_info['name'],
        student_branch=student_info['branch'],
        student_semester=student_info['semester'],
        student_cgpa=student_info['cgpa'],
        student_domains=', '.join(student_info.get('domains', [])),
        domain=domain,
        path=path,
        error=None
    )

@app.route("/similar_books/<int:book_id>")
def similar_books(book_id):
    if book_id not in recommender.books:
        return render_template(
            "similar_books.html",
            error="Book not found.",
            book_id=book_id
        )
    
    book_info = recommender.books[book_id]
    similar = recommender.get_similar_books(book_id, 10)
    
    return render_template(
        "similar_books.html",
        book_id=book_id,
        book_title=book_info['title'],
        book_author=book_info['author'],
        book_domain=book_info['domain'],
        similar_books=similar,
        error=None
    )

@app.route("/course_details/<int:course_id>")
def course_details(course_id):
    course_info, course_stats = recommender.get_course_details(course_id)
    
    if not course_info:
        return render_template(
            "course_details.html",
            error="Course not found.",
            course_id=course_id
        )
    
    # Get student progress if student_id is provided
    student_id = request.args.get("student_id", type=int)
    student_progress = None
    if student_id and student_id in recommender.student_progress:
        student_progress = recommender.student_progress[student_id].get(course_id)
    
    # Get similar courses
    similar_courses = recommender.get_similar_courses(course_id, 5)
    
    return render_template(
        "course_details.html",
        course_id=course_id,
        course=course_info,
        course_stats=course_stats,
        student_progress=student_progress,
        similar_courses=similar_courses,
        error=None
    )

@app.route("/books")
def books():
    return render_template(
        "books.html",
        books=recommender.books
    )

@app.route("/course_engagement")
def course_engagement():
    # This would typically aggregate data from multiple sources
    # For now, we'll simulate some data
    course_engagement_data = []
    for course_id, course_info in recommender.courses.items():
        if course_id in recommender.course_stats:
            # Simulate some engagement metrics
            total_watching_hours = recommender.course_stats[course_id]['enrollment_count'] * 8.5
            completion_rate = min(100, recommender.course_stats[course_id]['avg_rating'] * 20)
            
            engagement_record = {
                'course_name': course_info['course_name'],
                'domain': course_info['domain'],
                'enrollment_count': recommender.course_stats[course_id]['enrollment_count'],
                'avg_rating': recommender.course_stats[course_id]['avg_rating'],
                'total_watching_hours': total_watching_hours,
                'completion_rate': round(completion_rate, 1)
            }
            course_engagement_data.append(engagement_record)
    
    # Sort by enrollment count
    course_engagement_data.sort(key=lambda x: x['enrollment_count'], reverse=True)
    
    # Simulate top students data
    top_students_data = []
    for student_id, student_info in list(recommender.students.items())[:10]:
        # Simulate student engagement metrics
        courses_enrolled = len(recommender.student_progress.get(student_id, {}))
        total_watching_hours = sum(
            progress.get('watching_hours', 0) 
            for progress in recommender.student_progress.get(student_id, {}).values()
        )
        avg_progress = sum(
            progress.get('progress_percentage', 0) 
            for progress in recommender.student_progress.get(student_id, {}).values()
        ) / max(1, courses_enrolled) if courses_enrolled > 0 else 0
        
        student_record = {
            'name': student_info['name'],
            'branch': student_info['branch'],
            'courses_enrolled': courses_enrolled,
            'total_watching_hours': total_watching_hours,
            'avg_progress': avg_progress
        }
        top_students_data.append(student_record)
    
    # Sort by total watching hours
    top_students_data.sort(key=lambda x: x['total_watching_hours'], reverse=True)
    
    return render_template(
        "course_engagement.html",
        total_students=len(recommender.students),
        total_courses=len(recommender.courses),
        total_enrollments=sum(len(recommender.student_progress.get(sid, {})) for sid in recommender.students),
        course_engagement=course_engagement_data[:10],
        top_students=top_students_data[:10]
    )

@app.route("/test_youtube_links")
def test_youtube_links():
    """Test route to verify YouTube links are working"""
    # Get a few sample books with YouTube links
    sample_books = []
    for book_id, book_info in list(recommender.books.items())[:5]:
        if book_info.get('youtube_url'):
            sample_books.append({
                'book_id': book_id,
                'title': book_info['title'],
                'author': book_info['author'],
                'youtube_url': book_info['youtube_url']
            })
    
    # Get a few sample courses with YouTube links
    sample_courses = []
    for course_id, course_info in list(recommender.courses.items())[:5]:
        if course_info.get('youtube_url'):
            sample_courses.append({
                'course_id': course_id,
                'course_name': course_info['course_name'],
                'youtube_url': course_info['youtube_url']
            })
    
    return render_template_string("""
    <!DOCTYPE html>
    <html>
    <head>
        <title>YouTube Links Test</title>
        <link href="https://cdn.jsdelivr.net/npm/bootstrap@5.3.0/dist/css/bootstrap.min.css" rel="stylesheet">
        <script src="https://kit.fontawesome.com/a076d05399.js" crossorigin="anonymous"></script>
    </head>
    <body>
        <div class="container mt-4">
            <h1>YouTube Links Test</h1>
            
            <div class="card mb-4">
                <div class="card-header bg-primary text-white">
                    <h3>Book YouTube Links</h3>
                </div>
                <div class="card-body">
                    {% if sample_books %}
                        <ul class="list-group">
                        {% for book in sample_books %}
                            <li class="list-group-item d-flex justify-content-between align-items-center">
                                {{ book.title }} by {{ book.author }}
                                <a href="{{ book.youtube_url }}" target="_blank" class="btn btn-danger btn-sm">
                                    <i class="fab fa-youtube"></i> Watch on YouTube
                                </a>
                            </li>
                        {% endfor %}
                        </ul>
                    {% else %}
                        <p class="text-muted">No books with YouTube links found.</p>
                    {% endif %}
                </div>
            </div>
            
            <div class="card">
                <div class="card-header bg-success text-white">
                    <h3>Course YouTube Links</h3>
                </div>
                <div class="card-body">
                    {% if sample_courses %}
                        <ul class="list-group">
                        {% for course in sample_courses %}
                            <li class="list-group-item d-flex justify-content-between align-items-center">
                                {{ course.course_name }}
                                <a href="{{ course.youtube_url }}" target="_blank" class="btn btn-danger btn-sm">
                                    <i class="fab fa-youtube"></i> Watch on YouTube
                                </a>
                            </li>
                        {% endfor %}
                        </ul>
                    {% else %}
                        <p class="text-muted">No courses with YouTube links found.</p>
                    {% endif %}
                </div>
            </div>
            
            <div class="mt-3">
                <a href="/" class="btn btn-secondary">Back to Home</a>
            </div>
        </div>
    </body>
    </html>
    """, sample_books=sample_books, sample_courses=sample_courses)

@app.route("/test_department_branch")
def test_department_branch():
    """Test to check department vs branch matching"""
    # Check a sample student and course
    student_id = 17  # Test Student
    if student_id not in recommender.students:
        return "Student not found"
    
    student_info = recommender.students[student_id]
    student_branch = student_info['branch']
    
    # Check all courses
    mismatched_courses = []
    matched_courses = []
    
    for course_id, course_info in recommender.courses.items():
        department = course_info['department']
        if department == student_branch:
            matched_courses.append({
                'course_id': course_id,
                'course_name': course_info['course_name'],
                'department': department
            })
        else:
            mismatched_courses.append({
                'course_id': course_id,
                'course_name': course_info['course_name'],
                'department': department,
                'student_branch': student_branch
            })
    
    return render_template_string("""
    <!DOCTYPE html>
    <html>
    <head>
        <title>Department vs Branch Test</title>
        <link href="https://cdn.jsdelivr.net/npm/bootstrap@5.3.0/dist/css/bootstrap.min.css" rel="stylesheet">
    </head>
    <body>
        <div class="container mt-4">
            <h1>Department vs Branch Matching Test</h1>
            
            <div class="card mb-4">
                <div class="card-header bg-primary text-white">
                    <h3>Student Information</h3>
                </div>
                <div class="card-body">
                    <p><strong>Student ID:</strong> {{ student_id }}</p>
                    <p><strong>Branch:</strong> {{ student_branch }}</p>
                </div>
            </div>
            
            <div class="card mb-4">
                <div class="card-header bg-success text-white">
                    <h3>Matching Courses ({{ matched_courses|length }})</h3>
                </div>
                <div class="card-body">
                    {% if matched_courses %}
                        <ul class="list-group">
                        {% for course in matched_courses %}
                            <li class="list-group-item">
                                {{ course.course_name }} (ID: {{ course.course_id }}, Department: {{ course.department }})
                            </li>
                        {% endfor %}
                        </ul>
                    {% else %}
                        <p class="text-muted">No matching courses found.</p>
                    {% endif %}
                </div>
            </div>
            
            <div class="card">
                <div class="card-header bg-warning text-dark">
                    <h3>Mismatched Courses ({{ mismatched_courses|length }})</h3>
                </div>
                <div class="card-body">
                    {% if mismatched_courses %}
                        <ul class="list-group">
                        {% for course in mismatched_courses %}
                            <li class="list-group-item">
                                {{ course.course_name }} (ID: {{ course.course_id }}, Department: {{ course.department }}, Student Branch: {{ course.student_branch }})
                            </li>
                        {% endfor %}
                        </ul>
                    {% else %}
                        <p class="text-muted">All courses match.</p>
                    {% endif %}
                </div>
            </div>
            
            <div class="mt-3">
                <a href="/" class="btn btn-secondary">Back to Home</a>
            </div>
        </div>
    </body>
    </html>
    """, 
    student_id=student_id,
    student_branch=student_branch,
    matched_courses=matched_courses,
    mismatched_courses=mismatched_courses)

@app.route("/debug_recommendations/<int:student_id>")
def debug_recommendations(student_id):
    """Debug route to check why recommendations aren't showing"""
    if student_id not in recommender.students:
        return f"Student ID {student_id} not found in students data"
    
    student_info = recommender.students[student_id]
    
    # Check if student has ratings
    student_ratings = [e for e in recommender.enrollments if e['student_id'] == student_id]
    
    # Get recommendations using both methods
    collab_recs = recommender.collaborative_filtering(student_id, 5)
    content_recs = recommender.content_based_filtering(student_id, 5)
    
    # Check student domains
    student_domains = student_info.get('domains', [])
    
    # Check courses in same domain
    domain_courses = []
    for course_id, course_info in recommender.courses.items():
        if course_info['domain'] in student_domains:
            domain_courses.append({
                'course_id': course_id,
                'course_name': course_info['course_name'],
                'domain': course_info['domain']
            })
    
    return render_template_string("""
    <!DOCTYPE html>
    <html>
    <head>
        <title>Debug Recommendations</title>
        <link href="https://cdn.jsdelivr.net/npm/bootstrap@5.3.0/dist/css/bootstrap.min.css" rel="stylesheet">
    </head>
    <body>
        <div class="container mt-4">
            <h1>Debug Recommendations for Student ID: {{ student_id }}</h1>
            
            <div class="card mb-4">
                <div class="card-header bg-primary text-white">
                    <h3>Student Information</h3>
                </div>
                <div class="card-body">
                    <p><strong>Name:</strong> {{ student_info.name }}</p>
                    <p><strong>Branch:</strong> {{ student_info.branch }}</p>
                    <p><strong>Semester:</strong> {{ student_info.semester }}</p>
                    <p><strong>CGPA:</strong> {{ student_info.cgpa }}</p>
                    <p><strong>Domains:</strong> {{ student_domains|join(', ') }}</p>
                    <p><strong>Number of Ratings:</strong> {{ student_ratings|length }}</p>
                </div>
            </div>
            
            <div class="card mb-4">
                <div class="card-header bg-success text-white">
                    <h3>Collaborative Filtering Recommendations</h3>
                </div>
                <div class="card-body">
                    {% if collab_recs %}
                        <ul class="list-group">
                        {% for rec in collab_recs %}
                            <li class="list-group-item">
                                {{ rec.course_name }} (ID: {{ rec.course_id }}, Domain: {{ rec.domain }})
                            </li>
                        {% endfor %}
                        </ul>
                    {% else %}
                        <p class="text-muted">No collaborative filtering recommendations found.</p>
                    {% endif %}
                </div>
            </div>
            
            <div class="card mb-4">
                <div class="card-header bg-warning text-dark">
                    <h3>Content-Based Filtering Recommendations</h3>
                </div>
                <div class="card-body">
                    {% if content_recs %}
                        <ul class="list-group">
                        {% for rec in content_recs %}
                            <li class="list-group-item">
                                {{ rec.course_name }} (ID: {{ rec.course_id }}, Domain: {{ rec.domain }}, Score: {{ rec.score }})
                                {% if rec.domain_match %}<span class="badge bg-success">Domain Match</span>{% endif %}
                            </li>
                        {% endfor %}
                        </ul>
                    {% else %}
                        <p class="text-muted">No content-based filtering recommendations found.</p>
                    {% endif %}
                </div>
            </div>
            
            <div class="card">
                <div class="card-header bg-info text-white">
                    <h3>Courses in Student's Domains</h3>
                </div>
                <div class="card-body">
                    {% if domain_courses %}
                        <ul class="list-group">
                        {% for course in domain_courses %}
                            <li class="list-group-item">
                                {{ course.course_name }} (ID: {{ course.course_id }}, Domain: {{ course.domain }})
                            </li>
                        {% endfor %}
                        </ul>
                    {% else %}
                        <p class="text-muted">No courses found in student's domains.</p>
                    {% endif %}
                </div>
            </div>
            
            <div class="mt-3">
                <a href="/" class="btn btn-secondary">Back to Home</a>
            </div>
        </div>
    </body>
    </html>
    """, 
    student_id=student_id,
    student_info=student_info,
    student_domains=student_domains,
    student_ratings=student_ratings,
    collab_recs=collab_recs,
    content_recs=content_recs,
    domain_courses=domain_courses)

if __name__ == "__main__":
    app.run(debug=True)