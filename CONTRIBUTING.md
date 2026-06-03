# Contributing to PromptForge Studio

First, thank you for considering contributing to PromptForge Studio! 🎉

## How to Contribute

### Reporting Bugs
1. Check if the bug has already been reported in [Issues](https://github.com/gitstq/PromptForge-Studio/issues)
2. If not, create a new issue with:
   - Clear description of the bug
   - Steps to reproduce
   - Expected vs actual behavior
   - Your environment (OS, Python version)

### Submitting Changes
1. Fork the repository
2. Create a feature branch (`git checkout -b feature/your-feature`)
3. Make your changes
4. Add tests for new functionality
5. Ensure all tests pass (`python -m pytest tests/`)
6. Commit with conventional commit messages:
   - `feat: add new feature`
   - `fix: fix bug`
   - `docs: update documentation`
   - `refactor: code refactoring`
7. Push and create a Pull Request

### Development Setup
```bash
git clone https://github.com/gitstq/PromptForge-Studio.git
cd PromptForge-Studio
python -m promptforge
```

### Code Style
- Follow PEP 8 conventions
- Add docstrings to public functions
- Keep functions focused and small
- Write tests for new features

## License
By contributing, you agree that your contributions will be licensed under the MIT License.
