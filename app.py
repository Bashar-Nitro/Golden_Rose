import logging
import os
from pathlib import Path
from typing import List, Dict, Any, Optional

import numpy as np
import pandas as pd
import scipy.sparse as sp
import tensorflow as tf
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.preprocessing import OneHotEncoder, MinMaxScaler
from sklearn.metrics.pairwise import cosine_similarity
import joblib
from flask import Flask, jsonify, request

# Setup logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Configuration
DATA_DIR = Path("./data")
ARTIFACT_DIR = Path("./artifacts")

class MatrixFactorizationModel(tf.keras.Model):
    """Matrix Factorization model for collaborative filtering."""
    
    def __init__(self, num_users, num_items, embedding_dim=64, **kwargs):
        super().__init__(**kwargs)
        self.num_users = num_users
        self.num_items = num_items
        self.embedding_dim = embedding_dim
        
        # User and item embeddings
        self.user_embedding = tf.keras.layers.Embedding(num_users, embedding_dim)
        self.item_embedding = tf.keras.layers.Embedding(num_items, embedding_dim)
        
        # Bias terms
        self.user_bias = tf.keras.layers.Embedding(num_users, 1)
        self.item_bias = tf.keras.layers.Embedding(num_items, 1)
        
        # Global bias
        self.global_bias = tf.Variable(0.0, trainable=True)
    
    def call(self, inputs):
        user_id = inputs["user_id"]
        item_id = inputs["item_id"]
        
        # Get embeddings
        user_vec = self.user_embedding(user_id)
        item_vec = self.item_embedding(item_id)
        
        # Get biases
        user_bias = self.user_bias(user_id)
        item_bias = self.item_bias(item_id)
        
        # Compute dot product
        dot_product = tf.reduce_sum(user_vec * item_vec, axis=1, keepdims=True)
        
        # Add biases
        rating = dot_product + user_bias + item_bias + self.global_bias
        
        return tf.squeeze(rating)
    
    def get_config(self):
        config = super().get_config()
        config.update({
            "num_users": self.num_users,
            "num_items": self.num_items,
            "embedding_dim": self.embedding_dim,
        })
        return config
    
    @classmethod
    def from_config(cls, config):
        return cls(**config)

class TravelRecommendationSystem:
    """Complete travel recommendation system with multiple strategies."""
    
    def __init__(self):
        """Initialize and load all models and data."""
        logger.info("Initializing Travel Recommendation System...")
        
        # Load data
        self.load_data()
        
        # Load trained models and artifacts
        self.load_models()
        
        logger.info("✅ Travel Recommendation System initialized successfully!")
    
    def load_data(self):
        """Load CSV data files."""
        logger.info("Loading CSV data...")
        
        def _read_csv(name: str) -> pd.DataFrame:
            fp = DATA_DIR / name
            df = pd.read_csv(fp)
            df.columns = df.columns.str.strip().str.lower()
            return df
        
        self.travels = _read_csv("travels.csv")
        self.categories = _read_csv("categories.csv")
        self.hotels = _read_csv("hotels.csv")
        self.restaurants = _read_csv("restaurants.csv")
        self.cities = _read_csv("cities.csv")
        self.users = _read_csv("users.csv")
        
        logger.info(f"Loaded {len(self.travels)} travels, {len(self.users)} users")
    
    def load_models(self):
        """Load all trained models and preprocessors."""
        logger.info("Loading trained models and artifacts...")
        
        # Load ID mappings first to get dimensions
        mappings = joblib.load(ARTIFACT_DIR / "mappings.pkl")
        self.user_ids = mappings["user_ids"]
        self.item_ids = mappings["item_ids"]
        self.user_id_map = mappings["user_id_map"]
        self.item_id_map = mappings["item_id_map"]
        
        # Create reverse mappings
        self.user_idx_to_id = {idx: user_id for user_id, idx in self.user_id_map.items()}
        self.item_idx_to_id = {idx: item_id for item_id, idx in self.item_id_map.items()}
        
        # Get dimensions for model
        num_users = len(self.user_ids)
        num_items = len(self.item_ids)
        
        # Create a new model instance with correct dimensions
        self.tf_model = MatrixFactorizationModel(num_users, num_items, embedding_dim=64)
        
        # Try to load weights from the saved model
        try:
            saved_model = tf.keras.models.load_model(ARTIFACT_DIR / "tensorflow_cf_model.keras")
            # Copy weights from saved model
            self.tf_model.set_weights(saved_model.get_weights())
            logger.info("✅ Loaded model weights successfully")
        except Exception as e:
            logger.warning(f"Could not load saved model weights: {e}")
            logger.info("Using randomly initialized model")
        
        # Load feature matrices
        self.user_features = sp.load_npz(ARTIFACT_DIR / "user_features.npz")
        self.item_features = sp.load_npz(ARTIFACT_DIR / "item_features.npz")
        
        # Load TF-IDF components
        self.tfidf_matrix = sp.load_npz(ARTIFACT_DIR / "item_tfidf.npz")
        self.tfidf_vectorizer = joblib.load(ARTIFACT_DIR / "tfidf_vectorizer.pkl")
        
        # Load trending scores
        self.trending_scores = pd.read_pickle(ARTIFACT_DIR / "trending.pkl")
        
        # Load encoders
        self.user_encoder = joblib.load(ARTIFACT_DIR / "user_ohe_encoder.pkl")
        item_encoders = joblib.load(ARTIFACT_DIR / "item_encoders.pkl")
        self.item_num_scaler = item_encoders["num_scaler"]
        self.item_cat_encoder = item_encoders["cat_encoder"]
        
        logger.info("✅ All models and artifacts loaded successfully!")
    
    def get_general_recommendations(self, num_recommendations: int = 5) -> List[Dict[str, Any]]:
        """Get general trending recommendations."""
        logger.info("Getting general trending recommendations...")
        
        # Get top trending travel IDs
        top_trending = self.trending_scores.head(num_recommendations)
        
        recommendations = []
        for travel_id, score in top_trending.items():
            travel_info = self.get_travel_info(travel_id)
            if travel_info:
                travel_info["trending_score"] = float(score)
                travel_info["recommendation_type"] = "trending"
                recommendations.append(travel_info)
        
        logger.info(f"✅ Generated {len(recommendations)} general recommendations")
        return recommendations
    
    def get_user_recommendations(self, user_id: int, num_recommendations: int = 5) -> List[Dict[str, Any]]:
        """Get personalized recommendations for a user using collaborative filtering."""
        logger.info(f"Getting personalized recommendations for user {user_id}...")
        
        if user_id not in self.user_id_map:
            logger.warning(f"User {user_id} not found in training data, falling back to trending")
            return self.get_general_recommendations(num_recommendations)
        
        user_idx = self.user_id_map[user_id]
        
        # Get all items for prediction
        all_item_indices = list(range(len(self.item_ids)))
        user_indices = [user_idx] * len(all_item_indices)
        
        # Predict scores for all items
        predictions = self.tf_model.predict({
            "user_id": np.array(user_indices),
            "item_id": np.array(all_item_indices)
        }, verbose=0)
        
        # Get top recommendations
        top_indices = np.argsort(predictions)[::-1][:num_recommendations]
        
        recommendations = []
        for idx in top_indices:
            item_id = self.item_idx_to_id[idx]
            travel_info = self.get_travel_info(item_id)
            if travel_info:
                travel_info["predicted_score"] = float(predictions[idx])
                travel_info["recommendation_type"] = "collaborative_filtering"
                recommendations.append(travel_info)
        
        logger.info(f"✅ Generated {len(recommendations)} personalized recommendations")
        return recommendations
    
    def get_similar_travel_recommendations(self, travel_id: int, num_recommendations: int = 5) -> List[Dict[str, Any]]:
        """Get similar travel recommendations using content-based filtering."""
        logger.info(f"Getting similar travel recommendations for travel {travel_id}...")
        
        if travel_id not in self.item_id_map:
            logger.warning(f"Travel {travel_id} not found in training data, falling back to trending")
            return self.get_general_recommendations(num_recommendations)
        
        item_idx = self.item_id_map[travel_id]
        
        # Get TF-IDF similarity
        item_tfidf = self.tfidf_matrix[item_idx]
        similarities = cosine_similarity(item_tfidf, self.tfidf_matrix).flatten()
        
        # Get top similar items (excluding the item itself)
        similar_indices = np.argsort(similarities)[::-1][1:num_recommendations+1]
        
        recommendations = []
        for idx in similar_indices:
            similar_item_id = self.item_idx_to_id[idx]
            travel_info = self.get_travel_info(similar_item_id)
            if travel_info:
                travel_info["similarity_score"] = float(similarities[idx])
                travel_info["recommendation_type"] = "content_based"
                recommendations.append(travel_info)
        
        logger.info(f"✅ Generated {len(recommendations)} similar travel recommendations")
        return recommendations
    
    def get_hybrid_recommendations(self, travel_id: int, user_id: int, num_recommendations: int = 5) -> List[Dict[str, Any]]:
        """Get hybrid recommendations combining content-based and collaborative filtering."""
        logger.info(f"Getting hybrid recommendations for travel {travel_id} and user {user_id}...")
        
        # Check if both IDs exist
        if travel_id not in self.item_id_map or user_id not in self.user_id_map:
            logger.warning("Travel or user not found in training data, falling back to content-based")
            return self.get_similar_travel_recommendations(travel_id, num_recommendations)
        
        user_idx = self.user_id_map[user_id]
        item_idx = self.item_id_map[travel_id]
        
        # Get content-based similarities
        item_tfidf = self.tfidf_matrix[item_idx]
        content_similarities = cosine_similarity(item_tfidf, self.tfidf_matrix).flatten()
        
        # Get collaborative filtering scores for the user
        all_item_indices = list(range(len(self.item_ids)))
        user_indices = [user_idx] * len(all_item_indices)
        
        cf_scores = self.tf_model.predict({
            "user_id": np.array(user_indices),
            "item_id": np.array(all_item_indices)
        }, verbose=0)
        
        # Combine scores (weighted average)
        content_weight = 0.6
        cf_weight = 0.4
        
        # Normalize scores to [0,1]
        content_similarities_norm = (content_similarities - content_similarities.min()) / (content_similarities.max() - content_similarities.min() + 1e-8)
        cf_scores_norm = (cf_scores - cf_scores.min()) / (cf_scores.max() - cf_scores.min() + 1e-8)
        
        hybrid_scores = content_weight * content_similarities_norm + cf_weight * cf_scores_norm
        
        # Get top recommendations (excluding the original item)
        hybrid_scores[item_idx] = -1  # Exclude original item
        top_indices = np.argsort(hybrid_scores)[::-1][:num_recommendations]
        
        recommendations = []
        for idx in top_indices:
            if hybrid_scores[idx] > 0:  # Only positive scores
                item_id = self.item_idx_to_id[idx]
                travel_info = self.get_travel_info(item_id)
                if travel_info:
                    travel_info["hybrid_score"] = float(hybrid_scores[idx])
                    travel_info["content_similarity"] = float(content_similarities[idx])
                    travel_info["cf_score"] = float(cf_scores[idx])
                    travel_info["recommendation_type"] = "hybrid"
                    recommendations.append(travel_info)
        
        logger.info(f"✅ Generated {len(recommendations)} hybrid recommendations")
        return recommendations
    
    def get_travel_info(self, travel_id: int) -> Optional[Dict[str, Any]]:
        """Get detailed information about a travel package."""
        travel_row = self.travels[self.travels["id"] == travel_id]
        
        if travel_row.empty:
            return None
        
        travel = travel_row.iloc[0]
        
        # Get related information
        category_name = self.categories[self.categories["id"] == travel["category_id"]]["name"].iloc[0] if not self.categories[self.categories["id"] == travel["category_id"]].empty else "Unknown"
        
        hotel_name = self.hotels[self.hotels["id"] == travel["hotel_id"]]["name"].iloc[0] if not self.hotels[self.hotels["id"] == travel["hotel_id"]].empty else "Unknown"
        
        restaurant_name = self.restaurants[self.restaurants["id"] == travel["restaurant_id"]]["name"].iloc[0] if not self.restaurants[self.restaurants["id"] == travel["restaurant_id"]].empty else "Unknown"
        
        city_name = "Unknown"
        if pd.notna(travel.get("city_id")):
            city_row = self.cities[self.cities["id"] == travel["city_id"]]
            if not city_row.empty:
                city_name = city_row["name"].iloc[0]
        
        return {
            "travel_id": int(travel["id"]),
            "name": travel["name"],
            "description": travel.get("description", ""),
            "cost": float(travel["cost"]),
            "start_date": str(travel["start_date"]),
            "end_date": str(travel["end_date"]),
            "is_group": bool(travel["is_group"]),
            "category": category_name,
            "hotel": hotel_name,
            "restaurant": restaurant_name,
            "city": city_name
        }

# Initialize the recommendation system
logger.info("Initializing recommendation system...")
rec_system = TravelRecommendationSystem()

# Create Flask app
app = Flask(__name__)

@app.route("/", methods=["GET"])
def health_check():
    """Health check endpoint."""
    return jsonify({
        "status": "healthy",
        "message": "Travel Recommendation API is running!",
        "endpoints": [
            "GET /recommendations/general - General trending recommendations",
            "GET /recommendations/user/<user_id> - Personalized recommendations",
            "GET /recommendations/similar/<travel_id> - Similar travel recommendations", 
            "GET /recommendations/similar/<travel_id>/user/<user_id> - Hybrid recommendations"
        ]
    })

@app.route("/recommendations/general", methods=["GET"])
def get_general_recommendations():
    """Endpoint 1: General trending recommendations (no input required)."""
    try:
        num_recs = request.args.get("limit", 5, type=int)
        if num_recs <= 0 or num_recs > 20:
            num_recs = 5
            
        recommendations = rec_system.get_general_recommendations(num_recs)
        
        return jsonify({
            "status": "success",
            "recommendation_type": "general_trending",
            "count": len(recommendations),
            "recommendations": recommendations
        })
        
    except Exception as e:
        logger.error(f"Error in general recommendations: {str(e)}")
        return jsonify({
            "status": "error",
            "message": f"Failed to generate recommendations: {str(e)}"
        }), 500

@app.route("/recommendations/user/<int:user_id>", methods=["GET"])
def get_user_recommendations(user_id: int):
    """Endpoint 2: Personalized recommendations for a specific user."""
    try:
        num_recs = request.args.get("limit", 5, type=int)
        if num_recs <= 0 or num_recs > 20:
            num_recs = 5
            
        recommendations = rec_system.get_user_recommendations(user_id, num_recs)
        
        return jsonify({
            "status": "success", 
            "recommendation_type": "personalized",
            "user_id": user_id,
            "count": len(recommendations),
            "recommendations": recommendations
        })
        
    except Exception as e:
        logger.error(f"Error in user recommendations for user {user_id}: {str(e)}")
        return jsonify({
            "status": "error",
            "message": f"Failed to generate recommendations: {str(e)}"
        }), 500

@app.route("/recommendations/similar/<int:travel_id>", methods=["GET"])
def get_similar_travel_recommendations(travel_id: int):
    """Endpoint 3: Similar travel recommendations based on content."""
    try:
        num_recs = request.args.get("limit", 5, type=int)
        if num_recs <= 0 or num_recs > 20:
            num_recs = 5
            
        recommendations = rec_system.get_similar_travel_recommendations(travel_id, num_recs)
        
        return jsonify({
            "status": "success",
            "recommendation_type": "content_based",
            "base_travel_id": travel_id,
            "count": len(recommendations),
            "recommendations": recommendations
        })
        
    except Exception as e:
        logger.error(f"Error in similar travel recommendations for travel {travel_id}: {str(e)}")
        return jsonify({
            "status": "error",
            "message": f"Failed to generate recommendations: {str(e)}"
        }), 500

@app.route("/recommendations/similar/<int:travel_id>/user/<int:user_id>", methods=["GET"])
def get_hybrid_recommendations(travel_id: int, user_id: int):
    """Endpoint 4: Hybrid recommendations combining content-based and collaborative filtering."""
    try:
        num_recs = request.args.get("limit", 5, type=int)
        if num_recs <= 0 or num_recs > 20:
            num_recs = 5
            
        recommendations = rec_system.get_hybrid_recommendations(travel_id, user_id, num_recs)
        
        return jsonify({
            "status": "success",
            "recommendation_type": "hybrid",
            "base_travel_id": travel_id,
            "user_id": user_id,
            "count": len(recommendations),
            "recommendations": recommendations
        })
        
    except Exception as e:
        logger.error(f"Error in hybrid recommendations for travel {travel_id} and user {user_id}: {str(e)}")
        return jsonify({
            "status": "error",
            "message": f"Failed to generate recommendations: {str(e)}"
        }), 500

@app.errorhandler(404)
def not_found(error):
    """Handle 404 errors."""
    return jsonify({
        "status": "error",
        "message": "Endpoint not found. Check the API documentation."
    }), 404

@app.errorhandler(500)
def internal_error(error):
    """Handle 500 errors."""
    return jsonify({
        "status": "error",
        "message": "Internal server error occurred."
    }), 500

if __name__ == "__main__":
    print("🚀 Starting Travel Recommendation API...")
    print("📚 Available endpoints:")
    print("  GET / - Health check and API documentation")
    print("  GET /recommendations/general - General trending recommendations")
    print("  GET /recommendations/user/<user_id> - Personalized recommendations")
    print("  GET /recommendations/similar/<travel_id> - Similar travel recommendations")
    print("  GET /recommendations/similar/<travel_id>/user/<user_id> - Hybrid recommendations")
    print("  Optional query parameter: ?limit=N (default=5, max=20)")
    print("✅ API ready!")
    
    app.run(debug=True, host="0.0.0.0", port=5000) 