# Student Course Recommendation System

## Project Structure
```
student_course_recommender_web/
│
├── app.py                 # Main Flask application
├── train_model.py         # PySpark ALS model training script
├── cluster_students.py    # Student clustering script
├── requirements.txt       # Python dependencies
├── README.md              # This file
│
├── data/
│   ├── students.csv       # Student information
│   ├── courses.csv        # Course catalog
│   ├── books.csv          # Book catalog
│   ├── enrollments.csv    # Course enrollments and ratings
│   ├── book_ratings.csv   # Book ratings
│   ├── student_progress.csv  # Student course progress
│   ├── book_progress.csv  # Student book reading progress
│   ├── student_clusters.csv  # Student clustering results
│   ├── streaming_ratings.csv # Streaming platform ratings
│   └── watching_hours.json   # Watching hours data
│
├── models/                # Trained ALS recommendation model
│
└── templates/             # HTML templates for web interface
    ├── base.html
    ├── index.html
    ├── dashboard.html
    ├── recommendations.html
    ├── book_recommendations.html
    ├── unified.html
    ├── analytics.html
    ├── trending.html
    ├── progress.html
    ├── learning_path.html
    ├── similar_books.html
    ├── books.html
    ├── course_details.html
    ├── course_engagement.html
    ├── student_progress.html
    ├── trending_items.html
    └── unified_recommendations.html
```

## Features
- Intelligent course and book recommendations
- Collaborative and content-based filtering
- Student clustering for personalized learning
- Learning paths for different domains
- Progress tracking for courses and books
- Analytics dashboard
- Trending items discovery
- Similar book recommendations
- Course details and engagement tracking

## Prerequisites
- Python 3.7+
- pip (Python package installer)

## Installation

1. Clone or download the repository
2. Navigate to the project directory:
   ```
   cd c:\Users\RAMYA_H R\OneDrive\Desktop\Spark
   ```

3. Install the required dependencies:
   ```
   pip install -r requirements.txt
   ```

## Running the Application

1. Start the Flask web application:
   ```
   python app.py
   ```

2. Open your web browser and navigate to:
   ```
   http://localhost:5000
   ```

## Using the Application

1. **Home Page**: Enter your student information to get personalized recommendations
2. **Dashboard**: Access all features from the main dashboard
3. **Recommendations**: Get course and book recommendations based on your profile
4. **Learning Paths**: Follow structured learning paths in your chosen domain
5. **Progress Tracking**: Monitor your learning progress and achievements
6. **Analytics**: View insights into course popularity and ratings
7. **Trending Items**: Discover what's popular among students
8. **Book Recommendations**: Get personalized book suggestions

## Data Files Description

- `students.csv`: Contains student information including ID, name, branch, semester, CGPA, and domains of interest
- `courses.csv`: Course catalog with details like course name, department, level, credits, domain, and ideal semester
- `books.csv`: Book catalog with title, author, domain, level, and ISBN
- `enrollments.csv`: Course enrollments with student ID, course ID, and ratings
- `book_ratings.csv`: Book ratings given by students
- `student_progress.csv`: Tracking of student progress in courses
- `book_progress.csv`: Tracking of student progress in reading books
- `student_clusters.csv`: Results of student clustering for personalized learning
- `streaming_ratings.csv`: Ratings from streaming platform usage
- `watching_hours.json`: Detailed watching hours data for courses

## Troubleshooting

### Common Issues

1. **Port already in use**: If you see an error about port 5000 being in use, you can change the port in `app.py`:
   ```python
   if __name__ == "__main__":
       app.run(debug=True, port=5001)  # Change to a different port
   ```

2. **Missing dependencies**: If you encounter import errors, make sure all dependencies are installed:
   ```
   pip install -r requirements.txt
   ```

3. **Permission errors**: On Windows, you might need to run the command prompt as administrator.

## Customization

You can customize the application by:

1. Adding more courses and books to the CSV files
2. Modifying the recommendation algorithms in `app.py`
3. Changing the UI templates in the `templates/` directory
4. Adding new features by extending the Flask routes

## Contributing

1. Fork the repository
2. Create a new branch for your feature
3. Commit your changes
4. Push to the branch
5. Create a pull request

## License

This project is licensed under the MIT License - see the LICENSE file for details.

## Acknowledgments

- Thanks to all contributors who have helped develop this recommendation system
- Inspired by modern educational platforms and recommendation systems