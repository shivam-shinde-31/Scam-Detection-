# Cyber Safety Buddy (web app)

A small Streamlit chat page that sends the user's message to a Granite model on IBM watsonx.ai.
It finds the most relevant notes in `knowledge.txt` and passes them to the model with the system prompt.

## Files
- `app.py` - the web page and the call to watsonx.ai
- `retrieval.py` - simple keyword search over the knowledge notes
- `knowledge.txt` - the knowledge base
- `requirements.txt` - libraries to install
- `.streamlit/secrets.toml.example` - shows which secrets are needed

## What you need from IBM
1. **API key**: IBM Cloud > Manage > Access (IAM) > API keys > Create. Copy it once and keep it private.
2. **Project ID**: open your project in watsonx.ai > Manage > General > Project ID.
3. Region URL: Dallas is https://us-south.ml.cloud.ibm.com (default in the app).
4. The project must have the watsonx.ai Runtime service linked (it already does in your sandbox).

## Run on your computer (optional)
    pip install -r requirements.txt
    copy .streamlit/secrets.toml.example to .streamlit/secrets.toml and fill in the values
    streamlit run app.py

## Deploy free on Streamlit Community Cloud
1. Create a GitHub repository and upload all files EXCEPT `secrets.toml` (the `.gitignore` already blocks it).
2. Go to share.streamlit.io and sign in with GitHub.
3. Click Create app, choose your repository, branch main, main file `app.py`.
4. Open Advanced settings > Secrets and paste:

       WATSONX_API_KEY = "your key"
       WATSONX_PROJECT_ID = "your project id"
       WATSONX_URL = "https://us-south.ml.cloud.ibm.com"
       WATSONX_MODEL_ID = "ibm/granite-4-h-small"

5. Click Deploy. You get a public link to put in your report.

## Notes
- Anyone with the link uses your free token allowance. The app limits each chat to 15 messages. Share the link only when needed, and delete the API key when the internship is over.
- Long digit strings (OTPs, phone, card numbers) are hidden before they leave the browser session.
- If the model name is not available in your region, change WATSONX_MODEL_ID to one shown in Prompt Lab's model list.
