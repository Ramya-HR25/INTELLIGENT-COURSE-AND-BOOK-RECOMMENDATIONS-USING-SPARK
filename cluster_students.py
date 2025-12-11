from pyspark.sql import SparkSession
from pyspark.sql.functions import col, when, sum as spark_sum
from pyspark.ml.feature import VectorAssembler
from pyspark.ml.clustering import KMeans
import os

def cluster_students():
    spark = SparkSession.builder \
        .appName("ClusterStudents") \
        .master("local[*]") \
        .getOrCreate()

    # Load data
    students_df = spark.read.csv("data/students.csv", header=True, inferSchema=True)
    courses_df = spark.read.csv("data/courses.csv", header=True, inferSchema=True)
    enrollments_df = spark.read.csv("data/enrollments.csv", header=True, inferSchema=True)

    # Join enrollments with courses to get domain information
    joined = enrollments_df.join(courses_df, "course_id")

    # Count domain preference per student
    pref_df = joined.groupBy("student_id").pivot("domain").count().na.fill(0)

    # Add cgpa
    full = pref_df.join(students_df.select("student_id", "cgpa"), "student_id")

    # Prepare features for clustering
    # Get all domain columns (excluding student_id and cgpa)
    domain_columns = [col for col in full.columns if col not in ['student_id', 'cgpa']]
    
    assembler = VectorAssembler(
        inputCols=["cgpa"] + domain_columns,
        outputCol="features"
    )

    feat_df = assembler.transform(full)

    # Apply KMeans clustering
    kmeans = KMeans(featuresCol="features", k=3, seed=42)
    model = kmeans.fit(feat_df)
    result = model.transform(feat_df)  # adds prediction (cluster id)

    # Create data directory if it doesn't exist
    os.makedirs("data", exist_ok=True)

    # Save clustering results
    result.select("student_id", "cgpa", "AI", "Systems", "Web", "Programming", "prediction") \
          .write.mode("overwrite").csv("data/student_clusters", header=True)
    
    print("Student clustering completed and saved to data/student_clusters")
    
    # Show cluster centers for interpretation
    centers = model.clusterCenters()
    print("Cluster Centers:")
    for i, center in enumerate(centers):
        print(f"Cluster {i}: {center}")
    
    # Show sample results
    print("\nSample clustering results:")
    result.select("student_id", "cgpa", "prediction").show(10)
    
    spark.stop()

if __name__ == "__main__":
    cluster_students()