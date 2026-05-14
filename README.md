# Financial Budget Tracker with AI-Based Daily Financial Adviser

A comprehensive FastAPI backend for personal finance management with AI-powered financial advice and budgeting tools.

## Features

- **User Authentication**: JWT-based authentication with secure password hashing
- **Income Tracking**: Record and manage multiple income sources
- **Expense Management**: Track expenses by category with need/want classification
- **Budget Planning**: Set monthly budgets and monitor spending against limits
- **Financial Analytics**: Comprehensive dashboard with spending insights
- **AI-Powered Advice**: Personalized financial recommendations using OpenAI
- **Financial Health Score**: Automated scoring system for financial wellness

## Tech Stack

- **Backend**: FastAPI
- **Database**: PostgreSQL with SQLAlchemy ORM
- **Authentication**: JWT tokens with bcrypt hashing
- **AI**: OpenAI GPT integration
- **Validation**: Pydantic models
- **CORS**: Configurable CORS middleware

## Project Structure

```
backend/
├── auth/                 # Authentication modules
├── database/            # Database models and connections
├── routes/              # API route handlers
├── schemas/             # Pydantic models
├── services/            # Business logic services
├── utils/               # Helper functions and constants
├── middleware/          # Custom middleware
├── main.py             # Application entry point
├── requirements.txt    # Python dependencies
├── .env               # Environment variables
└── README.md          # This file
```

## Installation

1. **Clone the repository**
   ```bash
   git clone <repository-url>
   cd finance_tracker/backend
   ```

2. **Create virtual environment**
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. **Install dependencies**
   ```bash
   pip install -p requirements.txt
   ```

4. **Set up PostgreSQL database**
   ```sql
   CREATE DATABASE finance_tracker;
   ```

5. **Configure environment variables**
   Copy `.env` and update the values:
   ```bash
   DATABASE_URL=postgresql://username:password@localhost:5432/finance_tracker
   SECRET_KEY=your-secret-key-here
   OPENAI_API_KEY=your-openai-api-key-here
   ```

6. **Run database migrations**
   ```bash
   python -c "from database.database import engine, Base; Base.metadata.create_all(bind=engine)"
   ```

## Running the Application

### Development
```bash
uvicorn main:app --reload
```

### Production
```bash
uvicorn main:app --host 0.0.0.0 --port 8000
```

The API will be available at `http://localhost:8000`

## API Documentation

Once the server is running, visit:
- **Swagger UI**: `http://localhost:8000/docs`
- **ReDoc**: `http://localhost:8000/redoc`

## API Endpoints

### Authentication
- `POST /api/users/register` - Register new user
- `POST /api/users/login` - User login
- `GET /api/users/profile` - Get user profile
- `PUT /api/users/profile` - Update user profile

### Income Management
- `POST /api/income/` - Create income entry
- `GET /api/income/` - Get user incomes
- `GET /api/income/monthly` - Get monthly income summary
- `PUT /api/income/{income_id}` - Update income entry
- `DELETE /api/income/{income_id}` - Delete income entry

### Expense Management
- `POST /api/expenses/` - Create expense entry
- `GET /api/expenses/` - Get user expenses
- `GET /api/expenses/categories` - Get expense categories
- `GET /api/expenses/summary` - Get expense summary
- `PUT /api/expenses/{expense_id}` - Update expense entry
- `DELETE /api/expenses/{expense_id}` - Delete expense entry

### Budget Management
- `POST /api/budgets/` - Create budget
- `GET /api/budgets/` - Get user budgets
- `GET /api/budgets/alerts` - Get budget alerts
- `PUT /api/budgets/{budget_id}` - Update budget
- `DELETE /api/budgets/{budget_id}` - Delete budget

### Dashboard & Analytics
- `GET /api/dashboard/` - Get dashboard data
- `GET /api/dashboard/score` - Get financial health score

### AI Advice
- `GET /api/advice/` - Get personalized financial advice
- `GET /api/advice/history` - Get advice history

## Database Schema

### Users
- id, name, email, password, created_at

### Incomes
- id, user_id, source, amount, income_type, date

### Expenses
- id, user_id, title, category, amount, description, date, need_or_want, payment_method

### Budgets
- id, user_id, category, limit_amount, month

### AI Advice Logs
- id, user_id, advice, created_at

## Environment Variables

| Variable | Description | Default |
|----------|-------------|---------|
| `DATABASE_URL` | PostgreSQL connection string | Required |
| `SECRET_KEY` | JWT secret key | Required |
| `ALGORITHM` | JWT algorithm | HS256 |
| `ACCESS_TOKEN_EXPIRE_MINUTES` | Token expiration time | 60 |
| `OPENAI_API_KEY` | OpenAI API key for AI advice | Optional |
| `DEBUG` | Enable debug mode | False |
| `CORS_ORIGINS` | Allowed CORS origins | http://localhost:3000,http://localhost:5173 |

## Testing

```bash
# Run with test database
export DATABASE_URL="postgresql://user:pass@localhost:5432/test_db"
python -m pytest
```

## Deployment

### Docker
```dockerfile
FROM python:3.11-slim

WORKDIR /app
COPY requirements.txt .
RUN pip install -r requirements.txt

COPY . .
EXPOSE 8000

CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"]
```

### Docker Compose
```yaml
version: '3.8'
services:
  app:
    build: .
    ports:
      - "8000:8000"
    environment:
      - DATABASE_URL=postgresql://user:pass@db:5432/finance_tracker
    depends_on:
      - db

  db:
    image: postgres:15
    environment:
      - POSTGRES_DB=finance_tracker
      - POSTGRES_USER=user
      - POSTGRES_PASSWORD=pass
    volumes:
      - postgres_data:/var/lib/postgresql/data

volumes:
  postgres_data:
```

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests
5. Submit a pull request

## License

This project is licensed under the MIT License.