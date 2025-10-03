# 🔍 Code Smell Detector

A comprehensive Python application that detects common code smells in software development. This project was developed as part of a software engineering assignment to identify and analyze code quality issues.

## ✨ Features

- **6 Code Smell Types**: Detects Long Method, God Class, Duplicated Code, Large Parameter List, Magic Numbers, and Feature Envy
- **Dual Interface**: Both command-line and graphical user interface
- **Configurable Detection**: Customizable thresholds for each smell type
- **Professional GUI**: Modern, user-friendly interface with tabbed layout
- **Comprehensive Reporting**: Detailed analysis with file locations and descriptions
- **Multiple File Support**: Analyze single or multiple Python files
- **Export Functionality**: Save analysis reports to files

## 🚀 Quick Start

### GUI Interface (Recommended)
```bash
python gui_detector.py
```

### Command-Line Interface
```bash
# Basic detection
python smell_detector.py smelly_code.py

# Specific smells only
python smell_detector.py smelly_code.py --only LongMethod,MagicNumbers

# Exclude specific smells
python smell_detector.py smelly_code.py --exclude DuplicatedCode

# Save report to file
python smell_detector.py smelly_code.py --output report.txt
```

## 📁 Project Structure

```
code_smell_detector/
├── smell_detector.py          # Main detection engine
├── gui_detector.py            # GUI interface
├── smelly_code.py             # Deliberately smelly code for testing
├── external_calculator.py     # External test sample
├── test_smelly_code.py       # Unit tests
├── config.yml                # Configuration file
├── docs/
│   └── smells.md             # Smell documentation
└── README.md                 # This file
```

## 🧪 Testing

### Run Unit Tests
```bash
python -m unittest test_smelly_code.py -v
```

### Test Smelly Code
```bash
python smelly_code.py
```

## 📊 Available Code Smells

1. **Long Method** - Methods with too many lines (threshold: 30)
2. **God Class** - Classes with too many methods/lines (thresholds: 10 methods, 200 lines)
3. **Duplicated Code** - Similar code blocks (similarity threshold: 80%)
4. **Large Parameter List** - Methods with too many parameters (threshold: 5)
5. **Magic Numbers** - Hardcoded numeric literals
6. **Feature Envy** - Methods using other classes more than their own

## ⚙️ Configuration

Edit `config.yml` to adjust detection thresholds:
```yaml
smells:
  LongMethod:
    enabled: true
    threshold: 30
  # ... other settings
```

## 🎯 Requirements Fulfilled

- ✅ **Deliberately Smelly Code**: All 6 smells implemented with unit tests and documentation
- ✅ **Detection Application**: Complete system with CLI, GUI, and config support
- ✅ **Testing**: Unit tests, self-testing, and external sample testing
- ✅ **Documentation**: Comprehensive smell documentation and detection logic

## 🛠️ Installation

1. Clone the repository
2. Install required dependencies:
   ```bash
   pip install pyyaml
   ```
3. Run the application:
   ```bash
   python gui_detector.py
   ```

## 📝 License

This project is developed for educational purposes as part of a software engineering assignment.

## 🤝 Contributing

This is an academic project. For educational use only.
