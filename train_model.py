from pyspark.sql import SparkSession
from pyspark.sql.functions import col
from pyspark.ml.recommendation import ALS
from pyspark.ml.evaluation import RegressionEvaluator
import os

spark = SparkSession.builder \
    .appName("TrainCourseModel") \
    .master("local[*]") \
    .getOrCreate()

# Load CSV files
courses_df = spark.read.csv("data/courses.csv", header=True, inferSchema=True)
enrollments_df = spark.read.csv("data/enrollments.csv", header=True, inferSchema=True)

# Filter for CSE courses only
cse_courses_df = courses_df.filter(col("department") == "CSE")

# Show statistics
print("Total courses:", courses_df.count())
print("CSE courses:", cse_courses_df.count())

# Filter enrollments to only include CSE courses
cse_course_ids = [row.course_id for row in cse_courses_df.select("course_id").collect()]
cse_enrollments_df = enrollments_df.filter(col("course_id").isin(cse_course_ids))

print("Total enrollments:", enrollments_df.count())
print("CSE enrollments:", cse_enrollments_df.count())

ratings_df = cse_enrollments_df.select(
    col("student_id").cast("int"),
    col("course_id").cast("int"),
    col("rating").cast("float")
).na.drop()

# Show data statistics
print("Ratings count:", ratings_df.count())
ratings_df.show(5)

# Split data
train, test = ratings_df.randomSplit([0.8, 0.2], seed=42)

# Configure ALS model
als = ALS(
    userCol="student_id",
    itemCol="course_id",
    ratingCol="rating",
    maxIter=15,
    regParam=0.01,
    rank=15,
    nonnegative=True,
    coldStartStrategy="drop"
)

print("Training model...")
model = als.fit(train)

# Evaluate model
preds = model.transform(test)
evaluator = RegressionEvaluator(metricName="rmse", labelCol="rating", predictionCol="prediction")
rmse = evaluator.evaluate(preds)
print("Root Mean Square Error (RMSE):", rmse)

# Create models directory if it doesn't exist
os.makedirs("models", exist_ok=True)

# Save model
model.write().overwrite().save("models/course_recommender")
print("Model saved to models/course_recommender")

# Generate some sample recommendations
print("\nGenerating sample recommendations...")
sample_users = train.select("student_id").distinct().limit(3)
recommendations = model.recommendForUserSubset(sample_users, 5)
recommendations.show(truncate=False)

# Also save user and item factors for later use
user_factors = model.userFactors
item_factors = model.itemFactors

user_factors.write().mode("overwrite").parquet("models/user_factors")
item_factors.write().mode("overwrite").parquet("models/item_factors")

print("User and item factors saved to models/ directory")

spark.stop()