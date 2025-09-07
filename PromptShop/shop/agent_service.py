import os
from openai import OpenAI
from dotenv import load_dotenv
from typing import Dict, List, Optional

load_dotenv()

# Product context data
PRODUCTS = {
    "laptops": [
        {"product_id": "123f", "p_name": "Laptop A", "price": "40$"},
        {"product_id": "124f", "p_name": "Laptop B", "price": "80$"},
        {"product_id": "125f", "p_name": "Laptop C", "price": "10$"},
    ],
    "mobiles_phones": [
        {"product_id": "200f", "p_name": "Phone A", "price": "50$"},
        {"product_id": "201f", "p_name": "Phone B", "price": "10$"},
    ],
    "tablets": [
        {"product_id": "300f", "p_name": "Tablet A", "price": "10$"},
    ]
}

# Configure OpenAI client with Gemini backend
def get_openai_client():
    """Configure OpenAI client to use Gemini API"""
    try:
        gemini_api_key = os.getenv("GEMINI_API_KEY")
        if not gemini_api_key:
            return None

        client = OpenAI(
            api_key=gemini_api_key,
            base_url="https://generativelanguage.googleapis.com/v1beta/openai/"
        )
        
        return client
    except Exception as e:
        print(f"Error configuring OpenAI client: {e}")
        return None

# Product search and recommendation functions
# Main function to process user queries
def process_user_query(user_input: str) -> str:
    """Process user query using OpenAI SDK with Gemini backend"""
    try:
        client = get_openai_client()
        if not client:
            return "Sorry, I'm having trouble connecting to the AI service. Please try again."

        # Get all products info
        all_products = "🛍️ Our Available Products:\n\n"
        for category, products in PRODUCTS.items():
            all_products += f"📱 {category.replace('_', ' ').title()}:\n"
            for item in products:
                all_products += f"• {item['p_name']} - {item['price']} (ID: {item['product_id']})\n"
            all_products += "\n"

        # System prompt for the AI assistant
        system_prompt = """You are an intelligent AI shopping assistant for TechMart e-commerce platform. 
        Help customers find products, provide recommendations, compare items, and answer questions about our inventory.
        
        Available products in our store:
        - Laptops: Laptop A ($40), Laptop B ($80), Laptop C ($10)
        - Mobile Phones: Phone A ($50), Phone B ($10)  
        - Tablets: Tablet A ($10)
        
        Always be helpful, friendly, and provide specific product information including IDs and prices."""

        # Enhanced user prompt with context
        user_prompt = f"""
        Customer Query: "{user_input}"
        
        Product Database Context:
        {all_products}
        
        Please help the customer with their request. Provide specific product recommendations, 
        prices, and IDs when relevant. Be conversational and helpful.
        """

        # Make API call to Gemini via OpenAI-compatible endpoint
        response = client.chat.completions.create(
            model="gemini-2.0-flash-exp",
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt}
            ],
            max_tokens=500,
            temperature=0.7
        )
        
        if response.choices and response.choices[0].message:
            return response.choices[0].message.content
        else:
            return "I apologize, but I couldn't process your request. Please try again."
        
    except Exception as e:
        print(f"Error in process_user_query: {e}")
        return f"Sorry, I encountered an error: {str(e)}. Please try again."