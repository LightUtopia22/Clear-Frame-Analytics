# Clear Frame Analytics

Clear Frame Analytics is a web-based application designed to automate
data cleaning, analysis, and visualization for CSV and Excel datasets.

## Features

- CSV and Excel file uploads
- Automatic data type detection
- Data cleaning and standardization
- AI-assisted analysis requests
- Automatic visualization generation
- Visualization customization
- PNG and PDF export

## Technologies

- Python
- Streamlit
- Pandas
- NumPy
- OpenPyXL
- Matplotlib
- OpenAI API

## Running the Application

Install the required packages:

    pip install -r requirements.txt

Run the application:

    streamlit run app.py


## OpenAI API Configuration

Clear Frame Analytics requires an OpenAI API key to enable AI-assisted data analysis.
1. Obtain an API key from the OpenAI Platform.
2. Go to the .streamlit folder in the project's root directory.
3. Create a secrets.toml file inside that folder.
4. Add the following configuration:
    OPENAI_API_KEY = "your_api_key_here"
5. Restart the application.
   
Users who wish to explore the application without configuring their own API key can access the Live Demo.

## Live Demo
https://clear-frame-analytics.streamlit.app/
