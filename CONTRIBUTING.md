# Contributing to CivicAI

Thank you for your interest in contributing to CivicAI! This document provides guidelines for contributing.

## Code of Conduct

- Be respectful and inclusive
- Focus on factual, data-driven analysis
- Maintain transparency in all contributions
- Follow ethical guidelines for public data analysis

## Development Setup

1. Fork the repository
2. Clone your fork
3. Set up backend:
   ```bash
   cd backend
   pip install -r requirements.txt
   ```
4. Set up frontend:
   ```bash
   cd frontend
   npm install
   ```
5. Set up database:
   ```bash
   # Create PostgreSQL database
   createdb civicai
   # Run migrations (when available)
   ```

## Contribution Guidelines

### Pull Request Process

1. Create a feature branch from `main`
2. Make your changes
3. Add tests if applicable
4. Update documentation
5. Submit pull request with clear description

### Code Style

- Backend: Follow PEP 8
- Frontend: Follow ESLint configuration
- Use type hints in Python
- Use TypeScript for frontend

### Testing

- Write tests for new features
- Ensure all tests pass
- Maintain test coverage

## Areas for Contribution

- Data ingestion improvements
- NLP model enhancements
- Statistical analysis methods
- Frontend UI/UX improvements
- Documentation
- Testing

## Questions?

Open an issue or contact the maintainers.

