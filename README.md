# Perpustakaan Digital - AI Chatbot

An intelligent chatbot for library management that can answer questions about library data using natural language queries. The chatbot uses Google Gemini AI to understand user questions and automatically generates SQL queries to retrieve information from the library database.

## Features

- **Natural Language Queries**: Ask questions in plain language about library data
- **Intelligent SQL Generation**: Automatically converts questions to SQL queries
- **Comprehensive Library Database**: Includes members, books, shelves, stock, and borrowing records
- **Real-time Data Analysis**: Get instant insights about library operations
- **User-friendly Interface**: Built with Streamlit for easy interaction

## Database Schema

The system includes the following tables:
- **anggota**: Library members information
- **buku**: Books catalog with details
- **rak**: Shelf organization and locations
- **buku_stok**: Book inventory management
- **peminjaman**: Borrowing records and history

## Installation

1. Clone the repository:
```bash
git clone <repository-url>
cd final-project
```

2. Install dependencies:
```bash
pip install -r requirements.txt
```

3. Set up environment variables:
Create a `.env` file with your Google API key:
```
API_KEY=your_google_gemini_api_key_here
```

4. Initialize the database:
```bash
python database.py
```

## Usage

Run the Streamlit application:
```bash
streamlit run ai-chatbot-perpustakaan.py
```

Open your browser and navigate to the provided local URL (typically `http://localhost:8501`).

## Example Queries

- "Show me the most popular books"
- "How many members joined this year?"
- "Which books are currently available?"
- "List all books by a specific author"
- "Show borrowing statistics"

## Technologies Used

- **Streamlit**: Web interface
- **SQLite**: Database management
- **Google Gemini AI**: Natural language processing
- **LangChain**: AI framework for tool integration
- **LangGraph**: Agent orchestration
- **Faker**: Sample data generation

## Project Structure

```
final-project/
├── ai-chatbot-perpustakaan.py  # Main Streamlit application
├── database.py                 # Database operations and initialization
├── library_data.db            # SQLite database file
├── requirements.txt           # Python dependencies
├── .env                      # Environment variables
├── .gitignore               # Git ignore rules
└── README.md               # Project documentation
```

## License

This project is part of the Hacktiv8 final project coursework.