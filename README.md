# ✨ Cross-Domain Prompt Engineering Toolkit

A Streamlit web application for generating and testing AI prompts across multiple domains including Marketing & Content, Education & Tutoring, Software Development, and Healthcare.

## 🚀 Quick Start

### 1. Install Dependencies

```bash
pip install -r requirements.txt
```

### 2. Set Up Environment Variables

Create a `.env` file in the project root:

```env
OPENAI_API_KEY=your_openai_api_key_here
```

### 3. Run the Application

```bash
streamlit run app.py
```

The app will open in your default web browser at `http://localhost:8501`

## 📁 Project Structure

```
.
├── app.py              # Main Streamlit application
├── templates.json      # Domain templates and prompt patterns
├── history.json        # Local storage for prompt history (auto-generated)
├── requirements.txt    # Python dependencies
├── .env               # Environment variables (create this)
└── README.md          # This file
```

## 🎯 Features

- **Domain Selection**: Choose from 4 predefined domains
- **Use Case Templates**: Pre-built prompt templates for each domain
- **Dynamic Form Generation**: Forms adapt based on selected template variables
- **Prompt Preview**: See your generated prompt before sending
- **OpenAI Integration**: Send prompts directly to OpenAI API
- **Response Management**: Copy or download AI responses
- **History Tracking**: View and manage your prompt history

## 📋 Available Domains & Use Cases

### Marketing & Content
- Instagram Caption Generator
- Blog Outline Generator

### Education & Tutoring
- Lesson Plan Creator

### Software Development
- Bug Fix Assistant

### Healthcare
- Health Awareness Message

## 🔧 Configuration

The app uses `templates.json` to define domains, use cases, and prompt patterns. You can customize this file to add new domains or modify existing templates.

## 📝 Usage

1. Select a domain from the sidebar
2. Choose a use case
3. Fill in the required form fields
4. Review the generated prompt
5. Click "Send to OpenAI" to get AI response
6. Copy or download the response

## 🔐 Security Note

Never commit your `.env` file to version control. Keep your OpenAI API key secure.

## 📄 License

This project is provided as-is for educational and development purposes.

