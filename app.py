# --- NEW IMPORT ---
from huggingface_hub import InferenceClient
# 'requests' is no longer needed for the API call
import io
import base64
from PIL import Image
from flask import Flask, render_template, request

# --- CONFIGURATION ---
API_KEY = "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" 
API_MODEL = "stabilityai/stable-diffusion-xl-base-1.0"

# --- NEW: INITIALIZE THE CLIENT ---
# We create the client once, using your API key.
# We also remove the host, as the client handles that.
client = InferenceClient(
    token=API_KEY,
)

app = Flask(__name__)

# --- ROUTES (The URLs) ---

@app.route('/')
def home():
    # Renders the HTML file from the 'templates' folder
    return render_template('index.html')

@app.route('/generate', methods=['POST'])
def generate():
    base_prompt = request.form['prompt']
    print(f"Received prompt: {base_prompt}")

    # (The API_KEY check is still fine, no changes needed)
    if API_KEY == "hf_...YOUR_HUGGING_FACE_TOKEN_HERE..." or API_KEY == "":
        print("--- API ERROR ---")
        # ... (error handling code is unchanged) ...
        error_msg = "Error: The Hugging Face API_KEY is not set on the server. Please add it to the app.py file."
        return render_template('index.html', error=error_msg, old_prompt=base_prompt)

    
    print(f"Calling Hugging Face API for model: {API_MODEL}")
    print("This may take 10-30s for the free model to 'wake up'...")
    
    # --- UPDATED: API CALL ---
    # This is now much simpler.
    # We've replaced the 'requests.post()' and 'response.status_code' checks
    # with a single client call inside a try...except block.
    try:
        # The client.text_to_image call directly returns a PIL Image object
        img = client.text_to_image(
            base_prompt,
            model=API_MODEL,
        )

        print("API call successful. Processing image...")
        
        # We can skip 'Image.open()' because 'img' is already a PIL Image!
        buffered = io.BytesIO()
        img.save(buffered, format="WEBP")
        
        img_str = base64.b64encode(buffered.getvalue()).decode('utf-8')
        
        return render_template('index.html', generated_image=img_str, old_prompt=base_prompt)

    # --- UPDATED: ERROR HANDLING ---
    # We now catch a general Exception, as the client library
    # handles different types of API errors (like 403, 500, etc.)
    except Exception as e:
        print(f"--- API ERROR ---: {e}")
        error_details = f"API Error: {e}"
        return render_template('index.html', error=error_details, old_prompt=base_prompt)

# --- Run the App ---
if __name__ == '__main__':
    app.run(debug=True, port=5000)