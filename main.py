from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from dotenv import load_dotenv
import os
import google.generativeai as genai
import requests
import json
import urllib.parse
import traceback

# --- 1. Load Environment Variables ---
load_dotenv()

# --- 2. FastAPI App Initialization ---
app = FastAPI(
    title="Dining & Travel Compass Backend",
    description="Provides dining and travel recommendations using Gemini and Qloo."
)

# --- 3. Using Gemini LLM ---
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
if not GEMINI_API_KEY:
    raise ValueError("GEMINI_API_KEY not found in .env file. Please check your .env file.")
genai.configure(api_key=GEMINI_API_KEY)
gemini_model = genai.GenerativeModel('gemini-1.5-flash')

# --- 4. Using Qloo API ---
QLOO_API_KEY = os.getenv("QLOO_API_KEY")
if not QLOO_API_KEY:
    raise ValueError("QLOO_API_KEY not found in .env file. Qloo integration requires a valid key.")

QLOO_API_BASE_URL = "https://hackathon.api.qloo.com"
QLOO_HEADERS = {
    "x-api-key": QLOO_API_KEY,
    "Content-Type": "application/json"
}

class RecommendationRequest(BaseModel):
    user_input: str

# --- LLM Helper Functions ---

async def extract_taste_entities(user_input: str):
    """
    Uses Gemini to extract key cultural entities and their domains from user input.
    Focuses on entities relevant to dining and travel.
    """
    prompt = f"""
    The user wants dining or travel recommendations based on their interests.
    Extract up to 3 key cultural entities (e.g., specific food types, restaurant names, travel destinations, movie genres, music genres, art styles) mentioned in the following text.
    For each entity, identify its specific domain (e.g., "dining", "travel", "film", "music", "art").
    Prioritize specific items over general genres if both are present.
    Return the entities as a JSON list of objects with 'name' and 'domain' keys. Ensure the output is *only* the JSON array.

    Example 1:
    User: "I love sushi and want to travel somewhere exciting."
    Output:
    [
        {{"name": "sushi", "domain": "dining"}},
        {{"name": "exciting", "domain": "travel"}}
    ]

    Example 2:
    User: "Suggest a restaurant for someone who likes classical music and art museums."
    Output:
    [
        {{"name": "classical music", "domain": "music"}},
        {{"name": "art museums", "domain": "art"}}
    ]

    Example 3:
    User: "My favorite movie is Pulp Fiction, recommend a cool place to eat."
    Output:
    [
        {{"name": "Pulp Fiction", "domain": "film"}}
    ]

    User: "{user_input}"
    Output:
    """
    try:
        print(f"DEBUG: Sending prompt to Gemini for entity extraction. User input: {user_input}")
        response = gemini_model.generate_content(prompt, request_options={"timeout": 60}) 
        
        if not hasattr(response, 'text') or not response.text:
            print("DEBUG: Gemini response.text is empty or missing.")
            raise ValueError("Gemini returned an empty or invalid text response.")

        text_response = response.text.strip()
        print(f"DEBUG: Raw Gemini response for entity extraction:\n{text_response}")

        if text_response.startswith("```json") and text_response.endswith("```"):
            text_response = text_response[len("```json"):-len("```")].strip()
        
        print(f"DEBUG: Cleaned Gemini response for JSON parsing:\n{text_response}")

        entities = json.loads(text_response)
        print(f"DEBUG: Successfully parsed entities: {entities}")
        if not isinstance(entities, list):
            print(f"DEBUG: Parsed entities is not a list: {type(entities)}")
            raise ValueError("LLM did not return a list of entities.")
        return entities
    except (json.JSONDecodeError, ValueError) as e:
        print(f"Error parsing LLM response for entity extraction: {e}")
        print(f"LLM raw response: {response.text if hasattr(response, 'text') else 'N/A'}")
        traceback.print_exc()
        raise HTTPException(status_code=500, detail="Failed to extract tastes due to LLM response format.")
    except Exception as e:
        print(f"General error in entity extraction: {e}")
        traceback.print_exc()
        raise HTTPException(status_code=500, detail="Failed to extract tastes.")


async def synthesize_recommendations(user_input: str, qloo_data: dict):
    """
    Uses Gemini to synthesize Qloo's data into an explanatory, conversational recommendation.
    """
    qloo_data_str = json.dumps(qloo_data, indent=2)

    prompt = f"""
    You are the "Dining & Travel Compass," an intelligent AI navigator.
    The user shared their interests: "{user_input}"
    Based on Qloo's Taste AI, I've found these cultural affinities for them:
    {qloo_data_str}

    Please provide personalized and engaging recommendations for dining and travel.
    Your response should:
    1.  Clearly list the recommendations from 'qloo_cross_domain_recommendations'.
    2.  **Crucially, explain *why* each recommendation is a good fit, explicitly connecting it to the user's initial interests ('user_original_tastes') and highlighting the cross-domain cultural links found by Qloo (using 'qloo_generated_tags').**
    3.  Suggest one *new, adjacent interest* they might discover, related to dining or travel.
    4.  Maintain a helpful, insightful, and friendly tone.
    5.  Keep the response concise but informative, using clear headings or bullet points.

    Example of desired explanation style: "Given your love for [music_genre], Qloo's data suggests a strong affinity with [travel_destination] because people who enjoy [music_genre] often appreciate the vibrant [cultural_aspect] found in [travel_destination]. This is linked by the tag [common_tag]."
    """
    try:
        print(f"DEBUG: Sending prompt to Gemini for synthesis. Qloo data:\n{qloo_data_str}")
        response = gemini_model.generate_content(prompt, request_options={"timeout": 60})
        
        if not hasattr(response, 'text') or not response.text:
            print("DEBUG: Gemini synthesis response.text is empty or missing.")
            raise ValueError("Gemini returned an empty or invalid text response during synthesis.")

        return response.text
    except Exception as e:
        print(f"Error in LLM synthesis: {e}")
        traceback.print_exc()
        raise HTTPException(status_code=500, detail="Failed to synthesize recommendations.")

# Cross-domain mapping for Qloo entity types
QLOO_DOMAIN_TYPE_MAP = {
    "dining": "urn:entity:place",
    "restaurant": "urn:entity:place",
    "travel": "urn:entity:destination",
    "destination": "urn:entity:destination",
    "film": "urn:entity:movie", 
    "movie": "urn:entity:movie",
    "music": "urn:entity:music_genre",
    "artist": "urn:entity:music_artist",
    "art": "urn:entity:museum", 
    "museum": "urn:entity:museum",
    "books": "urn:entity:book",
    "book": "urn:entity:book",
    "author": "urn:entity:author",
}

TARGET_RECOMMENDATION_DOMAINS = [
    "travel",
    "dining"
]

async def search_qloo_item(query_name: str, domain: str = None):
    """
    Searches Qloo for either an entity or a tag by name.
    Prioritizes Tag Search for likely genres/concepts, otherwise uses Entity Search.
    And returns the first found item with its ID, type, and subtype.
    """
    
    is_likely_genre_or_concept = False
    if domain:
        domain_lower = domain.lower()
        if domain_lower in ["music", "film", "art", "books", "dining", "fashion"]:
            if len(query_name.split()) < 3 or query_name.lower() in ["sci-fi", "fantasy", "classical", "pop art", "sushi", "historical novels", "indie rock", "japanese food", "italian food"]:
                is_likely_genre_or_concept = True
    
    if is_likely_genre_or_concept:
        tags_search_url = f"{QLOO_API_BASE_URL}/v2/tags/search"
        params = {"query": query_name, "take": 1}
        try:
            print(f"DEBUG: Attempting Qloo TAG Search: {tags_search_url} with params {params}")
            response = requests.get(tags_search_url, headers=QLOO_HEADERS, params=params, timeout=30)
            response.raise_for_status()
            data = response.json()

            if data.get("success") and isinstance(data.get("results"), dict) and data["results"].get("tags"):
                tag = data["results"]["tags"][0]
                print(f"DEBUG: Qloo Tag Search Found: {tag.get('name')} (ID: {tag.get('tag_id')}, Type: {tag.get('type')})")
                return {
                    "name": tag.get("name"),
                    "id": tag.get("tag_id"),
                    "type": tag.get("type"),
                    "subtype": None 
                }
            print(f"DEBUG: Qloo Tag Search returned no suitable tags for '{query_name}'. Qloo Response: {data}")
        except requests.exceptions.RequestException as e:
            print(f"Qloo Tag Search API error for '{query_name}': {e}")
            if hasattr(e.response, 'text') and e.response.text: print(f"Qloo API Response Body: {e.response.text}")
            traceback.print_exc()
       

    # --- Fallback to Entity Search API (for specific entities or if tag search failed) ---
    entity_search_url = f"{QLOO_API_BASE_URL}/search"
    params = {"query": query_name, "take": 2}

    qloo_type_urn = None
    if domain:
        # For domains that are typically specific entities, use the type filter
        if domain.lower() not in ["dining", "restaurant", "music", "film", "art", "books", "fashion"]: # Ensure these are not strictly filtered for entity search
             qloo_type_urn = QLOO_DOMAIN_TYPE_MAP.get(domain.lower())
             if qloo_type_urn:
                 params["types"] = qloo_type_urn
             else:
                 print(f"DEBUG: No specific Qloo type mapping for direct entity search for domain '{domain}'. Searching broadly.")
        else: 
            print(f"DEBUG: Skipping 'types' filter for domain '{domain}' in Qloo entity search to allow broader matches.")
    
    try:
        print(f"DEBUG: Attempting Qloo ENTITY Search: {entity_search_url} with params {params}")
        response = requests.get(entity_search_url, headers=QLOO_HEADERS, params=params, timeout=30) 
        response.raise_for_status()
        data = response.json()
        
        entities_list = []
        if isinstance(data, dict):
            if data.get("success") and isinstance(data.get("results"), dict):
                entities_list = data["results"].get("entities", [])
            elif isinstance(data.get("results"), list):
                entities_list = data["results"]
            elif isinstance(data.get("entities"), list):
                entities_list = data["entities"]
        elif isinstance(data, list):
            entities_list = data
        
        if entities_list:
            entity = entities_list[0]
            
            qloo_types_list = entity.get("types")
            entity_type_urn = None
            if isinstance(qloo_types_list, list) and qloo_types_list:
                entity_type_urn = qloo_types_list[0]
            elif isinstance(entity.get("type"), str):
                entity_type_urn = entity.get("type")
            
            print(f"DEBUG: Qloo Entity Search Found: {entity.get('name')} (ID: {entity.get('entity_id')}, Type: {entity_type_urn}, Subtype: {entity.get('subtype')})")

            return {
                "name": entity.get("name"),
                "id": entity.get("entity_id"),
                "type": entity_type_urn,
                "subtype": entity.get("subtype")
            }
        print(f"DEBUG: Qloo Entity Search returned no suitable entities for '{query_name}' in domain '{domain or 'any'}'. Full Qloo Response (raw data): {data}")
        return None
    
    except requests.exceptions.RequestException as e:
        print(f"Qloo Entity Search API error for '{query_name}': {e}")
        if hasattr(e.response, 'text') and e.response.text:
            print(f"Qloo API Response Body: {e.response.text}")
        traceback.print_exc()
        return None


async def get_qloo_tags_from_entities_and_tags(entity_ids: list, tag_ids: list):
    """
    Qloo's Insights API to get tags associated with a list of entities and/or tags.
    Returns a list of unique tag URNs.
    """
    if not entity_ids and not tag_ids:
        print("DEBUG: No entity IDs or tag IDs provided to get_qloo_tags_from_entities_and_tags.")
        return []

    params = {
        "filter.type": "urn:tag",
        "take": 20
    }

    if entity_ids:
        params["signal.interests.entities"] = ",".join(entity_ids)
    if tag_ids:
        params["signal.interests.tags"] = ",".join(tag_ids)

    try:
        insights_url = f"{QLOO_API_BASE_URL}/v2/insights"
        print(f"DEBUG: Getting Qloo Tags: {insights_url} with params {params}")
        
        response = requests.get(insights_url, headers=QLOO_HEADERS, params=params, timeout=30) 
        response.raise_for_status()
        
        data = response.json()
        
        if data.get("success") and data["results"].get("tags"):
            tags = [tag.get("tag_id") for tag in data["results"]["tags"] if tag.get("tag_id")]
            print(f"DEBUG: Found Qloo Tags: {tags}")
            return tags
        print(f"DEBUG: No Qloo tags found for provided interests. Qloo Response: {data}")
        return []
    except requests.exceptions.RequestException as e:
        print(f"Qloo Tag Insights API error for interests: {e}")
        if hasattr(e.response, 'text') and e.response.text:
            print(f"Qloo API Response Body: {e.response.text}")
        traceback.print_exc()
        return []

async def get_qloo_recommendations_by_tags(tags: list, target_domains: list, take: int = 5):
    
    if not tags or not target_domains:
        print("DEBUG: No tags or target domains provided for get_qloo_recommendations_by_tags.")
        return []

    all_recommendations = []
    
    for domain in target_domains:
        qloo_entity_type = QLOO_DOMAIN_TYPE_MAP.get(domain.lower())
        if not qloo_entity_type:
            print(f"DEBUG: Warning: No Qloo entity type mapping found for domain: {domain}. Skipping.")
            continue

        params = {
            "filter.type": qloo_entity_type,
            "filter.tags": ",".join(tags),
            "operator.filter.tags": "union",
            "take": take,
            "sort_by": "affinity" 
        }
        
        try:
            insights_url = f"{QLOO_API_BASE_URL}/v2/insights"
            print(f"DEBUG: Getting Qloo Recommendations for {domain}: {insights_url} with params {params}")
            
            response = requests.get(insights_url, headers=QLOO_HEADERS, params=params, timeout=30) 
            response.raise_for_status()
            
            data = response.json()
            
            if data.get("success") and data["results"].get("entities"):
                for entity in data["results"]["entities"]:
                    all_recommendations.append({
                        "name": entity.get("name"),
                        "domain": domain,
                        "qloo_id": entity.get("entity_id"),
                        "qloo_type": entity.get("type"),
                        "properties": entity.get("properties", {})
                    })
                print(f"DEBUG: Found {len(data['results']['entities'])} recommendations for domain {domain}.")
            else:
                print(f"DEBUG: No Qloo recommendations found for domain {domain} with tags {tags}. Qloo Response: {data}")
        except requests.exceptions.RequestException as e:
            print(f"Qloo Recommendation Insights API error for {domain} with tags {tags}: {e}")
            if hasattr(e.response, 'text') and e.response.text:
                print(f"Qloo API Response Body: {e.response.text}")
            traceback.print_exc()
    return all_recommendations

@app.get("/")
async def read_root():
    return {"message": "Cultural Compass Backend is running! Access /docs for API documentation."}

# --- Main Recommendation Endpoint ---
@app.post("/recommend")
async def get_recommendations(request: RecommendationRequest):
    try:
        print(f"DEBUG: Received request with user_input: {request.user_input}")
        user_tastes = await extract_taste_entities(request.user_input)
        if not user_tastes:
            print("DEBUG: No user tastes extracted by LLM.")
            return {"recommendation_text": "I couldn't quite understand your tastes. Could you tell me more about your favorite music, movies or other cultural interests?"}
        
        qloo_entity_urns_for_analysis = []
        qloo_tag_urns_for_analysis = []
        user_taste_details = [] 

        print(f"DEBUG: Extracted user tastes: {user_tastes}")
        for taste in user_tastes:
            found_qloo_item = await search_qloo_item(taste['name'], taste['domain'])
            
            if found_qloo_item and found_qloo_item.get("id"):
                item_id = found_qloo_item["id"]
                item_type_raw = found_qloo_item.get("type")
                item_type = str(item_type_raw).lower() if item_type_raw is not None else ""
                print(f"DEBUG: Item type extracted for categorization: '{item_type}' (raw: '{item_type_raw}')")
                if "urn:entity:" in item_type:
                    qloo_entity_urns_for_analysis.append(item_id)
                    print(f"DEBUG: Categorized '{found_qloo_item['name']}' (ID: {item_id}, Type: {item_type}) as ENTITY URN.")
                elif "urn:tag:" in item_type:
                    qloo_tag_urns_for_analysis.append(item_id)
                    print(f"DEBUG: Categorized '{found_qloo_item['name']}' (ID: {item_id}, Type: {item_type}) as TAG URN.")
                else:
                    print(f"DEBUG: Found Qloo item '{found_qloo_item['name']}' with unhandled URN type: {item_type}. Skipping for analysis.")
                
                user_taste_details.append({
                    "name": found_qloo_item["name"],
                    "domain": taste["domain"],
                    "qloo_id": found_qloo_item["id"],
                    "qloo_type": found_qloo_item["type"],
                    "qloo_subtype": found_qloo_item.get("subtype")
                })
            else:
                print(f"DEBUG: Failed to get a valid Qloo ID for: {taste['name']} in domain {taste['domain']} from Qloo search.")

        if not qloo_entity_urns_for_analysis and not qloo_tag_urns_for_analysis:
            print("DEBUG: No valid Qloo Entity or Tag URNs found for analysis after searching for ALL tastes.")
            return {"recommendation_text": "I couldn't find enough specific cultural entities or tags in Qloo's database based on your input. Please try with more widely known interests."}

        relevant_tags = await get_qloo_tags_from_entities_and_tags(
            entity_ids=qloo_entity_urns_for_analysis,
            tag_ids=qloo_tag_urns_for_analysis
        )
        if not relevant_tags:
            print("DEBUG: No relevant tags found by Qloo for the extracted interests.")
            return {"recommendation_text": "I found your interests, but Qloo's Taste AI couldn't generate relevant cultural tags for them. This might be due to very niche interests or data limitations."}
        
        final_qloo_recommendations = await get_qloo_recommendations_by_tags(
            tags=relevant_tags,
            target_domains=TARGET_RECOMMENDATION_DOMAINS,
            take=3
        )

        if not final_qloo_recommendations:
            print("DEBUG: No final cross-domain recommendations found by Qloo.")
            return {"recommendation_text": "I found your tastes and relevant cultural tags, but couldn't find specific recommendations in other domains using Qloo's data. Try different input interests!"}
        
        data_for_llm_synthesis = {
            "user_original_tastes": user_taste_details,
            "qloo_generated_tags": [{"name": tag_id.split(':')[-1].replace('_',' ').title(), "id": tag_id, "type": ":".join(tag_id.split(':')[:-1])} for tag_id in relevant_tags[:5]],
            "qloo_cross_domain_recommendations": final_qloo_recommendations
        }
        print(f"DEBUG: Data for LLM synthesis:\n{json.dumps(data_for_llm_synthesis, indent=2)}")

        final_recommendation_text = await synthesize_recommendations(
            request.user_input,
            data_for_llm_synthesis
        )
        
        return {"recommendation_text": final_recommendation_text}

    except HTTPException as e:
        print(f"DEBUG: HTTPException caught: {e.detail}")
        raise e
    except Exception as e:
        print(f"DEBUG: An unexpected error occurred in /recommend: {e}")
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=f"An internal server error occurred: {e}")