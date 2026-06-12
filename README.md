# FITCOACH AI - Professional Fitness Transformation Assistant

FITCOACH AI is a premium, conversational web application built with Streamlit and powered by a local Ollama LLM instance. It is designed to guide users through a personalized fitness transformation program across nutrition, training, and recovery.

## Features

- **Conversational User Assessment**: Collects 18 essential variables step-by-step without overwhelming the user.
- **Dynamic Sidebar Dashboard**: Displays a real-time progress bar and profile checklist of gathered details.
- **Local AI Integration**: Extracts details and generates tailored plans using a local Ollama instance (default model: `llama3`).
- **Precision Math Engine**: Calculates BMI, BMR (Mifflin-St Jeor), TDEE, Target Calories, and custom macro targets (protein, carbs, fats, hydration) in Python to guarantee accuracy.
- **Silent Multi-Agent Plan Generation**: Simulates distinct expert agents (Nutrition, Workout, Recovery, Progress) with high-end visual progress spinners.
- **Success Tracking & Daily Checklists**: Includes interactive checklist actions and progress metric logging.
- **Exporting Options**: Download your customized report directly as a Markdown document.

## Setup Instructions

### Prerequisites
1. **Python**: Ensure Python 3.8 or higher is installed.
2. **Ollama**: Download and install [Ollama](https://ollama.com/).
   - Start the Ollama application.
   - Pull a suitable model of your choice, e.g.:
     ```bash
     ollama pull llama3
     ```
     *(You can also pull `mistral`, `gemma2`, `phi3`, etc. and specify the model name in the app UI)*

### Installation
1. Navigate to the project directory:
   ```bash
   cd fitcoach_ai
   ```
2. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

### Running the App
1. Start the Streamlit application:
   ```bash
   streamlit run app.py
   ```
2. Open the URL printed in your console (usually `http://localhost:8501`) in your web browser.

## Project Structure
- `app.py`: Main Streamlit application with custom layout, styles, and tabs.
- `utils.py`: Analytical calculations (BMR, TDEE, macros) and Ollama connection calls.
- `prompts.py`: Systems prompts for the conversational coach and multi-agent plan generators.
- `requirements.txt`: Python package dependencies.
- `test_math.py`: Local unit tests validating mathematical targets.
